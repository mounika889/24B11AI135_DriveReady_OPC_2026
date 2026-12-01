# MediFlow AI — Day 05

**Smarter Operations. Better Care.** | Drive Ready OPC 2026

## Memory and RAG

Gemini 3.1 Flash Lite, LangChain, LangGraph thread memory, MiniLM embeddings, ChromaDB (20 facts), PDF extraction and FAISS retrieval. The notebook contains the executed demonstrations and corrected regression.

| Evaluation | Passed | Rate |
|---|---:|---:|
| Original | 11/18 | 61.1% |
| Corrected | 16/18 | 88.9% |

Target ≥80% achieved. Two remaining failures were keyword mismatches: zero consultations was rejected correctly, and real patient records were prohibited. One transient GoogleAPIError recovered on retry. Automated score retained unchanged.

## Run

Open the notebook in Colab and set GOOGLE_API_KEY in Secrets. Install dependencies, restart the runtime if needed after OpenTelemetry upgrades, then run setup cells in order. Google Sheets writes are disabled by default. The notebook generates hospital_knowledge.pdf from the fictional facts. For a local read-only CLI, install requirements and set GOOGLE_API_KEY in the environment, then run `python task.py`. CLI is adapted from notebook code and has not been independently live-tested; it uses fresh threads per question.

## Safety

Fictional administrative prototype only. No real patient data, prescriptions, diagnosis, live booking confirmation or live schedules. Keyword evaluation is a proxy, not a clinical safety assessment.
