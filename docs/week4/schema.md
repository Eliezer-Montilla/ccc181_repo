# CareLine schema

## 2a. Nouns in the requirements

| Req ID | Requirement (nouns in bold) | Table or column? |
| --- | --- | --- |
| FR-01 | A **patient** joins the **queue** for a **service** with their **name** and **email**, and can tick the **priority lane**. | users, *(queue is not a table)*, services, users.name, users.email, tickets.is_priority |
| FR-02 | A patient sees their **ticket number**, **status** and **people ahead**. | tickets.id, tickets.status, *(people ahead is computed)* |
| FR-03 | Staff see the waiting and called **tickets** and filter by service. | tickets, tickets.status, tickets.service_id |
| FR-04 | Staff call the next ticket, then mark it **served** or **no-show**. | tickets.status, tickets.called_at |
| FR-05 | **Priority-lane** tickets are called first. | tickets.is_priority |
| FR-06 | A patient **leaves** the queue. | tickets.status = left |
| FR-07 | Staff add, rename and switch off a **service**. | services.name, services.active (added later by the second migration) |
| FR-08 | Staff see how many patients are waiting per service. | *(computed from tickets)* |
| FR-10 | Staff see how many patients left per service, per day. | *(computed from tickets.status, service_id and created_at)* |
| FR-11 | Staff delete a mistaken **ticket**. | tickets (the row is deleted) |

Two rules from this week's lecture:
- The queue is not a table. It is all tickets with status `waiting` for one service.
- I store facts, not results. I store when a ticket was created and compute the position in line.