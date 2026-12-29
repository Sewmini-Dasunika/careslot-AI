# Implementation plan

The assessment supplied a title and submission questions but no detailed functional specification or time limit.

## Scope
Build a small, local, fictional clinic scheduling prototype with CRUD-style appointment management, patient and doctor directories, availability checking, calendar and an optional AI parsing layer with explicit human confirmation.

## Design decisions
- FastAPI plus SQLite for REST API and durable local storage.
- Native HTML, CSS and JavaScript instead of proposed Next.js/Tailwind to avoid a frontend dependency install/build step and make the demo quick to run.
- Fixed 30-minute scheduling windows. Database unique indexes enforce active slot conflicts for both provider and patient.
- Server-side optional LLM integration; no mandatory key or paid service.
- Use no actual patient records. No clinical recommendations.

## Status
- Implemented: dashboard, create/update/cancel bookings, complete status, search/filter, calendar, patient/doctor directory and additions, available-slot suggestions, local parser, optional LLM path.
- Verified: API tests, isolated regression, Python compilation and JavaScript syntax.
- Pending: browser smoke test, screenshots, candidate's own review, optional live model test, GitHub upload and actual submission.
