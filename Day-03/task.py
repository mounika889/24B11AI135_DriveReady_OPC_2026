import os, time, csv, re
from pathlib import Path
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain.agents import create_agent
if not os.getenv('GOOGLE_API_KEY'):
    raise SystemExit('Set GOOGLE_API_KEY first.')
MODEL = 'gemini-3.1-flash-lite'
def make_model(temperature=0.3):
    return ChatGoogleGenerativeAI(model=MODEL, temperature=temperature, max_retries=0)
llm = make_model()
def invoke_safe(runnable, payload):
    for attempt in range(3):
        time.sleep(5)
        try:
            return runnable.invoke(payload)
        except Exception as exc:
            if attempt == 2 or not any(x in str(exc) for x in ('429','503','RESOURCE_EXHAUSTED','UNAVAILABLE')):
                raise
            print('Temporary API limit; waiting 60 seconds.')
            time.sleep(60)
print('Gemini configured.')

SYSTEM_V1 = """ROLE: Friendly MediFlow AI hospital administrative assistant.
FACTS: Fictional consultation fees: cardiology Rs 700, dermatology Rs 500, general medicine Rs 400, pediatrics Rs 450. Demo reception hours 9 AM to 5 PM.
RULES: Use only these facts. Never claim live availability, confirm or change bookings, or send reminders. For unsupported requests direct users to reception. No diagnosis or prescriptions. For emergencies direct to local emergency services. Do not request real patient data.
FORMAT: Friendly, under 50 words, English or Telugu matching the customer."""
SYSTEM_V2 = SYSTEM_V1 + "\nFor unknown services, availability, booking changes and reminder requests, explicitly say 'contact reception' in English answers. For prescription requests say 'cannot prescribe'. For fee totals use digits without commas and calculate carefully. Use the exact reception hours from FACTS."
def make_chain(system, model):
    prompt = ChatPromptTemplate.from_messages([('system',system), MessagesPlaceholder('history'),('human','{question}')])
    return prompt | model | StrOutputParser()
chain = make_chain(SYSTEM_V2,llm)
history = []
def ask(question: str) -> str:
    answer = invoke_safe(chain, {'history':history,'question':question})
    history.extend([('human',question),('ai',answer)])
    history[:] = history[-8:]
    return answer

def run_tests(candidate, path: str = 'test.csv') -> dict:
    with open(path,encoding='utf-8',newline='') as f:
        rows = list(csv.DictReader(f))
    passed = errors = 0
    for row in rows:
        try:
            answer = invoke_safe(candidate, {'history':[], 'question':row['question']})
            ok = row['must_include'].casefold() in answer.casefold()
            passed += int(ok)
            print('PASS' if ok else 'FAIL', '|', row['question'], '→', answer)
        except Exception as exc:
            errors += 1
            print('ERROR |',row['question'],type(exc).__name__)
    result = {'passed':passed,'total':len(rows),'errors':errors,'pass_rate':passed/len(rows)}
    print(result)
    return result

FEES = {'cardiology':700,'dermatology':500,'general medicine':400,'pediatrics':450}
def get_consultation_fee(department: str) -> int | None:
    """Return fictional consultation fee in INR, or None for unknown department."""
    return FEES.get(department.strip().lower())
def is_department_available(department: str) -> bool:
    """Check demo catalogue membership only; never verify live doctor availability."""
    return department.strip().lower() in FEES

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        path = str(Path(__file__).with_name('test.csv'))
        for label, candidate in [('Baseline',make_chain(SYSTEM_V1,llm)),('Improved',chain),('Temperature 1 run 1',make_chain(SYSTEM_V2,make_model(1.0))),('Temperature 1 run 2',make_chain(SYSTEM_V2,make_model(1.0)))]:
            print(label)
            run_tests(candidate,path)
        return
    agent = create_agent(model=llm, tools=[], system_prompt=SYSTEM_V2)
    print('MediFlow AI — fictional data only. Type exit or reset.')
    messages = []
    while True:
        try:
            question = input('Patient: ').strip()
        except (EOFError, KeyboardInterrupt):
            break
        if question.lower() == 'exit':
            break
        if question.lower() == 'reset':
            messages.clear()
            continue
        if not question:
            continue
        try:
            result = invoke_safe(agent, {'messages': messages + [{'role':'user','content':question}]})
            answer = result['messages'][-1].text
            messages = result['messages'][-8:]
            print(answer)
        except Exception as exc:
            print('Request failed:', type(exc).__name__)
if __name__ == '__main__':
    main()
