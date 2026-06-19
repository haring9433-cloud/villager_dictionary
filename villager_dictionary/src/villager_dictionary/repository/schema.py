"""DuckDB 스키마 정의 (설계서 6장 Logical Design). 4 tables, 모두 BCNF."""

SCHEMA_SQL = """
CREATE SEQUENCE IF NOT EXISTS seq_villager;
CREATE SEQUENCE IF NOT EXISTS seq_favorite;

CREATE TABLE IF NOT EXISTS species (
    name    VARCHAR(20) PRIMARY KEY,
    name_en VARCHAR(20) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS personality (
    name        VARCHAR(10) PRIMARY KEY,
    name_en     VARCHAR(20) NOT NULL UNIQUE,
    gender      VARCHAR(10) NOT NULL,
    description TEXT
);

CREATE TABLE IF NOT EXISTS villager (
    id              BIGINT PRIMARY KEY DEFAULT nextval('seq_villager'),
    name_ko         VARCHAR(30) NOT NULL,
    name_en         VARCHAR(30) NOT NULL UNIQUE,
    species         VARCHAR(20) NOT NULL,
    personality     VARCHAR(10) NOT NULL,
    gender          VARCHAR(10) NOT NULL CHECK (gender IN ('남','여')),
    birthday_month  TINYINT NOT NULL CHECK (birthday_month BETWEEN 1 AND 12),
    birthday_day    TINYINT NOT NULL CHECK (birthday_day BETWEEN 1 AND 31),
    catchphrase     VARCHAR(30),
    quote           TEXT,
    image_url       VARCHAR(255),
    FOREIGN KEY (species)     REFERENCES species(name),
    FOREIGN KEY (personality) REFERENCES personality(name)
);

CREATE TABLE IF NOT EXISTS favorite (
    id          BIGINT PRIMARY KEY DEFAULT nextval('seq_favorite'),
    villager_id BIGINT NOT NULL UNIQUE,
    memo        TEXT,
    added_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (villager_id) REFERENCES villager(id)
);

CREATE INDEX IF NOT EXISTS idx_villager_species     ON villager(species);
CREATE INDEX IF NOT EXISTS idx_villager_personality ON villager(personality);
CREATE INDEX IF NOT EXISTS idx_villager_name        ON villager(name_ko);
"""
