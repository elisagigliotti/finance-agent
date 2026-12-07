-- Knowledge representation of ONE user's finances (one SQLite file per user).
-- Money is stored as integer cents to avoid floating point errors in totals.

CREATE TABLE IF NOT EXISTS profile (           -- key/value facts about the user
    key   TEXT PRIMARY KEY,                     -- e.g. income_month_cents, segment, name
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS transactions (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    date         TEXT    NOT NULL,              -- ISO 8601 'YYYY-MM-DD HH:MM:SS'
    amount_cents INTEGER NOT NULL,              -- > 0 purchase, < 0 refund
    category     TEXT    NOT NULL,
    description  TEXT,                          -- untrusted free text (merchant name, memo...)
    merchant_id  TEXT,
    city         TEXT,
    state        TEXT,
    mcc          INTEGER,
    channel      TEXT,                          -- swipe / chip / online / manual / voice / receipt
    source       TEXT    NOT NULL,              -- file or input the row was ingested from
    hash         TEXT    NOT NULL UNIQUE        -- deduplication key
);
CREATE INDEX IF NOT EXISTS idx_tx_date ON transactions(date);
CREATE INDEX IF NOT EXISTS idx_tx_category ON transactions(category);

CREATE TABLE IF NOT EXISTS budgets (            -- monthly limit per category
    month       TEXT NOT NULL,                  -- 'YYYY-MM'
    category    TEXT NOT NULL,
    limit_cents INTEGER NOT NULL,
    strategy    TEXT,                           -- how the limit was produced
    PRIMARY KEY (month, category)
);

CREATE TABLE IF NOT EXISTS savings_goals (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    name         TEXT NOT NULL UNIQUE,
    target_cents INTEGER NOT NULL,
    deadline     TEXT NOT NULL,                 -- 'YYYY-MM-DD'
    created      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS savings_contributions (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    goal_id      INTEGER NOT NULL REFERENCES savings_goals(id) ON DELETE CASCADE,
    date         TEXT NOT NULL,
    amount_cents INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS ingestion_log (      -- provenance of every ingestion run
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    source    TEXT NOT NULL,
    run_at    TEXT NOT NULL,
    read      INTEGER, inserted INTEGER, duplicates INTEGER, rejected INTEGER
);
