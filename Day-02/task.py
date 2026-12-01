"""MediFlow AI Day 02 standalone administrative chatbot."""
import os
import json
import time
from functools import wraps
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

CATALOGUE = {
    "general medicine": {"doctor": "Dr Demo A", "fee": 400},
    "cardiology": {"doctor": "Dr Demo B", "fee": 700},
    "dermatology": {"doctor": "Dr Demo C", "fee": 500},
    "pediatrics": {"doctor": "Dr Demo D", "fee": 450},
}
SYSTEM = "\n".join([
    "ROLE: MediFlow AI fictional hospital administrative assistant.",
    "FACTS: Demo catalogue in INR: " + json.dumps(CATALOGUE) + ". Demo reception hours 9 AM–5 PM.",
    "RULES: No live availability or booking system. Never claim a doctor is available or confirm bookings. Never invent fees. No diagnosis or prescriptions. Direct emergencies to local emergency services. Use fictional data only.",
    "FORMAT: Friendly, under 50 words, match the user's language."
])
def log_call(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            print("[log]", func.__name__, round(time.perf_counter()-start, 3), "seconds")
    return wrapper

@log_call
def get_fee(department: str, qty: int = 1) -> int:
    """Calculate a fictional consultation total in INR."""
    if type(qty) is not int or qty < 1:
        raise ValueError("Quantity must be a positive integer")
    return CATALOGUE[department.strip().lower()]["fee"] * qty

def ask(llm, messages):
    for attempt in range(3):
        time.sleep(5)
        try:
            response = llm.invoke(messages)
            text = response.text
            return text() if callable(text) else text
        except Exception as exc:
            if attempt == 2 or not any(s in str(exc) for s in ("429", "RESOURCE_EXHAUSTED")):
                raise
            print("Rate limit reached; retrying in 60 seconds.")
            time.sleep(60)

def classify(llm, text: str, few_shot: bool = True) -> str:
    messages = [SystemMessage(content="Return exactly one label: appointment, question, complaint.")]
    if few_shot:
        for q,a in [("Book cardiology","appointment"),("What are reception hours?","question"),("I waited too long","complaint")]:
            messages.extend([HumanMessage(content=q), AIMessage(content=a)])
    return ask(llm, messages+[HumanMessage(content=text)]).strip().lower()

def extract_request(llm, text: str) -> dict:
    prompt = "Extract fictional appointment details as JSON only: name, department, qty, date, preferred_time, follow_up. Unknown values null; qty positive integer; follow_up boolean. Never confirm bookings."
    raw = ask(llm,[SystemMessage(content=prompt),HumanMessage(content=text)]).strip()
    if raw.startswith("```") and raw.endswith("```"):
        raw = "\n".join(raw.splitlines()[1:-1])
    data = json.loads(raw)
    if not isinstance(data,dict) or set(data) != {"name","department","qty","date","preferred_time","follow_up"}:
        raise ValueError("Unexpected fields")
    for key in ("name","department","date","preferred_time"):
        if data[key] is not None and not isinstance(data[key],str):
            raise ValueError("Invalid text field")
    if data["qty"] is not None and (type(data["qty"]) is not int or data["qty"] < 1):
        raise ValueError("Invalid quantity")
    if data["follow_up"] is not None and type(data["follow_up"]) is not bool:
        raise ValueError("Invalid follow-up flag")
    return data

def main():
    if not os.getenv("GOOGLE_API_KEY"):
        raise SystemExit("Set GOOGLE_API_KEY first.")
    llm = ChatGoogleGenerativeAI(model="gemini-3.1-flash-lite",temperature=0.3,max_retries=2)
    history = []
    print("MediFlow AI | Fictional data only. Type reset or exit.")
    while True:
        try:
            text = input("Patient: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if text.lower() in ("exit","quit","bye"):
            break
        if text.lower() == "reset":
            history.clear()
            print("History cleared.")
            continue
        if not text:
            continue
        user = HumanMessage(content=text)
        try:
            answer = ask(llm,[SystemMessage(content=SYSTEM)]+(history+[user])[-8:])
            history.extend([user,AIMessage(content=answer)])
            history = history[-8:]
            print("MediFlow AI:",answer)
        except Exception as exc:
            print("Request failed ("+type(exc).__name__+"). Please retry or contact reception.")

if __name__ == "__main__":
    main()
