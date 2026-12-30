// Résumé quotidien (demande du Dr, 30/12/2026) : bilan de la veille, puis programme PROVISOIRE du jour, puis la veille en détail.
// Usage : node resume.cjs <branche pronostics> <site> <AAAA-MM-JJ> <sortie> ; écrit 1.png, 2.png…, resume.pdf et info.json. Voir LISEZMOI.md.
// L'ordre et le nombre de chevaux viennent des fonctions de pronostics/index.html : une seule règle pour le site et le résumé.
const fs=require('fs'),path=require('path'),vm=require('vm');
const [,,don,site,jourD,out]=process.argv,lire=f=>fs.existsSync(f)?JSON.parse(fs.readFileSync(f)):null;
const veille=new Date(Date.parse(jourD+'T12:00:00Z')-864e5).toISOString().slice(0,10);
const JJ=lire(`${don}/${jourD}/jour.json`),JV=lire(`${don}/${veille}/jour.json`),M0=lire(`${don}/${jourD}/matin.json`);
let chromium;try{({chromium}=require('playwright-core'))}catch(e){({chromium}=require(require('child_process').execSync('npm root -g').toString().trim()+'/playwright'))}
const NAV=process.env.GITHUB_ACTIONS?{channel:'chrome'}:{};
const src=fs.readFileSync(path.join(site,'pronostics/index.html'),'utf8'),lig=d=>{const l=src.split('\n').filter(x=>x.startsWith(d));if(l.length!==1)throw Error('introuvable ou double : '+d);return l[0]};
const debut=src.indexOf('function ordreSyn('),fin=src.indexOf('// v315 (Dr, 28/12/2026)');
const B=vm.runInNewContext([lig('const DOUBLE='),lig('const doubleObs='),src.slice(debut,fin),lig('const SIX='),lig('const six='),lig('const huit='),'({ordreSyn,six,huit})'].join('\n'));
const E=s=>String(s??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';'),H=t=>+t.slice(11,13)+' h '+t.slice(14,16),pl=(n,s,p)=>n+' '+(n>1?p:s);
const H1=t=>{const h=+t.slice(11,13)-1;return h+' h '+t.slice(14,16)};
const DJ=d=>new Date(d+'T12:00:00Z').toLocaleDateString('fr-FR',{weekday:'long',day:'numeric',month:'long',timeZone:'UTC'}),dj=DJ(jourD),dv=DJ(veille),Maj=s=>s[0].toUpperCase()+s.slice(1);
// Même présentation pour toutes les courses, y compris celles publiées avant le 30/12.
const vue=(c,p)=>{const x={...c,prono:{...p,publie:'2026-12-31T00:00'}},n=p.partants,o=B.ordreSyn(x.prono,c.disc).o,b=n<9?Math.min(3,Math.ceil(n/2)):4,k=n<11?b:B.six(x)?6:8;return{o,b,k,n,L:o.slice(0,k),R:n>12?o.slice(8,10):[]}};
const PIED=`<footer><b>modeles-hippiques.github.io/pronostics</b> <span>gratuit, sans abonnement</span><p>Recherche indépendante, aucun gain promis. Interdit aux mineurs. Jouer comporte des risques : endettement, isolement, dépendance.</p></footer>`;
const reunions=l=>{const m=new Map;l.forEach(c=>{const r=c.id.split('C')[0];m.has(r)||m.set(r,[]);m.get(r).push(c)});return[...m]};
const PAR=9,pages=l=>reunions(l).flatMap(([r,cs])=>{const q=Math.ceil(cs.length/PAR),t=Math.ceil(cs.length/q);return Array.from({length:q},(_,i)=>({r,cs:cs.slice(i*t,(i+1)*t)}))});
const tags=p=>{const z=p.signes||{},t=(l,n,k)=>l&&l.length?`<q class="${k}">${n} ${l.join(', ')}</q>`:'';return `<span class="tg">${t(p.tocards,'Tocard','tk')}${t(z.surprise,'Surprise','sk')}${t(p.profils,'2 profils','pk')}${t(z.prudence,'Prudence','dk')}${(z.prep||[]).map(([x,q])=>`<q class="ek">Prépa. ${x} ${q==='+'?'▲':'▼'}</q>`).join('')}</span>`};
const PROG=[],DET=[];let CO=[],X=[];
const tete=(h,s,x='')=>`<header class="${x}"><p>${h}</p><h1>${s}</h1>`;
if(JJ&&M0){
 const MAT=M0.courses,apres=c=>new Date(c.depart)>new Date(M0.heure),cs=JJ.courses.filter(c=>c.suivie&&!c.annulee&&!c.quinte&&apres(c)),q=JJ.courses.find(c=>c.quinte&&apres(c)&&!c.annulee);
 PROG.push(...pages(cs).map(({r,cs},i)=>tete(`${Maj(dj)} · programme du jour`,E(cs[0].lieu))+`<p>Listes <b>provisoires</b> de ${H(M0.heure)}. La liste définitive sort sur le site environ une heure avant chaque départ.</p></header><main class="${cs.length>7?'se':''}">`+
  cs.map(c=>{const p=MAT[c.id],ok=!!p,v=ok?vue(c,p):null;
   return `<section><div class="t"><b>C${c.id.split('C')[1]}</b><span>${H(c.depart)}</span><i>${E(c.disc)}, ${pl(ok?p.partants:c.partants,'partant','partants')}</i>${ok?tags(p):''}${ok&&p.definitive?'<q class="ek">Définitive</q>':''}</div><div class="k">${v?v.L.map((x,j)=>`<u class="${j<v.b?'ba':''}">${x}</u>`).join('')+(v.R.length?`<em>puis ${v.R.join(', ')}</em>`:''):`<em class="at">Pas encore calculée ce matin : liste sur le site vers ${H1(c.depart)}</em>`}</div></section>`}).join('')+
  `</main><div class="lg"><u class="ba">1</u> nos bases ${cs.some(c=>c.partants>10)?'<u>2</u> les chevaux suivants':''} ${cs.some(c=>c.partants>12)?'· « puis » : en cas de non-partant':''}</div>${i===0&&q?`<div class="q">Quinté+ (${q.id}, ${E(q.lieu)}, ${H(q.depart)}) : publié à part.</div>`:''}`+PIED));
}
if(JV){
 const all=JV.courses.filter(c=>c.suivie&&!c.annulee),fin=all.filter(c=>c.prono?.modeles&&(c.arrivee||[]).length>=(c.prono.partants>10?5:3)),man=all.filter(c=>!c.prono),inc=all.filter(c=>c.prono&&!fin.includes(c));
 X=fin.map(c=>{const v=vue(c,c.prono),z=v.n>10?5:3,a=c.arrivee.slice(0,z),t=v.L.filter(x=>a.includes(x)).length,pub=(c.prono.modeles.find(m=>/^Le public/.test(m[0]))||[])[1],e=v.n>10?6:v.b;
  return{c,v,z,a,t,eg:pub&&pub.length>=e?[v.o.slice(0,e).filter(x=>a.includes(x)).length,pub.slice(0,e).filter(x=>a.includes(x)).length]:null,b4:v.o.slice(0,v.b).filter(x=>a.includes(x)).length}});
 const G=X.filter(x=>x.z===5),S=X.filter(x=>x.z===3),som=(l,f)=>l.reduce((s,x)=>s+f(x),0),F=x=>x.toFixed(1).replace('.',',');
 const niv=x=>x.z===5?(x.t===5?2:x.t===4?1:x.t===3?0:-1):(x.t===3?2:x.t===2?0:-1),st={2:'complet',1:'bien',0:'moyen','-1':'rate'};
 const res=x=>x.z===5?(x.t===5?'Les 5':`${x.t} sur 5`):(x.t===3?'Trio':`${x.t} sur 3`);
 const eG=G.filter(x=>x.eg),eS=S.filter(x=>x.eg),nous=som([...eG,...eS],x=>x.eg[0]),pub=som([...eG,...eS],x=>x.eg[1]);
 if(X.length){CO=[tete(`${Maj(dv)} · bilan de la veille`,`${pl(X.length,'course','courses')}, le bilan`)+`<p>Listes publiées avant chaque départ, réussites et échecs compris.</p></header><main class="b">
 ${G.length?`<h2>${pl(G.length,'course','courses')} de 11 partants et plus <small>nos 6 ou 8 chevaux, face aux 5 premiers</small></h2><div class="g"><div class="complet"><b>${G.filter(x=>x.t===5).length}</b>les 5 premiers</div><div class="bien"><b>${G.filter(x=>x.t===4).length}</b>4 sur 5</div><div class="moyen"><b>${G.filter(x=>x.t===3).length}</b>3 sur 5</div><div class="rate"><b>${G.filter(x=>x.t<3).length}</b>2 ou moins</div></div>`:''}
 ${S.length?`<h2>${pl(S.length,'course','courses')} de 10 partants et moins <small>nos 3 ou 4 bases, face aux 3 premiers</small></h2><div class="g g3"><div class="complet"><b>${S.filter(x=>x.t===3).length}</b>le trio</div><div class="moyen"><b>${S.filter(x=>x.t===2).length}</b>2 sur 3</div><div class="rate"><b>${S.filter(x=>x.t<2).length}</b>1 ou 0</div></div>`:''}
 <h2>Et le public ? <small>à nombre de chevaux égal</small></h2><div class="pu"><div><b>${nous}</b>arrivés trouvés<br>par nos modèles</div><div><b>${pub}</b>arrivés trouvés<br>par la cote</div></div><p class="n">${nous===pub?'Égalité sur la journée.':nous>pub?'Nos modèles devant sur la journée.':'Le public devant sur la journée.'} Une seule journée ne prouve rien.${man.length?` ${pl(man.length,'course','courses')} sans pronostic publié à temps.`:''}${inc.length?` Non comptée${inc.length>1?'s':''}, arrivée incomplète : ${inc.map(c=>`${c.id} ${E(c.lieu)}`).join(', ')}.`:''}</p></main>`+PIED];
 pages(X.map(x=>x.c)).forEach(({cs})=>DET.push(tete(`${Maj(dv)} · bilan de la veille`,E(cs[0].lieu))+`<p>En vert, nos chevaux arrivés, avec leur place.</p></header><main class="${cs.length>7?'se':''}">`+cs.map(c=>{const x=X.find(y=>y.c===c),np=[...(c.np||[]),...(c.npr||[])];
  return `<section><div class="t"><b>C${c.id.split('C')[1]}</b><span>Arrivée ${x.a.join(' - ')}</span><i>${c.quinte?'Quinté+, ':''}${pl(x.v.n,'partant','partants')}</i><s class="${st[niv(x)]}">${res(x)}</s></div><div class="k">${x.v.L.map(n=>{const i=x.a.indexOf(n);return `<u class="${i>=0?'ok':np.includes(n)?'np':''}">${n}${i>=0?`<sup>${i?i+1+'e':'1er'}</sup>`:''}</u>`}).join('')}</div></section>`}).join('')+`</main><div class="lg">Plus de 10 partants : comptés sur les 5 premiers. 10 et moins : sur les 3 premiers.</div>`+PIED))}
}
const P=[...CO,...PROG,...DET];
const POL=path.join(site,'outils/video-quinte/polices'),f=n=>fs.readFileSync(path.join(POL,n));
const css=`<!DOCTYPE html><meta charset=utf-8><style>${fs.readdirSync(POL).filter(x=>x.endsWith('.css')).map(x=>f(x).toString().replace(/url\(([^)]+)\)/g,(m,u)=>{const b=path.basename(u.replace(/['"]/g,''));return fs.existsSync(path.join(POL,b))?`url(data:font/woff2;base64,${f(b).toString('base64')})`:m})).join('')}
*{box-sizing:border-box;margin:0}body{font:500 30px/1.25 Archivo,Arial,sans-serif;color:#fff;background:#0f4a35;width:1080px;height:1350px;display:flex;flex-direction:column;overflow:hidden}
header{background:#d96a00;color:#1d0f00;padding:30px 48px 24px}header p{font-size:30px;font-weight:600}h1{font-size:76px;line-height:1.02;font-weight:800;font-stretch:85%;margin:4px 0 8px}
main{flex:1;min-height:0;padding:14px 48px 0;display:flex;flex-direction:column}section{flex:1;max-height:150px;min-height:0;display:flex;flex-direction:column;justify-content:center;gap:7px;border-bottom:2px solid #2b7257}section:last-child{border:0}
.t{display:flex;align-items:baseline;gap:18px;white-space:nowrap}.t b{font-size:36px;font-weight:800;color:#ffb066}.t span{font-size:32px;font-weight:700}.t i{font-style:normal;font-size:27px;color:#d8eade}.t s{margin-left:auto;text-decoration:none;font-size:28px;font-weight:800;border-radius:8px;padding:2px 14px}
.k{display:flex;gap:9px;align-items:center}u{text-decoration:none;display:inline-grid;grid-auto-flow:column;place-content:center;align-items:center;min-width:80px;height:54px;padding:0 9px;border-radius:9px;background:#1c6148;font-size:37px;font-weight:800;line-height:1}u.ba{background:#fff;color:#0f4a35;box-shadow:inset 0 0 0 5px #ff9a3d}u.ok{background:#b8f08c;color:#0b3a28;min-width:108px}u.np{text-decoration:line-through;opacity:.6}sup{font-size:21px;margin-left:5px;align-self:start;line-height:1;margin-top:3px}
.tg{margin-left:auto;display:flex;gap:8px;align-self:center}q{quotes:none;font-size:23px;font-weight:800;border-radius:7px;padding:2px 10px;line-height:1.2}.tk{background:#ffd84d;color:#2b0f45}.sk{background:#8a1c7c}.pk{background:#cfe3ff;color:#12305c}.dk{background:#c92a0e}.ek{background:#fff;color:#0f4a35}.se section{gap:3px}.se u{height:50px}.se .t b{font-size:33px;line-height:1.1}.se .t span{line-height:1.1}
em{font-style:normal;font-size:28px;font-weight:700;color:#ffc48a;margin-left:6px;white-space:nowrap}em.at{margin:0;color:#d8eade;font-weight:600}
.complet{background:#b8f08c;color:#0b3a28}.bien{background:#dff5c8;color:#0b3a28}.moyen{background:#ffd9a8;color:#3a1d00}.rate{background:#1c6148;color:#fff;box-shadow:inset 0 0 0 3px #7fae99}
.lg{padding:8px 48px 0;font-size:26px;font-weight:600}.lg u{min-width:44px;height:36px;font-size:24px;vertical-align:middle}.lg u.ba{box-shadow:inset 0 0 0 4px #ff9a3d}.q{padding:4px 48px 0;font-size:26px;font-weight:600;color:#ffc48a}
.b{gap:16px;padding-top:26px}h2{font-size:38px;font-weight:800}h2 small{display:block;font-size:28px;font-weight:500;color:#d8eade}.g{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.g3{grid-template-columns:repeat(3,1fr)}.g div,.pu div{border-radius:14px;padding:14px 8px 16px;text-align:center;font-weight:700;font-size:28px;line-height:1.15}.g b,.pu b{display:block;font-size:84px;line-height:1;font-weight:800}.pu{display:grid;grid-template-columns:1fr 1fr;gap:12px}.pu div{background:#1c6148}.n{font-size:29px;font-weight:600}
footer{padding:14px 48px 28px;font-size:30px}footer b{font-weight:800}footer span{font-size:26px}footer p{font-size:21px;color:#d8eade;margin-top:4px}</style>`;
if(!PROG.length&&!CO.length){console.error('rien à résumer');process.exit(1)}
(async()=>{fs.mkdirSync(out,{recursive:true});const b=await chromium.launch(NAV);let pb=0;const im=[];
 for(let i=0;i<P.length;i++){const g=await b.newPage({viewport:{width:1080,height:1350}});await g.setContent(css+P[i]);await g.evaluate(()=>document.fonts.ready);
  const d=await g.evaluate(()=>[...document.querySelectorAll('section,main,.k,.t,footer,header')].filter(e=>e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+3||e.getBoundingClientRect().bottom>1351).map(e=>e.tagName+'.'+e.className+' '+e.textContent.slice(0,40)));if(d.length){pb++;console.log('DÉBORDE',i+1,d)}
  const n=`${out}/${i+1}.png`;await g.screenshot({path:n});im.push(fs.readFileSync(n).toString('base64'));await g.close()}
 const g=await b.newPage();await g.setContent(`<style>*{margin:0}img{display:block;width:1080px;height:1350px;break-after:page}img:last-child{break-after:auto}</style>`+im.map(x=>`<img src="data:image/png;base64,${x}">`).join(''));await g.pdf({path:`${out}/resume.pdf`,width:'1080px',height:'1350px',printBackground:true});
 await b.close();fs.writeFileSync(out+'/info.json',JSON.stringify({date:jourD,veille:CO.length?veille:null,pages:P.length,bilan:CO.length,programme:PROG.length,detail:DET.length,courses:X.length}));console.log(P.length,'pages,',pb,'débordement(s)');if(pb)console.log('::warning::texte trop long dans le résumé')})();
