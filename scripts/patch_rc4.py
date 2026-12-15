from pathlib import Path
p=Path('app/src/main/assets/index.html')
s=p.read_text()
s=s.replace('4.0 RC3','4.0 RC4')
s+="""
<script>
(function(){
const started=new WeakMap();
const previous=drawConstruction;
drawConstruction=function(o){
 const now=Date.now();
 if(!started.has(o))started.set(o,now);
 const start=started.get(o);
 const progress=Math.max(0,Math.min(1,(now-start)/Math.max(1,o.ready-start)));
 const [x,y]=pos(o.x,o.y);
 ctx.save();
 try {
  // Reveal the actual building from the ground upwards.
  ctx.beginPath();ctx.rect(x-180,y+55-180*progress,360,180*progress);ctx.clip();
  building(o);
 } finally {ctx.restore();}
 previous(o);
 ctx.save();
 try{
  const phase=performance.now()/1000;
  for(let i=0;i<5;i++){
   const t=(phase*.8+i*.2)%1;
   ctx.globalAlpha=(1-t)*.55;
   ellipse(x+Math.sin(i*2.4)*20+t*8,y+15-t*24,2+t*3,1+t*2,'#d8ba89');
  }
 }finally{ctx.restore();}
};
const oldCivil=drawCivil;
drawCivil=function(o){
 oldCivil(o);
 if(o.stage!=='work')return;
 const [x,y]=pos(o.x,o.y);
 const t=(performance.now()/650)%1;
 ctx.save();
 try{
 ctx.globalAlpha=(1-t)*.75;
 for(let i=0;i<3;i++)ellipse(x+8+Math.sin(i*2.4)*t*12,y+8-t*16,1.4,1.4,'#e7c994');
 }finally{ctx.restore();}
};
})();
</script>
"""
p.write_text(s)
g=Path('app/build.gradle')
g.write_text(g.read_text().replace('versionCode 42','versionCode 43').replace('4.0-rc3','4.0-rc4'))
