from pathlib import Path
p=Path('app/src/main/assets/index.html')
s=p.read_text()
s=s.replace('4.0 RC7','4.0 RC8')
s+="""
<script>
(function(){
const oldBuilding=building;
building=function(o){
 const [x,y]=pos(o.x,o.y);
 ctx.save();
 try{
 const shadow=ctx.createRadialGradient(x,y+24,3,x,y+24,34);
 shadow.addColorStop(0,'rgba(18,24,18,.27)');
 shadow.addColorStop(1,'rgba(18,24,18,0)');
 ctx.translate(x,y+24);ctx.scale(1,.48);ctx.translate(-x,-y-24);
 ctx.fillStyle=shadow;ctx.fillRect(x-34,y-10,68,68);
 }finally{ctx.restore();}
 oldBuilding(o);
};
const oldConstruction=drawConstruction;
drawConstruction=function(o){
 oldConstruction(o);
 const [x,y]=pos(o.x,o.y);
 const t=performance.now()/1000;
 ctx.save();
 try{
 for(let i=0;i<3;i++){
 const a=(t*.7+i/3)%1;
 const px=x+Math.sin(i*2.4)*19+a*7,py=y+12-a*27,r=2+a*5;
 const g=ctx.createRadialGradient(px,py,0,px,py,r);
 g.addColorStop(0,'rgba(220,192,144,'+(.25*(1-a))+')');
 g.addColorStop(1,'rgba(220,192,144,0)');
 ctx.fillStyle=g;ctx.fillRect(px-r,py-r,r*2,r*2);
 }
 }finally{ctx.restore();}
};
})();
</script>
"""
p.write_text(s)
g=Path('app/build.gradle')
g.write_text(g.read_text().replace('versionCode 46','versionCode 47').replace('4.0-rc7','4.0-rc8'))
import re,subprocess,tempfile
for script in re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>',s,re.S):
 with tempfile.NamedTemporaryFile(suffix='.js',mode='w') as f:
  f.write(script);f.flush();subprocess.run(['node','--check',f.name],check=True)
