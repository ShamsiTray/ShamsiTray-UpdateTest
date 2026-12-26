# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

<!--
Work in progress lives under «Unreleased». The release workflow publishes the
section whose heading names the tag's version (`vX.Y.Z` -> `[X.Y.Z]`), or the
«Unreleased» section when the version heading has not been added yet, as the
release body (and with it the app's update card). A missing or empty section
falls back to GitHub's generated notes. Keep the heading shape:

    ## [X.Y.Z] - YYYY-MM-DD
-->

## [Unreleased]

### Added

- **Event manager** (مدیریت رویدادها): see, search, filter, edit and delete all your events in one window, and back them up or restore them with import and export. Search understands different Persian spellings, with or without half-spaces.
- **Repeating events**: repeat an event every month or every year. If an edit collides with another event, the app asks whether to merge them.
- **Reminders** (یادآوری): get reminded on the day itself or up to 30 days before, at the time you choose. New events start with the settings you used last.
- **Reminder card**: due reminders pop up on top of other windows with a sound. Dismiss, jump to the event, or snooze for 10 minutes, an hour, tomorrow or a time you pick. Snoozing can be undone. A reminder can also repeat daily until the event («هر روز»).
- **Theme gallery** (تم‌ها): browse 72 themes with a live preview, filter by light, dark or favorites, and star the ones you like. «هماهنگ با سیستم» follows Windows' light/dark setting.
- **Portable version**: a ZIP you can extract anywhere, USB sticks included, with no installation. Its data stays in a `Data` folder beside the app, and it updates itself. Autostart is off by default.
- **Built-in updates**: the app checks daily (can be turned off) or on demand with «بررسی بروزرسانی», and shows the release notes and download size. Downloads are faster, verified, cancellable, retryable and resume if interrupted. Press Esc or «ادامه در پسزمینه» to keep downloading in the background with a progress bubble in the tray corner. After updating, the next launch tells you which version you're on.
- **Distance from Today** (فاصله تا امروز): right-click a day to see how far it is from today. The separate distance window (فاصله دو تاریخ) compares any two Jalali or Gregorian dates, and every result can be copied.
- **Copy Date** (کپی تاریخ): copy a day's date from the day menu in six formats.
- **Holiday viewer** (مشاهده تعطیلات): browse a year's holidays by month, see days left until each one, and open straight on the next holiday.
- **Always on top** (تقویم همیشه در بالا): pin the calendar above other windows, or let it close when you click elsewhere. It now starts unpinned; your existing choice is kept.
- **Keyboard support**: use most of the app without a mouse, including arrow-key navigation in the day grid. Handy shortcuts: Ctrl+G (go to date), N (new event), Ctrl+D (distance from today), Ctrl+PageUp/PageDown (change year), Delete (remove an event).
- **In-app help** (راهنما or F1): a searchable manual for features and shortcuts.
- **Saved event drafts**: unfinished event text comes back if the calendar closes while you're typing.
- **Reminder sound toggle**: turn reminder sounds on or off from the tray menu.

### Changed

- **Now requires Windows 10 version 1809 or newer**, and runs on a newer UI framework with the Font Awesome 7 icon set.
- Settings, events and holidays now live in `%LOCALAPPDATA%\ShamsiTray` (or the `Data` folder for portable copies). Existing data moves over automatically on first launch, and a log file in `logs` helps diagnose problems.
- Holiday data now updates on its own, without waiting for an app release.
- The calendar always opens on today.
- A simpler date converter: pick Jalali or Gregorian, see both results side by side, and click a date to copy it. Invalid years are flagged right away.
- A clearer event editor: reminder presets, a quick time picker and a summary of exactly when the reminder will fire. The event manager shows reminder badges and countdowns.
- Messages, confirmations and update prompts now match your theme and can be dragged anywhere. Deleting events and «فاصله تا امروز» happen inside the calendar.
- The day grid marks days with multiple events, Friday holidays and event days with their own dots.
- Copying a date always shows the same confirmation («✓ کپی شد»).
- The tray menu is better organised, and minimized tool windows restore instead of staying hidden.
- Windows and dialogs open on the tray icon's monitor and remember their size on small screens and high display scaling.
- The theme follows Windows' light/dark switch instantly, including the tray icon, open menus and active reminders.
- The Setup uses the app's logo, and upgrading closes the running copy cleanly.
- The Start Menu now holds one app shortcut directly in Programs, with no folder to open first and no uninstaller shortcut.

### Fixed

- Corrupt settings, events or holiday files no longer crash the app or wipe your data. A damaged settings file is set aside rather than overwritten, and one bad holiday entry no longer clears the year.
- Launching the app twice no longer causes settings conflicts.
- Autostart now reflects what Windows actually has registered, and installed and portable copies each manage their own entry.
- The calendar and dialogs open on the right monitor and no longer end up off-screen or behind the taskbar, including after disconnects and remote desktop sessions.
- The tray icon now responds consistently to left-clicks, including from the hidden-icons menu, and no longer leaves stale highlights, menus or tooltips behind.
- Waking from sleep or changing the system clock refreshes once without flicker, and reminders still fire on time, including across daylight-saving changes.
- Reminder fixes: late reminders are clearly flagged and can't be saved by accident, snoozed reminders return at the chosen time, daily reminders are done only after every day is acknowledged, and the card scrolls when many are due and never covers open menus.
- Event fixes: editing keeps the original date and repeat anchor, importing replaces only truly conflicting events, repeated events are marked in the tooltip, and long or multi-line text no longer distorts the layout.
- Date fixes: impossible dates (such as 31 Mehr) are ignored, «فاصله تا امروز» and the converter now agree, month ends and leap years break down correctly, and all numbers use Persian digits.
- Date converter and «برو به تاریخ» fixes: the caret no longer jumps to the year, dropdowns open in the right direction, results stay selectable, year navigation stops at 1200, and error messages are clearer.
- Update fixes: the progress bar is accurate from the first byte, release notes display correctly, failed downloads can be retried, and leftover files from updates are cleaned up.
- Portable update fixes: updates no longer run from inside the ZIP's temporary folder, leave no half-extracted folders behind, and recover from interrupted updates.
- Installer fixes: silent uninstall no longer crashes, uninstalling only removes files the installer added, and upgrading or uninstalling only closes the copy in the selected folder.
- Dragging frameless windows keeps working when the pointer leaves them, and closing the tutorial with Alt+F4 no longer causes glitches.
- The tray icon's day number is easier to read on two-digit days, and wide dates are no longer clipped.

## [1.4.39] - 2026-12-26

### Changed

- Same content as 1.4.38, released as the update target for a 1.4.38 copy so stopping a download and resuming it on the next attempt can be tested end to end.

### Testing this pair

- This release is the update target for a 1.4.38 copy. Start the 1.4.39 download, press «توقف» partway through, then check for updates again: the next attempt continues from the saved bytes instead of starting over.

## [1.4.38] - 2026-12-25

### Fixed

- Stopping a download with «توقف» now keeps the bytes already received, and the next attempt resumes automatically without starting over. A stop before any data arrived still discards the empty partial file.

### Testing this pair

- This release verifies keeping a stopped download and resuming it on the next attempt. Start a download in a 1.4.37 copy, stop it partway, then check for updates again: the retry continues from the saved bytes.

## [1.4.37] - 2026-12-25

### Fixed

- Reinstalling after an uninstall that kept your data no longer claims the app was updated to the installed version. The first launch after a reinstall now starts its update baseline fresh while keeping your settings, events, themes, reminders and holidays.

### Testing this pair

- This release verifies the reinstall-over-retained-data fix and remains the update target for a 1.4.36 copy.

## [1.4.36] - 2026-12-25

### Changed

- Same content as 1.4.35, released as the update target for a 1.4.35 copy so the portable update offer, download and corrected blocked-folder notice can be retested end to end.

### Testing this pair

- This release is the update source for a 1.4.35 copy (installed or portable).

## [1.4.35] - 2026-12-25

### Fixed

- Portable updates now explain a blocked app folder more honestly: another program may have it open (File Explorer, a terminal, an archive tool, or an antivirus scan), or Windows denied access. Close anything using the folder, open ShamsiTray, and check for updates again.

### Testing this pair

- This release is the baseline for a 1.4.35 to 1.4.36 update test: install it (or unpack the portable bundle), then take the update offer once 1.4.36 is published. Hold the app folder open in File Explorer to exercise the corrected failure notice.

## [1.4.34] - 2026-12-25

### Changed

- Same content as 1.4.33, released as the update target for a 1.4.33 copy so the portable update offer, download and apply can be retested end to end.

### Testing this pair

- This release is the update source for a 1.4.33 copy (installed or portable).

## [1.4.33] - 2026-12-25

### Fixed

- Portable updates now wait up to 30 seconds for the updated app to confirm it finished starting, so slow cold starts are no longer rolled back.

### Testing this pair

- This release is the baseline for a 1.4.33 to 1.4.34 update test: install it (or unpack the portable bundle), then take the update offer once 1.4.34 is published.

## [1.4.32] - 2026-12-25

### Changed

- Same content as 1.4.31, released as the update target for a 1.4.31 copy so the update offer, download and apply can be retested end to end.

### Testing this pair

- This release is the update source for a 1.4.31 copy (installed or portable).

## [1.4.31] - 2026-12-25

### Fixed

- Portable updates now launch the staged updater with a clean environment, so the frozen app's PyInstaller state no longer leaks into it.
- The download card's «ادامه در پس‌زمینه» caption has its half-space restored.

### Testing this pair

- This release is the baseline for a 1.4.31 to 1.4.32 update test: install it (or unpack the portable bundle), then take the update offer once 1.4.32 is published.

## [1.4.30] - 2026-12-24

### Changed

- Same content as 1.4.29, released as the update target for a 1.4.29 copy so the update offer, download and apply can be retested end to end.

### Testing this pair

- This release is the update source for a 1.4.29 copy (installed or portable).

## [1.4.29] - 2026-12-24

### Changed

- Updated with the latest upstream fixes: reminder snooze targeting and custom-time undo, the calendar opening on today and starting unpinned, update recovery, resume and portable cleanup hardening, and safer release publishing.

### Testing this pair

- This release is the baseline for a 1.4.29 to 1.4.30 update test: install it (or unpack the portable bundle), then take the update offer once 1.4.30 is published.

## [1.4.28] - 2026-12-18

### Changed

- Same content as 1.4.27 plus two fixes: ordinary confirmation prompts ignore stray Space/Return/Enter keys, and the Start Menu now holds one app shortcut directly in Programs with no uninstaller shortcut.

### Testing this pair

- This release is the update source for a 1.4.27 copy (installed or portable).

## [1.4.27] - 2026-12-17

### Changed

- Same content as 1.4.26, released as the update target for a 1.4.26 copy so the update offer, download and apply can be retested end to end.

### Testing this pair

- This release is the update source for a 1.4.26 copy (installed or portable).

## [1.4.26] - 2026-12-17

### Fixed

- The installer and the uninstaller it writes both wear the app's icon again instead of Inno Setup's stock icon.
- The startup calendar warm-up no longer swallows the first tray click on some launches.

### Testing this pair

- This release is the baseline for a 1.4.26 to 1.4.27 update test: install it (or unpack the portable bundle), then take the update offer once 1.4.27 is published.

## [1.4.25] - 2026-12-17

### Changed

- Same feature content as 1.4.24, released as the update target for a 1.4.24 copy so the update offer and download can be retested end to end.

### Testing this pair

- This release is the update source for a 1.4.24 copy (installed or portable). Its offer shows these notes and its download uses the parallel path when the asset is large enough.

## [1.4.24] - 2026-12-17

### Added

- **Parallel downloads**: fresh update downloads of 4 MiB or more are fetched as six ranged streams on separate connections and reassembled in place. A server that answers a range request with the whole file falls back to one stream.
- **Background downloads**: press Esc or «ادامه در پس‌زمینه» on a running download to leave a small progress bubble in the tray corner. Click it to bring the download card back.
- **Custom snooze inside the reminder card**: «زمان دلخواه…» now turns the card itself into a clock strip instead of opening a second window, and the strip stands in for the snoozed row while other reminders stay on screen.
- **Reminder snooze confirmation**: after snoozing, the card names the day and time the reminder will return, with a «بازگردانی» link to undo it.

### Changed

- The calendar starts unpinned and always opens on today instead of a previously browsed month.

### Fixed

- The reminder card no longer leaves a keyboard focus ring on a control that was clicked with the mouse.

### Testing this pair

- This release is the update source for a 1.4.23 copy. Its offer shows these notes and its download uses the parallel path when the asset is large enough.

## [1.3.1] - 2026-05-20

### Changed
- Added pre-warming to make the calendar window load faster on the first click after startup

### Fixed
- Fixed the holiday dates issue for 1405

Note: If you prefer not to update the entire app for the fixed holidays, you can simply replace the `holidays.json` file in your installation folder with the latest version available [here](https://github.com/ShamsiTray/ShamsiTray/blob/main/assets/data/holidays.json).

## [1.3] - 2026-01-30

### Changed
- Migrated the application from PyQt5 to PyQt6
- Improved overall calendar visuals
- Improved user event visuals
- Enhanced dropdown behavior
- Refined calendar layout spacing and reduced excess empty space in the Date Converter using a grid layout
- Added an error message to Go To Date
- Blocked calendar interactions while overlays (Go To Date, User Event) are open
- Made Date Converter results copyable with a click

### Fixed
- Fixed Go To Date dropdown opening in the wrong direction
- Fixed a visual glitch caused by repeatedly right-clicking calendar dates
- Fixed Date Converter behavior where selecting method/month/day would re-select the year field
- Fixed an error in the Tutorial window and corrected its size
- Fixed sharp corners on calendar tooltips

## [1.2] - 2025-12-12

Previous builds of this app were never released on GitHub or public for that matter. This is the first and probably the last version that will be released. The changes from v1.1 to v1.2 were so substantial that the app transformed from a 3-script project into what you see now.

I hope you enjoy the app and that it proves useful!

[Unreleased]: https://github.com/ShamsiTray/ShamsiTray/compare/v1.3.1...HEAD
[1.3.1]: https://github.com/ShamsiTray/ShamsiTray/compare/v1.3...v1.3.1
[1.3]: https://github.com/ShamsiTray/ShamsiTray/compare/v1.2...v1.3
[1.2]: https://github.com/ShamsiTray/ShamsiTray/releases/tag/v1.2