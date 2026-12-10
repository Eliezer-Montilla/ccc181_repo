# CareLine personas

Setting: clinic laboratory (urinalysis, blood test, vaccinations). Everything below comes from the two Week 1 interviews (held on [11/17/2026]), marked (interview). Requirement IDs are from my Week 1 proposal (`activities/proposed-application/README.md`).

---

## Alex (fictional), the patient waiting

> "The most annoying part was not knowing how long I still had to wait." (interview)

| | |
| --- | --- |
| **Photo or sketch** | ![Alex, fictional persona](screenshots/alex.png) |
| **Age, role and background** | 20, graduating BS Computer Science student with classes and schoolwork, who sometimes has to go somewhere else after the visit (interview) |
| **Goals** | 1. Get the lab service done without a wait longer than expected. 2. Know when to go to the counter without listening for it. 3. Keep the rest of the schedule (classes, errands) on track. |
| **Frustrations** | 1. Waited about 40 minutes when expecting 15 to 20 (interview). 2. Has to listen carefully for the number even while using the phone (interview). 3. Nearly left because the line was slow, but stayed so as not to lose the turn (interview). |
| **Devices and context** | Smartphone on mobile data. The signal is okay but sometimes slow depending on where they sit (interview). Browses social media and messages while waiting. |
| **Tech comfort** | High: a graduating BS Computer Science student (interview), comfortable with a browser. |
| **Accessibility needs** | Slow mobile data, so pages must be light. Needs the status in words, not only colour. Worried about losing connection or  missing a notification (interview). The page should say clearly when information may be out of date (my design idea). |

### Scenario

Alex arrives at the clinic laboratory with schoolwork waiting and somewhere to be afterwards (interview). At the counter, staff ask what service Alex needs and hand over a numbered card. [Write how Alex finds out about CareLine, e.g. staff tell them or there is a link on the card, only if that is what really happens.] Alex joins the queue for a blood test on the phone and sits in the waiting area, scrolling through messages but still half-listening for the number. When the page shows "Called", Alex goes to the counter.

### Top tasks in the app

| Task | Screen | Requirement ID |
| --- | --- | --- |
| Join the queue for a service | Join | FR-01 |
| Use the priority lane when eligible | Join | FR-05 |
| Check my number, status and place in line | My place | FR-02 |
| See the status change without refreshing | My place | FR-02, NFR-01 |
| See a rough wait estimate (planned for Week 4) | My place | FR-02 |
| Leave the queue | My place | FR-06 |

### What this means for my interface

1. Because Alex cannot tell how long the wait is (interview), the ticket number and 'N people ahead of you must be the biggest thing on My place, with a rough estimate under it.
2. Because Alex uses mobile data that is sometimes slow (interview), pages must load fast with no large images, and must work if one refresh fails.
3. Because Alex worries about missing the call (interview), the status must change by itself within 10 seconds, in words ("Called"), with no refresh.
4. Because Alex nearly left to avoid losing the turn (interview), leaving the queue must ask for confirmation, and the page must show clearly that the place is kept while waiting.

---

## Rowena (fictional), the lab staff member

> "A screen with buttons for calling the next number and marking patients as served would be helpful." (interview)

| | |
| --- | --- |
| **Photo or sketch** | ![Rowena, fictional persona](screenshots/rowena.png) |
| **Age, role and background** | 35(fictional), Clinic staff (fictional name) with about three years of experience who hands out queue numbers, assists patients one by one and manages the waiting line (interview). |
| **Goals** | 1. Call the next patient quickly and fairly. 2. Serve senior citizens, pregnant women, PWDs and urgent cases first. 3. Spend less time answering questions about queue numbers. |
| **Frustrations** | 1. Patients keep asking "am I next?" and "how long will it be?", especially when the area is full (interview). 2. Patients complain about skipping when priority patients are served first (interview). 3. Crowded busy mornings leave patients confused about whose number is called (interview). |
| **Devices and context** | A desktop computer and a mobile phone at the counter. Most queue management is still physical cards and manual coordination (interview). Works between patients, with many interruptions. |
| **Tech comfort** | Needs a simple system with few steps; a slow system or many steps would be hard (interview). |
| **Accessibility needs** | Limited patient data: queue number and service status where possible (interview). Large, clearly labelled buttons that can be pressed quickly, readable at a glance (my assumption). |

### Scenario

Many patients arrive at once and the waiting area is full (interview). Patients are confused about whose number was called and keep asking if they are next (interview). Rowena opens the staff dashboard on the counter computer, sees the waiting list for a service and presses Call next. The patient's ticket changes to "Called" on their phone. When the patient is done, one button marks the ticket served.

### Top tasks in the app

| Task | Screen | Requirement ID |
| --- | --- | --- |
| See who is waiting, in order, by service | Staff dashboard | FR-03 |
| Call the next patient | Staff dashboard | FR-04 |
| Mark a patient served or no-show | Staff dashboard | FR-04 |
| Serve the priority lane first | Staff dashboard | FR-05 |
| See how many are waiting per service | Staff dashboard | FR-03 |

### What this means for my interface

1. Because Rowena is interrupted all the time and wants few steps (interview), Call next must be the largest, easiest to reach button at the top of the dashboard.
2. Because priority patients cause complaints about skipping (interview), priority tickets must be clearly marked and always listed first, in the same order the system will call them.
3. Because staff must protect patient information (interview), the dashboard must show only the ticket number, service and status, and never names or email addresses.
4. Because the counter computer may be slow or busy (interview), the dashboard must show only the ticket number and service status, and never names or email addresses.
