# MediFlow AI — Day 03
> Smarter Operations. Better Care.

Drive Ready OPC 2026 | Your first agent: what an agent is, and LangChain.

## Learning outcomes
Chatbot vs agent, four parts, ReAct loop, three AI levels, choosing simple solutions, LangChain models/templates/chains, CSV evaluation. The agent has no tools yet; two typed catalogue functions prepare for Day 04.

## Actual notebook results
| Experiment | Passed | API errors |
|---|---:|---:|
| Baseline | 4/10 | 0 |
| Improved | 10/10 | 0 |
| Temperature 1.0 run 1 | 10/10 | 0 |
| Temperature 1.0 run 2 | 10/10 | 0 |

Improvement: 60 percentage points. Keyword checks are not semantic or production validation. Temporary rate limits recovered. Four offline function checks passed.

## Run
Python 3.10+; install `python -m pip install -r requirements.txt`, set GOOGLE_API_KEY securely, then `python task.py` for the agent or `python task.py --test` for all four evaluation runs. The executed Colab notebook preserves the original results. The standalone adaptation has not been live-tested separately.

## Limitations
Fictional fees and hours only. No actual availability, bookings, reminders, diagnoses or prescriptions. Use no real patient data. Tools are planned for Day 04.
