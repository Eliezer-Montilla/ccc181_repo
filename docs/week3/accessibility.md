# Accessibility check

> **TO DO: run the checks yourself.** Do not enter scores you have not measured.

## 9a. Lighthouse (Chrome DevTools → Lighthouse → Accessibility + Mobile)

| Screen | Score | Screenshot | Issues fixed |
| --- | --- | --- | --- |
| Join | [ ] | screenshots/lighthouse-join.png | [ ] |
| My place | [ ] | screenshots/lighthouse-place.png | [ ] |
| Staff dashboard | [ ] | screenshots/lighthouse-staff.png | [ ] |

Aim for 90 or higher. If a screen is lower, explain what is left and why.

## 9b. Keyboard only (Tab, Shift+Tab, Enter, Space, arrow keys)

Tasks: join the queue from the home page; on the staff dashboard filter by service, call a ticket and serve it.

- Did the skip link appear on the first Tab? [ ]
- Could I always see where focus was? [ ]
- Could I reach and use every control? [ ]
- What failed, and how I fixed it: [ ]

## 9c. Manual checklist (✅ or ❌ with the fix)

| Check | Join | My place | Staff |
| --- | --- | --- | --- |
| Every input has a visible label | | | |
| Error messages say what to do, in text | | | |
| Status is shown in words, not only colour | | | |
| Readable at 375 px with no sideways page scroll | | | |
| Buttons at least about 44 × 44 px on a phone | | | |
| One `<h1>` and headings in order | | | |
| `<html lang="en">` is set | | | |

Things already built in: labels linked with `for`/`id`, error text under each field, status badges with words, a skip link, `aria-current` in the menu, `aria-label` on each staff button naming the ticket, and a `lang` attribute.
