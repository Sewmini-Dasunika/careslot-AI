import os,tempfile,unittest
from datetime import date,timedelta
from pathlib import Path
from fastapi.testclient import TestClient

class ClinicTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory()
        os.environ["CARESLOT_DB"]=str(Path(cls.temp.name)/"test.db")
        os.environ.pop("OPENAI_API_KEY",None)
        from app import app
        cls.client=TestClient(app)
    @classmethod
    def tearDownClass(cls): cls.temp.cleanup()
    def booking(self, **changes):
        return {"doctor_id":1,"patient_id":1,"day":(date.today()+timedelta(days=2)).isoformat(),"time":"09:00","reason":"Demo","status":"Scheduled",**changes}
    def test_01_list_and_home(self):
        self.assertEqual(self.client.get("/").status_code,200)
        self.assertEqual(len(self.client.get("/api/doctors").json()),3)
        self.assertEqual(len(self.client.get("/api/patients").json()),4)
    def test_02_create_and_conflicts(self):
        payload=self.booking()
        r=self.client.post("/api/appointments",json=payload)
        self.assertEqual(r.status_code,201)
        self.assertEqual(self.client.post("/api/appointments",json=self.booking(patient_id=2)).status_code,409)
        self.assertEqual(self.client.post("/api/appointments",json=self.booking(doctor_id=2)).status_code,409)
        self.assertNotIn("09:00",self.client.get("/api/slots",params={"doctor_id":1,"day":payload["day"]}).json())
    def test_03_update_and_cancel(self):
        payload=self.booking(day=(date.today()+timedelta(days=3)).isoformat())
        created=self.client.post("/api/appointments",json=payload)
        self.assertEqual(created.status_code,201)
        id=created.json()["id"]
        self.assertEqual(self.client.put(f"/api/appointments/{id}",json={**payload,"time":"10:00"}).status_code,200)
        self.assertEqual(self.client.patch(f"/api/appointments/{id}/cancel").status_code,200)
        self.assertIn("10:00",self.client.get("/api/slots",params={"doctor_id":1,"day":payload["day"]}).json())
        self.assertEqual(self.client.post("/api/appointments",json={**payload,"time":"10:00"}).status_code,201)
    def test_04_validation(self):
        self.assertEqual(self.client.post("/api/appointments",json=self.booking(time="08:00")).status_code,422)
        self.assertEqual(self.client.post("/api/appointments",json=self.booking(patient_id=999)).status_code,404)
        self.assertEqual(self.client.post("/api/appointments",json=self.booking(day="2000-01-01")).status_code,422)
        self.assertEqual(self.client.patch("/api/appointments/999999/cancel").status_code,404)
    def test_05_assistant(self):
        before=len(self.client.get("/api/appointments").json())
        r=self.client.post("/api/assistant",json={"prompt":"Book Sarah with Dr. Silva tomorrow morning"}).json()
        self.assertEqual(r["patient_id"],1)
        self.assertEqual(r["doctor_id"],1)
        self.assertEqual(r["day"],(date.today()+timedelta(days=1)).isoformat())
        self.assertTrue(r["slots"])
        self.assertTrue(all(s<"12:00" for s in r["slots"]))
        self.assertEqual(r["mode"],"Local rule-based parser")
        self.assertEqual(len(self.client.get("/api/appointments").json()),before)
    def test_06_assistant_ambiguity(self):
        r=self.client.post("/api/assistant",json={"prompt":"Book a consultation"}).json()
        self.assertEqual(set(r["missing"]),{"patient_id","doctor_id","day"})
        self.assertEqual(r["slots"],[])
    def test_07_directories(self):
        self.assertEqual(self.client.post("/api/patients",json={"name":"Test Person","email":"person@example.test"}).status_code,201)
        self.assertEqual(self.client.post("/api/doctors",json={"name":"Dr. Demo","specialty":"Family Medicine"}).status_code,201)
        self.assertEqual(self.client.post("/api/patients",json={"name":"  "}).status_code,422)
if __name__=="__main__": unittest.main()
