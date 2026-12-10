# Self-review of the personas and wireframes

> **DRAFT: re-read your wireframes after at least an hour away, and rewrite each entry in your own words.** Keep only what you agree with, and add anything you find yourself. The review is graded on your own judgement.

## Join the queue

**Works well:** The form has three required fields and one optional checkbox, so Alex can finish within seconds, and the service list uses the same words as the lab ("Urinalysis", "Blood test").
**Problem:** The priority-lane checkbox does not say who qualifies, so a patient may tick it wrongly or skip it when eligible (match with the real world, error prevention).
**Change:** Added a help line under the checkbox listing senior citizens, PWDs, pregnant patients and sick children, and saying that staff check at the counter.

## My place

**Works well:** The ticket number is the largest element and the status is shown in words, so Alex can read it at a glance (visibility of system status).
**Problem:** On a slow connection the status could silently stop updating, and Alex would not know the page is out of date (visibility of status).
**Change:** Kept the 10-second refresh, and made the status text and the position one live region that is rewritten each time. A "last updated" time is a possible improvement.

## Staff dashboard

**Works well:** Call next is at the top and the priority tickets come first, so the most frequent action is the easiest to reach (recognition rather than recall).
**Problem:** Five buttons per row (Call, Serve, No-show, Delete) are close together and the destructive one could be pressed by mistake at a busy counter (error prevention).
**Change:** Delete asks for confirmation, and the buttons have different colours and names that include the ticket number.
