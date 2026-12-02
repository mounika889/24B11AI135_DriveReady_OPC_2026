from uuid import uuid4
from langgraph.types import Command
from graph import graph
import json

def main():
    print('MediFlow AI | Fictional data only | Local staff-operated demo')
    while True:
        msg=input('\nCustomer (quit to exit): ').strip()
        if msg.lower()=='quit': break
        if not msg: continue
        config={'configurable':{'thread_id':str(uuid4())}}
        try:
            result=graph.invoke({'message':msg},config)
            if result.get('__interrupt__'):
                print(json.dumps(result['__interrupt__'][0].value,indent=2))
                decision=input('Staff only — approve yes/no: ').strip().lower()
                while decision not in ('yes','no'): decision=input('Enter yes or no: ').strip().lower()
                result=graph.invoke(Command(resume=decision),config)
            print('Bot:',result['reply'])
        except Exception as e: print('Request could not be processed:',type(e).__name__)
if __name__=='__main__': main()
