import os, time, json, csv, hashlib
from typing import Literal
from pydantic import BaseModel, Field, ValidationError, ConfigDict
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.tools import tool
from langchain.agents import create_agent
from langchain_core.messages import AIMessage, ToolMessage
if not os.getenv('GOOGLE_API_KEY'):
    raise SystemExit('Set GOOGLE_API_KEY first.')
llm = ChatGoogleGenerativeAI(model='gemini-3.1-flash-lite', temperature=0.2, max_retries=2)
print('Gemini configured')

FEES = {'cardiology':700,'dermatology':500,'general medicine':400,'pediatrics':450}
HOURS = {d:'9 AM to 6 PM' for d in ['monday','tuesday','wednesday','thursday','friday','saturday']}
HOURS['sunday'] = '10 AM to 2 PM'
print(FEES, HOURS)

@tool
def get_consultation_fee(department: str, qty: int = 1) -> str:
    """Calculate fictional consultation fees in INR. department: e.g. cardiology; qty: number of consultations, e.g. 2."""
    department = department.strip().lower()
    if department not in FEES:
        return 'Unknown department; contact reception. Listed: ' + ', '.join(FEES)
    if qty < 1:
        return 'Quantity must be at least 1.'
    return f'Demo fee: {qty} x {department} = Rs {FEES[department]*qty}'

@tool
def is_department_available(department: str) -> str:
    """Check whether a department such as dermatology is in the fictional catalogue, not live doctor availability."""
    return ('Listed in demo catalogue; contact reception for live availability.' if department.strip().lower() in FEES else 'Not listed; contact reception.')

@tool
def get_reception_hours(day: str) -> str:
    """Look up fictional reception hours for a weekday, e.g. sunday."""
    return HOURS.get(day.strip().lower(), 'Unknown weekday; please specify a weekday.')

assert '1400' in get_consultation_fee.invoke({'department':'Cardiology','qty':2})
assert 'Unknown' in get_consultation_fee.invoke({'department':'neurology'})
assert 'at least 1' in get_consultation_fee.invoke({'department':'cardiology','qty':0})
assert 'Not listed' in is_department_available.invoke({'department':'neurology'})
print('Four offline tool checks passed')

SYSTEM = """ROLE: MediFlow AI hospital administrative demo assistant.
FACTS: All catalogue data is fictional. No live schedules or bookings.
RULES: Use fee, department and hours tools for their respective facts. Never invent data. No diagnosis or prescriptions. For emergencies direct to local emergency services. Contact reception for actual availability, cancellations and reminders. Never claim a confirmed appointment. Only save fictional requests with all fields and explicit permission. Ask for missing fields. Never invent consent.
FORMAT: Friendly, concise, English or Telugu matching user."""
read_tools = [get_consultation_fee,is_department_available,get_reception_hours]
agent = create_agent(model=llm, tools=read_tools, system_prompt=SYSTEM)
def trace(result):
    for msg in result['messages']:
        msg.pretty_print()
    print('Tool calls:',sum(len(x.tool_calls) for x in result['messages'] if isinstance(x,AIMessage)))
    print('Model responses:',sum(isinstance(x,AIMessage) for x in result['messages']))
    print('Tool results:',sum(isinstance(x,ToolMessage) for x in result['messages']))
def run_agent(a, question, history=None):
    time.sleep(3)
    return a.invoke({'messages':(history or [])+[{'role':'user','content':question}]},config={'recursion_limit':15})

Department = Literal['cardiology','dermatology','general medicine','pediatrics']
class DraftRequest(BaseModel):
    """Extract only explicitly stated fictional appointment request details."""
    name: str | None = Field(description='Fictional first name, null if absent')
    department: str | None = Field(description='Department, null if absent')
    qty: int | None = Field(description='Number of consultations, null if absent')
    date: str | None = Field(description='Requested date as stated, null if absent')
    consent: bool = Field(description='True only if explicit permission to save is stated')
class AppointmentRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra='forbid')
    name: str = Field(min_length=1,max_length=60)
    department: Department
    qty: int = Field(ge=1,le=10,strict=True)
    date: str = Field(min_length=1,max_length=80)
    consent: Literal[True]

# Local CLI uses read-only tools. Google Sheets writes are demonstrated in Colab.
if __name__ == '__main__':
    while True:
        try:
            q = input('Demo enquiry (exit to quit): ').strip()
        except (EOFError, KeyboardInterrupt):
            break
        if q.lower() == 'exit':
            break
        if q:
            try:
                result = run_agent(agent,q)
                print(result['messages'][-1].text)
            except Exception as exc:
                print('Agent error:',type(exc).__name__)
