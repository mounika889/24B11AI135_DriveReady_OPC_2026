# MediFlow AI — Day 06

Workflows, planning and LangGraph. Fictional administrative prototype.

## Implementation
Gemini 3.1 Flash Lite, structured intent classifier, plain Python router, LangGraph conditional edges, focused FAQ and appointment draft agents, ChromaDB and MiniLM, explicit ToolNode loop.

## Results
Executed notebook: 8/8 intent routing tests (100%); all three branches exercised. This measures routing and nonempty replies, not comprehensive answer quality.

## Run
Open the notebook in Colab, enable the GOOGLE_API_KEY secret, and run all cells. For the optional standalone CLI, install requirements and set GOOGLE_API_KEY as an environment variable, then run `python task.py`. CLI adapted from notebook; not independently live-tested.

No real patient data, live availability, diagnoses, prescriptions or confirmed appointments. Requests are drafts only. Paper workflow drawing is a separate faculty requirement.
