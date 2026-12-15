// Local/cloud data boundary diagram only. No hosted data or accounts.
import {createRequire} from 'node:module';
const {chromium}=createRequire(new URL('../../apps/web/package.json',import.meta.url))('playwright');
const browser=await chromium.launch({timeout:90000});
try {
 const page=await browser.newPage({viewport:{width:1000,height:282},deviceScaleFactor:2});
 await page.setContent(`<!DOCTYPE html><meta charset="utf-8">
 <style>
 body{margin:0;color:#103239;font:21px/1.2 Arial;display:flex;align-items:center;gap:10px}
 section{padding:19px;width:358px;box-sizing:border-box;background:#dceee6;height:282px}
 h2{font:bold 27px Georgia;margin:0 0 18px}
 p{margin:12px 0 0;padding:10px 0 0;border-top:1px solid #94afa8}
 div{text-align:center;width:264px;color:#00665d}
 svg{display:block;margin:12px auto 20px}
 .team{background:#103239;color:#fff} .team p{border-color:#467171}
 </style>
 <section><h2>On the phone</h2>
 <p>Preview frames are processed on the device.</p>
 <p>Private files and the local index preserve reviewed visits.</p>
 <p>The queue keeps identity and destination for retry.</p></section>
 <div><strong>Operator approval</strong>
 <svg width="216" height="26"><path d="M0 10H190V0L216 13 190 26V16H0Z" fill="#00665d"/></svg>
 Two JPEGs and the<br>reviewed record</div>
 <section class="team"><h2>In the workspace</h2>
 <p>Sign-in establishes the user and workspace membership.</p>
 <p>Private storage holds the selected pair of images.</p>
 <p>Authorised reviewers see completed comparisons.</p></section>`);
 await page.screenshot({path:'docs/presentation/media/data.png'});
}finally{await browser.close()}
