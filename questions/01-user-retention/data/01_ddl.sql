-- dim_user + dwd_user_active_di（SQLite / MySQL 通用 DDL）
DROP TABLE IF EXISTS dwd_user_active_di;
DROP TABLE IF EXISTS dim_user;

CREATE TABLE dim_user (
    user_id       INTEGER PRIMARY KEY,
    register_date TEXT NOT NULL,
    channel       TEXT
);

CREATE TABLE dwd_user_active_di (
    user_id     INTEGER NOT NULL,
    dt          TEXT NOT NULL,
    event_type  TEXT,
    PRIMARY KEY (user_id, dt, event_type)
);
