# AI development log

## Tools actually used
ChatGPT with Codex coding tools generated and revised project files, commands, test cases and documentation. Python unittest/FastAPI TestClient were used for API verification, and Node for JavaScript syntax checking. The application optionally supports the OpenAI API, but no live model call was verified.

## How AI was used
- Clarified scope based on the assignment title and the twelve assessment questions.
- Proposed a clinic workflow, architecture and features.
- Generated the initial source and test suite.
- Executed checks, diagnosed a test design flaw and revised the test.
- Drafted run instructions, limitations and assessment answers.

## Prompt record
The actual interaction included the supplied assignment title and questions, confirmation that no separate instructions were provided, and the request to proceed quickly. The assistant generated the code in response to that conversation. The following are *suggested follow-up prompts*, not claimed verbatim as previously used:
1. Review the appointment workflow for double-booking and validation edge cases.
2. Explain the FastAPI booking route and SQLite unique indexes line by line.
3. Test the local booking parser with missing dates, unknown providers and ambiguous patient names.
4. Review the responsive interface and suggest accessibility improvements.
5. Identify what must change before this prototype could safely use real healthcare data.

If you actually run these prompts during review, save the exact prompt and result in this log for the assignment. Do not claim AI tools or prompts you did not use.

## Verified unsuitable AI output
The first AI-generated test suite made test_03_update_and_cancel depend on a booking_id created by test_02_create_and_conflicts. The full suite passed but the isolated test failed with AttributeError: ClinicTests has no attribute booking_id.

## Correction
The update/cancel test now creates its own booking and uses its returned ID, on a separate date. Re-running the isolated test and the full suite both succeeded. This is a real example of evaluating AI-generated code rather than assuming it is correct.
