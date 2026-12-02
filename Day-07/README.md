# MediFlow AI — Day 07
Smarter Operations. Better Care.

VS Code, hand-offs, checkpoints and human approval. Fictional records only. The local operator plays the staff role; this CLI is not an authenticated production system. Checkpoints are in memory and do not survive process restart. CSV storage is intended for one local process.

## Windows PowerShell setup
```powershell
py -3.12 -m venv .venv
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```
Open .env locally and fill GOOGLE_API_KEY with your existing Gemini key. Never commit it.
```powershell
.\.venv\Scripts\python.exe -m pytest -q -s
.\.venv\Scripts\python.exe app.py
```
Use the messages in tests/test.csv. Approve the first and decline the second. Inspect data/appointments.csv. The first should add one row, the second none. Invalid requests should not prompt for approval. Automated tests use mock extraction and temporary files; live Gemini tests are separate.

The intentional bug test writes before interrupt in a temporary file. LangGraph restarts the interrupted node on resume, so the write runs twice. The fixed graph puts saving in Operations after approval and checks request IDs for repeat writes.

## Verified local results — 2 December 2026
Python 3.12.2, Gemini 3.1 Flash Lite, Windows PowerShell.
- Final automated suite: **8/8 passed (100%) in 0.93 seconds**.
- Approval: one row; rejection: zero rows; five invalid draft cases passed.
- Unsafe interrupt experiment: two rows, demonstrating node restart.
- Live approval: fictional Demo Ravi, cardiology, quantity 2, INR 1400.
- Live rejection: no record saved.
- Final live correction: fictional Demo Anu, pediatrics, quantity 1, INR 450; draft PENDING_APPROVAL, saved APPROVED_REQUEST.
- Final local CSV: two distinct approved records, no rejected record.
- Dates are preserved as text; this is not a production scheduling or medical system.

Before pushing, check git status and git check-ignore .env. Never upload actual credentials, runtime data or .venv. No diagnoses, prescriptions or real appointment confirmations.
