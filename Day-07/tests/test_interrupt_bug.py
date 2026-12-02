from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command
from typing_extensions import TypedDict
class State(TypedDict):
    message:str

def test_duplicate(tmp_path):
    path=tmp_path/'unsafe_demo.csv'
    def unsafe(state):
        with path.open('a') as f: f.write('fictional request\n')
        interrupt('Approve?'); return {}
    b=StateGraph(State); b.add_node('unsafe',unsafe); b.add_edge(START,'unsafe'); b.add_edge('unsafe',END)
    g=b.compile(checkpointer=InMemorySaver()); c={'configurable':{'thread_id':'bug-demo'}}
    g.invoke({'message':'demo'},c); assert len(path.read_text().splitlines())==1
    g.invoke(Command(resume='yes'),c); assert len(path.read_text().splitlines())==2
    print('Unsafe experiment: 2 rows. Node restarts on resume. Fixed graph saves only after approval.')
