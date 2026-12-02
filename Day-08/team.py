import logging
from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from tools import model
from agents import support, marketing, approval, operations, decline
log=logging.getLogger('team')
class TeamState(TypedDict,total=False):
    message: str # app writes; supervisor and workers read
    role: str # app writes; supervisor and marketing read
    reply: str # workers write sequentially; app reads
    draft: dict # support writes; approval and operations read
    approved: bool # approval writes; supervisor and operations read
    estimate: str # operations writes; app reads
    post: str # marketing writes; app reads
    done: list[str] # workers append; supervisor reads
    next: str # supervisor writes; routing edge reads
class Decision(BaseModel):
    next: Literal['support','marketing']
    reason: str

def supervisor(state):
    done=state.get('done',[])
    if 'approved' in state or 'marketing' in done: nxt,why='FINISH','handled'
    elif 'support' in done:
        nxt,why=('approval','validated draft') if state.get('draft') else ('FINISH','support answered')
    else:
        d=model().with_structured_output(Decision).invoke('Route owner announcement drafts to marketing; other requests to support. Role: '+state.get('role','customer')+' Message: '+state['message'])
        nxt=d.next if state.get('role')=='owner' else 'support'
        why='initial routing: '+nxt
    log.info('supervisor -> %s (%s)',nxt,why)
    return {'next':nxt}

def build_graph(router=supervisor,support_worker=support,marketing_worker=marketing,operations_worker=operations):
    b=StateGraph(TeamState)
    for name,fn in [('supervisor',router),('support',support_worker),('marketing',marketing_worker),('approval',approval),('operations',operations_worker),('decline',decline)]: b.add_node(name,fn)
    b.add_edge(START,'supervisor')
    b.add_conditional_edges('supervisor',lambda s:s['next'],{'support':'support','marketing':'marketing','approval':'approval','FINISH':END})
    b.add_conditional_edges('approval',lambda s:'operations' if s['approved'] else 'decline',{'operations':'operations','decline':'decline'})
    for name in ['support','marketing','operations','decline']: b.add_edge(name,'supervisor')
    return b.compile(checkpointer=InMemorySaver())
graph=build_graph()
