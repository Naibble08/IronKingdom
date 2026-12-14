from pathlib import Path
p=Path('app/src/main/assets/index.html')
s=p.read_text()
old='completeJobs();setInterval(completeJobs,250);home();draw();showRoyalMenu();'
assert s.count(old)==1
s=s.replace(old,'')
s=s.replace('width=device-width,initial-scale=1','width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no')
s=s.replace('Kingdom Management · 2.5','Kingdom Management · 4.0 RC2')
s=s.replace('4.0 RC1 — Release Candidate','4.0 RC2')
s=s.replace('<small>2.3</small>','<small>4.0 RC2</small>')
s += """
<style>
html,body{overscroll-behavior:none;touch-action:manipulation;-webkit-text-size-adjust:100%}
#map{touch-action:none}
body>nav,body>section:not([id]){padding:5px 10px 7px!important;border-radius:12px 12px 0 0!important}
body>nav button,#actions .ikTile{width:clamp(70px,12vw,108px)!important;height:clamp(54px,18dvh,76px)!important;min-width:70px!important;margin:0!important;gap:2px!important;font-size:12px!important}
body>nav button canvas,#actions .ikTile canvas{height:52%!important;width:100%!important;background:transparent!important}
#actions{gap:7px!important;align-items:center!important}
#hudToast{bottom:clamp(78px,23dvh,100px)!important}
.royalOverlay{z-index:100000!important}
.royalOverlay[hidden]{display:none!important}
</style>
<script>
(function(){
 const start=()=>{completeJobs();setInterval(completeJobs,250);home();fitScreen();resetCamera();showRoyalMenu();requestAnimationFrame(engineFrame310);};
 if(document.readyState==='complete')start();else window.addEventListener('load',start,{once:true});
})();
</script>
"""
p.write_text(s)
g=Path('app/build.gradle')
s=g.read_text().replace('versionCode 40','versionCode 41').replace('4.0-rc1','4.0-rc2')
g.write_text(s)
