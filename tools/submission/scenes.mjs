// Design the film's title, diagram and caption layers without recording any protected view.
import { createRequire } from 'node:module';
import { readFile,writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
const {chromium}=createRequire(new URL('../../apps/web/package.json',import.meta.url))('playwright');
const media='.local/media/';
const shots=JSON.parse(await readFile(media+'shots.json','utf8'));
const asset=n=>pathToFileURL(resolve('docs/presentation/media/'+n+'.png')).href;
const css=`
*{box-sizing:border-box}body{width:1920px;height:1080px;margin:0;background:#f9f8f0;color:#103239;--accent:#00665d;font-family:Arial;overflow:hidden}
body.dark{background:#0c3037;color:#fff;--accent:#9ae7cb}
header{margin:0 93px;height:120px;display:flex;align-items:center;border-bottom:2px solid #829c9160}
header b{font-size:34px}header span{margin-left:auto;font-size:24px;letter-spacing:3px;color:var(--accent);font-weight:700}
header i{margin-right:20px;width:40px;height:40px;background:linear-gradient(var(--accent),var(--accent)) center/12px 12px no-repeat; border:6px dashed var(--accent)}
section{height:795px;margin:0 96px;display:flex;gap:72px;align-items:center}
article{flex:1}h1,h2,p{margin:0}h1{font: bold 78px/1.10 Georgia;letter-spacing:-2px}
h2{font: bold 63px/1.1 Georgia;margin-bottom:25px}
p{font: 39px/1.3 Arial}strong{color:var(--accent)}
.eyebrow{color:var(--accent);font-size:27px;font-weight:bold;letter-spacing:3px;margin:0 0 27px;text-transform:uppercase}
.k{font-size:32px;margin-top:24px;color:var(--accent);font-weight:bold}
figure{width:850px;text-align:center;margin:0}
figure img{display:block;width:100%;height:597px;object-fit:contain}
figcaption{font:26px Arial;margin-top:18px}
.list{margin-top:36px}
.step{font-size:35px;line-height:1.15;padding:17px 0 17px 23px;border-left:7px solid transparent;margin-top:8px;}
.step.active{color:#113038;border-color:#e19938;background:#ffda93;font-weight:700}
.full{width:100%}.center{text-align:center}
.cards{display:flex;align-items:stretch;gap:23px;margin:55px 0 42px}
.tile{flex:1;padding:37px 28px 36px;min-height:210px;text-align:left;color:#0f3037;background:#dceee6}
.tile b{display:block;font:bold 42px/1.13 Georgia;margin:21px 0}
.tile span{display:block;font:32px/1.25 Arial}
.tile.active{background:#ffc76a}
.tile small{font-size:25px;font-weight:bold;color:#00564e}
.note{font-size:35px;line-height:1.27}
footer{position:absolute;z-index:1;bottom:0;width:100%;height:158px;background:#081f26}
.logo{font-size:103px;letter-spacing:-4px}
a{display:block;color:inherit;text-decoration:none;font-size:37px;margin:27px 0;font-weight:700}
`;
const art=(n,c='Public web illustration   /   Library ramp')=>`<figure><img src="${asset(n)}"><figcaption>${c}</figcaption></figure>`;
const list=(h,steps,k,img,legend)=>`<article><h2>${h}</h2><div class="list">${steps.map((s,i)=>`<div class="step ${k===i?'active':''}">${s}</div>`).join('')}</div></article>`+art(img,legend);
function flow(h,cols,k,sub){
 return `<div class="full"><h2>${h}</h2><div class="cards">${cols.map(([a,b],i)=>`<div class="tile ${k===i?'active':''}"><small>0${i+1}</small><b>${a}</b><span>${b}</span></div>`).join('')}</div><p class="note">${sub}</p></div>`;
}
const scenes=[
 k=>`<article><div class="eyebrow">Offline AI for Android</div><h1 class="logo">AccessProof</h1><p style="margin-top:52px;font-size:50px">${['A new chair at the library ramp.','Did the chair move, or did the camera?','Can the next shift compare both views?','Repeat the view. Review the change.'][k]}</p><p class="k">Team outlier   /   Gaurav Singh</p></article>`+art(k===1?'reference-scene':'chair-scene'),
 k=>'<div></div>',
 k=>list('Set a checkpoint',['Name the entrance','Trace the inspection area','Use the same area next time','Check clearance in person'],k,'reference-scene'),
 k=>list('Match the view',['Use the saved overlay','Match the doorway and rails','Confirm the marked area','Check the edges of the frame'],k,'reference-scene'),
 k=>list('When to retake',['Check light, focus and motion','Too dark? Add light.','Movement? Realign and restart.','Field calibration is pending.'],k,k===2?'reference':'low-light'),
 k=>flow('What runs on the phone?',[
 ['Local model','EfficientDet-Lite0 INT8 on LiteRT'],['Two classes','Chairs and bicycles only'],['One call','No parallel model calls'],['180 ms','Minimum gap between selected frames']],Math.min(k,3),'The interval controls scheduling. Actual response time needs a handset measurement.'),
 k=>`<article class="center"><h2>Five views, one review image</h2><img style="width:1680px;margin:49px 0 36px" src="${asset('selection')}"><p><strong>${['Five suitable observations','Group repeated sightings within the scan','Keep the view with the most candidates','A brief sighting in another frame can be lost'][k]}</strong></p><div class="k">Illustrative sequence   /   No measured results</div></article>`,
 k=>list('A person decides',['Inspect the whole photograph','Check a candidate in context','Look beyond supported objects','Correct or add a manual note'],k,k===2?'reference':'chair'),
 k=>flow('A record for the next shift',[
 ['Save','Two images and the capture time'],['Separate','Machine state and human decision'],['Compare','Reopen the visit beside the reference'],['Offline','No account needed for local history']],k,'Records stay in app storage. Removing the app can erase local history.'),
 k=>flow('Sharing is optional',[
 ['Choose','Sign in and select a workspace'],['Approve','Send the record and both photos'],['Interrupt','One file leaves the visit incomplete'],['Retry','Use the original identity and visit']],k,'Only completed visits appear in the team review list.'),
 k=>flow('What we verified',[
 ['Hosted test','Two accounts and two synthetic JPEGs'],['Denied','No workspace access before invitation'],['Granted','Both files decoded after an owner grant'],['Emulator','Offline capture through saved history']],k,'Phone upload and field performance still need a physical device.'),
 k=>`<article class="center"><div class="eyebrow">Proposed study   /   No field results</div><h2>Eight checkpoints, ten clips each</h2><img style="width:1670px;margin:46px 0" src="${asset('allocation')}"><p><strong>${['First, validate capture and upload on a phone.','Keep all clips from each location together.','Compare usable records across three methods.','Measure retakes, review time, heat and battery use.'][k]}</strong></p></article>`,
 k=>`<article><div class="eyebrow">Team outlier   /   Open Innovation</div><h1>AccessProof</h1><a>accessproof-dun.vercel.app</a><a>github.com/GauravSRC/accessproof</a><p class="note" style="margin-top:62px">A person still checks the route. The app cannot certify accessibility.</p></article>`+art('homepage','Public website   /   Synthetic walkthrough')
];
const browser=await chromium.launch({timeout:90000});
try {
 const page=await browser.newPage({viewport:{width:1920,height:1080}});
 const file=resolve(media,'scene.html');
 for(const [i,shot] of shots.entries()){
  for(let k=0;k<shot.lines.length;k++){
   if(i===1 && k>0)continue;
   const name=shot.title.split(' / ')[1];
   const pageBody=`<!doctype html><meta charset="UTF-8"><style>${css}</style><body class="${[0,1,4,5,8,10,12].includes(i)?'dark':''}"><header><i></i><b>AccessProof</b><span>${i===1?'PUBLIC WEBSITE RECORDING   /   SYNTHETIC SCENES':('CONCEPT WALKTHROUGH    /    '+String(i+1).padStart(2,'0')+'     '+name.toUpperCase())}</span></header><section>${scenes[i](k)}</section><footer></footer></body>`;
   await writeFile(file,pageBody);
   await page.goto(pathToFileURL(file).href);
   const valid=await page.evaluate(()=>[...document.images].every(img=>img.complete&&img.naturalWidth>0)&&[...document.querySelectorAll('section>*')].every(el=>el.getBoundingClientRect().bottom<922 && el.getBoundingClientRect().top>=119));
   if(!valid)throw Error('Check image or overflow at scene '+i+' line '+k);
   await page.screenshot({path:media+'stage-'+i+'-'+k+'.png'});
  }
 }
}finally{await browser.close()}
