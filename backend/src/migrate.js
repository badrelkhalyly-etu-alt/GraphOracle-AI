import { migrate, getPool } from "./db.js";
await migrate();
await getPool().end();
console.log("migrations applied");
