from pathlib import Path
p=Path('app/src/main/assets/index.html')
s=p.read_text()
# The original 10x10 map uses centered sprites, not top-left anchors.
# Reserve a separation ring rather than shift existing building anchors.
helper="""
function compactRC6(t){return t==='wall'||t==='gate'}
function buildAllowedRC6(t,x,y,ignore=null,bs=s.b){
 if(!Number.isInteger(x)||!Number.isInteger(y)||x<0||y<0||x>=N||y>=N)return false;
 return !bs.some(o=>{
  if(o===ignore)return false;
  const dx=Math.abs(o.x-x),dy=Math.abs(o.y-y);
  if(dx===0&&dy===0)return true;
  if(compactRC6(t)&&compactRC6(o.t))return false;
  return Math.max(dx,dy)<=1;
 });
}
"""
anchor='function place(k,x,y){'
assert s.count(anchor)==1
s=s.replace(anchor,helper+anchor,1)
old="if(s.b.some(o=>o.x===x&&o.y===y))return say('Клетка занята. Выберите свободную.');"
assert s.count(old)==1
s=s.replace(old,"if(!buildAllowedRC6(k,x,y))return say('Недостаточно места: оставьте отступ от соседних зданий.');",1)
old="if(moving){if(o)return say('Клетка занята. Выберите свободную.');"
assert s.count(old)==1
s=s.replace(old,"if(moving){if(!buildAllowedRC6(moving.t,x,y,moving))return say('Недостаточно места для перемещения здания.');",1)
old="selected?'#ffe38b88':'#ffffff0c'"
assert s.count(old)==1
s=s.replace(old,"grid?(buildAllowedRC6(moving?moving.t:buildChoice,x,y,moving)?(selected?'#77e68b88':'#55b96a38'):(selected?'#ef555588':'#c83f3f48')):'#ffe38b88'",1)
old="selected?'#ffe38b':'#ffffff38'"
assert s.count(old)==1
s=s.replace(old,"grid?(buildAllowedRC6(moving?moving.t:buildChoice,x,y,moving)?'#8cda8b88':'#f17a7a88'):'#ffe38b'",1)
s=s.replace('4.0 RC5','4.0 RC6')
p.write_text(s)
g=Path('app/build.gradle')
g.write_text(g.read_text().replace('versionCode 44','versionCode 45').replace('4.0-rc5','4.0-rc6'))
# Test actual helper in Node against placement, move, walls and legacy data.
import subprocess
test=helper+"""
const N=10;const s={b:[{t:'hall',x:4,y:4},{t:'wall',x:8,y:8}]};
const assert=require('node:assert/strict');
assert.equal(buildAllowedRC6('house',5,4),false);
assert.equal(buildAllowedRC6('house',5,5),false);
assert.equal(buildAllowedRC6('house',6,4),true);
assert.equal(buildAllowedRC6('wall',8,9),true);
assert.equal(buildAllowedRC6('gate',8,8),false);
assert.equal(buildAllowedRC6('house',9,9),false);
assert.equal(buildAllowedRC6('hall',4,4,s.b[0]),true);
assert.equal(buildAllowedRC6('house',10,4),false);
console.log('RC6 placement tests passed');
"""
subprocess.run(['node','-e',test],check=True)
