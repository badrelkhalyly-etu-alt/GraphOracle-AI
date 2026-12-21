import { createApp } from "./app.js";
import { migrate } from "./db.js";
import { PORT } from "./config.js";

try { await migrate(); } catch (e) { console.error("migration skipped:", e.message); }
createApp().listen(PORT, () => console.log(`GraphOracle-AI API on :${PORT}`));
