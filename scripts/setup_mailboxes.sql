CREATE TABLE IF NOT EXISTS mailboxes (
    id SERIAL PRIMARY KEY,
    email_address TEXT UNIQUE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Seed a few mailboxes for local testing.
-- These belong to the hosted domain configured in SMTP_DOMAINS.
INSERT INTO mailboxes (email_address)
VALUES
    ('alice@manjhss.com'),
    ('bob@manjhss.com')
ON CONFLICT (email_address) DO NOTHING;
