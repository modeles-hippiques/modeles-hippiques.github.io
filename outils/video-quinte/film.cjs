// Filme les scènes : node film.cjs <plan.json> <dossier d'images>
const fs=require('fs'),path=require('path'),{chromium}=require('playwright-core');
const [plan,out]=process.argv.slice(2),P=JSON.parse(fs.readFileSync(plan)),IPS=25;
(async()=>{const b=await chromium.launch(process.env.CHROME?{executablePath:process.env.CHROME}:{channel:'chrome'});let bad=0;
 await Promise.all([0,1,2].map(async w=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error(e.message);bad=1});
  await p.goto('file://'+path.join(__dirname,process.env.SCENE||'scene.html'));
  for(let i=w;i<P.scenes.length;i+=3){const s=P.scenes[i],d=`${out}/${String(i).padStart(2,'0')}`;fs.mkdirSync(d,{recursive:true});
   const r=await p.evaluate(([s,m])=>prep(s,m),[s,P.meta]);if(r.debord>1){console.error('déborde',i,r);bad=1}
   let last;const N=Math.round(s.duree*IPS);
   for(let f=0;f<N;f++){const m=await p.evaluate(t=>pas(t),f/IPS),n=`${d}/${String(f).padStart(5,'0')}.jpg`;
    if(m||!last){await p.screenshot({path:n,type:'jpeg',quality:92});last=n}else fs.linkSync(last,n)}
   console.log(i,s.genre,N,r.z.toFixed(2))}}));
 // aperçu des partages, 1200 x 630
 const E=s=>String(s).replace(/[&<>"]/g,c=>'&#'+c.charCodeAt(0)+';'),M=P.meta,p=await b.newPage({viewport:{width:1200,height:630}});
 await p.goto('file://'+path.join(__dirname,process.env.SCENE||'scene.html'));
 await p.evaluate(h=>{document.body.innerHTML=h;document.body.style.cssText='width:1200px;height:630px;display:flex;flex-direction:column;justify-content:center;gap:34px;padding:0 70px'},
  `<div style="display:flex;align-items:center;gap:44px"><svg width="170" height="170" viewBox="0 0 10 10"><circle cx="5" cy="5" r="5" fill="#d96a00"/><path d="M3.8 2.7v4.6l3.8-2.3z" fill="#fff"/></svg><div><h1 style="font-size:88px">Quinté+ en vidéo</h1><p style="font-size:39px;margin-top:12px">${E(M.quand[0].toUpperCase()+M.quand.slice(1))}, ${E(M.lieu)}, départ ${E(M.heure).replace(/ /g,'&nbsp;')}</p></div></div>
  <p style="font-size:44px;font-weight:700">Le pour et le contre de nos ${E(M.k)} premiers chevaux</p><div style="display:flex;gap:16px">${M.resume.map(n=>`<span class="n" style="width:116px;height:116px;font-size:74px">${E(n)}</span>`).join('')}</div>
  <p style="font-size:29px;color:#d8eade">Gratuit, sans abonnement. Aucun gain promis. Interdit aux mineurs.</p>`);
 await p.evaluate(()=>document.fonts.ready);if(await p.evaluate(()=>document.body.scrollHeight>630||document.body.scrollWidth>1200)){console.error('partage déborde');bad=1}
 await p.screenshot({path:out+'/partage.jpg',type:'jpeg',quality:88});await b.close();process.exit(bad)})().catch(e=>{console.error(e);process.exit(1)});
