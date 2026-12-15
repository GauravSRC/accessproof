// Capture only the public, illustrated walkthrough in a new anonymous browser.
import { createRequire } from 'node:module';
import { mkdir, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
const { chromium } = createRequire(new URL('../../apps/web/package.json', import.meta.url))('playwright');
const out = resolve('docs/presentation/media');
const raw = resolve('.local/media');
const origin = 'https://accessproof-dun.vercel.app';
await Promise.all([out,raw].map(dir=>mkdir(dir,{recursive:true})));
const browser = await chromium.launch({timeout:90000});
const viewport = {width:1440,height:810};
async function home(ctx) {
  const page = await ctx.newPage();
  const response = await page.goto(origin,{waitUntil:'networkidle',timeout:90000});
  if (!response.ok() || page.url() !== origin+'/') throw Error('Unexpected public page');
  await page.evaluate(()=>document.fonts.ready);
  await page.getByText('Synthetic demo',{exact:true}).waitFor();
  return page;
}
const state = (page,name) => page.getByRole('button',{name, exact:true});
try {
  const still = await browser.newContext({viewport,deviceScaleFactor:2,reducedMotion:'reduce'});
  const page = await home(still);
  await page.screenshot({path:resolve(out,'homepage.png')});
  for(const name of ['Reference','Chair','Low light']) {
    await state(page,name).click();
    await page.mouse.move(55,50);
    await page.waitForTimeout(400);
    const key = name.toLowerCase().replace(' ','-');
    const demo = page.locator('#walkthrough');
    await demo.screenshot({path:resolve(out,key+'.png')});
    await demo.locator('svg[role="img"]').screenshot({path:resolve(out,key+'-scene.png')});
  }
  await still.close();
  const recorded = await browser.newContext({viewport,recordVideo:{dir:raw,size:viewport}});
  const time = Date.now();
  const live = await home(recorded);
  const marks = {};
  for(const name of ['Reference','Chair','Low light','Reference']) {
    await state(live,name).hover();
    await live.waitForTimeout(300);
    await state(live,name).click();
    await live.mouse.move(50,50);
    marks[Object.keys(marks).length]=[name,(Date.now()-time)/1000];
    await live.waitForTimeout(6400);
  }
  await live.getByRole('navigation').getByText('How it works').click();
  await live.waitForTimeout(4500);
  const video=live.video();
  await recorded.close();
  await video.saveAs(resolve(raw,'walkthrough.webm'));
  await video.delete();
  await writeFile(resolve(raw,'marks.json'),JSON.stringify(marks,null,2));
  console.log('Captured public site',marks);
} finally {await browser.close();}
