"use server";
import { updateTag } from "next/cache"; import { writeFileSync, readFileSync } from "node:fs";
export async function voidIt(){ const f=process.env.STATE!; writeFileSync(f, String(Number(readFileSync(f,"utf8"))+1)); updateTag("invoices:t1"); }
