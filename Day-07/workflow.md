# Workflow
Patient Support extracts and validates a fictional appointment draft. Operations records only staff-approved drafts.
```mermaid
flowchart TD
 A[Customer message] --> B[Patient Support]
 B --> C{Valid draft?}
 C -->|No| D[Reject]
 C -->|Yes| E[Staff approval interrupt]
 E -->|Yes| F[Operations saves request]
 E -->|No| G[Decline without save]
```
Day 8 roles: Marketing introduces fictional services; Patient Support handles enquiries and drafts; Operations records approved requests.
