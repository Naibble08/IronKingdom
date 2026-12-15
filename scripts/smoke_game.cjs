const { chromium } = require('playwright');
const path = require('node:path');
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 try{
 const page=await browser.newPage({viewport:{width:960,height:432},deviceScaleFactor:2,isMobile:true,hasTouch:true});
 const errors=[];
 page.on('pageerror',e=>errors.push(e.message));
 page.on('requestfailed',r=>errors.push(r.url()+': '+r.failure()?.errorText));
 await page.goto('file://'+path.resolve('app/src/main/assets/index.html'),{waitUntil:'load'});
 await page.waitForTimeout(3500);
 await page.screenshot({path:'smoke-start.png'});
 const state=await page.evaluate(()=>({canvas:document.querySelectorAll('canvas').length,menu:[...document.querySelectorAll('.royalOverlay')].some(e=>!e.hidden&&getComputedStyle(e).display!=='none'&&e.getBoundingClientRect().width>0)}));
 console.log(JSON.stringify({state,errors}));
 if(!state.canvas||!state.menu||errors.length)throw new Error('Startup smoke test failed: '+JSON.stringify({state,errors}));
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
