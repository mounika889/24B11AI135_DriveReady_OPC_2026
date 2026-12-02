# MediFlow AI — Day 08
Smarter Operations. Better Care.

Fictional local staff-operated multi-agent demo, adapted from faculty Sweet Crumbs Day 8. Gemini replaces Groq; consultation estimates replace invoices. No confirmed appointments or actual medical advice. Owner prefix is not authentication. No real patient data.

## Windows PowerShell setup
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
Copy-Item .env.example .env
python -m pip install -r requirements.txt
python -m pip check
python app.py
```
Set GOOGLE_API_KEY in .env before running. Chroma downloads its default embedding model on first FAQ search. Internet required for Gemini and first embedding download.

## Faculty sign-off
Run the first four cases in tests/test.csv; approve yes for the first booking, no for the second. Inspect data/appointments.csv and team.log. Run `python -m pytest -v` and `python -m pytest -s -v tests/test_recursion.py`. The latter removes completion rules in an isolated graph with a deterministic repeating decision, limit 6, no writes. For the live model-only experiment, temporarily replace the supervisor in a separate copy with model-only routing and limit 6, use a no-op saver, and record actual results; restore rules afterward. The deterministic experiment does not predict the live model outcome.

Role cards, state contract and workflow are separate documents. Keep .env, team.log, local CSV, venv and Chroma out of GitHub. Tests use injected workers/router for offline graph checks, not live Gemini. Actual results pending local execution. Before Day 9 prepare Telegram and project Gmail with two-step verification.
