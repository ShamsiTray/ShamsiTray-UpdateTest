"""Tests for ui.widgets.download_dialog: the themed installer-download card."""
import pytest
from PySide6.QtCore import QRect, Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QApplication

from config import APP_CONFIG
from tests.qt_mousing import release
from ui.widgets.download_dialog import DownloadUpdateDialog, _mb_str

_MB = 1024 * 1024
_DASHES = ("\u2014", "\u2013")


def _card_texts(dialog):
    """Every string the card shows the user, in whatever state it is in."""
    return (dialog.windowTitle(), dialog.title_label.text(),
            dialog.message_label.text(), dialog.status_label.text(),
            dialog.cancel_button.text())


def test_mb_str_persian_digits_one_decimal():
    assert _mb_str(0) == "۰.۰"
    assert _mb_str(_MB) == "۱.۰"
    assert _mb_str(int(1.5 * _MB)) == "۱.۵"
    assert _mb_str(int(12.34 * _MB)) == "۱۲.۳"


def test_dialog_initial_state_is_busy(qtbot):
    """A fresh card is the designed 340px wide, tray-owned modal (Application-
    Modal, topmost so the pinned calendar can never cover it), RTL, measuring
    nothing (busy) until the first reply total arrives, and naming the
    version."""
    dialog = DownloadUpdateDialog("1.4.0")
    qtbot.addWidget(dialog)
    assert dialog.width() == 340  # fixed card width
    assert dialog.windowModality() == Qt.WindowModality.ApplicationModal
    # App-wide blocker over a window that can be pinned always-on-top: the
    # card must not exec below the pinned calendar it covers.
    assert bool(dialog.windowFlags() & Qt.WindowType.WindowStaysOnTopHint)
    assert dialog.layoutDirection() == Qt.LayoutDirection.RightToLeft
    assert (dialog.progress.minimum(), dialog.progress.maximum()) == (0, 0)  # busy
    assert "1.4.0" in dialog.message_label.text()
    assert dialog.progress.isTextVisible() is False


def test_dialog_narrows_inside_a_narrow_work_area(qtbot):
    """The 340px design width cannot fit a narrower work area: the card
    narrows to the margins-spent remainder, its labels wrapping the squeeze,
    so the progress bar never rides outside the screen."""
    class _NarrowScreen:
        def availableGeometry(self):
            return QRect(0, 0, 260, 400)

    dialog = DownloadUpdateDialog("1.4.0", screen=_NarrowScreen())
    qtbot.addWidget(dialog)
    assert dialog.width() == 220  # 260 - the 40 horizontal layout margins
    # Shown children report their real laid-out widths (pre-show they would
    # only report the default 640px QWidget width), so this is where the
    # progress bar and the cancel button can be caught inside the narrow
    # card: both must fit its inner 180px.
    dialog.show()
    QApplication.processEvents()
    inner = 220 - 40
    assert dialog.progress.width() <= inner
    assert dialog.cancel_button.width() <= inner


def test_dialog_carries_the_hover_driver(qtbot):
    """The dialog is a frameless surface too, so the tray-click hover repair
    reaches it: armed by show, disarmed by hide."""
    dialog = DownloadUpdateDialog("1.4.0")
    qtbot.addWidget(dialog)
    dialog._hover_timer.setInterval(10 ** 9)  # ticks fire only when a test calls them
    dialog.show()
    qtbot.waitExposed(dialog)

    assert dialog._hover_timer.isActive()

    dialog.hide()
    assert not dialog._hover_timer.isActive()


def test_set_progress_switches_to_determinate(qtbot):
    dialog = DownloadUpdateDialog("1.4.0")
    qtbot.addWidget(dialog)
    dialog.set_progress(50 * _MB, 100 * _MB)
    assert (dialog.progress.minimum(), dialog.progress.maximum()) == (0, 100)
    assert dialog.progress.value() == 50
    # The percent is in the progress bar; the status only names the sizes.
    assert "٪" not in dialog.status_label.text()
    assert "۵۰.۰" in dialog.status_label.text() and "۱۰۰.۰" in dialog.status_label.text()


def test_set_progress_clamps_over_100(qtbot):
    dialog = DownloadUpdateDialog("1.4.0")
    qtbot.addWidget(dialog)
    dialog.set_progress(150, 100)
    assert dialog.progress.value() == 100


def test_set_progress_unknown_total_returns_to_busy(qtbot):
    dialog = DownloadUpdateDialog("1.4.0")
    qtbot.addWidget(dialog)
    dialog.set_progress(10, 100)          # determinate first
    dialog.set_progress(3 * _MB, -1)      # total became unknown
    assert dialog.progress.maximum() == 0  # back to the busy indicator
    assert "۳.۰" in dialog.status_label.text()


def test_the_status_line_does_not_repeat_the_percentage(qtbot):
    dialog = DownloadUpdateDialog("1.4.0")
    qtbot.addWidget(dialog)
    dialog.set_progress(14 * _MB, 25 * _MB)   # exactly 56%
    assert dialog.status_label.text() == "۱۴.۰ از ۲۵.۰ مگابایت"
    assert dialog.progress.value() == 56
    assert dialog.progress.height() == 24


@pytest.mark.parametrize("state", ["idle", "unknown_total", "0", "56", "100",
                                   "done", "failure", "canceled"])
def test_no_card_text_uses_an_em_or_en_dash(qtbot, state):
    """G11: the card is Persian prose and counters, never a typographic dash -
    in any state it can be put in. Success and failure both close the card
    through `dismiss()` (the failure notice is a separate ConfirmDialog, not
    card text); «لغو» is the card's own reject."""
    dialog = DownloadUpdateDialog("1.4.0")
    qtbot.addWidget(dialog)
    if state == "unknown_total":
        dialog.set_progress(3 * _MB, -1)
    elif state == "done":
        dialog.set_progress(100 * _MB, 100 * _MB)
    elif state == "failure":
        dialog.set_progress(14 * _MB, 25 * _MB)
    elif state.isdigit():
        dialog.set_progress(int(state) * _MB // 100, _MB)
    if state in ("done", "failure"):
        dialog.show()
        dialog.dismiss()
    elif state == "canceled":
        dialog.reject()
    for text in _card_texts(dialog):
        for dash in _DASHES:
            assert dash not in text, (state, text)


def test_cancel_button_emits_canceled_once(qtbot):
    dialog = DownloadUpdateDialog("1.4.0")
    qtbot.addWidget(dialog)
    canceled, rejected = [], []
    dialog.canceled.connect(lambda: canceled.append(1))
    dialog.rejected.connect(lambda: rejected.append(1))
    dialog.cancel_button.click()
    assert canceled == [1]
    assert rejected == [1]


def test_dismiss_does_not_emit_canceled(qtbot):
    """UPD-4: the controller's post-success/failure close must not re-fire
    `canceled` - Qt's closeEvent -> reject() chain used to emit it every
    time, misreporting successful downloads as user cancellations."""
    dialog = DownloadUpdateDialog("1.0.0")
    fired = []
    dialog.canceled.connect(lambda: fired.append(1))
    dialog.show()
    dialog.dismiss()
    assert fired == []
    assert not dialog.isVisible()


def test_reject_path_emits_canceled(qtbot):
    """Esc / programmatic dismiss must abort the download too."""
    dialog = DownloadUpdateDialog("1.4.0")
    qtbot.addWidget(dialog)
    canceled = []
    dialog.canceled.connect(lambda: canceled.append(1))
    dialog.reject()
    assert canceled == [1]


def _ink_run(image, row: int, colour: QColor, tolerance: int = 12) -> int:
    """How many pixels on one device row carry ``colour`` (a run, not a count:
    the bar paints one contiguous stretch of it)."""
    run = 0
    for x in range(image.width()):
        pixel = image.pixelColor(x, row)
        if (abs(pixel.red() - colour.red()) <= tolerance
                and abs(pixel.green() - colour.green()) <= tolerance
                and abs(pixel.blue() - colour.blue()) <= tolerance):
            run += 1
    return run


def test_the_progress_chunk_is_a_capsule_at_every_percentage(qtbot):
    """The determinate chunk keeps the busy indicator's inset pill shape.

    The old ``::chunk`` rule was a full-height square sliver until the chunk
    was wide enough for Qt to honour the radius, so 1% and 100% were two
    different objects - and nothing at all was painted at 0%."""
    dialog = DownloadUpdateDialog("1.4.0")
    qtbot.addWidget(dialog)
    dialog.show()
    QApplication.processEvents()
    bar = dialog.progress
    palette = APP_CONFIG.get_current_palette()
    accent = QColor(palette["ACCENT_COLOR"])
    border = QColor(palette["CALENDAR_BORDER_COLOR"])

    dialog.set_progress(0, 100)
    QApplication.processEvents()
    image = bar.grab().toImage()
    scale = image.devicePixelRatio()
    row = image.height() // 2
    # Zero paints the groove alone, in the same inset frame as every percent.
    assert _ink_run(image, row, accent) == 0
    assert image.pixelColor(image.width() // 2, 0) == border

    # One percent is already a round cap one track height wide: the shape never
    # changes as the percentage moves.
    dialog.set_progress(1, 100)
    QApplication.processEvents()
    image = bar.grab().toImage()
    run = _ink_run(image, image.height() // 2, accent)
    track_height = bar.height() - 2 * bar.INSET_PX
    assert abs(run / scale - track_height) <= 3


def test_update_styles_and_paint(qtbot):
    dialog = DownloadUpdateDialog("1.4.0")
    qtbot.addWidget(dialog)
    dialog.resize(340, 180)
    palette = APP_CONFIG.get_current_palette()
    dialog.update_styles()
    assert palette["ACCENT_COLOR"] in dialog.status_label.styleSheet()
    assert palette["ACCENT_COLOR"] in dialog.progress.styleSheet()
    assert dialog.cancel_button.styleSheet()
    pixmap = dialog.grab()  # exercises paintEvent's rounded card
    assert not pixmap.isNull()


def test_message_label_uses_readable_text_color(qtbot):
    """The download card's one explanatory sentence must read as normal text,
    not the de-emphasised grey reserved for secondary/minor metadata."""
    palette = APP_CONFIG.get_current_palette()
    dialog = DownloadUpdateDialog("1.4.0")
    qtbot.addWidget(dialog)
    assert palette["TEXT_COLOR"] in dialog.message_label.styleSheet()
    assert palette["GREY_COLOR"] not in dialog.message_label.styleSheet()


def test_message_label_height_fits_its_wrapped_text(qtbot):
    """Spacing regression: a one-line message must sit compactly under the
    title — the word-wrapped label's inflated sizeHint used to leave a band
    of dead air around it (title 25px + message 21px need rendered as
    28px + 29px inside a taller card)."""
    dialog = DownloadUpdateDialog("1.4.0")
    qtbot.addWidget(dialog)
    dialog.adjustSize()
    dialog.show()
    margins = dialog.layout().contentsMargins()
    inner_width = dialog.width() - margins.left() - margins.right()
    needed = dialog.message_label.heightForWidth(inner_width)
    assert needed > 0
    assert dialog.message_label.height() == needed


def test_drag_from_blank_surface_moves_dialog(qtbot):
    """Dragging the blank card tracks the cursor 1:1 (unclamped)."""
    from PySide6.QtCore import QPoint, QPointF, QEvent
    from PySide6.QtGui import QMouseEvent
    dialog = DownloadUpdateDialog("1.4.0")
    qtbot.addWidget(dialog)
    dialog.resize(340, 180)
    dialog.show()
    dialog.move(100, 100)
    start = QPoint(dialog.x(), dialog.y())
    press_global = dialog.mapToGlobal(dialog.rect().center())
    press_event = QMouseEvent(QEvent.Type.MouseButtonPress, QPointF(170, 90),
                              QPointF(press_global),
                              Qt.MouseButton.LeftButton, Qt.MouseButton.LeftButton,
                              Qt.KeyboardModifier.NoModifier)
    dialog.handle_drag_press(press_event)
    move_global = press_global + QPoint(25, 15)
    move_event = QMouseEvent(QEvent.Type.MouseMove, QPointF(170, 90),
                             QPointF(move_global),
                             Qt.MouseButton.LeftButton, Qt.MouseButton.LeftButton,
                             Qt.KeyboardModifier.NoModifier)
    dialog.handle_drag_move(move_event)
    dialog.handle_drag_release(release(dialog))
    # 1:1 cursor tracking; a ±1px tolerance absorbs offscreen frame rounding.
    assert abs((dialog.x() - start.x()) - 25) <= 1
    assert abs((dialog.y() - start.y()) - 15) <= 1
