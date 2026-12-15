from pathlib import Path
import re, subprocess, tempfile
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def replace(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b,1)
replace('duration=heavy?760:620','duration=({knight:540,giant:850,troll:880,bow:680,garch:680,mage:780,orc:620}[o.t]||620)')
replace('Math.floor((.38+.62*elapsed/duration)*n)','Math.floor(elapsed/duration*n)')
replace('st.walk*(heavy?.006:.010)','st.walk*({knight:.015,giant:.005,troll:.005,bow:.011,garch:.011,mage:.008}[o.t]||.010)')
replace('*(heavy?5:3):0','*({knight:8,giant:6,troll:6,bow:1,garch:1,mage:1}[o.t]||3):0')
replace('ctx.rotate(dead?dead*1.35:hit*-.15)','ctx.rotate(dead?dead*1.55:hit*-.22)')
replace('if(hit&&!dead)ctx.filter=`brightness(${1+hit*.65})`','if(hit&&!dead)ctx.filter=`brightness(${1+hit*.8})`')
replace('(now-p.start)/850','(now-p.start)/1100')
replace("let a=o.anim==='attack'?Math.sin(t*13)*8:0;","let elapsed=performance.now()-armyState38(o).attack;let a=elapsed>=0&&elapsed<650?Math.sin(Math.PI*elapsed/650)*12:0;")
s=s.replace('4.0 RC6','4.0 RC7')
# Validate every inline script after all patches.
for i,script in enumerate(re.findall(r'<script(?:\\s[^>]*)?>(.*?)</script>',s,re.S)):
 with tempfile.NamedTemporaryFile(suffix='.js',mode='w') as f:
  f.write(script);f.flush();subprocess.run(['node','--check',f.name],check=True)
p.write_text(s)
g=Path('app/build.gradle')
g.write_text(g.read_text().replace('versionCode 45','versionCode 46').replace('4.0-rc6','4.0-rc7'))
