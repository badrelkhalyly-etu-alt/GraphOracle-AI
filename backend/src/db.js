import fs from "node:fs";
import path from "node:path";
import pg from "pg";
import { REPO } from "./config.js";

let pool = null;
export function setPool(p) { pool = p; }
export function getPool() {
  if (!pool) pool = new pg.Pool({ connectionString: process.env.DATABASE_URL || "postgres://graphoracle:graphoracle@localhost:5432/graphoracle" });
  return pool;
}
export async function migrate(p = getPool()) {
  const dir = path.join(REPO, "backend/db");
  for (const f of fs.readdirSync(dir).filter((x) => x.endsWith(".sql")).sort()) {
    await p.query(fs.readFileSync(path.join(dir, f), "utf8"));
  }
}
