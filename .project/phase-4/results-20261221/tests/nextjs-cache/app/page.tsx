import { cached } from "./data"; import { voidIt } from "./act/actions"; import { Suspense } from "react"; import { connection } from "next/server";
async function V(){ await connection(); return <p id="v">v={await cached()}</p>; }
export default function P(){ return <main><Suspense fallback="..."><V/></Suspense><form action={voidIt}><button id="b">void</button></form></main>; }
