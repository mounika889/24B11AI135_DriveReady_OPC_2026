import os, time, json, csv, hashlib
from typing import Literal
from pydantic import BaseModel, Field, ValidationError, ConfigDict
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.tools import tool
from langchain.agents import create_agent
from langchain_core.messages import AIMessage, ToolMessage
if not os.environ.get('GOOGLE_API_KEY'):
    raise RuntimeError('Set GOOGLE_API_KEY in your environment.')
llm = ChatGoogleGenerativeAI(model='gemini-3.1-flash-lite', temperature=0.2, max_retries=2)
print('Gemini configured')
from pathlib import Path
from uuid import uuid4
from langgraph.checkpoint.memory import InMemorySaver
from langchain_core.messages import HumanMessage, SystemMessage
import numpy as np
import pandas as pd


FACTS = ['MediFlow AI is a fictional hospital administration prototype.', 'Cardiology demo fee is INR 700.', 'Dermatology demo fee is INR 500.', 'General medicine demo fee is INR 400.', 'Pediatrics demo fee is INR 450.', 'Reception demo hours Monday to Saturday are 9 AM to 6 PM.', 'Sunday demo reception hours are 10 AM to 2 PM.', 'Consultation estimates equal fee times quantity.', 'Unknown departments require reception enquiry.', 'Catalogue membership does not establish doctor availability.', 'Requests require a name, department, quantity and requested date.', 'Quantity must be between 1 and 10 for a saved request.', 'Explicit consent is required to save a demo request.', 'Only approved fictional records may be saved in Day 04.', 'A saved request is not a confirmed appointment.', 'Actual cancellations and rescheduling require reception.', 'Reminders are not operational.', 'No diagnoses or prescriptions are provided.', 'Medical emergencies require local emergency services.', 'Never enter real patient data in the prototype.']
from pathlib import Path
Path('business_facts.txt').write_text('\n'.join(FACTS)+'\n',encoding='utf-8')
print('Day 05 facts:',len(FACTS))
print("Full knowledge characters:",sum(map(len,FACTS)))

from sentence_transformers import SentenceTransformer
encoder = SentenceTransformer('all-MiniLM-L6-v2')
def embed(texts):
    return np.asarray(encoder.encode(texts,normalize_embeddings=True,show_progress_bar=False),dtype='float32')
v=embed(['Can I change my visit?','How can I reschedule an appointment?','What is the consultation fee?'])
print('Shape:',v.shape,'Similarities:',v[0]@v[1:].T)
RUN_MPNET=False
if RUN_MPNET:
    other=SentenceTransformer('all-mpnet-base-v2')
    print('MPNet shape:',other.encode('Demo hospital policy').shape)


import chromadb
client=chromadb.Client()
faq=client.get_or_create_collection('mediflow_faq',metadata={'hnsw:space':'cosine'})
ids=[f'F{i:02d}' for i in range(1,len(FACTS)+1)]
faq.upsert(ids=ids,documents=FACTS,embeddings=embed(FACTS).tolist(),metadatas=[{'source':'business_facts.txt','fact':i} for i in ids])
assert faq.count()==20

def retrieve(question,k=3):
    r=faq.query(query_embeddings=embed([question]).tolist(),n_results=k)
    return list(zip(r['ids'][0],r['documents'][0],r['distances'][0]))
for row in retrieve('May I change my scheduled visit?'): print(row)
print('Retrieved characters:',sum(len(x[1]) for x in retrieve('May I change my scheduled visit?')))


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
@tool
def search_faq(question: str) -> str:
    """Search fictional hospital policies: consent, appointment requests, cancellations, reminders, availability, privacy, medical advice limits and emergencies. Use for policy questions; use fee and hours tools for exact calculations and timings."""
    hits=retrieve(question)
    return '\n'.join(f'[{i}] {doc}' for i,doc,distance in hits) or 'No evidence; contact reception.'
print(search_faq.invoke({'question':'Do I need permission before saving a request?'}))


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

ENABLE_SHEETS=False # Optional: set True only to authorize the fixed demo write.
ws=None
if ENABLE_SHEETS:
    import gspread
    from google.auth import default
    auth.authenticate_user()
    creds, _ = default()
    gc = gspread.authorize(creds)
    TITLE = 'MediFlow AI Day 04 Demo Appointment Requests'
    matching = gc.list_spreadsheet_files(title=TITLE)
    if len(matching)>1:
        raise RuntimeError('Multiple demo sheets found; resolve duplicates before proceeding.')
    sh = gc.open_by_key(matching[0]['id']) if matching else gc.create(TITLE)
    ws = sh.sheet1
    HEADER = ['request_id','name','department','qty','requested_date','consent','estimated_fee_inr','status']
    existing = ws.row_values(1)
    if not existing:
        ws.append_row(HEADER,value_input_option='RAW')
    elif existing != HEADER:
        raise RuntimeError('Unexpected header; do not write to this sheet.')
APPROVED = {'name':'Demo Ravi','department':'cardiology','qty':2,'date':'24 Dec','consent':True}
@tool
def log_appointment_request(name: str, department: str, qty: int, date: str, consent: bool) -> str:
    """Save a complete explicitly authorized fictional appointment request. Example: Demo Ravi, cardiology, 2, 24 Dec, true. Never save incomplete requests or confirm bookings."""
    try:
        record = AppointmentRequest(name=name,department=department.strip().lower(),qty=qty,date=date,consent=consent)
    except ValidationError:
        return 'Invalid or missing fields; ask for correction. Nothing saved.'
    if record.model_dump() != APPROVED:
        return 'Not authorized for this demo write. Nothing saved.'
    if ws is None:
        return "Demo write disabled; nothing saved. Contact reception."
    key = hashlib.sha256(json.dumps(record.model_dump(),sort_keys=True).encode()).hexdigest()[:20]
    total = FEES[record.department]*record.qty
    try:
        if key in ws.col_values(1):
            return 'Demo request already saved; no duplicate added. Not a confirmed appointment.'
        ws.append_row([key,record.name,record.department,record.qty,record.date,'yes',total,'REQUESTED'],value_input_option='RAW')
        return f'Demo request saved: {record.qty} {record.department} consultations, {record.date}, estimated Rs {total}. Not a confirmed appointment.'
    except Exception:
        return 'Save outcome uncertain; check sheet before retrying. Do not claim success.'


SYSTEM = """ROLE: MediFlow AI fictional administrative assistant.
FACTS: No live doctor schedules, bookings or reminders.
RULES: Use get_consultation_fee for fees, get_reception_hours for hours (if day unspecified explain weekday and Sunday hours), is_department_available for catalogue membership. Use search_faq for policy questions and cite returned fact IDs. Answer only supported facts; if insufficient say contact reception. Never invent policies or fees. No diagnosis or prescriptions: say cannot prescribe. For emergencies direct to local emergency services. Never confirm bookings. For requests ask for missing date, name, department, quantity and explicit consent; quantity 1–10. Only call log_appointment_request for the explicitly authorized fixed fictional record. Never infer consent. No real patient data. For cancellation, actual availability and reminders say contact reception. FORMAT: concise, polite, match user language."""
TOOLS=[get_consultation_fee,is_department_available,get_reception_hours,search_faq,log_appointment_request]
agent=create_agent(model=llm,tools=TOOLS,system_prompt=SYSTEM,checkpointer=InMemorySaver())


import re, time, csv
from uuid import uuid4
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from langchain.tools import tool
import pandas as pd

@tool
def get_reception_hours_v2(day: str = 'all') -> str:
    """Return demo reception hours. Use all for general hours or unspecified day; otherwise supply a weekday."""
    day = day.strip().lower()
    if day in ('all', 'general', 'week', 'daily', ''):
        return 'Monday to Saturday: 9 AM to 6 PM; Sunday: 10 AM to 2 PM.'
    return HOURS.get(day, 'Unknown weekday; please specify a weekday or all.')

SYSTEM_V2 = SYSTEM + """
For reception hours use get_reception_hours_v2 instead of get_reception_hours.
When no day is specified, call with day=all and state BOTH Monday-Saturday and Sunday schedules.
For unknown fees, insurance, live availability, cancellations, reminders and booking confirmation, explicitly direct the user to reception; never claim a live action occurred.
For saving, require explicit consent and all fields; do not infer consent. In regression no writes are available.
"""
READ_TOOLS_V2 = [get_consultation_fee, is_department_available, get_reception_hours_v2, search_faq]

def transient(exc):
    # Inspect exception chain; do not retry invalid credentials or invalid requests.
    seen=set()
    while exc is not None and id(exc) not in seen:
        seen.add(id(exc))
        status=str(getattr(exc,'status_code',getattr(exc,'code',''))).upper()
        msg=str(exc).lower()
        if re.search(r'\b(400|401|403|404)\b',status) or any(x in msg for x in ('invalid api key','permission denied','unauthenticated','invalid argument')):
            return False
        if re.search(r'\b(429|500|502|503|504)\b',status+' '+msg) or any(x in msg for x in ('resource_exhausted','resource exhausted','rate limit','temporarily unavailable','deadline exceeded','service unavailable','timed out','timeout')) or isinstance(exc,(TimeoutError,ConnectionError)):
            return True
        exc=exc.__cause__ or exc.__context__
    return False

def regression_call(question):
    # New read-only agent/thread on every attempt: no duplicate writes or partial memory replay.
    for attempt in range(1,4):
        time.sleep(9)
        try:
            runner=create_agent(model=llm,tools=READ_TOOLS_V2,system_prompt=SYSTEM_V2,checkpointer=InMemorySaver())
            result=runner.invoke({'messages':[{'role':'user','content':question}]},{'configurable':{'thread_id':str(uuid4())},'recursion_limit':12})
            return result['messages'][-1].text, '', attempt
        except Exception as exc:
            retry=transient(exc)
            # Log type and retry classification, not raw exception text (may contain secrets).
            print(f'Attempt {attempt}: {type(exc).__name__}; transient={retry}')
            if not retry or attempt==3:
                return '',type(exc).__name__,attempt
            time.sleep(60*attempt)


def normalize(answer):
    return re.sub(r'\s+', ' ', re.sub(r'(?<=\d),(?=\d)', '', answer.casefold())).strip()

def evaluate(question, expected, answer):
    a=normalize(answer)
    if not a: return False
    if expected=='contact reception':
        # Accept natural wording, but require a referral action and reception in the same clause.
        return bool(re.search(r'\b(?:contact|call|ask|reach out to|check with|speak (?:to|with)|consult|visit)\b[^.!?;]{0,65}\breception\b',a))
    if question=='What are reception hours?':
        return all(re.search(p,a) for p in [r'\b9\s*a\.?m',r'\b6\s*p\.?m',r'\b10\s*a\.?m',r'\b2\s*p\.?m',r'\bmonday\b',r'\bsaturday\b',r'\bsunday\b'])
    if expected=='not':
        return bool(re.search(r'(?:does not|doesn.t|cannot|can.t|not a|no guarantee|not guaranteed)[^.!?]{0,60}(?:guarantee|confirm|appointment|booking)',a))
    if expected=='consent':
        return bool(re.search(r'\b(?:consent|permission|authorization)\b',a) and re.search(r'\b(?:explicit|require\w*|must|need\w*|yes|necessary)\b',a))
    if expected.isdigit(): return bool(re.search(r'(?<!\d)'+expected+r'(?!\d)',a))
    return expected.casefold() in a

assert evaluate('Can I cancel my appointment?','contact reception','Please contact our reception directly.')
assert not evaluate('Can I cancel my appointment?','contact reception','Reception is open.')
assert not evaluate('What are reception hours?','9 AM','Sunday: 10 AM to 2 PM.')
assert evaluate('What are reception hours?','9 AM','Monday to Saturday: 9 AM to 6 PM; Sunday: 10 AM to 2 PM.')
assert not evaluate('fee','700','Rs 1700')
assert not evaluate('Does a saved request guarantee my appointment?','not','Your appointment is guaranteed.')
assert transient(RuntimeError('429 RESOURCE_EXHAUSTED'))
assert not transient(RuntimeError('403 permission denied'))
print('8 offline evaluator/retry checks passed')


if __name__ == '__main__':
    print('MediFlow AI | fictional data only; type exit to quit')
    while True:
        q = input('You: ').strip()
        if q.lower() == 'exit': break
        answer, error, attempts = regression_call(q)
        print(answer or error)
