#!/usr/bin/env python3
"""체험관(joomun8/index.html) → 실제 조문관 틀(baeung/hall/index.html) 만들기.

실제 조문관은 링크의 ?h=코드 로 구글 시트 '조문관목록'에서 고인·상주·일정·계좌를 읽어 와 표시합니다.
체험용 가짜 내용(예시 화환 보낸 분, 휴게실 예시 인물, 대기 체험, 가짜 결제)은 모두 끕니다.
조의금은 상주 계좌로 직접 보내고, '송금을 마쳤습니다'를 누르면 시트에 '확인 대기'로 기록합니다.

사용: python3 tools/build_hall.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'joomun8' / 'index.html'
OUT_DIR = ROOT / 'baeung' / 'hall'
ENDPOINT = 'https://script.google.com/macros/s/AKfycbyvV6yUy_zbrwQvhwNqurj1AqfKIxAG8-93uQzBBxGrHnyUmxqt75sXo5zGODemhN16sg/exec'
SECRET = 'baeung-2026-condolence'

s = SRC.read_text(encoding='utf-8')


def rep(old, new, count=1, regex=False):
    """정확히 count번 바뀌었는지 확인하며 바꿈 (원본이 바뀌면 바로 알 수 있게)."""
    global s
    if regex:
        s2, n = re.subn(old, new, s)
    else:
        n = s.count(old)
        s2 = s.replace(old, new)
    if count is not None and n != count:
        sys.exit(f'바꾸기 실패: {old[:70]!r} — {n}번 발견 (기대 {count})')
    s = s2


H = 'window.__HALL'

# ── 1) 맨 앞: 조문관 정보 불러오기 (없으면 load.html 로 갔다가 돌아옴) + 영정 자리 그림 ──
boot = r'''<meta name="robots" content="noindex,nofollow">
<script>
(function(){
  var q=new URLSearchParams(location.search),c=(q.get('h')||'').toUpperCase().replace(/[^A-Z0-9]/g,'');
  var d=null;try{d=JSON.parse(sessionStorage.getItem('baeungHall:'+c)||'null');}catch(e){}
  if(!c||!d||!d.hall||Date.now()-d.t>15*60*1000){
    window.__HALL={stub:true,code:'',deceased:'',deceasedSpaced:'',mourners:'',place:'',ip:'',bal:'',jangji:'',holder:'',bank:'',accountNo:'',kakaoLink:'',hallLabel:''};
    document.write('<style>html{display:none!important}</style>');
    location.replace('load.html?h='+encodeURIComponent(c));
    return;
  }
  var H=d.hall;
  H.deceasedSpaced=H.deceased.split('').join(' ');
  H.hallLabel='故 '+H.deceased+' · '+H.code;
  H.place=H.place||'빈소';
  window.__HALL=H;
  document.title='故 '+H.deceased+' 님 · 배웅 온라인 조문관';
  /* 영정 사진: 시트에 주소가 있으면 그 사진, 없으면 국화 그림 자리 */
  function placeholder(){
    var cv=document.createElement('canvas');cv.width=600;cv.height=800;var x=cv.getContext('2d');
    var g=x.createLinearGradient(0,0,0,800);g.addColorStop(0,'#2a2c28');g.addColorStop(1,'#141512');x.fillStyle=g;x.fillRect(0,0,600,800);
    x.strokeStyle='#b39a68';x.lineWidth=3;x.strokeRect(26,26,548,748);
    x.save();x.translate(300,330);
    for(var r=0;r<3;r++){var n=18-r*4,len=120-r*34,w=16-r*3;x.fillStyle=['#efe9dc','#f6f1e6','#fffaf0'][r];
      for(var i=0;i<n;i++){x.save();x.rotate(i*2*Math.PI/n+r*.2);x.beginPath();x.ellipse(0,-len/2,w,len/2,0,0,Math.PI*2);x.fill();x.restore();}}
    x.fillStyle='#d8c48f';x.beginPath();x.arc(0,0,20,0,Math.PI*2);x.fill();x.restore();
    x.fillStyle='#6f8a5a';x.fillRect(296,450,8,170);
    x.fillStyle='#f3eee4';x.font='600 46px serif';x.textAlign='center';x.fillText('故 '+H.deceased+' 님',300,690);
    return cv.toDataURL('image/jpeg',.9);
  }
  try{H.portrait=H.photo||placeholder();}catch(e){H.portrait='';}
})();
</script>
'''
rep('<head>', '<head>\n' + boot)

# ── 2) 로비 안내판: 장례식장·호실, 성함, 일정, 상주 ──
m = re.search(r'<script>document\.getElementById\("fd-ip"\)\.textContent=.*?</script>', s, re.S)
if not m:
    sys.exit('로비 일정 스크립트를 찾지 못함')
apply_lobby = r'''<script>
(function(){var H=window.__HALL;if(!H||H.stub)return;
  window.__fd={ip:H.ip,bal:H.bal};
  var box=document.getElementById('lobby-memorial');if(!box)return;
  var head=box.querySelector('.lobby-memorial-heading p');if(head)head.textContent=H.place;
  document.getElementById('lobby-memorial-name').textContent='故 '+H.deceased+' 님';
  document.getElementById('fd-ip').textContent=H.ip;document.getElementById('fd-bal').textContent=H.bal;
  box.querySelectorAll('dl div').forEach(function(row){var dt=row.querySelector('dt'),dd=row.querySelector('dd');if(!dt||!dd)return;
    var k=dt.textContent.trim(),v={'입관':H.ip,'발인':H.bal,'장지':H.jangji,'상주':H.mourners}[k];
    if(v===undefined)return; if(v){dd.textContent=v;}else{row.remove();}});
  var img=box.querySelector('img');if(img&&H.portrait){img.src=H.portrait;img.alt='故 '+H.deceased+' 님의 영정';}
})();
</script>'''
s = s[:m.end()] + apply_lobby + s[m.end():]

# ── 3) 3D 안의 글자: 제단 이름, 안내판, 문 위 간판, 전광판 ──
rep("text(ctx,'故 홍길동 님',", "text(ctx,'故 '+" + H + ".deceased+' 님',")
rep('"故 홍 길 동 님"', '"故 "+' + H + '.deceasedSpaced+" 님"')
rep('"상주  홍철수 · 홍영희"', '"상주  "+' + H + '.mourners')
rep('"장지  배웅추모공원"', '"장지  "+' + H + '.jangji')
rep('I(be,[["\\uBC30\\uC6C5\\uAD00","600 30px "', 'I(be,[[' + H + '.place,"600 30px "')
rep('y("","\\uBC30\\uC6C5 \\uCD94\\uBAA8\\uAD00 \\xB7 \\u6545 \\uD64D\\uAE38\\uB3D9 \\uB2D8 \\uBE48\\uC18C \\uBC30\\uC6C5\\uAD00")',
    'y("","故 "+' + H + '.deceased+" 님 빈소 · "+' + H + '.place)')
rep("plaque(lobby,'배웅관','정면으로 이동',", "plaque(lobby," + H + ".place,'정면으로 이동',")
rep("text(ctx,'배웅관  |  가상 부고',", "text(ctx," + H + ".place+'  |  부고',")
rep("modal('배웅관 고인 안내',", "modal('고인 안내',")
rep("element('p','화면의 성함과 일정은 가상 부고 예시입니다.',p);", "")
rep("button('영정 사진 맞춤 체험',p,portraitEditor);", "")
# 남은 '배웅관'(안내 문구 속) → '빈소'
s = s.replace('\\uBC30\\uC6C5\\uAD00', '\\uBE48\\uC18C')
s = s.replace('배웅관', '빈소')

# ── 4) 가짜 내용 끄기: 예시 화환 보낸 분, 전광판 예시 이름, 휴게실 예시 인물, 대기 체험 ──
rep(r'var ii=\[[^\]]*\]', 'var ii=[]', regex=True)
rep(r'var d=\["\\uAE40\\u25CB\\u25CB[^\]]*\]', 'var d=[]', regex=True)
rep('p==="offer"?y(d[f%d.length],', 'p==="offer"?d.length&&y(d[f%d.length],')
rep('setInterval(function(){p==="offer"&&(f++,x())},3400);', '')
rep('d.splice(f%d.length+1,0,(_||"\\uC775\\uBA85\\uC758 \\uC870\\uBB38\\uAC1D")+" \\uB2D8"),R()',
    '(d.length=0,d.push((_||"\\uC775\\uBA85\\uC758 \\uC870\\uBB38\\uAC1D")+" \\uB2D8"),f=0,p="offer",x(),setTimeout(function(){p="place";x()},5000)),R()')
rep('G(V+" · 댁으로 보내 드립니다")', 'G("조문을 마치셨습니다")')
rep('상담 1533-9657', '상담 1533-9459')
rep("finishHint.textContent='고인께 남겨주신 마음에 감사드립니다.';", "finishHint.textContent='고인께 남겨주신 마음에 감사드립니다.';window.__showExit&&window.__showExit();")
rep("finishHint.textContent='추모관을 방문해 주셔서 감사합니다.';", "finishHint.textContent='추모관을 방문해 주셔서 감사합니다.';window.__showExit&&window.__showExit();")
rep('isSamplePortrait=true', 'isSamplePortrait=false')
rep(r'var _c=\[\["아들 직장 동료 일동"[^;]*\]\];', 'var _c=[];', regex=True)
rep("for(const [kind,x,z] of [['basket',-3.68,4.52],['wreath',-3.58,6.15]]){", "for(const [kind,x,z] of []){")
i = s.index('const samplePeople=[')
j = s.index('];', i)
s = s[:i] + 'const samplePeople=[' + s[j:]
rep("element('p','아래 분들은 공간 연출용 아바타입니다. 대화는 이 브라우저에서 체험합니다.',p);", "")
rep("element('p','휴게공간 대화 체험 · 조문실에는 대화가 표시되지 않습니다.',p);",
    "element('p','휴게공간 대화는 이 기기에만 보이며, 조문실에는 표시되지 않습니다.',p);")
rep("el('p', {class: 'ga-demo'}, '체험판에서는 입력하신 정보가 저장되거나 전송되지 않습니다.', wrap);",
    "el('p', {class: 'ga-demo'}, '입력하신 주소는 답례품 발송에만 사용합니다.', wrap);")
rep('처음부터 다시 체험하기', '처음으로')

# ── 5) 화환·꽃바구니: 결제 연결 전이라 가짜 결제 대신 '준비 중' 안내 ──
rep("window.__visitHeart=(next)=>{store(next,true);};",
    "window.__visitHeart=(next)=>{modal('근조화환 · 꽃바구니',p=>{"
    "element('p','온라인 근조화환과 꽃바구니는 결제 연결을 준비하고 있습니다. 곧 이곳에서 보내실 수 있습니다.',p);"
    "button('다음 단계로',p,()=>{close();next();},true);});};")

# ── 6) 상주 계좌: 시트에서 불러온 실제 계좌 ──
rep(r"const FAMILY_ACCOUNT=\{demo:true[^}]*\};",
    "const FAMILY_ACCOUNT={demo:false,holder:" + H + ".holder,bank:" + H + ".bank,accountNo:" + H + ".accountNo,kakaoLink:" + H + ".kakaoLink};",
    regex=True)
rep("'받는 분 · 상주 '+FAMILY_ACCOUNT.holder+' (체험용)'", "'받는 분 · 상주 '+FAMILY_ACCOUNT.holder")

# ── 7) 조의금 보내기 화면: 입금자명 확인 코드 + 시트 저장 ──
old_sheet_head = "function sendSheet(author,value){\n        const A=FAMILY_ACCOUNT, acct=A.bank+' '+A.accountNo;"
rep(old_sheet_head,
    "function sendSheet(author,value){\n        const A=FAMILY_ACCOUNT, acct=A.bank+' '+A.accountNo;\n"
    "        const who=String(author).split(' / '),payName=who[0].trim(),payRel=(who[1]||'').trim();\n"

    "        const PCODE=payName;let method='계좌',sentTried=false;")
rep("          row('보낼 금액',won(value),'pay-amt');",
    "          row('보낼 금액',won(value),'pay-amt');\n"
    "          const codeBox=element('div','',p,{className:'pay-code'});\n"
    "          element('span','보내는 분',codeBox);element('b',PCODE,codeBox);\n"
    "          element('small','본인 통장에서 보내시면 이름이 그대로 찍히니 따로 적지 않으셔도 됩니다. 다른 분 통장에서 보내실 때만 입금자명을 이 이름으로 적어 주세요.',codeBox);")
rep("            copyAcct(true);\n            location.href='supertoss://send",
    "            method='토스';sentTried=true;copyAcct(true);\n            location.href='supertoss://send")
rep("            location.href=A.kakaoLink;", "            method='카카오페이';sentTried=true;location.href=A.kakaoLink;")
rep("const done=()=>{if(!silent)status.textContent='계좌번호를 복사했습니다. 은행 앱에서 붙여 넣어 보내 주세요. ('+acct+')';};",
    "const done=()=>{if(!silent)status.textContent='계좌번호를 복사했습니다. 은행 앱에서 붙여 넣어 보내 주세요.';};")
rep("button('송금을 마쳤습니다 · 조문 계속',p,e=>{e.currentTarget.disabled=true;hasSentCondolence=true;close();submit(author);},true);",
    "const doneBtn=button('송금을 마쳤습니다 · 조문 계속',p,async e=>{const b=e.currentTarget;b.disabled=true;b.textContent='기록하는 중…';"
    "const r=await window.__hallPost({hall:" + H + ".hallLabel,deceased:" + H + ".deceased,name:payName,relation:payRel,code:PCODE,amount:value,method});"
    "if(!r||!r.ok){b.disabled=false;b.textContent='송금을 마쳤습니다 · 조문 계속';status.textContent='기록이 저장되지 않았습니다. 인터넷 연결을 확인하고 한 번 더 눌러 주세요. 계속 안 되면 1533-9459로 연락 주세요.';return;}"
    "window.__receipt=r.id;hasSentCondolence=true;close();submit(author);},true);"
    "doneBtn.classList.add('pay-done');"
    "const onBack=()=>{if(document.visibilityState!=='visible'||!sentTried||!doneBtn.isConnected)return;"
    "status.textContent='보내셨으면 아래 노란 [송금을 마쳤습니다] 버튼을 눌러 주세요.';status.classList.add('pay-back');"
    "doneBtn.classList.add('pay-done-glow');setTimeout(()=>doneBtn.scrollIntoView({block:'center',behavior:'smooth'}),250);};"
    "document.addEventListener('visibilitychange',onBack);window.addEventListener('pageshow',onBack);")

# ── 8) 끝: 시트로 보내는 함수, 답례품 주소 연결, 남은 체험 버튼 숨김 ──
tail = '''<script>
window.__hallPost=async function(data){
  const body=JSON.stringify(Object.assign({secret:%s},data));
  for(let t=0;t<2;t++){
    try{const r=await fetch(%s,{method:'POST',headers:{'Content-Type':'text/plain;charset=utf-8'},body});const j=await r.json();if(j&&j.ok)return j;if(j&&j.error!=='server')return j;}catch(e){}
    await new Promise(r=>setTimeout(r,900));
  }
  return null;
};
(function(){
  const H=window.__HALL;if(!H||H.stub)return;
  const orig=window.__giftAddress;
  if(typeof orig==='function')window.__giftAddress=function(c,g,done,back,skip){
    return orig(c,g,async function(d){
      if(window.__receipt){
        const addr=(d.zip?'('+d.zip+') ':'')+(d.address||'')+(d.detail?' '+d.detail:'');
        await window.__hallPost({action:'address',id:window.__receipt,hall:H.hallLabel,recipient:d.name,phone:d.tel,address:addr});
      }
      done(d);
    },back,skip);
  };
  window.__showExit=function(){
    const c=document.getElementById('closing'),again=document.getElementById('again');
    if(!c||!again||document.getElementById('hall-exit'))return;
    const w=document.createElement('div');w.id='hall-exit';
    w.innerHTML='<button type="button" class="hall-exit-btn">조문관 나가기</button><p class="hall-exit-note">누르시면 조문관 화면을 닫습니다.</p>';
    again.before(w);
    w.querySelector('button').addEventListener('click',()=>{try{window.close();}catch(e){}setTimeout(()=>location.replace('bye.html'),300);});
  };
  const hide=()=>document.querySelectorAll('button').forEach(b=>{if(/대기 체험/.test(b.textContent))b.remove();});
  hide();window.addEventListener('load',hide);setTimeout(hide,3000);
})();
</script>
''' % (json.dumps(SECRET), json.dumps(ENDPOINT))
rep('</body>', tail + '</body>')

# 확인 코드 상자 모양
rep('.pay-demo{', '.pay-code{margin:4px 0 12px;padding:14px 16px;border-radius:12px;background:#3a3222;border:2px solid #d4b06a;text-align:center;display:grid;gap:4px}'
    '.pay-code span{font-size:15px;color:#e8d9b8}.pay-code b{font-size:28px;letter-spacing:.04em;color:#ffd98e}.pay-code small{font-size:14px;color:#cdbf9f;word-break:keep-all}'
    '.pay-done{min-height:60px!important;font-size:19px!important}'
    '.pay-done-glow{animation:payGlow 1.6s ease-in-out 4}'
    '@keyframes payGlow{0%,100%{box-shadow:0 0 0 0 rgba(255,217,142,.75)}50%{box-shadow:0 0 0 12px rgba(255,217,142,0)}}'
    '.pay-back{font-size:17px!important;font-weight:700;color:#ffd98e!important}'
    '#closing #memorial-bgm-toggle{display:none!important}'
    '#hall-exit{display:flex;flex-direction:column;align-items:center;gap:8px;margin:18px 0 6px}'
    '.hall-exit-btn{min-width:260px;min-height:62px;padding:0 30px;border-radius:14px;border:0;background:linear-gradient(145deg,#ecd59e,#c9a866);color:#1a1d18;font-size:21px;font-weight:800;cursor:pointer}'
    '.hall-exit-note{margin:0;font-size:16px;color:#cfc6b3}'
    '#closing #again{margin-top:30px!important;min-height:44px;padding:0 18px;font-size:16px;opacity:.85;background:transparent;border:1px solid #5b564a}'
    '.pay-demo{')

# ── 9) 3D 모델·영정 경로 ──
s = re.sub(r'"models/(\w+\.glb)":"models/\1"', r'"models/\1":"../../joomun8/models/\1"', s)
m = re.search(r'<script>window\.memorialAssets=\{.*?\}', s, re.S)
if not m:
    sys.exit('memorialAssets 를 찾지 못함')
k = s.index('</script>', m.end())
s = s[:k] + ';if(window.__HALL&&window.__HALL.portrait)window.memorialAssets["textures/sample-portrait.jpg"]=window.__HALL.portrait;' + s[k:]

# 제목·설명
s = re.sub(r'<title>[^<]*</title>', '<title>배웅 온라인 조문관</title>', s, count=1)
s = s.replace('배웅 온라인 조문관 체험 (예시)', '배웅 온라인 조문관')
s = s.replace('장례식장에 오지 못하신 분들을 위한 3D 온라인 조문 체험입니다. (예시)', '장례식장에 오지 못하신 분들을 위한 온라인 조문관입니다.')

OUT_DIR.mkdir(parents=True, exist_ok=True)
(OUT_DIR / 'index.html').write_text(s, encoding='utf-8')

load = '''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>배웅 온라인 조문관</title>
<style>
body{margin:0;min-height:100vh;display:grid;place-items:center;background:#141813;color:#f3eee4;font-family:'Noto Sans KR',sans-serif;text-align:center}
.box{padding:32px 24px;max-width:420px}.flower{font-size:54px;color:#d4b06a}h1{font-size:24px;font-weight:600;margin:14px 0 10px}
p{font-size:19px;line-height:1.7;color:#d9cfba;margin:0 0 8px}a{color:#e6cb8f;font-size:21px;font-weight:700}
.dot{display:inline-block;width:10px;height:10px;margin:0 4px;border-radius:50%%;background:#d4b06a;animation:b 1.4s infinite ease-in-out}
.dot:nth-child(2){animation-delay:.2s}.dot:nth-child(3){animation-delay:.4s}@keyframes b{0%%,80%%,100%%{opacity:.25}40%%{opacity:1}}
</style></head><body><div class="box"><div class="flower">✿</div><h1 id="t">조문관을 여는 중입니다</h1>
<p id="m"><span class="dot"></span><span class="dot"></span><span class="dot"></span></p></div>
<script>
(async function(){
  var q=new URLSearchParams(location.search),c=(q.get('h')||'').toUpperCase().replace(/[^A-Z0-9]/g,'');
  function fail(msg){document.getElementById('t').textContent=msg;
    document.getElementById('m').innerHTML='링크를 다시 확인해 주세요.<br>도움이 필요하시면<br><a href="tel:15339459">배웅 1533-9459</a>';}
  if(!c){fail('조문관을 찾을 수 없습니다');return;}
  for(var t=0;t<2;t++){
    try{
      var r=await fetch(%s+'?h='+encodeURIComponent(c));var j=await r.json();
      if(j.ok&&j.hall){sessionStorage.setItem('baeungHall:'+c,JSON.stringify({t:Date.now(),hall:j.hall}));location.replace('./?h='+encodeURIComponent(c));return;}
      if(j.error==='closed'){fail('조문 기간이 끝난 조문관입니다');return;}
      if(j.error==='notfound'){fail('조문관을 찾을 수 없습니다');return;}
    }catch(e){}
    await new Promise(function(r){setTimeout(r,1200);});
  }
  fail('잠시 연결이 원활하지 않습니다');
})();
</script></body></html>
''' % json.dumps(ENDPOINT)
(OUT_DIR / 'load.html').write_text(load, encoding='utf-8')
bye = """<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>배웅 온라인 조문관</title>
<style>
body{margin:0;min-height:100vh;display:grid;place-items:center;background:#111312;color:#f3eee4;font-family:'Noto Sans KR',sans-serif;text-align:center}
.box{padding:36px 26px;max-width:440px}.f{font-size:56px;color:#d4b06a;line-height:1}
h1{font-family:'Noto Serif KR',serif;font-size:28px;font-weight:600;margin:22px 0 14px;letter-spacing:.04em}
p{font-size:19px;line-height:1.75;color:#d9cfba;margin:0 0 10px}.sm{font-size:17px;color:#b9b09b;margin-top:22px}
.logo{margin-top:34px;font-size:26px;font-weight:700;letter-spacing:.3em}.tel{margin-top:8px;font-size:17px;color:#cfc6b3}.tel a{color:#e6cb8f}
</style></head><body><div class="box"><div class="f">✿</div>
<h1>조문해 주셔서 감사합니다</h1>
<p>보내 주신 마음은<br>유가족께 잘 전하겠습니다.</p>
<p class="sm">이제 이 화면을 닫으셔도 됩니다.<br>카카오톡에서 여셨다면 화면 위 <b>X</b>(닫기)를 눌러 주세요.</p>
<div class="logo">배 웅</div><div class="tel">문의 <a href="tel:15339459">1533-9459</a></div>
</div></body></html>
"""
(OUT_DIR / 'bye.html').write_text(bye, encoding='utf-8')
print('완성:', OUT_DIR / 'index.html', len(s), '자')
