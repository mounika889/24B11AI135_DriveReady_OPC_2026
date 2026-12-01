# MediFlow AI — Day 01

> Smarter Operations. Better Care.

**Drive Ready OPC 2026 | Hospital Operations Co-Pilot**

## Objective
Build a foundational LLM-powered administrative assistant for clinics and small hospitals.

## Technology
Python, LangChain, Google Gemini (gemini-3.1-flash-lite), Google Colab.
Gemini is a temporary substitute because Groq registration was blocked.

## Learning exercises
- Basic LLM invocation and system prompts
- Patient enquiries and ten customer FAQs
- Temperature comparison (0.0, 0.3, 0.7, 1.0)
- Hallucination comparison with and without system instructions
- Temporary conversation history and reset
- English/Telugu token comparison and multilingual enquiries

The experiment notebook is pending upload; task.py provides a standalone interactive chatbot. Actual experiment results require verification from notebook outputs. Groq-specific exercises remain pending.

## Run locally
Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Set GOOGLE_API_KEY as an environment variable (never commit the key), then run:

```bash
python task.py
```

Type `reset` to clear conversation history or `exit` to quit.

## Safety and limitations
Use fictional data only. No diagnosis, prescriptions, verified availability, actual booking or reminder delivery. System prompts do not guarantee factual accuracy. Conversation history is temporary and not suitable for real patient records.

## Next steps
Structured prompts, validated outputs, authorized data sources and tool integration.
