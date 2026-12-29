# Assessment answer draft — review before submission

Do not submit until you have personally run the application and verified the details. Answers describe the present prototype and AI-assisted development; update them with your own actual actions.

1. **Source code:** [Insert your actual GitHub repository URL after uploading the project.]
2. **Run instructions:** Install Python 3.11+, create a virtual environment, install requirements.txt, then run python -m uvicorn app:app --reload. Open http://127.0.0.1:8000. See README for full instructions.
3. **AI usage summary:** ChatGPT/Codex assisted with architecture, initial implementation, test generation, debugging and documentation. The booking assistant supports optional LLM parsing with a local rule-based fallback and human confirmation.
4. **Screenshots/demo:** I plan to include screenshots after running the app locally. [Attach your own verified captures before answering yes.]
5. **AI tools:** ChatGPT with Codex coding tools. The application supports OpenAI API integration, but the initial testing used only the offline parser.
6. **Development process:** I used AI assistance to translate the assessment title into a prototype, generate implementation and tests, and inspect test results. The database validates booking conflicts independently of the AI. [Add your own actual review and changes.]
7. **Important prompts:** [Copy 3–5 exact prompts you actually use during your code review or development. Suggested starting prompts are in AI_USAGE.md. Do not submit the suggested prompts as historical evidence unless you actually use them.]
8. **Incorrect AI answer:** An AI-generated update/cancel test assumed that a different test would create the required booking ID first.
9. **Identification and correction:** Running the update/cancel case independently raised an AttributeError. The test was changed to create its own record and use the returned ID. The isolated test and full test suite then passed.
10. **Testing:** Seven automated API cases passed, covering booking conflicts, editing, cancellation, validation, directory records and local assistant behavior; JavaScript syntax was checked. Full browser testing and live LLM testing were not completed initially. [Add your actual local test results.]
11. **Limitations:** The prototype is intended for a single fictional clinic, has fixed appointment slots, no login/roles, no notifications, and limited local language parsing. It is not designed for actual patient records.
12. **Another two hours:** Complete browser verification, strengthen availability and validation, test the optional live model with fictional data, and improve accessibility and test coverage.
