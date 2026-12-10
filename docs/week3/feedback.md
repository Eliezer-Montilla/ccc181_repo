# Self-review of the personas and wireframes

Reviewed on December 10, 2026, against the personas' "Because..." rules.

## Join the queue

## Join the queue

**Works well:** The form has three required fields and one optional checkbox, so Alex can finish quickly. The service names match the words the lab uses, such as "Urinalysis" and "Blood test". The priority checkbox lists who qualifies (senior citizen, PWD, pregnant or sick child).
**Problem:** The page did not say that staff check eligibility at the counter, so a patient might tick the box without knowing they may be asked to confirm (error prevention).
**Change:** Added a line under the checkbox: "Staff may ask you to confirm at the counter."

## My place

**Works well:** The ticket number is the largest element and the status is shown in words, so Alex can read it at a glance (visibility of system status, Alex rule 1).
**Problem 1:** If a refresh failed, the page kept showing old information with no warning, so Alex could miss the call (Alex rule 3).
**Change:** The page now shows "Connection problem: this page may be out of date" when a refresh fails, and hides it again when a refresh works. It keeps retrying every 10 seconds.
**Problem 2:** Leaving the queue took one click, although Alex nearly left already and wanted to keep the turn (Alex rule 4).
**Change:** Leaving now asks for confirmation, and the page says the place is kept while waiting.
**Still open:** The page shows "N people ahead of you" but no wait estimate. That is planned for Week 4.

## Staff dashboard

**Works well:** Call next is the largest button at the top, and priority tickets are marked and listed first, so the most frequent action is easy to reach (Rowena rules 1 and 2). The dashboard shows only the ticket number, service and status, and never names or email addresses (Rowena rule 3).
**Problem:** Serve and No-show sit side by side with no confirmation, so a slip at a busy counter could not be undone (error prevention).
**Change:** No-show now asks for confirmation, and Serve appears only once a ticket has been called.