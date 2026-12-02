import logging
from uuid import uuid4
from langgraph.types import Command
from langgraph.errors import GraphRecursionError
from team import graph
from tools import ROOT

def main():
    logging.basicConfig(level=logging.INFO,format='%(asctime)s %(name)s %(message)s',handlers=[logging.FileHandler(ROOT/'team.log',encoding='utf-8'),logging.StreamHandler()])
    print('MediFlow AI | Fictional data only | Local staff-operated demo')
    while True:
        msg=input('\nCustomer message or Owner: draft request (quit to exit): ').strip()
        if msg.lower()=='quit': break
        if not msg: continue
        config={'configurable':{'thread_id':str(uuid4())},'recursion_limit':15}
        try:
            result=graph.invoke({'message':msg,'role':'owner' if msg.lower().startswith('owner:') else 'customer','done':[]},config)
            if result.get('__interrupt__'):
                print(result['__interrupt__'][0].value)
                decision=input('Staff only — approve yes/no: ').strip().lower()
                while decision not in ('yes','no'): decision=input('Enter yes or no: ').strip().lower()
                result=graph.invoke(Command(resume=decision),config)
            print('Bot:',result.get('reply','No reply. Contact reception.'))
        except GraphRecursionError: print('Safety limit reached; contact reception.')
        except Exception as e: logging.getLogger('team').error('Request failed: %s',type(e).__name__); print('Request failed:',type(e).__name__)
if __name__=='__main__': main()
