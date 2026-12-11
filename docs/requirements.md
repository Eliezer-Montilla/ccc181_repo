# CareLine requirements

**Setting:** Clinic laboratory (urinalysis, blood test, vaccinations), weekday mornings
**People who wait:** Patients with a phone, such as Alex in [personas.md](week3/personas.md)
**People who serve:** Lab staff, such as Rowena in [personas.md](week3/personas.md)

**Problem statement:** A patient at the clinic laboratory needs a way to know how long they still have to wait, because they cannot tell when their turn will come and are afraid to step away.

## Functional requirements

| ID | Requirement | Priority | Stores data? | Status |
| --- | --- | --- | --- | --- |
| FR-01 | A patient can join the queue for a service by entering their name and email, and can tick the priority lane if they qualify. | Must | **Yes** | Built (Week 3) |
| FR-02 | A patient can see their ticket number, status in words, and how many people are ahead of them. | Must | **Yes** | Built (Week 3), position by window function (Week 6) |
| FR-03 | A staff member can see the waiting and called tickets and filter them by service. | Must | **Yes** | Built (Week 3), one join query (Week 6) |
| FR-04 | A staff member can call the next waiting ticket, then mark it served or no-show. | Must | **Yes** | Built (Week 3), safe Call next and API (Week 6) |
| FR-05 ★ | Priority-lane tickets (senior citizens, PWDs, pregnant patients, sick children) are listed and called before other tickets. | Must | **Yes** | Built (Week 3) |
| FR-06 | A patient can leave the queue, after a confirmation. | Must | **Yes** | Built (Week 3) |
| FR-07 | A staff member can add, rename and switch off a service. | Must | **Yes** | Built (Week 4), API (Week 6) |
| FR-08 ★ | A staff member can see how many patients are waiting for each service. | Should | **Yes** | Built (Week 3) |
| FR-09 ★ | My place warns the patient when the page may be out of date. | Should | No | Built (Week 3) |
| FR-10 ★ | A staff member can see how many patients left before being served, per service, per day. | Should | **Yes** | Built (Week 6) |
| FR-11 | A staff member can delete a ticket created by mistake, after a confirmation. | Could | **Yes** | Built (Week 4), API (Week 6) |

## Non-functional requirements

| ID | Requirement | Category | Priority |
| --- | --- | --- | --- |
| NFR-01 | The status on My place updates within 10 seconds without reloading. | Performance | Must |
| NFR-02 | No ticket is lost when the server or the database restarts. | Reliability | Must |
| NFR-03 | Two patients can never get the same ticket number, even if they join at the same moment. | Data integrity | Must |
| NFR-04 | Every screen scores 90 or higher in the Lighthouse accessibility check. | Accessibility | Must |
| NFR-05 | Staff buttons are at least 44 px tall at 375 px, with no sideways scrolling. | Usability | Should |
| NFR-06 | No password or secret key is stored in the repository. | Security | Must |

## MVP

**MVP:** FR-01 to FR-07 and NFR-01 to NFR-04 and NFR-06. This is the smallest version where a patient joins, sees their place, and staff run the queue, including the priority lane, without losing any tickets.

**Out of scope this semester:**
- SMS or push notifications when a ticket is called, because they need a paid messaging service.
- Staff login and roles, because they come in Week 11.

## Checked with a real person

| Who (role only, no full name) | What they said | What I changed |
| --- | --- | --- |
| Graduating BS Computer Science student (not in CCC181) | Missing: "None". Wrong or not important: "None". Three that matter most: clarity, consistency and visual. | Nothing changed in the list. He found nothing missing or wrong, and his three priorities are about how the screens look and read, which my Week 3 usability test and Lighthouse checks (NFR-04) already covered. He is not a clinic patient or staff member, so I treat his answer as a weaker check than one from the setting. |