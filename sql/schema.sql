CREATE TABLE IF NOT EXISTS categories (
    code TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS specialists (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL CHECK (length(trim(name)) > 0),
    max_active INTEGER NOT NULL CHECK (max_active > 0)
);

CREATE TABLE IF NOT EXISTS specialist_categories (
    specialist_id INTEGER NOT NULL REFERENCES specialists(id) ON DELETE CASCADE,
    category_code TEXT NOT NULL REFERENCES categories(code),
    PRIMARY KEY (specialist_id, category_code)
);

CREATE TABLE IF NOT EXISTS tickets (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL CHECK (length(trim(title)) >= 3),
    description TEXT NOT NULL CHECK (length(trim(description)) >= 10),
    category TEXT NOT NULL REFERENCES categories(code),
    affected_users INTEGER NOT NULL CHECK (affected_users >= 0),
    work_stopped INTEGER NOT NULL CHECK (work_stopped IN (0, 1)),
    priority TEXT NOT NULL CHECK (priority IN ('high', 'medium', 'low')),
    status TEXT NOT NULL CHECK (status IN ('new', 'in_progress', 'resolved', 'cancelled')),
    assigned_to INTEGER REFERENCES specialists(id),
    created_at TEXT NOT NULL,
    FOREIGN KEY (assigned_to, category)
        REFERENCES specialist_categories(specialist_id, category_code),
    CHECK (status != 'new' OR assigned_to IS NULL),
    CHECK (status NOT IN ('in_progress', 'resolved') OR assigned_to IS NOT NULL)
);

CREATE INDEX IF NOT EXISTS tickets_status_priority ON tickets(status, priority);
CREATE INDEX IF NOT EXISTS tickets_assignment ON tickets(assigned_to, status);
