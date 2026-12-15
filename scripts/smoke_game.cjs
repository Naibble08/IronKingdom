const { chromium } = require('playwright');
const path = require('node:path');
const http=require('node:http'),fs=require('node:fs');
const root=path.resolve('app/src/main/assets');
const server=http.createServer((req,res)=>{const p=path.resolve(root,'.'+decodeURIComponent(new URL(req.url,'http://localhost').pathname));if(!p.startsWith(root+path.sep)){res.writeHead(403);return res.end();}const types={'.html':'text/html','.png':'image/png','.webp':'image/webp','.js':'text/javascript','.css':'text/css','.mp3':'audio/mpeg'};fs.readFile(p,(err,data)=>{res.writeHead(err?404:200,{'Content-Type':types[path.extname(p)]||'application/octet-stream'});res.end(err?'Not found':data);});});
(async()=>{
 await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 try{
 const page=await browser.newPage({viewport:{width:960,height:432},deviceScaleFactor:2,isMobile:true,hasTouch:true});
 const errors=[];
 page.on('pageerror',e=>errors.push(e.message));
 page.on('requestfailed',r=>errors.push(r.url()+': '+r.failure()?.errorText));
 await page.goto('http://127.0.0.1:'+server.address().port+'/index.html',{waitUntil:'load'});
 await page.waitForTimeout(3500);
 await page.screenshot({path:'smoke-start.png'});
 const state=await page.evaluate(()=>({canvas:document.querySelectorAll('canvas').length,menu:[...document.querySelectorAll('.royalOverlay')].some(e=>!e.hidden&&getComputedStyle(e).display!=='none'&&e.getBoundingClientRect().width>0)}));
 console.log(JSON.stringify({state,errors}));
 if(!state.canvas||!state.menu||errors.length)throw new Error('Startup smoke test failed: '+JSON.stringify({state,errors}));
 console.log('SAVE API:',await page.evaluate(()=>({storage:Object.keys(localStorage),menu:typeof showRoyalMenu==='function'?showRoyalMenu.toString():null,functions:Object.keys(window).filter(k=>/save|load|reset|newGame|royal/i.test(k)).filter(k=>typeof window[k]==='function').map(k=>[k,String(window[k]).slice(0,3500)])})));
 const menu=page.locator('.royalOverlay:visible').first();
 const buttons=await menu.locator('button').allTextContents();
 console.log('Menu buttons:',JSON.stringify(buttons));
 const start=menu.locator('button').filter({hasText:/продолжить|новая игра|начать игру|играть|войти в игру/i}).first();
 if(!await start.count())throw new Error('No recognized game entry button: '+JSON.stringify(buttons));
 await start.click();
 await page.waitForTimeout(2000);
 await page.screenshot({path:'smoke-world.png'});
 const world=await page.evaluate(()=>({map:!!document.querySelector('#map')?.getBoundingClientRect().width,menu:[...document.querySelectorAll('.royalOverlay')].some(e=>!e.hidden&&getComputedStyle(e).display!=='none'&&e.getBoundingClientRect().width>0)}));
 console.log(JSON.stringify({world,errors}));
 if(!world.map||world.menu||errors.length)throw new Error('World entry failed: '+JSON.stringify({world,errors}));
 if(await page.evaluate(()=>typeof writeSlot10==='function')){
 const result=await page.evaluate(()=>{
 const original=JSON.stringify(s);s.g=12345;
 if(!writeSlot10(1))throw Error('Slot write failed');
 s.g=54321;if(!writeSlot10(2))throw Error('Second slot failed');
 const confirmOriginal=window.confirm;window.confirm=()=>true;
 try{newGame10();if(s.g===54321)throw Error('Reset failed');
 if(readSlot10(1)?.g!==12345||readSlot10(2)?.g!==54321)throw Error('Slots lost on reset');
 if(!restoreSlot10(1)||s.g!==12345)throw Error('Restore failed');
 if(JSON.parse(localStorage.getItem('ironKingdom04')).g!==12345)throw Error('Autosave mismatch');
 return 'Save/reset/restore passed';
 }finally{window.confirm=confirmOriginal;s=JSON.parse(original);save();home();}
 });
 console.log(result);if(errors.length)throw Error(JSON.stringify(errors));
 }
 }finally{await browser.close();server.close();}
})().catch(e=>{console.error(e);server.close();process.exitCode=1;});
