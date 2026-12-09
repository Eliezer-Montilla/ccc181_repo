# Proposed Application: CareLine – Clinic Laboratory Queue Management System

| | |
|---|---|
| **Student name** | Montilla, Eliezer |
| **Section** | CS3B |
| **GitHub username** | Eliezer-Montilla |
| **Date submitted** | 2026-12-09 |

---

## 1. Problem Statement

### 1.1 Background

Patients visiting a clinic laboratory (for services such as urinalysis, blood tests and vaccinations) often face long and uncertain waiting times, especially during busy hours. The current process uses physical numbered cards: patients receive a number and wait until staff call it aloud. Although this keeps the queue organized, patients cannot easily check their position in line or estimate how much longer they must wait, so they must keep listening for announcements or ask staff. This is inconvenient for patients who have other responsibilities, such as attending classes, working or traveling, and it interrupts staff who must keep answering the same questions.

### 1.2 Evidence from research

| Method | Who / where | Key finding |
|---|---|---|
| Interview | BS Computer Science student (graduating), November 17, 2026, at home (Barangay San Roque, Lambaguhon) | Waiting without knowing how long it will take was the most frustrating part. The patient waited about 40 minutes when expecting 15 to 20. They used their phone while waiting but still had to listen for their number. They use mobile data, which sometimes gets slow, and would like to check their queue number on a phone but worry about losing connection or missing a notification. |
| Interview | Clinic staff member (about 3 years of experience), November 17, 2026, by phone call from home | Staff distribute numbered cards and call patients by number. Patients often ask "am I next?" when the waiting area is full, which interrupts their work. Complaints about skipping happen when priority patients are served first. Staff have a desktop computer and a phone at the counter, and would use a simple screen with buttons for calling the next number and marking patients served. Only necessary information, such as the queue number and service status, should be shown. |

### 1.3 Point-of-view (POV) statement

Patients visiting a clinic laboratory need a convenient way to monitor their queue position and waiting progress because the current physical number system requires them to keep listening for their number and asking staff for updates.

### 1.4 "How might we…?" question

How might we make waiting at the clinic laboratory more convenient and organized by letting patients see their place in line on their own phone, without constantly approaching staff, while keeping the priority lane fair?

### 1.5 Self-check

- [x] Names a real user group
- [x] States a need, not a feature
- [x] Rests on an insight from research
- [x] Is narrow enough to act on and open enough to allow different ideas

---

## 2. Target-User Profile

### 2.1 Primary persona

*Fictional persona based on the patient interview.*

| | |
|---|---|
| **Name, age** | Alex, 20 years old (fictional persona) |
| **Role / background** | College student who occasionally visits the clinic laboratory for tests, with classes or schoolwork before and after. |
| **Goals** | Get the lab service done without waiting longer than expected. Know when their turn is approaching and manage their time. |
| **Frustrations / pain points** | Not knowing how long the wait will be, needing to listen carefully for the number, and a wait much longer than expected (40 minutes instead of 15 to 20). |
| **Context of use** | Uses a smartphone while waiting, on mobile data that may be slow depending on where they sit. |
| **Accessibility considerations** | Readable text, a status shown in words, simple navigation, a page that works on slow data, and not relying only on hearing announcements. |
| **Current workaround** | Keeps the physical numbered card, sits in the waiting area, checks their phone, and listens for the number to be called. |

### 2.2 User groups and stakeholders

| Group | Who | Relationship to the app |
|---|---|---|
| Primary users | Patients | Join the queue, then check their ticket number, status and how many people are ahead. |
| Secondary users | Clinic staff | Manage the queue: see the waiting list, call the next patient, and mark patients served or no-show. |
| Stakeholders | Clinic administrators | Approve the system and make sure it follows clinic policies. |
| Stakeholders | System maintainer (the developer) | Maintains the application, database and technical setup. |
| Stakeholders | Senior citizens, PWDs, pregnant patients and sick children | Affected by how the priority lane is handled and how clearly queue updates are shown. |

### 2.3 Organizational needs

The clinic needs a queue system that improves patient service without making staff work more complicated.

- Follow the Data Privacy Act of 2012 (RA 10173) and protect patients' personal information. Patient-facing and shared screens should show only what is needed, such as the queue number and service status.
- Be affordable, easy to maintain and work on the clinic's existing computers and phones.
- Support priority patients (senior citizens, pregnant patients, PWDs and sick children), who staff identify when they approach the counter.
- Keep the physical numbered cards as an alternative for patients without smartphones or internet access.
- Restrict staff functions to authorized staff. (The first version leaves the dashboard open; staff login is planned for a later version.)

**Possible conflict between user and organizational needs:**

Patients want real-time updates and easy access to their queue information, while the clinic must protect confidential details and avoid extra work for staff. This is handled by showing patients only their own ticket number, service and status, and by keeping the staff view to the information needed to run the queue.

---

## 3. Proposed Application

### 3.1 Concept

CareLine is a web-based queue management system for a clinic laboratory. A patient joins the queue from their phone by choosing a service (urinalysis, blood test or vaccinations), and receives a ticket number. Their ticket page shows the number, status and how many people are ahead, and updates automatically without a refresh. Patients who qualify for the priority lane (senior citizens, PWDs, pregnant patients and sick children) are called first, and staff verify this at the counter. Staff use a dashboard to see the waiting list by service, call the next patient, and mark patients served or no-show. Physical numbered cards remain available for patients who cannot use the app.

### 3.2 Value proposition

For patients of a clinic laboratory who need a convenient way to monitor their waiting progress, CareLine is a web-based queue management system that shows each person their ticket, status and place in line on their own phone. Unlike the traditional physical numbered-card system, it lets patients check their position without constantly listening for announcements or asking staff, and it helps staff call people in the right order, priority lane first.

### 3.3 Value Proposition Canvas

| User side | Product side |
|---|---|
| **Jobs:** Receive laboratory services, know their place in the queue, manage their time while waiting, and avoid missing their turn. | **Features:** Join form with service choice, ticket page with live status and position, priority lane, staff dashboard with call/serve/no-show. |
| **Pains:** Long and uncertain waits, missed number announcements, and repeatedly asking staff for updates. | **Pain relievers:** Status and "people ahead" update automatically within seconds; staff can call the next patient with one button. |
| **Gains:** More convenient waiting, better time management, less confusion, and a more organized queue. | **Gain creators:** Simple, mobile-friendly interface, large ticket number, and fairer ordering with a clear priority lane. |

### 3.4 Existing applications (from your application analysis)

| Existing app | What it does well | Where it falls short | How your app differs |
|---|---|---|---|
| Qminder | Provides digital queue management and customer flow monitoring. | May require an organization to adopt its platform and associated services. | CareLine focuses on a simpler system suited to a small clinic laboratory. |
| Qmatic | Offers queue management and customer journey solutions. | Its broader enterprise features may be unnecessary for a small clinic. | CareLine focuses on essential queue functions and affordability. |
| Traditional numbered-card system | Simple, inexpensive, and does not need internet access. | Patients cannot check their position remotely and must listen for announcements. | CareLine adds digital queue monitoring while keeping physical cards as a fallback. |

### 3.5 Technology choice

**Options considered:** Responsive web application (Flask), native mobile application, and SMS-based queue notification system.

**Weighted decision matrix** (scores 1–5, higher is better):

| Option | Solves problem ×3 | Team skills ×2 | Cost ×2 | Privacy ×2 | Time to MVP ×1 | Total /50 |
|---|---:|---:|---:|---:|---:|---:|
| Responsive web app (Flask + PostgreSQL) | 5 | 5 | 5 | 4 | 5 | 48 |
| Native mobile app | 5 | 3 | 2 | 3 | 2 | 33 |
| SMS-based system | 4 | 4 | 4 | 3 | 4 | 38 |

**Chosen technology and rationale:**

A responsive web application built with Flask, Jinja and Bootstrap, backed by a PostgreSQL database run with Docker. It runs in a phone or desktop browser, so patients do not need to install anything, and it matches the tools taught in the course. All of the tools are free, which suits a student project and a small clinic. A mobile app can later use the same data through an API.

---

## 4. Preliminary Requirements

### 4.1 Functional requirements (user stories)

| ID | User story | Priority (MoSCoW) |
|---|---|---|
| FR-01 | As a patient, I want to join the queue for a laboratory service so that I get a ticket number. | Must |
| FR-02 | As a patient, I want to see my ticket number, status and how many people are ahead so that I know when to go to the counter. | Must |
| FR-03 | As a clinic staff member, I want to see the waiting list in order, filtered by service, so that I can serve patients fairly. | Must |
| FR-04 | As a clinic staff member, I want to call the next patient and mark them served or no-show so that the queue keeps moving. | Must |
| FR-05 | As a senior citizen, PWD, pregnant patient or parent of a sick child, I want to be called first so that I do not wait longer than I should. | Should |
| FR-06 | As a patient, I want to leave the queue so that I do not hold up others if I cannot wait. | Could |
| FR-07 | As a patient, I want a notification when my turn is approaching so that I do not miss my number. | Won't (this time) |
| FR-08 | As a patient, I want to book an appointment online before visiting so that I can avoid waiting entirely. | Won't (this time) |

### 4.2 Non-functional requirements

| ID | Category | Requirement |
|---|---|---|
| NFR-01 | Performance | A patient's ticket page shows an updated status and position within 10 seconds after staff update the queue. |
| NFR-02 | Usability | A patient can join the queue in 3 simple steps (open the page, fill in the form, submit), and every screen works on a 375 px wide phone with a Lighthouse Accessibility score of 90 or higher. |
| NFR-03 | Security / privacy | Collect only what is needed (name, email, service), do not expose confidential medical information to other patients, and restrict staff functions to authorized staff once staff login is added. |
| NFR-04 | Compatibility | Works on modern mobile and desktop browsers, including Chrome, Edge and Firefox, without installing an app. |

### 4.3 MoSCoW summary

- **Must have:**
  - Joining the queue and receiving a ticket number.
  - A ticket page with status and position in line.
  - A staff dashboard that lists the waiting patients by service and lets staff call, serve or mark a no-show.

- **Should have:**
  - A priority lane for senior citizens, PWDs, pregnant patients and sick children.

- **Could have:**
  - Leaving the queue from the ticket page.
  - Queue history and basic reports for clinic administrators.

- **Won't have (this time):**
  - Notifications such as SMS or email when a turn is approaching.
  - Estimated waiting time.
  - Online appointment booking.
  - Electronic medical records.

---

## 5. Minimum Viable Product (MVP)

### 5.1 MVP features

The MVP focuses on the essentials needed to remove uncertainty about waiting.

1. **Join the queue** – A patient chooses a service (urinalysis, blood test or vaccinations) and gets a ticket number, with a priority option for qualifying patients.
2. **My place page** – Shows the ticket number, status and number of people ahead, and updates automatically.
3. **Staff queue dashboard** – Staff see the waiting list in order, filter by service, call the next patient, and mark patients served or no-show.

### 5.2 Out of scope

- **Notifications (SMS, email, push):** Not included in the first version, because they need an extra service and add cost. The ticket page updates itself instead.
- **Estimated waiting time:** A basic position count is enough for the first version.
- **Online appointment booking:** The goal is to improve the existing walk-in queue.
- **Electronic medical records and online payment:** Not related to the queue problem.
- **Multiple clinic branches:** The first version focuses on one clinic laboratory.

### 5.3 Constraints and assumptions

- **Constraints:**
  - The project must be completed within one semester by one developer.
  - Development uses free tools.
  - The clinic may have limited computers and internet connectivity.
  - Staff must be able to use the system without extensive training.
  - The first version leaves the staff dashboard open to anyone who knows the address, and staff login is added in a later version.

- **Assumptions:**
  - The clinic has at least one computer or phone that staff can use to manage the queue.
  - Most patients have a smartphone, although physical cards remain available.
  - The clinic has an internet connection.
  - Staff are willing to use a digital dashboard alongside their existing process.
  - The clinic follows its existing policies for priority patients and staff verify eligibility at the counter.

### 5.4 Feasibility check (TELOS)

| Dimension | Key question | Your assessment |
|---|---|---|
| Technical | Can I build it with my skills and tools? | Yes. Flask, Jinja, Bootstrap, PostgreSQL and Docker are covered in the course, and a working first version already exists. |
| Economic | Do the benefits justify the costs? | Yes. All tools are free, and the system can reduce repeated "am I next?" questions and improve queue organization. |
| Legal | Does it comply with law and policy (e.g., RA 10173)? | Yes, provided the system collects only necessary information, shows only what is needed on each screen, and adds proper access controls and security measures. |
| Operational | Will people use it, and can it be run? | Yes, if the interface is simple. The staff interviewee said they could use a simple screen with call-next and served buttons, and physical cards remain as an alternative. |
| Schedule | Can I deliver the MVP this semester? | Yes. The scope is limited to joining, the ticket page, and the staff dashboard. |

**Verdict: Feasible.**

CareLine is feasible as a student project because it uses accessible technologies, addresses one specific problem, and has a manageable MVP. Success depends on staff cooperation, reliable internet access, and careful handling of patient information.

---

## References

- Republic Act No. 10173 – Data Privacy Act of 2012.
- Qminder – Queue Management System (https://www.qminder.com/)
- Qmatic – Queue Management Solutions (https://www.qmatic.com/)
