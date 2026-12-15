from pathlib import Path
import re,subprocess,tempfile
p=Path('app/src/main/assets/index.html')
s=p.read_text()
old="""const shadow=ctx.createRadialGradient(x,y+24,3,x,y+24,34);
 shadow.addColorStop(0,'rgba(18,24,18,.27)');
 shadow.addColorStop(1,'rgba(18,24,18,0)');
 ctx.translate(x,y+24);ctx.scale(1,.48);ctx.translate(-x,-y-24);
 ctx.fillStyle=shadow;ctx.fillRect(x-34,y-10,68,68);"""
new="""ctx.drawImage(shadowSprite,x-34,y+24-16.32,68,32.64);"""
assert s.count(old)==1
s=s.replace(old,new)
old="const oldBuilding=building;\nbuilding=function(o){"
assert s.count(old)==1
s=s.replace(old,"""function radialSprite(color,alpha){
 const c=document.createElement('canvas');c.width=c.height=128;
 const g=c.getContext('2d'),r=g.createRadialGradient(64,64,5,64,64,64);
 r.addColorStop(0,'rgba('+color+','+alpha+')');r.addColorStop(1,'rgba('+color+',0)');
 g.fillStyle=r;g.fillRect(0,0,128,128);return c;
}
const shadowSprite=radialSprite('18,24,18',.27),dustSprite=radialSprite('220,192,144',.25);
const oldBuilding=building;
building=function(o){""")
old="""const g=ctx.createRadialGradient(px,py,0,px,py,r);
 g.addColorStop(0,'rgba(220,192,144,'+(.25*(1-a))+')');
 g.addColorStop(1,'rgba(220,192,144,0)');
 ctx.fillStyle=g;ctx.fillRect(px-r,py-r,r*2,r*2);"""
assert s.count(old)==1
s=s.replace(old,"ctx.globalAlpha=1-a;ctx.drawImage(dustSprite,px-r,py-r,r*2,r*2);")
s=s.replace('4.0 RC8','4.0 RC9')
s+="""
<script>
(function(){
const badge=document.createElement('div');
badge.textContent='FPS';badge.style.cssText='position:fixed;top:3px;left:50%;transform:translateX(-50%);z-index:99999;background:#142018d9;color:#b9efb2;font:11px monospace;padding:3px 7px;border-radius:5px;pointer-events:none;display:none';
document.body.appendChild(badge);
let enabled=false,frames=0,start=0,request=0;
function sample(t){if(!enabled)return;if(!start)start=t;frames++;if(t-start>=1000){badge.textContent=Math.round(frames*1000/(t-start))+' FPS';frames=0;start=t;}request=requestAnimationFrame(sample);}
let taps=0,last=0;
document.addEventListener('pointerup',e=>{if(e.clientY>32||Math.abs(e.clientX-innerWidth/2)>45)return;const t=performance.now();taps=t-last<500?taps+1:1;last=t;if(taps!==3)return;taps=0;enabled=!enabled;badge.style.display=enabled?'block':'none';cancelAnimationFrame(request);frames=0;start=0;if(enabled)request=requestAnimationFrame(sample);},{passive:true});
})();
</script>
"""
for script in re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>',s,re.S):
 with tempfile.NamedTemporaryFile(suffix='.js',mode='w') as f:
  f.write(script);f.flush();subprocess.run(['node','--check',f.name],check=True)
p.write_text(s)
g=Path('app/build.gradle')
g.write_text(g.read_text().replace('versionCode 47','versionCode 48').replace('4.0-rc8','4.0-rc9'))
