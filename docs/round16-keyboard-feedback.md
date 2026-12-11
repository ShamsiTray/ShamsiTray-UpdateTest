# Round 16 — keyboard feedback (user's report, verbatim)

Received after the arrow-map/ring round. Kept verbatim so nothing is lost; each
item's verdict sits in the section at the end of this file.

## Calendar

**1.1** add a few qol shortcuts something like Ctrl+C or C opening the copy
submenu, or Ctrl+D or D opening the distance till today sub menu (choose whatever
button you feel is best, i just gave those as a suggestion)

**1.2** these are all the problems in the reminder sub menu

- **1.2.1** the 1 day pill is already pre focused before hitting the tab
- **1.2.2** the textbox for custom themes should only be passed using tab (right
  now arrows work on it as well)
- **1.2.3** enter doesn't really do anything in this page, what do you think is
  the best ux thing it can do?
- **1.2.4** when you are on the day pills using mouse and hit tab it goes straight
  to the تایید button
- **1.2.5** arrow act a bit weird in this window for some reason mostly up and down

## Date converter

**2** when you are on the day, month comboboxes and you hit enter instead of
opening the dropdown how about enter presses the تبدیل? good for a user that
changes the date and wants to see the results fast

**2.1** should the comboboxes and textbox be movable in between using the arrows?

**2.2** maybe make it so when you press the up arrow when on تبدیل it goes back to
the combo boxes?

## Date distance

**3** same as 2.1 but for distance window

## Event manager

**4** in the add/delete when you press down arrow from remove after passed there is
no keyboard outline on the reminder (it is selected as it space works but just no
visible outline) this issue doesn't happen when i use tab

**4.1** the reminder's hour:min gets skipped

**4.2** should tab goes between the each delete and edit button of every event
individually?

## Holiday viewer

**5** in holiday viewer the arrows skip the combobox is that good design?

## Follow-up (same round, after the fixes landed)

**1.2.6** i don't like the fact it skips the hour:min and goes straight onto the
hour pills, i want a suggestions for a fix

**1.2.7** i want enter to تایید right now it keeps selecting

---

## Verdicts

**1.1 — done.** The focused day answers Ctrl+C (opens the day menu already on
its «کپی تاریخ» rows) and Ctrl+D (opens «فاصله تا امروز»). The bare letters stay
free, so the grid can use them later; the shortcuts live on the cell, so an open
editor's text box keeps Ctrl+C for its own clipboard.

**1.2.1 — bug, fixed.** The sub-page opened with the keyboard already on the chip
carrying the value, so the first Tab skipped the row it had just entered. The
page now opens on a seat of its own and the first Tab enters the picker.

**1.2.2 — bug, fixed.** The day box is a text field, and the app keeps text
fields out of the arrow lines so the caret keys stay theirs. It left the row:
Tab reaches it, and ↑/↓ inside it still step the lead.

**1.2.3 — answered.** Enter commits the sub-page, the «تأیید» button's twin. A
focused chip, the clock cells, the presets and the «هر روز» switch answer their
own Enter first, so the control under the keyboard still does its own job.
Follow-up 1.2.7 was the opposite ask and was withdrawn — see below.

**1.2.4 — bug, fixed.** The chips were Tab-only, so a click left the focus on the
page's scrolling host and the next Tab walked out of the picker. A click now lands
the keyboard on the chip, the group keeps exactly one Tab stop, and the scrolling
host is no longer a Tab stop.

**1.2.5 — bug, fixed.** Same cause as 1.2.4: the page host took the arrows and
scrolled instead of walking the declared rows. With the host out of the Tab chain
and out of the arrow lines, ↑/↓ follow the rows as the map states them.

**2 — done.** Enter on the day or month list presses «تبدیل». It goes through the
button, so an unusable year still swallows the key instead of converting around a
disabled button.

**2.1 — deliberate: no.** Combos and text fields keep their own arrow keys — a
caret and a list need them — and Tab is how a form reaches them. Arrow keys move
between *controls that are buttons*; mixing the two makes the caret unusable.

**2.2 — done.** «تبدیل»'s ↑ climbs to the month list, the middle field of the row
above it.

**3 — deliberate: no.** The same answer as 2.1, for the same reason.

**4 — bug, fixed.** The gate's ring is painted by the host as one outline over the
glyph and the caption, and only Tab's focus reason reached that painter. The
gate's keyboard-ring hook now arms the outline too, so an arrow move lights what
Tab lights.

**4.1 — split by shape.** The wide manager editor keeps ↑/↓ stepping the clock
cell and Tab reaching the field: an arrow that left the field there would make
the clock impossible to set by keyboard. The calendar's compact sub-page was the
case the follow-up (1.2.6) complained about, and it declares the clock as a line
of its own now.

**4.2 — no change needed.** Tab already visits each row's edit and delete buttons
individually, in reading order, before the footer. Measured and left as is.

**5 — deliberate: yes, it is good design.** The year combo keeps its own list
keys, so ←/→ step between the year buttons *across* it and each button answers
with the year the combo shows. A combo is a value, not a stop on a horizontal
walk.

**1.2.6 — done, with its cost named.** The clock is a line of its own on the
compact sub-page: ↓ from the lead chips reaches the hour cell, ↓ from the clock
reaches the time presets, and ↑ climbs back — so the walk no longer skips the
hour:minute. Because ↑/↓ are the walk there, **PageUp/PageDown** (and the wheel)
step a cell on that page; the wide manager editor declares no clock line and
keeps ↑/↓ stepping, as 4.1 says.

**1.2.7 — withdrawn at the user's request.** Enter as «تأیید» everywhere on the
page was implemented — the chips, presets and the «هر روز» switch handing the key
up, a clock cell committing its digits first — and then asked to be reverted. The
control under the keyboard keeps its own Enter again, Space remains the chips'
and the switch's own key, and the page-level Enter on the page's seat (1.2.3)
stands as it was.

---

## Design questions (same round)

Four follow-up questions, kept here with their verdicts. Only the day-dot spec is
quoted word for word; the rest are summarised from the message.

**A — the «هفته کامل» line in «فاصله دو تاریخ» reads as a second accent.**
Verdict: real, fixed. The line borrowed `WEEKDAY_NAMES_COLOR`, and several packs
tint that one (a steel blue, a teal, a sand), so the line sat beside its white
siblings in a foreign hue. It now takes `muted_ink()` like every other quiet
label.

**B — do holiday descriptions in `holidays.json` need digit normalization?**
Verdict: yes, and it belongs at the load seam. The shipped file happens to carry
no Latin or Arabic-Indic digits in its prose today (checked: ~1,180 description
strings, 0 non-Persian digit runs; the 997 Latin digits in the file are
structural keys), but the store is replaced wholesale by a downloaded file, so a
publisher using another digit convention would have reached the viewer, the day
tooltip and a screen reader unnormalized. `parse_holidays()` normalizes once, for
every consumer; the file on disk stays byte-identical to what was shipped.

**C — day-cell event dots.** Reported verbatim:

> if 1 user even: normal / if 2 on same date: 1 accent colored dot / if 3 on the
> same date: 2 accent colored dot / if 3 and a holiday: 2 accent colored dot and
> a holiday colored dot

Verdict: implemented exactly, one dot per event *beyond the first* (a lone event
already speaks through the day number's accent ink), the holiday dot last. A date
holds at most one event per recurrence mode, so three events is the maximum and
two dots covers every real case; the painter still clamps to what the 35px cell
holds. Adjacent-month days fade to 45%, as the holiday dot already did.

**D — should the app have an in-app help page, opened with F1?**
Verdict: built, after the user approved both halves. The text lives in
`src/help_content.py` as data, the window in `src/ui/windows/help_window.py`, and
it opens from F1 anywhere or from the tray's «راهنما» row. F1 is an
application-wide event filter, not a `QShortcut`: a shortcut parented to a widget
whose window has never been shown is not in Qt's shortcut map, and the calendar
is a popup that only appears on the first tray click.

**E — should the day tooltip prefix same-date events with «ماهانه:» / «سالانه:»?**
Verdict: half of it already existed, and the missing half was the tooltip. The
day menu's per-event rows end on a parenthetical (« (ماهانه)» / « (سالانه)»), so
two events with one text were already tellable apart there; the tooltip printed
both as identical accent lines. The suffix is now owned once by
`recurrence_suffix()` and read by both surfaces — a parenthetical rather than a
colon prefix, because the event's text is the subject and the mode is a qualifier
on it, the suffix survives the label's 30-character elision, and one fact keeps
one wording. Only a recurring event carries the mark, so a one-time twin is the
unlabelled line.


