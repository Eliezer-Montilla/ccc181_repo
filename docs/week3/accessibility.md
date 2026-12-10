# Accessibility check

## 9a. Lighthouse (Chrome DevTools → Lighthouse → Accessibility + Mobile)

| Screen | Score | Screenshot | Issues fixed |
| --- | --- | --- | --- |
| Join | 100 | screenshots/lighthouse-join.png | None needed: Lighthouse reported no failures |
| My place | 100 | screenshots/lighthouse-place.png | None needed: Lighthouse reported no failures |
| Staff dashboard | 100 | screenshots/lighthouse-staff.png | None needed: Lighthouse reported no failures |

All three screens scored 100, above the target of 90. Lighthouse only runs automatic checks, so I also did the keyboard test and the manual checklist below.

## 9b. Keyboard only (Tab, Shift+Tab, Enter, Space, arrow keys)

Tasks: join the queue from the home page; on the staff dashboard filter by service, call a ticket and serve it.

- Did the skip link appear on the first Tab? Yes.
- Could I always see where focus was? Yes.
- Could I reach and use every control? Yes.
- What failed, and how I fixed it: Nothing failed, so there was nothing to fix.

## 9c. Manual checklist (✅ or ❌ with the fix)

| Check | Join | My place | Staff |
| --- | --- | --- | --- |
| Every input has a visible label | ✅ | N/A | ✅ |
| Error messages say what to do, in text | ✅ | N/A | N/A |
| Status is shown in words, not only colour | N/A | ✅ | ✅ |
| Readable at 375 px with no sideways page scroll | ✅ | ✅ | ✅ |
| Buttons at least about 44 × 44 px on a phone | ✅ | ✅ | ✅ |
| One `<h1>` and headings in order | ✅ | ✅ | ✅ |
| `<html lang="en">` is set | ✅ | ✅ | ✅ |

Things already built in: labels linked with `for`/`id`, error text under each field, status badges with words, a skip link, `aria-current` in the menu, `aria-label` on each staff button naming the ticket, and a `lang` attribute.