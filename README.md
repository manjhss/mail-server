# mail-server

A minimal SMTP server built to understand how email delivery works under the hood.

It runs on `aiosmtpd`, stores received mail in PostgreSQL, and parses messages
into structured fields. Built incrementally as a learning project.

## Features

- **SMTP server** (`aiosmtpd`) handling `MAIL FROM`, `RCPT TO`, and `DATA`.
- **Recipient validation** — syntax check, hosted-domain check, and mailbox-existence check.
- **Email parsing** — extracts sender, recipients, subject, date, text body, HTML body,
  and attachments using Python's `email` package.
- **PostgreSQL storage** — parsed fields plus the raw message are stored in the `emails` table.
- **Outbound delivery** — resolves a domain's MX records and delivers via SMTP
  (available as a standalone module; not yet wired into the live accept flow).

## Project layout

```
src/
  main.py                  # entry point: starts the SMTP server
  handler.py               # MAIL / RCPT / DATA handling + validation
  config/
    settings.py            # pydantic-settings (reads .env)
    database.py            # psycopg connection + mailbox lookup
    logger.py              # loguru logger
  utils/
    email_parser.py        # parse raw bytes into structured fields
    validators.py          # recipient address syntax validation
    outbound.py            # MX lookup + outbound SMTP delivery
scripts/
  send_test_mail.py        # send a test email to the running server
  setup_mailboxes.sql      # create + seed the mailboxes table
  run_sql.py               # run a .sql file against the database
  demo_outbound.py         # demonstrate outbound delivery against a local test server
tests/                     # pytest suite
```

## Configuration

Copy `.env.example` to `.env` and fill in the values:

| Variable | Purpose |
|----------|---------|
| `SMTP_HOST` | Address the server listens on |
| `SMTP_PORT` | Port the server listens on |
| `SMTP_DOMAINS` | Comma-separated list of domains this server hosts |
| `DATABASE_URL` | PostgreSQL connection string |

## Setup

```bash
uv sync
uv run python scripts/run_sql.py scripts/setup_mailboxes.sql
```

## Running

```bash
uv run python src/main.py
```

In another terminal, send a test email (to an existing mailbox on a hosted domain):

```bash
uv run python scripts/send_test_mail.py
```

## Testing

```bash
uv run pytest -v
```

Demonstrate outbound delivery against a local test server (no external mail servers):

```bash
uv run python scripts/demo_outbound.py
```
