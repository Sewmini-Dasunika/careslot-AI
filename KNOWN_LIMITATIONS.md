# Known limitations

- Local demo only; no login, roles, audit logs, encryption configuration, or healthcare compliance review.
- No actual medical data; no diagnosis or clinical decision support. Optional external LLM use is not suitable for real patient data without privacy and security review.
- Single clinic and uniform 30-minute hours, no leave calendar, holidays, variable appointment length or timezone support.
- No email/SMS reminders, patient portal or pagination. Directories support listing and creation, not full editing/deletion.
- Local parser supports simple names, ISO dates, today/tomorrow and weekday expressions; ambiguous input requires clarification. Time-of-day preferences are limited.
- Optional LLM path is not live-tested, and the browser flow remains unverified in the development environment.
- No daily AI summary in this initial MVP.

## Another two hours
1. Run browser E2E tests, correct any visual/interaction bugs, capture screenshots.
2. Add explicit clinic hours and provider availability rules, strengthen date/name handling.
3. If a personal API key is available, test LLM structured output and malformed response handling using fictional cases only.
4. Improve API tests, document status transition rules, and prioritize authentication/audit trails for any future production work.
