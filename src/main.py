"""
Main Application Entry Point
-----------------------------

This module contains the primary entry point that initializes and runs the
ShamsiTray application. It sets up the application instance, handles asset
verification, loads necessary resources like fonts, and launches the system
tray icon controller.
"""
import ctypes
import sys

from PySide6.QtCore import QLockFile, Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication, QSystemTrayIcon

from config import APP_CONFIG
from portable_common import (ALREADY_RUNNING_EXIT, HANDOFF_FAILED_EXIT,
                             clean_superseded_backup, heal_interrupted_update,
                             relaunch_app, take_update_announcement)
from utils.asset_loader import verify_assets, load_fonts
from utils.date_utils import to_persian_digits
from utils.json_settings import JsonSettings
from utils.logger import install_qt_message_handler, setup_logging
from utils.settings_migration import migrate_from_registry
from utils.stylesheet_guard import install_stylesheet_guard
from core.app_controller import SystemTrayIcon
from core.update_checker import clear_applied_installer, is_newer_version
from ui.widgets.confirm_dialog import ConfirmDialog
from ui.windows.tutorial_window import TutorialWindow

logger = setup_logging(__name__)
# The Qt-free heal module cannot import utils.logger (that imports config),
# so its wait-start diagnostics ride the shared handlers from here.
setup_logging("portable_common")


def _handoff_failure_notice() -> None:
    """A native message box: no QApplication exists yet at handoff time."""
    try:
        ctypes.windll.user32.MessageBoxW(
            None, "بروزرسانی اعمال شد. لطفا برنامه را دوباره اجرا کنید.",
            APP_CONFIG.APP_NAME, 0x00000040)  # MB_ICONINFORMATION
    except Exception:
        # The handoff failure path must never break the exit itself; the
        # log line beside it carries the same fact.
        pass


def _version_changed(recorded: str, running: str) -> bool:
    """Whether two version strings name two different releases.

    Not a string comparison: the running version can be padded to four parts
    while the recorded one carries three (a tag spells "1.4.23", an exe
    resource "1.4.23.0"), and announcing a change that did not happen is worse
    than staying quiet. Two versions the numeric compare cannot read are
    treated as unchanged for the same reason - the notice is a claim.
    """
    if recorded == running:
        return False
    return is_newer_version(recorded, running) or is_newer_version(running, recorded)


# The frozen payload's smoke test, run by the release workflow against the
# installed tree and the extracted portable tree. A probe, not a boot: it
# verifies the shipped assets and fonts, creates the data dir, reads the
# settings store, and exits. No lock (a probe must never contend with a
# running instance), no boot heal (a probe must never repair), no tray - a CI
# runner has no notification area, and the payload is what this judges. It is
# also dialog-free on purpose: nothing on a runner could dismiss a modal, so
# the exit code is the whole report. For a portable copy the created Data dir
# is the proof the tree resolved as the portable flavor.
SELF_CHECK_FLAG = "--self-check"


def _run_self_check() -> int:
    """Verify the shipped payload; returns the process exit code."""
    install_qt_message_handler()
    # The data dir comes FIRST: the rotating file handler opens lazily on the
    # first record, so a probe that logged before creating Data wrote a
    # FileNotFoundError traceback into every packaged run - and the exit code
    # was still right, which is exactly why it went unnoticed.
    if not APP_CONFIG.ensure_user_data_dirs():
        logger.error("Self-check failed: cannot create %s",
                     APP_CONFIG.USER_DATA_DIR)
        return 1
    logger.info("Self-check: %s v%s (%s flavor), app dir %s",
                APP_CONFIG.APP_NAME, APP_CONFIG.APP_VERSION,
                "portable" if APP_CONFIG.IS_PORTABLE_BUILD else "installed",
                APP_CONFIG.APP_DIR)
    try:
        verify_assets()
        load_fonts()
    except (FileNotFoundError, RuntimeError, OSError) as e:
        logger.error("Self-check failed: %s", e)
        return 1
    # A store that could not be read is a broken install, not a first run.
    settings = JsonSettings()
    if settings.read_only or settings.recovery_backup:
        logger.error("Self-check failed: the settings store is unreadable.")
        return 1
    logger.info("Self-check passed.")
    return 0


def main():
    """Initialize and run the ShamsiTray application."""

    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)

    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    # One seam for the styling churn, installed before any widget exists so
    # every surface is covered: Qt re-parses and re-polishes on every
    # ``setStyleSheet``, even for the sheet the widget already carries, and
    # the app re-applies identical sheets per window open (a calendar open
    # measured 179 calls, all identical). See utils.stylesheet_guard.
    install_stylesheet_guard()

    # The payload probe (see SELF_CHECK_FLAG) runs before the lock and the
    # boot heal: it must never contend with a running instance, and it must
    # never repair an interrupted update it did not diagnose.
    if SELF_CHECK_FLAG in sys.argv:
        sys.exit(_run_self_check())

    # Single-instance guard, acquired BEFORE any user-state work - including
    # the portable boot self-heal below. Without it, the installer's auto-run
    # plus a manual launch produce two tray icons racing on the same settings
    # and events files; with it, a boot racing a live updater's swap cannot
    # heal under that swap (contention skips the heal entirely - the
    # instance holding the lock either has healthy data or ran its own heal
    # at its own boot). For a portable copy the lock lives in the machine's
    # temp dir (see Config.instance_lock_path), so taking it pre-creates
    # nothing the heal needs to observe absent; for an installed copy the
    # lock's creation IS the data dir's first creation, and that flavor has
    # no .old repair to defeat. The lock must also cover the one-time
    # registry->JSON migration, which is exactly the kind of stateful step
    # two near-simultaneous launches could both run before either acquired a
    # later lock, and auto-heals when a crashed process leaves it behind
    # (QLockFile tests staleness itself).
    lock = QLockFile(str(APP_CONFIG.instance_lock_path()))
    # The lock guards the app for its whole runtime, so it must never expire by
    # age: Qt documents that a resource protected indefinitely should always
    # call setStaleLockTime(0). Zero only turns the timestamp expiry off - a
    # lock whose owner is gone is still detected and healed through the pid
    # check, so a crashed instance does not block the next launch.
    lock.setStaleLockTime(0)
    if not lock.tryLock(0):
        if lock.error() != QLockFile.LockError.LockFailedError:
            # A lock failure other than contention has a cause of its own: an
            # unwritable temp/data dir (PermissionError) or a full disk
            # (UnknownError) fails the lock with no other instance around, and
            # reporting that as "already running" while exiting 0 would make
            # the launch look fine while nothing actually started. For a
            # portable copy the interrupted-update repair still runs first:
            # the lock's failure says nothing about Data, and the repair must
            # run before any log write can pre-create the dirs it needs
            # absent (the repair itself never logs).
            if APP_CONFIG.IS_PORTABLE_BUILD and APP_CONFIG.APP_DIR:
                heal_interrupted_update(APP_CONFIG.APP_DIR)
            logger.error(f"Cannot acquire the single-instance lock ({lock.error().name}); exiting.")
            ConfirmDialog.notify(None, "خطای اجرا",
                                 "برنامه نتوانست قفل اجرا را ایجاد کند. دسترسی به پوشه داده‌ها را بررسی کنید.",
                                 glyph=APP_CONFIG.FAS.FA_CIRCLE_EXCLAMATION,
                                 danger=True)
            sys.exit(1)
        logger.warning("Another ShamsiTray instance is already running; exiting.")
        ConfirmDialog.notify(None, "اجرای برنامه",
                             "یک نسخه دیگر از برنامه در حال اجرا است.",
                             glyph=APP_CONFIG.FAS.FA_CIRCLE_INFO)
        # A distinct code, not 0: the portable updater's launch-confirm
        # window reads ANY exit as a crashed boot and would roll back a
        # good update - this one means "another instance already runs the
        # updated tree" there.
        sys.exit(ALREADY_RUNNING_EXIT)

    # The portable boot self-heal, now under the lock: the interrupted-update
    # repair only observes the user's store ABSENT, so no data-dir
    # pre-creation may happen ahead of it - the logger's file handler is
    # delayed (delay=True) precisely so neither its import-time build nor a
    # first record can create the dirs first, and the lock-failure paths
    # above order their own writes the same way. Inside the repair, a record
    # the updater may still be acting on makes the boot WAIT for it to settle
    # (heal_interrupted_update) instead of repairing under a live swap. The
    # ensure right behind it is safe again: the store is repaired (or stayed
    # lost), so pre-creating the dirs is just what every boot already did.
    heal = None
    if APP_CONFIG.IS_PORTABLE_BUILD and APP_CONFIG.APP_DIR:
        heal = heal_interrupted_update(APP_CONFIG.APP_DIR,
                                       running_version=APP_CONFIG.APP_VERSION)
    if heal is not None and heal.handoff_required:
        # This boot healed AFTER the updater's swap: the tree on disk holds
        # the target version and this process is still the old image. Hand
        # the boot over - release the lock, spawn the updated exe, exit.
        # The spawned exe runs its own (no-op) heal and takes the lock back.
        logger.info("portable boot heal: the staged update is live on disk "
                    "while this process is the old image; handing off.")
        lock.unlock()
        try:
            relaunch_app(APP_CONFIG.APP_DIR)
        except OSError as e:
            logger.error("portable handoff: relaunching the updated app "
                         "failed (%s).", e)
            _handoff_failure_notice()
            sys.exit(HANDOFF_FAILED_EXIT)
        # The updated tree takes the boot from here; this process is done.
        return 0
    APP_CONFIG.ensure_user_data_dirs()
    if heal is not None:
        # The waited boot is the diagnosable case ("the app took a while to
        # start"): the seconds and the verdict go to the log even when the
        # settle ended without a repair to report.
        if heal.apply_wait_s > 0:
            logger.info("portable boot heal: waited %.1fs for the updater to "
                        "settle (reason=%s).", heal.apply_wait_s,
                        heal.apply_settle_reason)
        if heal.record_consumed or heal.data_restored or heal.data_error:
            logger.info("portable boot heal: %s", heal)
        if heal.version_read_failed:
            # Diagnostics AFTER the ensure: a handoff verdict that could not
            # read the updated exe's version refused it, and the boot
            # proceeds as plain - the user should find that in the log.
            logger.warning("portable boot heal: the updated exe's version "
                           "could not be read; no handoff was attempted.")

    # Route Qt's own diagnostics into the rotating log and drop the two
    # known-benign internals warnings (QSslSocket teardown, QSS font resolve)
    # that kept popping up as stderr noise after normal operations.
    install_qt_message_handler()

    logger.info(f"Starting {APP_CONFIG.APP_NAME} v{APP_CONFIG.APP_VERSION} "
                f"({'portable' if APP_CONFIG.IS_PORTABLE_BUILD else 'installed'} flavor)")

    try:
        verify_assets()
    except FileNotFoundError as e:
        ConfirmDialog.notify(None, "خطای فایل‌های برنامه", str(e),
                             danger=True, glyph=APP_CONFIG.FAS.FA_CIRCLE_EXCLAMATION)
        sys.exit(1)

    if sys.platform == 'win32':
        try:
            # Stable AppUserModelID: Microsoft's AppUserModelID guidance says the
            # version segment is only for apps that must coexist as separate
            # taskbar entities, and should be omitted otherwise so an upgrade
            # keeps the same identity (pinning, jump lists). A version-qualified
            # ID here reset taskbar identity on every release.
            myappid = f"{APP_CONFIG.COMPANY_NAME}.{APP_CONFIG.APP_NAME}"
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
            logger.debug("Windows AppUserModelID set successfully")
        except Exception as e:
            logger.warning(f"Failed to set Windows AppUserModelID: {e}")

    try:
        load_fonts()
    except (RuntimeError, FileNotFoundError) as e:
        ConfirmDialog.notify(None, "خطای فونت", str(e),
                             danger=True, glyph=APP_CONFIG.FAS.FA_CIRCLE_EXCLAMATION)
        sys.exit(1)

    # Give every widget a concrete default font. Without this, widgets that
    # never get an explicit font inherit one with pointSize -1, and Qt emits
    # "QFont::setPointSize: Point size <= 0 (-1)" while re-resolving fonts
    # under Windows fractional DPI scaling (e.g. 125%).
    app.setFont(QFont(APP_CONFIG.FONT_FAMILY, 10))

    if not QSystemTrayIcon.isSystemTrayAvailable():
        ConfirmDialog.notify(None, "خطا", "ناحیه اعلان (System Tray) در این سیستم پیدا نشد.",
                             danger=True, glyph=APP_CONFIG.FAS.FA_CIRCLE_EXCLAMATION)
        sys.exit(1)

    settings = JsonSettings()
    migrate_from_registry(settings)

    # An unreadable store is not a first run: the preferences are gone, and the
    # user should know rather than wonder later why their choices reverted. The
    # file itself is normally kept (as <name>.corrupt) so nothing is thrown
    # away; when it could not be kept aside it is still in place and the store
    # refuses to write over it, which the user has to hear about too - otherwise
    # the settings they change in this run look saved and are gone at exit.
    if settings.recovery_backup:
        if settings.read_only:
            ConfirmDialog.notify(
                None, "خطا در ذخیره تنظیمات",
                "فایل تنظیمات قابل خواندن نیست و امکان تهیه نسخه پشتیبان از آن وجود ندارد.",
                detail="برای جلوگیری از آسیب به فایل اصلی، ذخیره تنظیمات در این اجرای برنامه "
                       "غیرفعال شده است. تغییراتی که اکنون در تنظیمات ایجاد می‌کنید، پس از بستن "
                       "برنامه از بین خواهند رفت.",
                danger=True, glyph=APP_CONFIG.FAS.FA_CIRCLE_EXCLAMATION)
            logger.warning("Settings are read-only: the unreadable store could not be kept aside, "
                           "so no preference change will be saved this session.")
        else:
            ConfirmDialog.notify(
                None, "بازنشانی تنظیمات",
                "فایل تنظیمات خوانده نشد و تنظیمات به حالت پیش‌فرض بازگشت.",
                detail=f"فایل قبلی با نام «{settings.recovery_backup}» در پوشه داده‌های برنامه نگه داشته شد.",
                glyph=APP_CONFIG.FAS.FA_CIRCLE_INFO)
            logger.warning(f"Settings were reset; the unreadable store is at {settings.recovery_backup!r}.")

    # User-facing half of the portable boot self-heal (the repair itself ran
    # before ensure_user_data_dirs, above). The .old backup is never deleted
    # and never renamed by the app - its fate stays with the user.
    if heal is not None and (heal.data_restored or heal.data_error):
        if heal.data_restored:
            ConfirmDialog.notify(
                None, "بروزرسانی", "داده های شما بازیابی شد.",
                detail="پوشه ShamsiTray.old نسخه قبلی برنامه را نگه می دارد؛ "
                       "بعد از بررسی می توانید حذفش کنید.",
                glyph=APP_CONFIG.FAS.FA_CIRCLE_INFO)
            logger.info("portable boot heal: Data restored from the backup sibling.")
        else:
            logger.warning("portable boot heal: Data restore failed (%s).", heal.data_error)
            ConfirmDialog.notify(
                None, "بروزرسانی", "داده های شما در پوشه ShamsiTray.old است.",
                detail="بروزرسانی وسط جابجایی پوشه داده ها نیمه کاره قطع شده است. "
                       "برای بازیابی دستی، پوشه Data را از داخل ShamsiTray.old "
                       "کنار فایل های برنامه منتقل کنید.",
                danger=True, glyph=APP_CONFIG.FAS.FA_CIRCLE_EXCLAMATION)

    tray_icon = SystemTrayIcon(settings=settings)
    tray_icon.show()
    logger.info("System tray icon initialized")

    # A portable update's own boot. The handoff note was written before the
    # previous copy quit, and only a boot already running the note's target
    # version may announce it - that IS the swap's proof. The retired backup
    # tree goes in the same breath: its rollback window was one good boot,
    # and a stray .old makes the next update refuse to run. Both are silent
    # in the ordinary case (no note, no backup) and both run after the tray
    # is up, because a boot that cannot show it owes the user the previous
    # tree they can still run.
    # What the two app-driven paths below have already announced. Both can only
    # speak about a swap THEY proved; anything they leave unsaid is the generic
    # version-change notice's business.
    announced_version = ""
    if APP_CONFIG.IS_PORTABLE_BUILD and APP_CONFIG.APP_DIR:
        announced = take_update_announcement(APP_CONFIG.APP_DIR,
                                             APP_CONFIG.APP_VERSION)
        if announced:
            announced_version = announced
            logger.info("portable boot: the update to %s is live.", announced)
            ConfirmDialog.notify(
                None, "بروزرسانی",
                f"برنامه با موفقیت به نسخه {to_persian_digits(announced)} بروزرسانی شد.",
                glyph=APP_CONFIG.FAS.FA_SQUARE_CHECK_SOLID)
        # A restore notice points the user at the same backup folder, so the
        # cleanup waits for a boot that owes no such sentence.
        if not (heal is not None and (heal.data_restored or heal.data_error)):
            if clean_superseded_backup(APP_CONFIG.APP_DIR,
                                       APP_CONFIG.APP_VERSION):
                logger.info("portable boot: removed the retired backup tree.")

    # Either flavor's payload goes the same way: a portable zip is removed by
    # the updater the moment the swap lands, and an installed copy's setup
    # file by the first boot already running the version it installed. A boot
    # with nothing recorded is the ordinary case and reads nothing. The
    # installed flavor's confirmation rides the same proof: that boot already
    # running the recorded target IS the install, and it is the only moment
    # an installed copy can honestly say the update landed.
    applied_version = clear_applied_installer(settings, APP_CONFIG.APP_VERSION)
    if applied_version:
        logger.info("installed boot: the update to %s is live.", applied_version)
        ConfirmDialog.notify(
            None, "بروزرسانی",
            f"برنامه با موفقیت به نسخه {to_persian_digits(applied_version)} بروزرسانی شد.",
            glyph=APP_CONFIG.FAS.FA_SQUARE_CHECK_SOLID)

    # An update nothing else can prove: a setup the user ran by hand records no
    # installer target, and a portable tree replaced by hand leaves no handoff
    # note - the boot that finds a different version from the one this store
    # last ran is the only witness there is. A first run (no recorded version)
    # has no "before" and stays silent. A move UP is the same news the two
    # app-driven paths above report, so it says it the same way; anything else
    # (a move down, or two spellings the compare cannot read) keeps the neutral
    # sentence, because "updated to" would be a lie about which way it went.
    last_run_version = str(
        settings.value(APP_CONFIG.LAST_RUN_VERSION_SETTING_KEY, "") or "")
    version_moved = _version_changed(last_run_version, APP_CONFIG.APP_VERSION)
    if not announced_version and not applied_version and last_run_version \
            and version_moved:
        if is_newer_version(APP_CONFIG.APP_VERSION, last_run_version):
            logger.info("boot: the app moved up from %s to %s outside its own "
                        "update flow.", last_run_version, APP_CONFIG.APP_VERSION)
            ConfirmDialog.notify(
                None, "بروزرسانی",
                f"برنامه با موفقیت به نسخه {to_persian_digits(APP_CONFIG.APP_VERSION)} بروزرسانی شد.",
                glyph=APP_CONFIG.FAS.FA_SQUARE_CHECK_SOLID)
        else:
            logger.info("boot: the app now runs %s, not the recorded %s.",
                        APP_CONFIG.APP_VERSION, last_run_version)
            ConfirmDialog.notify(
                None, "بروزرسانی",
                f"نسخه برنامه اکنون {to_persian_digits(APP_CONFIG.APP_VERSION)} است.",
                detail=f"نسخه قبلی {to_persian_digits(last_run_version)} بود.",
                glyph=APP_CONFIG.FAS.FA_SQUARE_CHECK_SOLID)
    if last_run_version != APP_CONFIG.APP_VERSION:
        settings.setValue(APP_CONFIG.LAST_RUN_VERSION_SETTING_KEY,
                          APP_CONFIG.APP_VERSION)

    if not settings.value(APP_CONFIG.TUTORIAL_SHOWN_SETTING_KEY, False, type=bool):
        logger.info("First run detected: Showing tutorial window")

        tutorial = TutorialWindow()
        tray_icon.tutorial_window = tutorial
        # An update offer an automatic round produced while this window was up
        # is presented when it closes, not on top of the first thing the app
        # ever says.
        tutorial.closed.connect(tray_icon.release_deferred_update_offer)
        tutorial.setPalette(app.palette())
        tutorial.update_styles()
        tutorial.show()
        screen = QApplication.primaryScreen()
        if screen:
            screen_center = screen.availableGeometry().center()
            tutorial.move(screen_center - tutorial.rect().center())
        settings.setValue(APP_CONFIG.TUTORIAL_SHOWN_SETTING_KEY, True)
        logger.debug("Tutorial window displayed and marked as shown")

    logger.info("Application initialization complete, entering main loop")
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
