# CareSlot AI

A small appointment management prototype for the Medical Wizard AI Engineering Intern practical assessment. All records are fictional. This is not production medical software.

## Features
- Dashboard, patient and doctor directories, weekly calendar.
- Create, search, edit, reschedule, mark complete and cancel appointments.
- Fixed 30-minute clinic slots (09:00–16:30). Database constraints prevent doctor and patient double-booking, even when simultaneous requests arrive.
- Natural-language booking assistant: extract a patient, doctor, date and preferred time of day, suggest free slots, and require human confirmation before saving.
- Optional OpenAI LLM integration; explicitly labeled deterministic fallback when no key is configured or the request fails.

## Architecture
Browser (HTML/CSS/JavaScript) → FastAPI REST endpoints → SQLite. Optional server-side LLM extracts structured booking details; the database remains the source of truth for availability. No LLM can directly execute a booking.

## Run on Windows (PowerShell)
Install Python 3.11 or later. Open this folder in VS Code and use the terminal:
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app:app --reload
```
Open http://127.0.0.1:8000. API documentation: http://127.0.0.1:8000/docs.

On macOS/Linux use `python3 -m venv .venv` then `.venv/bin/python -m pip install -r requirements.txt` and `.venv/bin/python -m uvicorn app:app --reload`.

The first launch creates a local SQLite database with sample patients, providers and appointments. Reset demo data only by stopping the server and deleting `careslot.db`. Do not store real medical information.

### Optional LLM mode (not needed for local demo)
Set an OpenAI API key in the current terminal before starting Uvicorn. Do not put a secret in source code, screenshots, or Git. The default model is gpt-4o-mini; override via OPENAI_MODEL if available for your account.
```powershell
$env:OPENAI_API_KEY = "your-own-key"
$env:OPENAI_MODEL = "gpt-4o-mini"
.\.venv\Scripts\python.exe -m uvicorn app:app --reload
```
This sends fictional booking text and fictional names to the provider; API charges may apply. The tested offline mode uses rules, not an LLM, and cannot understand arbitrary language. Live LLM integration was not exercised during initial verification.

### Try it
Open Booking assistant, choose Use example, then Find available slots. Select a slot, review the appointment form and save. Try booking the same doctor at the same time again: it is rejected by the backend.

### Tests
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
Seven API test cases passed in the development environment. JavaScript syntax was checked with Node. Browser smoke testing is supplied but was blocked because the environment lacked a working Chromium executable. To run it locally on a fresh demo database, start the server, install Playwright and its browser, and run:
```powershell
.\.venv\Scripts\python.exe -m pip install playwright
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe tests/browser_smoke.py
```
The smoke script creates and cancels sample data and writes screenshots. Do not run it on real data.

## Project documentation
- PLAN.md — scope and approach
- AI_USAGE.md — AI assistance and verified correction
- TEST_REPORT.md — tests and outstanding verification
- KNOWN_LIMITATIONS.md — limitations and improvements
- SUBMISSION_DRAFT.md — draft answers to review and complete before submission

This initial implementation was generated with AI assistance. Review the code, run it locally and confirm the behavior yourself before submitting or discussing it in an interview.

## Application Screenshots

### Dashboard
![Dashboard](docs/screenshots/dashboard.webp)

### Appointment Management
![Appointments](docs/screenshots/appointments.webp)

### Weekly Calendar
![Calendar](docs/screenshots/calendar.webp)

### Doctor Directory
![Doctors](docs/screenshots/doctors.webp)

### Booking Assistant
![Booking Assistant](docs/screenshots/booking-assistant.webp)

### Automated Testing
![Test Results](docs/screenshots/test-results.png)