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
 console.log('RC11 ENGINE:',await page.evaluate(()=>Object.keys(window).filter(k=>/building|sprite|unit|mortar|attack|battle|dead|death|drawCivil|enemy|art|bounds|turret|shot|damage|combat/i.test(k)&&typeof window[k]==='function').map(k=>[k,String(window[k]).slice(0,16000)])));
 console.log('RC11 ART:',await page.evaluate(()=>({unitArt:typeof unitArt==='undefined'?null:unitArt,unitBounds:typeof unitBounds==='undefined'?null:unitBounds})));
 console.log('RC12 HOOKS:',await page.evaluate(()=>Object.keys(window).filter(k=>/defen|raid|siege|upgrade|place|build|spawn|tick|fresh|home|finish|start|step/i.test(k)&&typeof window[k]==='function').map(k=>[k,String(window[k]).slice(0,18000)])));
 console.log('RC12 STATE:',await page.evaluate(()=>JSON.stringify({s,N,mode})));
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
 const territory=await page.evaluate(async()=>{const old=JSON.stringify(s);try{for(let l=1;l<=6;l++){s.b=[{t:'hall',x:4,y:4,l}];await new Promise(r=>setTimeout(r,350));if(N!==8+2*l)throw Error('Territory mismatch '+l+': '+N)}return 'RC12 territory expansion passed'}finally{s=JSON.parse(old);home();save()}});
 console.log(territory);
 const raid=await page.evaluate(async()=>{const old=JSON.stringify(s);try{s.b=[{t:'hall',x:4,y:4,l:1}];s.raid12={remaining:0,count:3,directions:['north','east'],army:['goblin','goblin','goblin']};hideRoyal();home();await new Promise(r=>setTimeout(r,1600));if(mode!=='defense')throw Error('Automatic raid did not start: '+mode);const enemies=units.filter(u=>u.enemy);if(enemies.length!==3)throw Error('Unexpected enemy count '+enemies.length);return 'RC12 automatic raid and enemy count passed'}finally{mode='home';units=[];s=JSON.parse(old);home();save()}});
 console.log(raid);
 const combat=await page.evaluate(async()=>{const old=JSON.stringify(s);try{s.b=[{t:'hall',x:4,y:4,l:2},{t:'tower',x:4,y:6,l:2},{t:'mortar',x:6,y:4,l:2}];s.raid12={remaining:0,count:1,directions:['north'],army:['goblin']};hideRoyal();home();await new Promise(r=>setTimeout(r,1600));if(mode!=='defense')throw Error('Combat raid not started');const enemy=units.find(u=>u.enemy),tower=en.find(b=>b.t==='tower'),mortar=en.find(b=>b.t==='mortar');if(!enemy||!tower||!mortar)throw Error('Missing combat actors');enemy.x=tower.x;enemy.y=tower.y+.5;enemy.hp=enemy.max=10000;tower.cd=0;mortar.cd=100;let hp=enemy.hp;step();if(enemy.hp>=hp)throw Error('Tower failed to damage enemy');enemy.x=mortar.x;enemy.y=mortar.y+.5;tower.cd=100;mortar.cd=0;hp=enemy.hp;step();if(enemy.hp>=hp)throw Error('Mortar failed to damage enemy');let gold=s.g;enemy.hp=0;step();if(mode!=='home'||s.g!==gold+150||!(s.raid12.remaining>0))throw Error('Victory reward or next raid failed');return 'RC12 tower, mortar, victory reward and next raid passed'}finally{mode='home';units=[];s=JSON.parse(old);home();save()}});
 console.log(combat);
 console.log('RC12 ARMY ENGINE:',await page.evaluate(()=>({functions:Object.keys(window).filter(k=>typeof window[k]==='function').filter(k=>/army|barrack|recruit|queue|train|troop|camp|capacity/i.test(k+' '+String(window[k]))).map(k=>[k,String(window[k]).slice(0,14000)]),state:JSON.stringify(s),units:U})));
 console.log('RC12 ECONOMY:',await page.evaluate(()=>Object.keys(window).filter(k=>/income|resource|train|collect|produce|econom|job|capacity|housing|population|spend/i.test(k)&&typeof window[k]==='function').map(k=>[k,String(window[k]).slice(0,12000)])));
 const repair=await page.evaluate(()=>{const old=JSON.stringify(s);try{s.b=[{t:'hall',x:4,y:4,l:2,condition12:.5}];s.g=s.w=10000;const b=s.b[0];if(!repairBuilding12(b))throw Error('Repair start failed');b.repair12=Date.now()-1;completeJobs();if(b.condition12!==1||b.repair12)throw Error('Repair completion failed');return 'RC12 repair passed'}finally{s=JSON.parse(old);home();save()}});
 console.log(repair);
 console.log(await page.evaluate(()=>{const old=JSON.stringify(s);try{for(let l=1;l<=6;l++){s.b=[{t:'mine',l,x:1,y:1},{t:'wood',l,x:3,y:3},{t:'farm',l,x:5,y:5}];s.g=s.w=s.f=0;income(4);const m=1+(l-1)*.25;if(s.g!==8*m||s.w!==8*m||s.f!==4*m)throw Error('Production mismatch '+l);s.b[0].condition12=.5;s.b[1].condition12=0;s.g=s.w=s.f=0;income(4);if(s.g!==4*m||s.w!==0)throw Error('Damage production mismatch '+l)}return 'RC12 economy all levels and damage passed'}finally{s=JSON.parse(old);home();save()}}));
 console.log(await page.evaluate(()=>{const old=JSON.stringify(s);try{const a={t:'barracks',l:1,x:2,y:2},b={t:'barracks',l:6,x:5,y:5};s.b=[a,b];s.g=s.f=10000;s.army=Object.fromEntries(friendly.map(k=>[k,0]));if(cap()!==52||trainingDuration12(b,'sword')>=trainingDuration12(a,'sword'))throw Error('Barracks scaling failed');if(!queueUnit12(a,'sword')||!queueUnit12(b,'sword')||queuedCount()!==2)throw Error('Parallel queues failed');b.condition12=0;if(queueUnit12(b,'sword')||cap()!==16)throw Error('Destroyed barracks still active');return 'RC12 barracks speed, capacity and parallel queues passed'}finally{s=JSON.parse(old);home();save()}}));
 await page.evaluate(()=>{const old=JSON.stringify(s);window.visualBackup12=old;s.b=[{t:'hall',x:4,y:4,l:4},{t:'house',x:2,y:2,l:2,condition12:.35},{t:'mine',x:6,y:6,l:3,condition12:0}];home();if(buildingStatus12(s.b[1]).condition!==.35)throw Error('Visual state mismatch')});
 await page.waitForTimeout(500);await page.screenshot({path:'smoke-world.png'});await page.evaluate(()=>{s=JSON.parse(window.visualBackup12);home();save()});
 console.log(await page.evaluate(()=>{const b={l:1,training:[{k:'sword',start:1000,end:5000},{k:'bow',start:5000,end:9000}]};const a=trainingProgress12(b,'sword',3000),q=trainingProgress12(b,'bow',3000);if(a.progress!==.5||a.seconds!==2||!a.active||q.active||q.progress!==0||q.count!==1)throw Error('Training progress mismatch');return 'RC12 training progress and waiting queue passed'}));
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
 console.log(result);
 const backup=await page.evaluate(()=>{
 const c=window.confirm,a=window.alert;let alerts=[];window.confirm=()=>true;window.alert=m=>alerts.push(m);
 try{
 backup10();const t=document.getElementById('backupText10');t.value='invalid';import10();
 if(readSlot10(3)||!alerts.length)throw Error('Invalid import accepted');
 const v=JSON.parse(JSON.stringify(s));v.g=67890;t.value=JSON.stringify(v);import10();
 if(readSlot10(3)?.g!==67890)throw Error('Import failed');
 backup10();document.getElementById('backupText10').value=JSON.stringify({...v,g:99999});import10();
 if(readSlot10(3)?.g!==67890||readSlot10(1)?.g!==12345||readSlot10(2)?.g!==54321)throw Error('Import overwrote slots');
 hideRoyal();return 'JSON import validation and full-slot protection passed';
 }finally{window.confirm=c;window.alert=a;}
 });console.log(backup);
 if(errors.length)throw Error(JSON.stringify(errors));
 }
 }finally{await browser.close();server.close();}
})().catch(e=>{console.error(e);server.close();process.exitCode=1;});
