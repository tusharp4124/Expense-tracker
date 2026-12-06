CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    amount INTEGER NOT NULL CHECK (amount > 0),
    category TEXT NOT NULL,
    spent_on TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS expenses_date ON expenses(spent_on);
CREATE TABLE IF NOT EXISTS budgets (
    month TEXT PRIMARY KEY,
    amount INTEGER NOT NULL CHECK (amount > 0)
);
