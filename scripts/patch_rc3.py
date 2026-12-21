from pathlib import Path
import re
from PIL import Image, ImageFilter
p=Path('app/src/main/assets/index.html')
s=p.read_text()
# Repair interior opacity, preserving antialiased silhouettes and transparent gaps.
names=set(re.findall(r'assets/[a-f0-9]+\.png',s[s.index('const unitArt='):s.index('const unitBounds=')]))
names.update(re.findall(r'assets/[a-f0-9]+\.png',s[s.index('"magic": ['):s.index('"ballista": [')]))
names.add('assets/689058a333818b24f05d.webp')
for name in sorted(names):
    f=p.parent/name
    im=Image.open(f).convert('RGBA')
    a=im.getchannel('A')
    interior=a.point(lambda v:255 if v>=96 else 0).filter(ImageFilter.MinFilter(3))
    # Recover coherent translucent interiors without filling transparent gaps.
    support=a.point(lambda v:255 if v>=40 else 0).filter(ImageFilter.MinFilter(3))
    a.putdata([255 if inside or (core and v>=40) else v for v,inside,core in zip(a.getdata(),interior.getdata(),support.getdata())])
    im.putalpha(a)
    im.save(f, **({'lossless':True} if f.suffix=='.webp' else {}))
    print('Repaired',name)
# Capture original renderer and asset anchors for ground alignment diagnostics.
for token in ('function building(', 'function pos(', 'function draw(', 'function sprite('):
    i=s.find(token)
    if i>=0: print('GROUND_RENDER_SOURCE',token,s[i:i+8500])
# Isolate drawing state between world objects.
s=s.replace('ctx.setTransform(1,0,0,1,0,0);ctx.clearRect','ctx.globalAlpha=1;ctx.globalCompositeOperation="source-over";ctx.filter="none";ctx.setTransform(1,0,0,1,0,0);ctx.clearRect',1)
# Replace flat hand overlays with shaded props, keeping original character art.
start=s.index('let swing=o.route.length?',s.index('function drawCivil(o)'))
end=s.index('ctx.restore();ctx.restore()}',start)
s=s[:start]+'''let swing=o.route.length?Math.sin(o.phase)*.14:o.stage==='work'?Math.sin(performance.now()/180)*.55:0;
ctx.save();ctx.translate(8,-17);ctx.rotate(swing);
function prop(points,colors){let g=ctx.createLinearGradient(-7,-15,8,8);colors.forEach((c,i)=>g.addColorStop(i/(colors.length-1),c));ctx.beginPath();points.forEach(([a,b],i)=>i?ctx.lineTo(a,b):ctx.moveTo(a,b));ctx.closePath();ctx.fillStyle=g;ctx.fill();ctx.strokeStyle='#473b30';ctx.lineWidth=.7;ctx.stroke();}
if(o.cargo){prop([[-7,-4],[5,-6],[8,-2],[7,6],[-5,8],[-8,4]],['#e1b77b','#a47743','#604326']);line([[-5,-3],[-4,6]],'#e6c18a',1);line([[3,-4],[4,5]],'#79502e',1);}
else if(role<3||role===5){prop([[-1,9],[1,9],[2,-12],[-1,-13]],['#e0b67c','#9b6636','#50331e']);let metal=['#f4f5eb','#a6b8c0','#56616c'];if(role===0){prop([[-7,-13],[7,-13],[7,-9],[-7,-9]],metal);for(let j=-5;j<=5;j+=5)prop([[j-1,-10],[j+1,-10],[j+1,-5],[j-1,-5]],metal);}else if(role===1){prop([[-9,-9],[-5,-14],[2,-15],[9,-9],[3,-11],[-3,-11]],metal);}else if(role===2){prop([[0,-14],[8,-16],[10,-10],[7,-5],[0,-8]],metal);}else{prop([[-6,-15],[6,-15],[8,-9],[-6,-8]],metal);}}
else if(role===3){let g=ctx.createRadialGradient(-2,-6,1,0,-3,6);g.addColorStop(0,'#f6d8ff');g.addColorStop(.4,'#b963ed');g.addColorStop(1,'#53257c');ellipse(0,-3,5,6,g);}
else if(role===4){prop([[-6,-8],[6,-8],[5,2],[0,7],[-5,2]],['#ffe7a0','#b58331','#634722']);prop([[-4,-6],[4,-6],[3,1],[0,4],[-3,1]],['#91c3f2','#376bb0','#19365d']);}
''' +s[end:]
# Visible construction countdown and completion burst; retain scaffold and original timing.
s += """
<script>
(function(){
const originalConstruction=drawConstruction;
drawConstruction=function(o){ctx.save();ctx.globalAlpha=1;originalConstruction(o);let [x,y]=pos(o.x,o.y);y+=25;let seconds=Math.max(0,Math.ceil((o.ready-Date.now())/1000));ctx.fillStyle='#30291e';ctx.fillRect(x-28,y-88,56,17);ctx.strokeStyle='#d5ac63';ctx.strokeRect(x-28,y-88,56,17);ctx.fillStyle='#ffe2a0';ctx.font='bold 11px sans-serif';ctx.textAlign='center';ctx.fillText(seconds+' сек.',x,y-76);ctx.restore();};
const done=new WeakMap(), originalJobs=completeJobs;
completeJobs=function(){let pending=s.b.filter(o=>o.ready&&o.ready<=Date.now());originalJobs();for(let o of pending)if(!o.ready)done.set(o,performance.now());};
const originalBuilding=building;
building=function(o){ctx.save();ctx.globalAlpha=1;originalBuilding(o);ctx.restore();let age=(performance.now()-(done.get(o)??-10000))/850;if(age>=0&&age<1){let [x,y]=pos(o.x,o.y);ctx.save();ctx.globalAlpha=1-age;for(let i=0;i<12;i++){let a=i*Math.PI/6;ellipse(x+Math.cos(a)*age*48,y+25+Math.sin(a)*age*23,2+age*3,2,'#eacb8a');}ctx.restore();}};
})();
</script>
"""
s=s.replace('4.0 RC2','4.0 RC3')
p.write_text(s)
g=Path('app/build.gradle')
g.write_text(g.read_text().replace('versionCode 41','versionCode 42').replace('4.0-rc2','4.0-rc3'))
