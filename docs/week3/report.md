# CareLine: Week 3 report

## 1. Title details
CareLine · clinic laboratory queue · Montilla, Eliezer · 2024-1265 · CS3B · December 11, 2026 · Pull request: https://github.com/Eliezer-Montilla/ccc181_repo/pull/6

## 2. Personas
- **Alex**, the patient waiting: "The most annoying part was not knowing how long I still had to wait." Top tasks: join (FR-01), see my place (FR-02), see status update (FR-02, NFR-01).
- **Rowena**, lab staff: "A screen with buttons for calling the next number and marking patients as served would be helpful." Top tasks: see the list (FR-03), call next and serve (FR-04), serve the priority lane first (FR-05).

Full personas: [personas.md](personas.md)

## 3. Screens

### Join the queue
Alex (patient) gets a ticket with three required fields and an optional priority-lane checkbox (FR-01).

| Phone (375 px) | Laptop |
| --- | --- |
| ![Join, phone](screenshots/join-phone.png) | ![Join, laptop](screenshots/join-laptop.png) |

### My place
Alex sees the ticket number, the status in words and how many people are ahead, and the page updates by itself every 10 seconds (FR-02, NFR-01).

| Phone (375 px) | Laptop |
| --- | --- |
| ![My place, phone](screenshots/place-phone.png) | ![My place, laptop](screenshots/place-laptop.png) |

### Staff dashboard
Rowena (lab staff) sees the waiting list with priority tickets first, and can call the next ticket and mark tickets served or no-show (FR-03, FR-04, FR-05).

| Phone (375 px) | Laptop |
| --- | --- |
| ![Staff dashboard, phone](screenshots/staff-phone.png) | ![Staff dashboard, laptop](screenshots/staff-laptop.png) |

## 4. Design decisions
1. I made the ticket number the largest element on My place because Alex said not knowing how long was the most annoying part, and checks the phone while waiting.
2. I put Call next at the top of the staff dashboard because Rowena wants few steps between patients.
3. I marked priority tickets and list them first because staff said complaints about skipping happen when priority patients go first.

## 5. Self-review
I reviewed my wireframes against the personas' "Because..." rules (see [feedback.md](feedback.md)). The main problems I found and what I changed:
- **My place:** if a refresh failed, the page kept showing old information with no warning, so Alex could miss the call. The page now shows "Connection problem: this page may be out of date" when a refresh fails.
- **My place:** leaving the queue took one click, although Alex nearly left already. Leaving now asks for confirmation, and the page says the place is kept while waiting.
- **Staff dashboard:** Serve and No-show sat side by side with no confirmation. No-show now asks for confirmation, and Serve appears only once a ticket has been called.
- **Join:** the priority checkbox listed who qualifies but did not say that staff check at the counter. I added a line saying so.

## 6. Accessibility
Lighthouse accessibility scores (mobile): Join 100, My place 100, Staff dashboard 100 (see [accessibility.md](accessibility.md)). The Staff score was measured before the button changes below. Keyboard-only testing found no failures, and the skip link appeared on the first Tab.

My manual check at 375 px found a problem Lighthouse did not: the Staff buttons (Call, Serve, No-show) were shorter than 44 px. I removed `btn-sm` and added padding, which made the table too wide, so No-show was pushed off-screen. I merged the Service and Status columns and let the buttons wrap, so everything now fits.

## 7. Usability test
One graduating BS Computer Science student (not in CCC181) tested the app on my laptop on December 11, 2026, at my home. He finished all three tasks without help: joining the queue (about 10 seconds), reading his number and the people ahead (about 8 seconds), and calling and serving a ticket as staff (about 15 seconds). He said there was no confusing part. Because he is a friend, I weighed what he did more than what he said.

Two persona rules were not tested: Alex 3 (status changes by itself) and Rowena 2 (priority tickets clearly marked).

The test found no serious problem, so my improvement came from my accessibility check: larger Staff buttons and merged columns, as described in section 6.

| Before | After |
| --- | --- |
| ![Before](screenshots/before.png) | ![After](screenshots/after.png) |

Details: [usability-test.md](usability-test.md)

## 8. Reflection
The hardest part this week was making the interface match the personas and still work on a phone. My first draft of the self-review described changes the app did not have, so I had to check each claim against the real templates. Making the Staff buttons 44 px tall pushed the table wider than a 375 px screen and hid No-show, so I had to merge two columns to fix it. Lighthouse gave 100 on that page, so only the manual check at phone width caught it.

When the data moves to a database, tickets will stay when Flask restarts, and the position count ("people ahead") will come from a query instead of a Python list. I will need to make sure the status page and the staff actions still give the same results, and that two staff clicks on the same ticket cannot break the queue. I will also test the one thing I did not test this week: that the status changes by itself.

## 9. Declaration
I used an AI assistant (Claude) this week to draft the document templates, suggest wording, write and fix HTML edits (confirmations, the out-of-date warning, the priority help line, the Staff table and buttons), and check my pages against the persona rules. I reviewed and edited the results, and I ran and tested the app myself. The interviews, the Lighthouse and keyboard tests, the 375 px checks, the usability test and its observations are my own work. I also used the Bootstrap framework and Chrome DevTools (Lighthouse).