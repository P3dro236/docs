import { cacheTag, cacheLife } from "next/cache";
import { readFileSync } from "node:fs";
export const read = () => readFileSync(process.env.STATE!, "utf8").trim();
export async function cached() { "use cache"; cacheTag("invoices:t1"); cacheLife("hours"); return read(); }
