-- Local demo schema. IF NOT EXISTS preserves data on subsequent starts.
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    password TEXT NOT NULL,
    diaries INTEGER NOT NULL DEFAULT 0,
    private INTEGER NOT NULL DEFAULT 1,
    date TEXT,
    totaldiary INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS diaries (
    creator_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    paragraph1 TEXT NOT NULL,
    paragraph2 TEXT NOT NULL,
    paragraph3 TEXT,
    paragraph4 TEXT,
    paragraph5 TEXT,
    creationdate TEXT NOT NULL,
    private INTEGER,
    name TEXT NOT NULL,
    diaryid INTEGER PRIMARY KEY
);
