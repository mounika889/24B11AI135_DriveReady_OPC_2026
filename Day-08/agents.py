import logging
from uuid import uuid4
from langgraph.types import interrupt
from langchain.agents import create_agent
from pydantic import BaseModel
from typing import Literal
from tools import model, FEES, get_price, reception_hours, search_faq, extract, save_request
from models import Appointment
log=logging.getLogger('team')
class Intent(BaseModel):
    kind: Literal['request','question']

def support(state):
    msg=state['message']
    intent=model().with_structured_output(Intent).invoke('Classify explicit appointment booking requests as request; availability questions and everything else as question. Message: '+msg)
    update={'done':state.get('done',[])+['support']}
    if intent.kind=='request':
        try:
            a=Appointment.model_validate(extract(msg))
            if a.date.strip().lower() in ('','unknown','none','n/a'): raise ValueError('Missing date')
        except (ValueError,TypeError):
            return {**update,'reply':'Provide fictional Demo name, supported department, quantity 1–10, date and explicit consent.'}
        draft={**a.model_dump(),'request_id':str(uuid4()),'total':FEES[a.department]*a.qty,'status':'PENDING_APPROVAL'}
        log.info('support: validated draft; total=%s',draft['total'])
        return {**update,'draft':draft,'reply':f"Estimate INR {draft['total']}; administrator approval required."}
    agent=create_agent(model(),tools=[get_price,reception_hours,search_faq],system_prompt='MediFlow fictional administrative support. Use tools for fees, hours and policies. Never diagnose, prescribe, confirm appointments or invent availability. Unknown facts: contact reception. No real patient data. Emergencies: local emergency services.')
    r=agent.invoke({'messages':[{'role':'user','content':msg}]}, {'recursion_limit':12})
    return {**update,'reply':r['messages'][-1].text}

def marketing(state):
    if state.get('role')!='owner': return {'reply':'Staff only.','done':['marketing']}
    post=model().invoke([('system','Draft a short fictional hospital awareness or administrative announcement, under 40 words. No invented offers, prices, clinical claims or guarantees. Never publish.'),('human',state['message'])]).text
    log.info('marketing: draft created')
    return {'post':post,'reply':'Draft for staff review: '+post,'done':state.get('done',[])+['marketing']}

def approval(state):
    decision=interrupt({'question':'Staff: approve fictional request?','draft':state['draft']})
    approved=str(decision).strip().lower()=='yes'
    log.info('approval: %s',approved)
    return {'approved':approved}

def operations(state,saver=save_request):
    if state.get('approved') is not True: raise PermissionError('Approval required')
    draft={**state['draft'],'status':'APPROVED_REQUEST'}
    saver(draft)
    slip=f"DEMO CONSULTATION ESTIMATE | {draft['department']} x {draft['qty']} | INR {draft['total']} | Requested date: {draft['date']}"
    log.info('operations: saved approved request; total=%s',draft['total'])
    return {'estimate':slip,'reply':slip+'\nNot a confirmed appointment or payment receipt.','done':state.get('done',[])+['operations']}

def decline(state):
    log.info('decline: nothing saved')
    return {'reply':'Request declined. Nothing saved.','done':state.get('done',[])+['decline']}
