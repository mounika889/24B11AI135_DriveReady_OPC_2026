from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt
from models import Appointment
from tools import extract, save_request, FEES
from uuid import uuid4

class State(TypedDict,total=False):
    message: str
    draft: dict
    approved: bool
    reply: str

def build_graph(extractor=extract, saver=save_request):
    def support(state):
        try:
            a=Appointment.model_validate(extractor(state['message']))
            if not a.date.strip() or a.date.lower().strip() in ('unknown','none','n/a'): raise ValueError('Missing date')
        except (ValueError, TypeError):
            return {'reply':'Invalid draft. Provide fictional Demo name, supported department, quantity 1–10, date and explicit consent.'}
        return {'draft':{**a.model_dump(),'request_id':str(uuid4()),'total':FEES[a.department]*a.qty,'status':'PENDING_APPROVAL'}}
    def approval(state):
        decision=interrupt({'question':'Staff: approve this fictional request?','draft':state['draft']})
        return {'approved':str(decision).strip().lower() in ('yes','y')}
    def operations(state):
        if state.get('approved') is not True: raise PermissionError('Approval required')
        draft = {**state['draft'], 'status': 'APPROVED_REQUEST'}
        saver(draft)
        return {'reply':'Approved demo request saved. This is not a confirmed appointment.'}
    def decline(state): return {'reply':'Request declined. Nothing saved.'}
    b=StateGraph(State)
    for name,fn in [('support',support),('approval',approval),('operations',operations),('decline',decline)]: b.add_node(name,fn)
    b.add_edge(START,'support')
    b.add_conditional_edges('support',lambda s:'approval' if s.get('draft') else 'invalid',{'approval':'approval','invalid':END})
    b.add_conditional_edges('approval',lambda s:'operations' if s['approved'] else 'decline',{'operations':'operations','decline':'decline'})
    b.add_edge('operations',END); b.add_edge('decline',END)
    return b.compile(checkpointer=InMemorySaver())
graph=build_graph()
