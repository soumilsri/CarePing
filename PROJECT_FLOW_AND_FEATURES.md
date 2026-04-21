# CarePing - Data Flow and Feature Explanation

This document explains the current independent CarePing MVP and its runtime data flow.

## Product Scope

CarePing is a lightweight WhatsApp-first caregiving reminder system focused on:

- Daily medicine check-in to parent.
- Parent response capture (`1` yes, `2` not yet).
- Follow-up reminder and no-response child alert.

Parent has no app UI. WhatsApp is the primary interface.

## Core MVP Features

1. Child onboarding via simple web form / API endpoint.
2. Parent activation through first inbound WhatsApp reply.
3. Daily scheduled check-in message.
4. Response handling for `yes` and `not_yet`.
5. Reminder polling for delayed intake.
6. No-response escalation to child after threshold.

## Current Technical Layout

- Backend: FastAPI (`server/app`)
- Messaging: WhatsApp Cloud API (Meta)
- Scheduler: APScheduler (cron/polling jobs)
- Local persistence model:
  - `users`
  - `checkins`

## End-to-End Data Flow

### 1) Onboarding

1. Child submits parent details and medicine time through `POST /onboarding`.
2. Backend upserts user in `users`.
3. Backend sends parent activation WhatsApp message.

### 2) Activation

1. Parent replies on WhatsApp (any text for MVP).
2. Webhook receives inbound message at `POST /webhook`.
3. Backend marks `users.is_active = true`.

### 3) Daily Check-in

1. Scheduler runs check-in job.
2. Backend fetches active users whose configured check-in time matches current cycle.
3. For each due user:
   - Sends check-in message (`1`/`2` options).
   - Inserts `checkins` row with `status = pending`.

### 4) Parent Response Handling

1. Webhook receives parent reply.
2. Backend maps:
   - `1` -> `status = yes`
   - `2` -> `status = not_yet`
3. On `1`, parent receives positive acknowledgement.

### 5) Reminder Logic

1. Reminder polling job runs periodically.
2. It finds `not_yet` check-ins older than reminder threshold.
3. Sends reminder to parent and transitions state as configured by logic engine.

### 6) No-Response Alert Logic

1. No-response polling job runs periodically.
2. It finds check-ins still effectively pending beyond threshold.
3. Marks `status = no_response`.
4. Sends alert WhatsApp message to child.

## API Surface (MVP)

- `GET /health`
- `POST /onboarding`
- `GET /webhook` (Meta verification)
- `POST /webhook` (inbound messages)
- `POST /jobs/run-daily-checkins`
- `POST /jobs/run-reminders`
- `POST /jobs/run-no-response-alerts`

## Reliability Notes

- Keep webhook endpoint reachable via stable tunnel/public host.
- Ensure WhatsApp credentials and verify token are valid.
- Monitor scheduler cadence and message delivery outcomes during pilot usage.
