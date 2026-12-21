import { test } from "node:test";
import assert from "node:assert/strict";
import request from "supertest";
import { newDb } from "pg-mem";
import { createApp } from "../src/app.js";
import { setPool, migrate } from "../src/db.js";

const mem = newDb();
const { Pool } = mem.adapters.createPg();
const pool = new Pool();
setPool(pool);
await migrate(pool);

const fakeEngine = async (url) => ({
  ok: true,
  json: async () => url.endsWith("/health") ? { status: "ok" } : {
    instance_id: "x", provider: "local", model_version: "t", threshold: 0.7,
    verdict: { choice: "VALID" }, action: { choice: "BUG_FINDING" },
    scores: [{ name: "oracle_validity", value: 0.91, kind: "calibrated_probability" }] },
});
const app = createApp({ fetchImpl: fakeEngine });

test("summary snapshot is served", async () => {
  const r = await request(app).get("/api/summary");
  assert.equal(r.status, 200);
  assert.ok(Array.isArray(r.body.methods));
});

test("verification is persisted with provenance", async () => {
  const r = await request(app).post("/api/verify").send({ instance_id: "x" });
  assert.equal(r.body.action.choice, "BUG_FINDING");
  const h = await request(app).get("/api/history");
  assert.equal(h.body.verifications[0].source, "live-engine");
  assert.equal(h.body.verifications[0].verdict, "VALID");
});

test("unknown bug is a 404", async () => {
  const r = await request(app).get("/api/bugs/Nope-1");
  assert.equal(r.status, 404);
});
