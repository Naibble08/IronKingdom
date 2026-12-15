from pathlib import Path
p=Path('app/src/main/assets/index.html')
s=p.read_text()
old="let swing=o.route.length?Math.sin(o.phase)*.14:o.stage==='work'?Math.sin(performance.now()/180)*.55:0;"
new="""let clock=performance.now(), working=o.stage==='work', wave=Math.sin(clock/[240,190,260,440,380,210][role%6]);
let swing=o.route.length?Math.sin(o.phase)*.12:working?(role===1||role===2||role===5?wave*.72:role===0?wave*.28:wave*.09):0;"""
assert old in s
s=s.replace(old,new,1)
old="ctx.save();ctx.translate(8,-17);ctx.rotate(swing);"
new="""ctx.save();ctx.translate(8+(working&&role===0?wave*3:0),-17+(working&&role===0?wave*2:0));ctx.rotate(swing);"""
assert old in s
s=s.replace(old,new,1)
# Keep the original prop artwork, but rasterize it once per role/cargo
# into a high-resolution transparent sprite rather than redraw paths each frame.
start=s.index('function prop(points,colors)',s.index('function drawCivil(o)'))
end=s.index('ctx.restore();ctx.restore()}',start)
# Existing helpers use the world context; capture the tool in a local canvas
# by temporarily redirecting only the local prop drawing helpers.
part=s[start:end]
part=part.replace('line([','toolLine([').replace('ellipse(0,-3,5,6,g)','toolEllipse(0,-3,5,6,g)')
part=part.replace('ctx.','tc.')
prefix="""const cache=drawCivil.toolSprites||(drawCivil.toolSprites=new Map());
const key=o.cargo?'cargo':String(role);
let sprite=cache.get(key);
if(!sprite){
sprite=document.createElement('canvas');sprite.width=96;sprite.height=96;
const tc=sprite.getContext('2d');tc.scale(3,3);tc.translate(16,20);
function toolLine(points,color,width){tc.beginPath();points.forEach(([a,b],i)=>i?tc.lineTo(a,b):tc.moveTo(a,b));tc.strokeStyle=color;tc.lineWidth=width;tc.stroke();}
function toolEllipse(x,y,rx,ry,color){tc.beginPath();tc.ellipse(x,y,rx,ry,0,0,Math.PI*2);tc.fillStyle=color;tc.fill();}
"""
s=s[:start]+prefix+part+"\ncache.set(key,sprite);}\nctx.drawImage(sprite,-16,-20,32,32);\n"+s[end:]
s=s.replace('4.0 RC4','4.0 RC5')
p.write_text(s)
g=Path('app/build.gradle')
g.write_text(g.read_text().replace('versionCode 43','versionCode 44').replace('4.0-rc4','4.0-rc5'))
