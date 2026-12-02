## 1. Workflows vs agents — draw first
Copy this diagram onto paper before running the graph. The diamond is the routing decision. Fixed routing is a workflow; the FAQ and request agents choose tools inside their branches.
```mermaid
flowchart TD
 S([START]) --> C[Classify]
 C --> D{Intent?}
 D -->|faq| F[FAQ agent]
 D -->|request| R[Request agent]
 D -->|other| O[Other handler]
 F --> E([END])
 R --> E
 O --> E
```
Day 06 intentionally handles each message independently, as in the faculty tutorial. Graph-level memory and human approval are Day 07 topics.

## Day 07 preparation
Staff approval is proposed for appointment requests, cancellations, rescheduling and fee changes. Day 06 does not save or approve requests.
