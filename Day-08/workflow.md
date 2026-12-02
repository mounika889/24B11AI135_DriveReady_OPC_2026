# Workflow
```mermaid
flowchart TD
 START --> Supervisor
 Supervisor --> Support
 Supervisor --> Marketing
 Support --> Supervisor
 Marketing --> Supervisor
 Supervisor --> Approval
 Approval -->|yes| Operations
 Approval -->|no| Decline
 Operations --> Supervisor
 Decline --> Supervisor
 Supervisor --> FINISH
```
Supervisor uses completion rules before model routing. Approval interrupts before any write. Recursion limit 15; isolated unsafe test uses 6.
