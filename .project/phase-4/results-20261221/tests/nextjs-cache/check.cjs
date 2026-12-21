const {chromium}=require('playwright');const fs=require('fs');const S=process.env.STATE,U='http://localhost:3055';
const set=v=>fs.writeFileSync(S,String(v)),v=async()=>(await (await fetch(U)).text()).match(/v=(?:<!-- -->)?(\d+)/)[1],sl=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{let ok=true;const chk=(n,c,x)=>{ok&&=c;console.log(c?'PASS':'FAIL',n,x??'')};
set(1);await v();await fetch(U+'/hook?m=now',{method:'POST'});chk('seed',await v()==='1');
set(2);chk('control: cached without invalidation',await v()==='1');
await fetch(U+'/hook?m=now',{method:'POST'});chk('{expire:0} first read fresh',await v()==='2');
set(3);await fetch(U+'/hook?m=max',{method:'POST'});const seq=[];for(let i=0;i<8;i++){seq.push(await v());await sl(100)}
chk("'max' converges",seq.at(-1)==='3','reads '+seq);
set(4);await fetch(U+'/hook?m=max',{method:'POST'});const par=await Promise.all(Array.from({length:12},v));chk("'max' concurrent burst: stale responses",true,par.filter(x=>x==='3').length+' of 12');
await sl(500);const r=await fetch(U+'/hook?m=update',{method:'POST'});chk('updateTag rejected in Route Handler',r.status===500,(await r.text()).slice(0,140));
const b=await chromium.launch(),p=await b.newPage();await p.goto(U);await p.waitForSelector('#v');const before=await p.textContent('#v');
await p.click('#b');await p.waitForFunction(x=>document.querySelector('#v')?.textContent!==x,before,{timeout:5000}).catch(()=>{});
const after=await p.textContent('#v');chk('updateTag: same page shows own write',after==='v='+fs.readFileSync(S,'utf8').trim()&&after!==before,before+' -> '+after);
chk('updateTag: next request fresh',await v()===fs.readFileSync(S,'utf8').trim());await b.close();process.exit(ok?0:1)})();
