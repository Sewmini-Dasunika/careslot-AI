import os, sqlite3, json, re
from datetime import date, datetime, timedelta
from pathlib import Path
from contextlib import contextmanager
from urllib.request import Request, urlopen
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from typing import Literal

ROOT = Path(__file__).parent
DB = os.getenv("CARESLOT_DB", str(ROOT / "careslot.db"))
app = FastAPI(title="CareSlot AI", version="1.0")
STATUSES = ("Scheduled", "Completed", "Cancelled")

@contextmanager
def db():
    conn = sqlite3.connect(DB, timeout=5)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def init_db():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS doctors(id INTEGER PRIMARY KEY, name TEXT NOT NULL, specialty TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS patients(id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL DEFAULT '');
        CREATE TABLE IF NOT EXISTS appointments(id INTEGER PRIMARY KEY, patient_id INTEGER NOT NULL REFERENCES patients(id), doctor_id INTEGER NOT NULL REFERENCES doctors(id), day TEXT NOT NULL, time TEXT NOT NULL, reason TEXT NOT NULL DEFAULT '', status TEXT NOT NULL DEFAULT 'Scheduled' CHECK(status IN ('Scheduled','Completed','Cancelled')));
        CREATE UNIQUE INDEX IF NOT EXISTS doctor_slot ON appointments(doctor_id,day,time) WHERE status != 'Cancelled';
        CREATE UNIQUE INDEX IF NOT EXISTS patient_slot ON appointments(patient_id,day,time) WHERE status != 'Cancelled';
        """)
        if not c.execute("SELECT 1 FROM doctors LIMIT 1").fetchone():
            c.executemany("INSERT INTO doctors(name,specialty) VALUES (?,?)", [("Dr. Maya Silva","General Medicine"),("Dr. Arun Perera","Cardiology"),("Dr. Nisha Fernando","Dermatology")])
            c.executemany("INSERT INTO patients(name,email) VALUES (?,?)", [("Sarah Morgan","sarah@example.test"),("Daniel Lee","daniel@example.test"),("Amelia Rose","amelia@example.test"),("Noah James","noah@example.test")])
            today=date.today().isoformat()
            c.executemany("INSERT INTO appointments(patient_id,doctor_id,day,time,reason,status) VALUES (?,?,?,?,?,?)",[(1,1,today,"09:00","Routine check-up","Scheduled"),(2,2,today,"10:30","Consultation","Scheduled"),(3,3,today,"11:00","Follow-up","Completed")])
init_db()

class Patient(BaseModel):
    name: str = Field(min_length=2,max_length=100)
    email: str = Field(default="",max_length=150)

class Doctor(BaseModel):
    name: str = Field(min_length=2,max_length=100)
    specialty: str = Field(min_length=2,max_length=100)

class Appointment(BaseModel):
    patient_id: int
    doctor_id: int
    day: date
    time: str
    reason: str = Field(default="",max_length=300)
    status: Literal["Scheduled","Completed","Cancelled"]="Scheduled"

class AssistantRequest(BaseModel):
    prompt: str = Field(min_length=3,max_length=500)

def list_rows(table):
    with db() as c:
        return [dict(r) for r in c.execute(f"SELECT * FROM {table} ORDER BY id")]

@app.get("/api/patients")
def patients(): return list_rows("patients")

@app.post("/api/patients",status_code=201)
def add_patient(p:Patient):
    if len(p.name.strip())<2: raise HTTPException(422,"Enter a valid name.")
    with db() as c:
        id=c.execute("INSERT INTO patients(name,email) VALUES (?,?)",(p.name.strip(),p.email.strip())).lastrowid
    return {"id":id}

@app.get("/api/doctors")
def doctors(): return list_rows("doctors")

@app.post("/api/doctors",status_code=201)
def add_doctor(p:Doctor):
    if min(len(p.name.strip()),len(p.specialty.strip()))<2: raise HTTPException(422,"Enter valid details.")
    with db() as c:
        id=c.execute("INSERT INTO doctors(name,specialty) VALUES (?,?)",(p.name.strip(),p.specialty.strip())).lastrowid
    return {"id":id}

@app.get("/api/appointments")
def appointments():
    with db() as c:
        return [dict(r) for r in c.execute("""SELECT a.*, p.name patient, d.name doctor, d.specialty FROM appointments a JOIN patients p ON a.patient_id=p.id JOIN doctors d ON a.doctor_id=d.id ORDER BY day,time,id""")]

def clinic_slots():
    return [f"{h:02}:{m:02}" for h in range(9,17) for m in (0,30)]

def available_slots(doctor_id, day, patient_id=None, exclude_id=None):
    with db() as c:
        if not c.execute("SELECT 1 FROM doctors WHERE id=?",(doctor_id,)).fetchone(): raise HTTPException(404,"Doctor not found.")
        rows=c.execute("SELECT time FROM appointments WHERE day=? AND status!='Cancelled' AND (doctor_id=? OR patient_id=?) AND id!=?",(day,doctor_id,patient_id,exclude_id or -1))
        busy={r["time"] for r in rows}
        return [s for s in clinic_slots() if s not in busy and day>=date.today().isoformat()]

@app.get("/api/slots")
def slots(doctor_id:int, day:date, patient_id:int|None=None, exclude_id:int|None=None):
    return available_slots(doctor_id,day.isoformat(),patient_id,exclude_id)

def save_appointment(a,id=None):
    if a.time not in clinic_slots(): raise HTTPException(422,"Choose a 30-minute slot between 09:00 and 16:30.")
    if a.status=="Scheduled" and a.day<date.today(): raise HTTPException(422,"Cannot schedule an appointment in the past.")
    values=(a.patient_id,a.doctor_id,a.day.isoformat(),a.time,a.reason.strip(),a.status)
    try:
        with db() as c:
            if not c.execute("SELECT 1 FROM patients WHERE id=?",(a.patient_id,)).fetchone() or not c.execute("SELECT 1 FROM doctors WHERE id=?",(a.doctor_id,)).fetchone():
                raise HTTPException(404,"Patient or doctor not found.")
            if id is None:
                id=c.execute("INSERT INTO appointments(patient_id,doctor_id,day,time,reason,status) VALUES (?,?,?,?,?,?)",values).lastrowid
            else:
                count=c.execute("UPDATE appointments SET patient_id=?,doctor_id=?,day=?,time=?,reason=?,status=? WHERE id=?",(*values,id)).rowcount
                if not count: raise HTTPException(404,"Appointment not found.")
    except sqlite3.IntegrityError:
        raise HTTPException(409,"This doctor or patient already has an appointment at that time.")
    return {"id":id}

@app.post("/api/appointments",status_code=201)
def create_appointment(a:Appointment): return save_appointment(a)

@app.put("/api/appointments/{id}")
def update_appointment(id:int,a:Appointment): return save_appointment(a,id)

@app.patch("/api/appointments/{id}/cancel")
def cancel(id:int):
    with db() as c:
        if not c.execute("UPDATE appointments SET status='Cancelled' WHERE id=?",(id,)).rowcount:
            raise HTTPException(404,"Appointment not found.")
    return {"id":id}

def resolve_local(prompt, ps, ds):
    q=prompt.lower()
    def match(items):
        full=[x for x in items if x["name"].lower() in q]
        if len(full)==1: return full[0]["id"]
        partial=[x for x in items if any(re.search(r"\b"+re.escape(w)+r"\b",q) for w in x["name"].lower().split() if len(w)>2)]
        return partial[0]["id"] if len(partial)==1 else None
    today=date.today()
    day=None
    iso=re.search(r"\b\d{4}-\d{2}-\d{2}\b",q)
    if iso:
        try: day=date.fromisoformat(iso.group()).isoformat()
        except ValueError: pass
    elif "day after tomorrow" in q: day = (today + timedelta(days=2)).isoformat()
    elif "tomorrow" in q: day=(today+timedelta(days=1)).isoformat()
    elif "today" in q: day=today.isoformat()
    else:
        for i,w in enumerate(("monday","tuesday","wednesday","thursday","friday","saturday","sunday")):
            if w in q:
                delta=(i-today.weekday())%7
                day=(today+timedelta(days=delta or 7)).isoformat()
                break
    part="morning" if "morning" in q else "afternoon" if "afternoon" in q else None
    return {"patient_id":match(ps),"doctor_id":match(ds),"day":day,"part":part}

@app.post("/api/assistant")
def assistant(req:AssistantRequest):
    ps,ds=patients(),doctors()
    local=resolve_local(req.prompt,ps,ds)
    result=local
    mode="Local rule-based parser"
    warning=None
    key=os.getenv("OPENAI_API_KEY")
    if key:
        try:
            # Only use fictional data in this demo. Never send real patient data.
            instruction={"today":date.today().isoformat(),"patients":[{"id":p["id"],"name":p["name"]} for p in ps],"doctors":[{"id":d["id"],"name":d["name"]} for d in ds]}
            body={"model":os.getenv("OPENAI_MODEL","gpt-4o-mini"),"response_format":{"type":"json_object"},"messages":[{"role":"system","content":"Parse a fictional appointment booking request. Return JSON with patient_id, doctor_id, day (YYYY-MM-DD), part (morning/afternoon/null). Use null for missing or ambiguous values. Do not provide medical advice. Do not invent IDs. Roster: "+json.dumps(instruction)},{"role":"user","content":req.prompt}]}
            r=Request("https://api.openai.com/v1/chat/completions",data=json.dumps(body).encode(),headers={"Content-Type":"application/json","Authorization":"Bearer "+key})
            with urlopen(r,timeout=15) as response: parsed=json.loads(json.load(response)["choices"][0]["message"]["content"])
            if not isinstance(parsed,dict): raise ValueError("Invalid model response")
            for field,items in [("patient_id",ps),("doctor_id",ds)]:
                value=parsed.get(field)
                if type(value) is not int or value not in [x["id"] for x in items]: parsed[field]=None
            if parsed.get("day"):
                parsed["day"]=date.fromisoformat(parsed["day"]).isoformat()
            if parsed.get("part") not in ("morning","afternoon",None): parsed["part"]=None
            result={k:parsed.get(k) for k in local}
            mode="LLM-assisted parser"
        except Exception:
            warning="LLM unavailable; local parser used."
    missing=[k for k in ("patient_id","doctor_id","day") if not result.get(k)]
    suggestions=[]
    if not missing:
        suggestions=available_slots(result["doctor_id"],result["day"],result["patient_id"])
        if result["part"]=="morning": suggestions=[s for s in suggestions if s<"12:00"]
        if result["part"]=="afternoon": suggestions=[s for s in suggestions if s>="12:00"]
    return {**result,"mode":mode,"warning":warning,"missing":missing,"slots":suggestions[:6],"message":"Please confirm details before booking."}

app.mount("/",StaticFiles(directory=ROOT/"static",html=True),name="static")
