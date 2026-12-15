from pathlib import Path
import re, subprocess,tempfile
p=Path('app/src/main/assets/index.html')
s=p.read_text().replace('4.0 RC9','4.0 RC10')
s=s.replace('onclick="hideRoyal();save(true)">Сохранить прогресс','onclick="slots10(true)">Сохранить игру')
s=s.replace('onclick="hideRoyal();resetGame()">Новая игра</button>','onclick="newGame10()">Новая игра</button><button class="secondary" onclick="slots10(false)">Загрузить игру</button>')
assert 'onclick="slots10(true)"' in s and 'onclick="slots10(false)"' in s
s+="""
<script>
function slotKey10(i){return 'ironKingdom04.manual.'+i}
function readSlot10(i){try{const v=JSON.parse(localStorage.getItem(slotKey10(i)));return validSave40(v)?v:null}catch(e){return null}}
function writeSlot10(i){if(busy())return false;try{if(!validSave40(s))throw Error();const v=JSON.parse(JSON.stringify(s));v.last=Date.now();localStorage.setItem(slotKey10(i),JSON.stringify(v));return true}catch(e){say('Не удалось сохранить игру');return false}}
function restoreSlot10(i){if(busy())return false;const v=readSlot10(i);if(!v)return false;try{localStorage.setItem('ironKingdom04',JSON.stringify(v));s=v;for(const k of friendly)s.army[k]??=0;save();hideRoyal();home();resetCamera();return true}catch(e){say('Не удалось загрузить игру');return false}}
function newGame10(){if(busy())return;if(!confirm('Начать с нуля? Автосохранение будет заменено. Ручные сохранения останутся.'))return;const v=fresh();for(const k of friendly)v.army[k]??=0;try{if(!validSave40(v))throw Error();localStorage.setItem('ironKingdom04',JSON.stringify(v));s=v;save();hideRoyal();home();resetCamera()}catch(e){say('Не удалось начать новую игру')}}
function slots10(writing){let html='';for(let i=1;i<=3;i++){const v=readSlot10(i);const info=v?'Миссия '+v.level+' · '+new Date(v.last||0).toLocaleString('ru-RU'):'Пустой слот';html+='<button '+(!writing&&!v?'disabled ':'')+'onclick="chooseSlot10('+i+','+writing+')">Слот '+i+' · '+info+'</button>'}html+='<button class="secondary" onclick="backup10()">Резервная копия JSON</button><button class="secondary" onclick="showRoyalMenu()">Назад</button>';overlay(writing?'Сохранить игру':'Загрузить игру',html)}
function chooseSlot10(i,writing){if(writing){if(readSlot10(i)&&!confirm('Перезаписать слот '+i+'?'))return;if(writeSlot10(i))slots10(true)}else if(confirm('Загрузить слот '+i+'? Текущий прогресс будет заменён.'))restoreSlot10(i)}
function backup10(){overlay('Резервная копия','<textarea id="backupText10" style="width:95%;height:80px" placeholder="Вставьте JSON для импорта"></textarea><button onclick="export10()">Экспорт JSON</button><button onclick="import10()">Импорт в свободный слот</button><button class="secondary" onclick="showRoyalMenu()">Назад</button>')}
function export10(){if(busy())return;const v=JSON.parse(JSON.stringify(s));v.last=Date.now();if(!validSave40(v))return;const t=document.getElementById('backupText10');t.value=JSON.stringify(v);t.select();const url=URL.createObjectURL(new Blob([t.value],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='iron-kingdom-save.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),3000)}
function import10(){if(busy())return;try{const raw=document.getElementById('backupText10').value;if(raw.length>2000000)throw Error();const v=JSON.parse(raw);if(!validSave40(v))throw Error();const i=[1,2,3].find(i=>localStorage.getItem(slotKey10(i))===null);if(!i){alert('Нет свободных слотов');return}if(!confirm('Импортировать в слот '+i+'?'))return;v.last=Date.now();localStorage.setItem(slotKey10(i),JSON.stringify(v));slots10(false)}catch(e){alert('Некорректная резервная копия или ошибка хранилища')}}
</script>
"""
# Construction overlay uses the same placement predicate as the engine.
s=s.replace("grid?(buildAllowedRC6(moving?moving.t:buildChoice,x,y,moving)?(selected?'#77e68b88':'#55b96a38'):(selected?'#ef555588':'#c83f3f48')):'#ffe38b88'", "grid?buildCellColor11(x,y,selected):'#ffe38b88'")
s=s.replace("grid?(buildAllowedRC6(moving?moving.t:buildChoice,x,y,moving)?'#8cda8b88':'#f17a7a88'):'#ffe38b'", "grid?buildCellColor11(x,y,true):'#ffe38b'")
s+="""
<script>
function buildCellColor11(x,y,selected){const occupied=s.b.some(o=>o!==moving&&o.x===x&&o.y===y);return occupied?(selected?'#ef5555bb':'#c83f3f88'):buildAllowedRC6(moving?moving.t:buildChoice,x,y,moving)?(selected?'#77e68baa':'#55b96a55'):(selected?'#ffad44bb':'#e89a4466')}
(function(){const original=building;building=function(o){if(mode!=='home'||!(buildChoice||moving))return original(o);ctx.save();try{ctx.globalAlpha=.4;const old=ctx.globalAlpha;original(o)}finally{ctx.restore()}}})();
</script>
"""
# Earlier building wrapper resets alpha; preserve the incoming drawing state.
s=s.replace('ctx.save();ctx.globalAlpha=1;originalBuilding(o);','ctx.save();originalBuilding(o);')
for script in re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>',s,re.S):
 with tempfile.NamedTemporaryFile(suffix='.js',mode='w') as f:
  f.write(script);f.flush();subprocess.run(['node','--check',f.name],check=True)
p.write_text(s)
g=Path('app/build.gradle')
g.write_text(g.read_text().replace('versionCode 48','versionCode 49').replace('4.0-rc9','4.0-rc10'))
