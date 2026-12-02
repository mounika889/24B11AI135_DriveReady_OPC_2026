from uuid import uuid4
import pytest
from langgraph.types import Command
from team import build_graph
from agents import operations
from tools import save_request

def router(s):
    if 'approved' in s or 'marketing' in s['done']: return {'next':'FINISH'}
    if 'support' in s['done']: return {'next':'approval' if s.get('draft') else 'FINISH'}
    return {'next':'marketing' if s['role']=='owner' else 'support'}

def support(s):
    update={'done':['support'],'reply':'INR 700'}
    if s['message']=='book': update['draft']={'request_id':'demo-id','name':'Demo Ravi','department':'cardiology','qty':2,'date':'2026-12-24','consent':True,'total':1400,'status':'PENDING_APPROVAL'}
    return update

@pytest.mark.parametrize('decision,expected',[('yes',1),('no',0)])
def test_approval(tmp_path,decision,expected):
    path=tmp_path/'appointments.csv'
    g=build_graph(router,support,operations_worker=lambda s:operations(s,lambda d:save_request(d,path)))
    c={'configurable':{'thread_id':str(uuid4())},'recursion_limit':15}
    r=g.invoke({'message':'book','role':'customer','done':[]},c)
    assert r['__interrupt__'][0].value['draft']['status']=='PENDING_APPROVAL'
    assert not path.exists()
    r=g.invoke(Command(resume=decision),c)
    assert (len(path.read_text().splitlines())-1 if path.exists() else 0)==expected
    if expected: assert 'APPROVED_REQUEST' in path.read_text() and '1400' in r['estimate']

def test_faq():
    g=build_graph(router,support)
    r=g.invoke({'message':'fee','role':'customer','done':[]},{'configurable':{'thread_id':'faq'}})
    assert r['reply']=='INR 700' and not r.get('__interrupt__')

def test_marketing():
    g=build_graph(router,support,lambda s:{'done':['marketing'],'post':'Draft','reply':'Draft'})
    r=g.invoke({'message':'post','role':'owner','done':[]},{'configurable':{'thread_id':'owner'}})
    assert r['post']=='Draft'

def test_guard():
    with pytest.raises(PermissionError): operations({'approved':False})
