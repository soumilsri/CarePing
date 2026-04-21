# CarePing MVP

Standalone reliability-first MVP for WhatsApp medicine check-ins.

## What it does
- Child onboards parent and morning medicine time.
- Parent gets activation prompt and any reply activates service.
- Parent receives daily WhatsApp check-in (`1` yes, `2` not yet).
- If `2`, reminder is sent after 30 minutes.
- If no response for 60 minutes, child is alerted.

## Quick start
1. Copy `.env.example` to `.env` and fill Meta WhatsApp values.
2. Install dependencies:
   - `cd careping/server`
   - `pip install -r requirements.txt`
3. Run API:
   - `uvicorn app.main:app --reload --port 8081`
4. Open onboarding form:
   - `careping/client/index.html` in browser.

## API endpoints
- `POST /onboarding`
- `GET /webhook`
- `POST /webhook`
- `GET /health`
- `POST /jobs/run-daily-checkins`
- `POST /jobs/run-reminders`
- `POST /jobs/run-no-response-alerts`

## Test runbook
1. Onboard using real WhatsApp numbers.
2. Reply any text from parent number to activate.
3. Trigger `POST /jobs/run-daily-checkins`.
4. Parent replies `1` and verify acknowledgement.
5. Trigger again, parent replies `2`, then run `POST /jobs/run-reminders`.
6. Trigger again with no parent reply, then run `POST /jobs/run-no-response-alerts`.
