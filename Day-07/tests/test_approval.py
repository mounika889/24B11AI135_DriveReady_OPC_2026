import pytest
from graph import build_graph
from tools import save_request
from langgraph.types import Command
from uuid import uuid4
BASE=dict(name='Demo Ravi',department='cardiology',qty=2,date='24 Dec',consent=True)
def config(): return {'configurable':{'thread_id':str(uuid4())}}
@pytest.mark.parametrize('decision,count',[('yes',1),('no',0)])
def test_approval(tmp_path,decision,count):
    path=tmp_path/'records.csv'; g=build_graph(lambda _:BASE,lambda r:save_request(r,path)); c=config()
    r=g.invoke({'message':'fictional'},c); assert r['__interrupt__']; assert not path.exists()
    g.invoke(Command(resume=decision),c)
    assert (len(path.read_text().splitlines())-1 if path.exists() else 0)==count
@pytest.mark.parametrize('change',[{'department':'neurology'},{'qty':0},{'date':''},{'consent':False},{'name':'Ravi'}])
def test_invalid(change):
    g=build_graph(lambda _:{**BASE,**change},lambda _:pytest.fail('Unexpected save'))
    r=g.invoke({'message':'fictional'},config()); assert not r.get('__interrupt__'); assert 'Invalid' in r['reply']
