"""MediFlow AI — Day 01 administrative chatbot prototype."""
import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

SYSTEM_PROMPT = """You are MediFlow AI. Tagline: Smarter Operations. Better Care.
Assist with hospital administrative enquiries and appointment guidance.
Be polite and respond in the user's language. Do not diagnose or prescribe.
Never invent schedules, fees, hospital details or booking confirmations.
Direct medical emergencies to local emergency services. Protect privacy.
You are a prototype without live hospital records or booking systems.
Reminders and booking integrations are planned, not operational.
Use fictional data only."""


def main():
    if not os.getenv('GOOGLE_API_KEY'):
        raise SystemExit('Set GOOGLE_API_KEY in your environment first.')
    llm = ChatGoogleGenerativeAI(model='gemini-3.1-flash-lite', temperature=0.3, max_retries=2)
    history = [SystemMessage(content=SYSTEM_PROMPT)]
    print('MediFlow AI | Smarter Operations. Better Care.')
    print('Use fictional data only. Type reset or exit.')
    while True:
        try:
            query = input('\nPatient: ').strip()
        except (EOFError, KeyboardInterrupt):
            break
        if query.lower() == 'exit':
            break
        if query.lower() == 'reset':
            history = [SystemMessage(content=SYSTEM_PROMPT)]
            print('Conversation cleared.')
            continue
        if not query:
            continue
        message = HumanMessage(content=query)
        try:
            response = llm.invoke(history + [message])
            answer = response.text
            if callable(answer):
                answer = answer()
            history.extend([message, response])
            print('MediFlow AI:', answer)
        except Exception as exc:
            print(f'Request failed ({type(exc).__name__}). Please try again.')


if __name__ == '__main__':
    main()
