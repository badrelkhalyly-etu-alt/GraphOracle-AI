import path from "node:path";
import { fileURLToPath } from "node:url";
const here = path.dirname(fileURLToPath(import.meta.url));
export const REPO = process.env.GO_REPO || path.resolve(here, "../..");
export const ENGINE_URL = process.env.ENGINE_URL || "http://localhost:8000";
export const RESULTS_DIR = process.env.GO_RESULTS || path.join(REPO, "results");
export const SNAPSHOT_DIR = process.env.GO_SNAPSHOT || path.join(REPO, "frontend/public/demo");
export const PORT = Number(process.env.PORT || 4000);
