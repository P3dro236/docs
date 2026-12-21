import { revalidateTag, updateTag } from "next/cache";
export async function POST(req: Request){ const m=new URL(req.url).searchParams.get("m");
 try { if(m==="now") revalidateTag("invoices:t1",{expire:0}); else if(m==="max") revalidateTag("invoices:t1","max"); else updateTag("invoices:t1"); return Response.json({ok:m}); }
 catch(e){ return Response.json({error:String(e)},{status:500}); } }
