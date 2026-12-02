import logging
import pytest
from langgraph.errors import GraphRecursionError
from team import build_graph

def test_recursion(caplog):
    # Deliberately remove completion rules and simulate a repeating model decision.
    def unsafe(s):
        logging.getLogger('team').info('unsafe supervisor -> support')
        return {'next':'support'}
    def worker(s):
        return {'done':s['done']+['support'],'reply':'Demo request draft (no writes)'}
    g=build_graph(unsafe,worker)
    with caplog.at_level(logging.INFO), pytest.raises(GraphRecursionError):
        g.invoke({'message':'Book Demo Ravi cardiology','role':'customer','done':[]},{'configurable':{'thread_id':'unsafe'},'recursion_limit':6})
    print(caplog.text)
    print('Recursion limit stopped repeated routing; no records saved.')
