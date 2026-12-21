-- Experiment records and provenance (GraphOracle-AI)
CREATE TABLE IF NOT EXISTS experiment_runs (
  id            SERIAL PRIMARY KEY,
  name          TEXT NOT NULL,
  protocol      TEXT NOT NULL,            -- e.g. grouped-cv R5xK5
  git_commit    TEXT,
  config        JSONB NOT NULL,
  dataset_hash  TEXT,
  started_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
  finished_at   TIMESTAMPTZ,
  status        TEXT NOT NULL DEFAULT 'running'
);
CREATE TABLE IF NOT EXISTS method_results (
  id        SERIAL PRIMARY KEY,
  run_id    INTEGER NOT NULL REFERENCES experiment_runs(id) ON DELETE CASCADE,
  method    TEXT NOT NULL,
  metrics   JSONB NOT NULL
);
CREATE TABLE IF NOT EXISTS verifications (
  id            SERIAL PRIMARY KEY,
  instance_id   TEXT NOT NULL,
  provider      TEXT NOT NULL,
  model_version TEXT NOT NULL,
  verdict       TEXT NOT NULL CHECK (verdict IN ('VALID','INVALID','UNKNOWN')),
  action        TEXT NOT NULL CHECK (action IN ('ACCEPT','REJECT','BUG_FINDING','HUMAN_REVIEW')),
  p_valid       DOUBLE PRECISION,
  threshold     DOUBLE PRECISION,
  output        JSONB NOT NULL,
  source        TEXT NOT NULL,            -- 'live-engine' | 'stored-heldout-snapshot'
  created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS verifications_instance ON verifications(instance_id);
