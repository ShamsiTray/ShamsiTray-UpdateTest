# Arrow keys and keyboard focus — the shipped map

Status: **implemented.** Every surface below declares its visual lines with
`ui/widgets/arrow_navigation.py`; the discovery that matters is that Qt's own
focus walk is geometric and surface-blind — it jumps from the calendar's month
arrow into the date grid and from a header button into the sub-bar beneath it.
The map replaces that walk surface by surface. `tests/test_arrow_maps.py` pins
each surface's steps, `tests/test_arrow_navigation.py` pins the shared rule.

## The rule

1. **Left / Right** move to the previous / next control **of the same declared
   line**, left to right.
2. **Up / Down** move to the control of the nearest declared line above / below
   whose horizontal centre is closest. A member may name its own target where
   the geometric answer would depend on a caption's width, refuse one
   (`NO_TARGET`), or keep one for the control itself (`OWN_KEY`).
3. **At the end of a line the key does nothing.** Focus stays. Nothing wraps,
   nothing jumps into another band, nothing jumps into the date grid.
4. Only bare arrows are taken. **Shift/Ctrl/Alt/Meta + arrow are never touched**,
   so every modified shortcut keeps working.
5. A line holding one visible member has no sideways move, but Up/Down still
   cross it.
6. Every arrow move focuses its target with `OtherFocusReason` and arms the
   keyboard ring — so an arrow step paints exactly what a Tab step paints. A
   target inside a scroll area is scrolled into view first: focus the user
   cannot see reads as nothing happening.
7. Controls that *own* arrows keep them and are in no line: text boxes, the date
   grid, combos, the year field, the clock cells, the calendar switch, the
   gallery, scroll areas. The one exception is declared explicitly and paid for:
   the compact reminder sub-page puts the two clock cells in a line so the walk
   reaches the hour:minute, and PageUp/PageDown step the cell there instead.
8. Only the *visible* members of a row can be reached: a disabled button, a
   hidden page, a closed stepper, a spent chip drop out of the walk on their own.
9. A member Qt keeps out of the Tab chain (an exclusive group's unchecked chip)
   is no target — the ring would land where Tab never goes — unless the map names
   it `tab_chain=False`, which the lead chips do: for a radio group the arrows
   *are* the movement.

## Calendar popup

**Line A — header** (left to right): «ماه بعد» (❮) · month/year label
(«برو به تاریخ») · «ماه قبل» (❯)

**Line B — sub-bar** (left to right): Gregorian date label · «امروز»

| focus is on | ← | → | ↑ | ↓ |
|---|---|---|---|---|
| «ماه بعد» | — | month/year label | — | Gregorian date label |
| month/year label | «ماه بعد» | «ماه قبل» | — | «امروز» |
| «ماه قبل» | month/year label | — | — | «امروز» |
| Gregorian date label | — | «امروز» | «ماه بعد» | — |
| «امروز» | Gregorian date label | — | «ماه قبل» | — |

«ماه قبل»'s ↓ is «امروز» because the pill sits directly beneath it (10 px).
The month label's ↓ is «امروز» by request, and «امروز»'s ↑ stays on «ماه قبل»:
each sub-bar control climbs to the arrow above its own column, so the two
directions are deliberately not each other's inverse.

The date grid is in neither line. Its own walk is unchanged: ←/→ one day, ↑/↓ one
week, Home/End ends of the week, PageUp/PageDown one month, Ctrl+Home to today.
The focused day also answers three shortcuts of its own: **Ctrl+C** opens the day
menu already standing on «کپی تاریخ»'s rows, **Ctrl+D** opens «فاصله تا امروز»,
and Delete removes the day's event (one event straight away; several open the
delete submenu). Only the Ctrl pair is a shortcut — the bare letters stay free —
and they live on the cell, so a text box in the editor keeps Ctrl+C for itself.

## Event editor (calendar overlay and the manager's editor — one widget)

The inputs keep their own arrows: the text box (caret), the recurrence combo and
the date row's year/month/day fields. The clock's two cells are their own case:
in the wide shape they are in no line and ↑/↓ step them, while the compact
sub-page declares them as a line of their own (see below). The reminder panel
folds into two shapes, and they declare different lines for the same controls.

**Wide shape** (the manager's editor) — one line per row:

| line | contents, left to right |
|---|---|
| auto-delete checkbox | one member — arrows do nothing |
| «یادآوری» checkbox | one member — arrows do nothing |
| picker | `+` · `−` · `…` · «۱ هفته» · «۱ روز» · «همان روز» — the open stepper is inline here |
| clock presets | «عصر ۱۸:۰۰» · «ظهر ۱۲:۰۰» · «صبح ۰۸:۰۰» |
| «هر روز» checkbox | one member — arrows do nothing |
| bottom buttons | «لغو» · «ذخیره» |

The day box between the two step buttons is a text field, so it is in no line:
Tab reaches it, and inside it ↑/↓ still step the lead. In the wide shape the
chips stay Tab-only (a click there refines the digits being typed and keeps the
caret in the box), and the checked chip is the group's one Tab stop.

**Compact shape** (the calendar's card) — the home page shows only the checkbox
and the pill, so that is its whole walk; the pill opens a sub-page over the
picker, and the sub-page's lines replace the home page's while it is current:

| line | contents, left to right |
|---|---|
| auto-delete checkbox | one member — arrows do nothing |
| home page | «یادآوری» pill · «یادآوری» checkbox |
| lead chips | `…` · «۱ هفته» · «۱ روز» · «همان روز» |
| stepper (below the chips) | `+` · `−` |
| clock | the hour cell · the minute cell |
| clock presets | «عصر ۱۸:۰۰» · «ظهر ۱۲:۰۰» · «صبح ۰۸:۰۰» |
| «هر روز» checkbox | one member — arrows do nothing |
| bottom buttons | «لغو» · «ذخیره» — on the sub-page the same two read «بازگشت» · «تأیید» |

The chips are one exclusive group, so exactly one is in the Tab chain; all of
them are arrow targets. Chips hidden by the firable ceiling and a closed stepper
simply leave their line.

The stepper's day box is a text field and in no line (Tab reaches it; ↑/↓ there
step the lead). The clock is a line of its own on this page — ↓ from the chips
reaches the hour cell, ↓ from the clock reaches the presets, ↑ climbs back — so
the walk no longer skips the hour:minute. Because ↑/↓ belong to the walk here,
**PageUp/PageDown step a clock cell** on the compact page (the wheel does too);
the wide shape has no clock line and keeps ↑/↓ stepping. The sub-page opens with
no control focused — a seat, not a pill — so its first Tab enters the picker. The
page's scrolling host is a surface, not a control: it is not a Tab stop and never
swallows ↑/↓.

Enter on the sub-page commits it, the «تأیید» button's twin; a focused chip, the
clock cells, the presets and the «هر روز» switch answer their own Enter first.
Esc discards the page, like «بازگشت».

## Reminder card

The card shows without taking focus, so its controls become keyboard-reachable
once the user has clicked it. After that the walk is:

Line per row, left to right: «✕» (close this reminder) · «بعداً» (the clock menu)
· «نمایش در تقویم»

Then the card is a column: one line per row, and under them «باشه».

| focus is on | ← | → | ↑ | ↓ |
|---|---|---|---|---|
| «✕» | — | «بعداً» | — | the row below |
| «بعداً» | «✕» | «نمایش در تقویم» | — | the row below |
| «نمایش در تقویم» | «بعداً» | — | — | the row below |
| «باشه» | — | — | the last row | — |

An in-place snooze line carries its own «بازگردانی», a line of one. When it is
the last row the whole card becomes that lone button — rows and footer hidden —
and it is a dead end in both vertical directions; while hidden the map skips it.

The rows' scroll host is in no line: with the list scrollable it keeps its own
arrow keys.

## Event manager

| line | contents, left to right |
|---|---|
| caption bar | «افزودن رویداد» · minimize · close |
| row actions (one line per event) | «حذف» · «ویرایش» |
| footer | «وارد کردن» · «خروجی گرفتن» |

The event rows form a grid: ←/→ stay inside one event's two buttons, ↑/↓ move to
the nearest button of the row above / below — so Down walks down the list, by
design. A rebuilt list re-declares its rows; the group's single filter stays on
the window.

The search box, the three filter combos and the «گذشته» checkbox keep their own
arrows.

## Holiday viewer

The caption bar is the header row, one line, left to right:

«سال بعد» (❮) · «سال قبل» (❯) · minimize · close

The year combo physically sits between the two stepper buttons but keeps its own
list keys, so it is in no line and «سال بعد» → «سال قبل» steps straight across
it — the buttons answer with the year the combo shows. «سال بعد» is disabled on
the newest year, so it leaves the line there: the line is exactly as long as the
years it can reach.

## Date converter

The caption bar is one line: the «شمسی | میلادی» switch (own ←/→, unchanged) then
minimize · close.

`تبدیل` is a line of its own with one declared way out: ↓ into the results. Its
↑ climbs to the month list, the middle field of the row above (a field is no
arrow target, but it is a declared *target* for the button's one climb). Enter on
the day or month list presses «تبدیل» when the list is closed — through the
button, so a disabled تبدیل swallows the key like a click would. The results are
two side-by-side cards — Gregorian on the right, Jalali on the left, reading-first
column first — and three lines:

| line | contents, left to right |
|---|---|
| result row 1 | Shamsi numeric · Gregorian numeric |
| result row 2 | Shamsi long · Gregorian long |
| elapsed | the span (one member; absent when the date is today) |

| focus is on | ← | → | ↑ | ↓ |
|---|---|---|---|---|
| «تبدیل» | — | — | month list | Gregorian numeric |
| Shamsi numeric | — | Gregorian numeric | «تبدیل» | Shamsi long |
| Gregorian numeric | Shamsi numeric | — | «تبدیل» | Gregorian long |
| Shamsi long | — | Gregorian long | Shamsi numeric | the elapsed span |
| Gregorian long | Shamsi long | — | Gregorian numeric | the elapsed span |
| the elapsed span | — | — | Gregorian long | — |

All five result lines are copy rows. The elapsed span's ↑ is fixed to the
Gregorian long form on purpose: the span sits centred under both cards and its
width moves with the sentence, so a nearest-centre rule there would change
target as the payload changed. Before the first conversion the result lines do
not exist, so ↓ from «تبدیل» does nothing.

## Date distance

Same caption shape as the converter: the «شمسی | میلادی» switch (own keys), then
minimize · close. The result card is a column:

| line | contents |
|---|---|
| the hero sentence | the day total, one member |
| breakdown | the y/m/d line, one member (hidden when it would restate the total) |
| months | the whole-months line, one member (hidden without a year) |
| weeks | the whole-weeks line, one member (hidden under one week) |

↑/↓ walk those lines; each hidden line is skipped, so the column is exactly as
long as the answer is. A line of one has no sideways move. The hero's ↑ climbs to
the caption's minimize — the chrome button nearest the card's centre column, so
the target cannot shift with the chrome's own width.

«کپی همه» keeps its Tab seat in the card's corner and is in no line.

## Go-to-date

«لغو» · «تأیید» — one line, left to right. The year field and the month combo
keep their own caret and list keys.

## Confirmation cards and dialogs

«انصراف» · «تأیید» — one line, left to right (danger cards: «انصراف» · «حذف»).
RTL puts the first-added leading action on the right, so the row is declared in
the add order *reversed*: ← walks toward the cancel end, → toward the leading
action. Three-way prompts keep one line of three. Enter still agrees from the
initial focus, Esc still declines.

## Tutorial and update-download card

One action each: «بستن آموزش», «لغو». Each window's only focusable control is
that button, so Qt's own walk already had nowhere to go — no line is declared and
arrows do nothing. Esc and Enter keep working as today.

## Not covered, on purpose

- **Theme gallery** — already correct: the filter segments and the card picker
  own their arrow walks.
- **Help window's section rail** — a `QListWidget`: Up/Down walk its sections
  and Enter/Space opens one, which *is* the page switch. Tab comes in from the
  window body and leaves for the page.
- **Tray menu** — Enter/Space plus Qt's own up/down menu walk.
- **Day cell menus** — Qt-owned menus.
- **Scroll areas, lists, text fields, combos, the date grid, the clock cells,
  the calendar switch** — they own their arrows (rule 7; the compact reminder
  sub-page is the one clock placement that puts them in a line).

---

# Focus ring

The rings existed but several were invisible against the colour they were painted
on: the ring is a 1 px (2 px on filled buttons) line on the control's outer edge,
so it touches two colours — **the control's own fill inside it** and **the ground
outside it**. The app used to have three competing policies, and two of them
asked only one of the two neighbours.

The fix is **one resolver**, `focus_ring_ink(fill, ground)`:

- candidates are black and white; **the ground decides** — for any colour one of
  the pair clears 4.5:1 (`FOCUS_RING_GROUND_MIN`), and the outline is what the eye
  needs to see;
- the chosen ink must also clear 1.5:1 against the control's own fill
  (`FOCUS_RING_FILL_MIN`), so the ring never dissolves into the button it
  surrounds — this is what the checked chip and the near-white accent themes
  failed;
- where the fill and the ground sit at opposite extremes (Cyberpunk's yellow pill
  on near-black) no single ink clears both and the ground wins: the ring reads as
  a halo on the control's silhouette.

Every ringed control passes the two colours it actually touches — its own fill
and the ground it is placed on (the window background, a result card's fill, the
editor's surface) — through that resolver, so the rule lives in one place and the
per-surface stylesheets cannot drift apart.

Related rules the same round settled:

- Rings are **keyboard-only**: `KeyboardFocusRingMixin` mirrors the focus reason
  into a `keyboardFocused` property and every `:focus` clause is gated on it, so a
  mouse click focuses without outlining. A press on a control that already holds
  keyboard focus never re-enters `focusInEvent`; a subclass that consumes a press
  clears the verdict itself.
- The calendar's **day cell** keeps its own policy: a neutral inside ring, floored
  at 4.0:1 against the day's own fill (hover included) rather than the shared
  outside-ring resolver.
- The reminder panel's **«یادآوری» gate** is an ordinary captioned box: its ring
  is the widget's own paint, one outline over the glyph and the caption, the way
  the auto-delete box's ring reads. (It used to be a captionless box named by the
  row's own label, with the host painting a second outline around both; caption
  and box are one widget now, so Tab, an arrow move and a click all reach the one
  control.)
- Controls that had no ring at all now have one: the reminder card's «باشه» and
  both «بازگردانی» buttons, the card's three row glyphs, and the distance
  window's «کپی همه» (whose `:focus` clause was unconditional before — it now
  carries the keyboard gate).
- The guard is a sweep over **every registered theme × every ringed builder**
  proving each painted ring clears both floors, plus real-widget pixel tests for
  the Cyberpunk «امروز» pill, a light-theme danger button and a checked lead chip.
