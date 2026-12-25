#!/usr/bin/env python3
"""체험관(joomun8/index.html) → 실제 조문관 틀(meongil/hall/index.html) 만들기.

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
OUT_DIR = ROOT / 'meongil' / 'hall'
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
  document.title='故 '+H.deceased+' 님 · 온라인조문관 먼길';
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
rep('"장지  ○○추모공원"', '"장지  "+' + H + '.jangji')
rep('I(be,[["\\uB9C8\\uC74C\\uAD00","600 30px "', 'I(be,[[' + H + '.place,"600 30px "')
rep('y("","\\uC628\\uB77C\\uC778\\uC870\\uBB38\\uAD00 \\uBA3C\\uAE38 \\xB7 \\u6545 \\uD64D\\uAE38\\uB3D9 \\uB2D8 \\uBE48\\uC18C \\uB9C8\\uC74C\\uAD00")',
    'y("","故 "+' + H + '.deceased+" 님 빈소 · "+' + H + '.place)')
rep("plaque(lobby,'마음관','정면으로 이동',", "plaque(lobby," + H + ".place,'정면으로 이동',")
rep("text(ctx,'마음관  |  가상 부고',", "text(ctx," + H + ".place+'  |  부고',")
rep("modal('마음관 고인 안내',", "modal('고인 안내',")
rep("element('p','화면의 성함과 일정은 가상 부고 예시입니다.',p);", "")
rep("button('영정 사진 맞춤 체험',p,portraitEditor);", "")
# 남은 '마음관'(체험관 이름) → '빈소'. 실제 조문관에는 '마음관'이 나오면 안 됨 (맨 아래에서 한 번 더 확인)
s = s.replace('\\uB9C8\\uC74C\\uAD00', '\\uBE48\\uC18C')
s = s.replace('\\uB9C8 \\uC74C \\uAD00', '\\uBE48 \\uC18C')   # 문 위 작은 간판(띄어 쓴 글자)
s = s.replace('마음관', '빈소')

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

# ── 5) 화환·꽃바구니: 대금은 먼길(주식회사 푸르미르) 계좌로. 조의금 화면과 완전히 분리 ──
# 체험관 예시 화환(○○주식회사) 끄기, 이 조문관 전용 저장 칸
rep("display({kind:'wreath',slot:4,sender:'○○주식회사 이○○',message:'함께한 시간을 오래 기억하겠습니다'},true);", "")
rep("const storeKey = 'bitgoeul-exhibition-v3';", "const storeKey = 'baeung-hall-'+(" + H + ".code||'x');")
# 금액은 시트 '화환설정'에서
rep("wreath:{label:'온라인 근조화환',price:4800,", "wreath:{label:'온라인 근조화환',price:((" + H + ".wreath||{}).wreathPrice||0),")
rep("basket:{label:'온라인 꽃바구니',price:9800,", "basket:{label:'온라인 꽃바구니',price:((" + H + ".wreath||{}).basketPrice||0),")
# 시트에 올라온 화환(다른 조문객 것 포함) + 이 기기에서 보낸 것 → 빈소에 함께 전시
rep("for(const order of saved.orders) if(products[order.kind]) display(order);",
    "window.__allOrders=[];{const sv=(" + H + ".flowers||[]),ids=new Set(sv.map(o=>o.id)),cnt={wreath:0,basket:0};"
    "for(const o of sv.concat(saved.orders.filter(o=>!ids.has(o.id)))){if(!products[o.kind])continue;o.slot=cnt[o.kind]++;o.place=slot(o.kind,o.slot).place;window.__allOrders.push(o);display(o);}}")
rep("const taken=saved.orders.filter(order=>order.kind===kind).length;", "const taken=window.__allOrders.filter(order=>order.kind===kind).length;")
rep("const count=saved.orders.filter(x=>x.kind===kind).length;", "const count=window.__allOrders.filter(x=>x.kind===kind).length;")
rep("const ribbonBtn=button('복도 리본 보기',tools,()=>showRibbon({kind:'wreath',sender:'○○주식회사 이○○',message:'함께한 시간을 오래 기억하겠습니다'}));",
    "const ribbonBtn=button('복도 리본 보기',tools,()=>{});ribbonBtn.remove();")
rep("modal('리본 보기 · 예시',", "modal('리본 보기',")
# 시트에 계좌·금액이 아직 없으면 '준비 중' 안내만
rep("function store(onExit=null, showTransfer=false){",
    "function store(onExit=null, showTransfer=false){\n"
    "      if(!((" + H + ".wreath||{}).ready)){modal('근조화환 · 꽃바구니',p=>{"
    "element('p','온라인 근조화환과 꽃바구니는 준비하고 있습니다. 곧 이곳에서 보내실 수 있습니다.',p);"
    "button(onExit?'다음 단계로':'닫기',p,()=>{close();onExit&&onExit();},true);});return;}")
rep("const name=element('input','',element('label','보내는 분',form),{required:true,maxLength:18,placeholder:'성함 또는 단체명'});",
    "const name=element('input','',element('label','보내는 분 (리본에 적힐 이름)',form),{required:true,maxLength:18,placeholder:'성함 또는 단체명'});if(window.__guestName)name.value=window.__guestName;")
rep("element('strong','결제 전 확인',box,{className:'fx-title'});", "element('strong','보내기 전 확인',box,{className:'fx-title'});")
rep("row('유가족 확인','유가족 화면에서 보내신 분과 문구를 확인하실 수 있습니다');", "row('전시','빈소를 찾는 모든 조문객에게 보입니다');")
# 실제 조문관: 화환·꽃바구니 보낸 분 이름을 가리지 않고 그대로 전시 (체험관만 ○○ 처리)
rep("if(!preview)order=Object.assign({},order,{sender:maskSender(order.sender)});", "")
# 테마: 모달을 열 때마다 초기화
rep("body.replaceChildren();", "body.replaceChildren();dialog.removeAttribute('data-theme');")
# 성함 기억 (화환 입금자 대조용)
rep("nameField.placeholder='성함 (예: 홍길동)';", "nameField.placeholder='성함 (예: 홍길동)';nameField.addEventListener('input',()=>{window.__guestName=nameField.value.trim();});")
# 결제 확인 → 먼길 계좌로 보내는 화면
i = s.index("function confirmOrder(order,onExit) {")
j = s.index("function receipt(order,onExit=null,persisted=true){", i)
s = s[:i] + r"""function confirmOrder(order,onExit) {
      const W=window.__HALL.wreath, P=products[order.kind], amt=P.price, acct=W.bank+' '+W.accountNo;
      let method='계좌',sentTried=false;
      modal(P.label+' 대금 보내기',p=>{
        dialog.dataset.theme='wreath';
        const hd=element('div','',p,{className:'wr-head'});
        element('span','받는 곳',hd);element('b','화환 대금 · '+W.payee,hd);
        element('p','이 돈은 상주께 드리는 조의금이 아닙니다. 화환 대금으로 '+W.payee+' 계좌에 입금됩니다.',p,{className:'wr-warn'});
        const box=element('div','',p,{className:'pay-acct wr-acct'});
        const row=(k,v,cls)=>{const r=element('div','',box,{className:'pay-row'+(cls?' '+cls:'')});element('span',k,r);element('b',v,r);};
        row('상품',P.label);row('리본',order.sender);row('예금주',W.holder);row('계좌',acct);row('보낼 금액',won(amt),'pay-amt');
        const status=element('p','',p,{className:'pay-status',role:'status'});
        function copyAcct(silent){
          const done=()=>{if(!silent)status.textContent='계좌번호를 복사했습니다. 은행 앱에서 붙여 넣어 보내 주세요.';};
          try{navigator.clipboard.writeText(acct).then(done,()=>{status.textContent='계좌: '+acct;});}catch(e){status.textContent='계좌: '+acct;}
        }
        const toss=button('토스로 보내기',p,()=>{method='토스';sentTried=true;copyAcct(true);
          location.href='supertoss://send?amount='+amt+'&bank='+encodeURIComponent(W.bank)+'&accountNo='+encodeURIComponent(W.accountNo.replace(/[^0-9]/g,''));
          status.textContent='토스 앱이 열리지 않으면, 계좌번호가 복사되어 있으니 은행 앱에 붙여 넣어 보내 주세요.';});
        toss.classList.add('pay-toss');
        if(W.kakaoLink){const kakao=button('카카오페이로 보내기',p,()=>{method='카카오페이';sentTried=true;location.href=W.kakaoLink;
          status.textContent='카카오페이가 열리지 않으면 [계좌번호 복사]를 눌러 은행 앱으로 보내 주세요.';});kakao.classList.add('pay-kakao');}
        const copy=button('계좌번호 복사',p,()=>copyAcct(false));copy.classList.add('pay-copy');
        const doneBtn=button('입금을 마쳤습니다 · 화환 올리기',p,async e=>{
          const b=e.currentTarget;b.disabled=true;b.textContent='기록하는 중…';
          const r=await window.__hallPost({action:'wreath',hall:window.__HALL.hallLabel,deceased:window.__HALL.deceased,kind:order.kind,sender:order.sender,message:order.message,payer:window.__guestName||order.sender,method});
          if(!r||!r.ok){b.disabled=false;b.textContent='입금을 마쳤습니다 · 화환 올리기';status.textContent='기록이 저장되지 않았습니다. 인터넷 연결을 확인하고 한 번 더 눌러 주세요. 계속 안 되면 1533-9459로 연락 주세요.';return;}
          order.id=r.id;
          if(!saved.orders.some(x=>x.id===order.id)){saved.orders.push(order);window.__allOrders.push(order);}
          const persisted=save();display(order);receipt(order,onExit,persisted);
        },true);
        doneBtn.classList.add('pay-done','wr-done');
        const onBack=()=>{if(document.visibilityState!=='visible'||!sentTried||!doneBtn.isConnected)return;
          
          doneBtn.classList.add('wr-glow');setTimeout(()=>doneBtn.scrollIntoView({block:'center',behavior:'smooth'}),250);};
        document.addEventListener('visibilitychange',onBack);window.addEventListener('pageshow',onBack);
        button('리본 수정',p,()=>checkout(order.kind,onExit));
      },onExit);
    }
    """ + s[j:]
rep("element('p',persisted?'가상 결제 완료 · 전시 완료 · 이 기기의 가족 기록에 추가됨':'가상 전시 완료 · 브라우저 설정으로 재방문 저장이 제한됩니다.',p);",
    "element('p','빈소에 올려 드렸습니다. 먼길에서 입금을 확인합니다. 입금이 확인되지 않으면 내려질 수 있습니다.',p);")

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
    "          row('보낼 금액',won(value),'pay-amt');\n")
rep("modal('조의금 보내기',p=>{\n          const box=element('div','',p,{className:'pay-acct'});",
    "modal('조의금 보내기',p=>{\n          dialog.dataset.theme='gift';"
    "const hd=element('div','',p,{className:'gf-head'});element('span','받는 분',hd);element('b','상주 '+A.holder,hd);"
    "element('p','조의금은 먼길을 거치지 않고 상주 계좌로 바로 갑니다.',hd);\n          const box=element('div','',p,{className:'pay-acct'});")
rep("          row('받는 분','상주 '+A.holder);\n", "")
rep("element('p','조의금은 먼길을 거치지 않고 상주 계좌로 바로 갑니다. 수수료가 없습니다.',p,{className:'pay-note'});",
    "element('p','수수료가 없습니다.',p,{className:'pay-note'});")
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
    ""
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
    '.pay-done-glow{animation:payBlink 1.1s ease-in-out infinite;position:relative}'
    '@keyframes payBlink{0%,100%{filter:brightness(1);box-shadow:0 0 0 0 rgba(255,217,142,.85)}50%{filter:brightness(1.18);box-shadow:0 0 0 12px rgba(255,217,142,0);background:#f3d58c}}'
    '.pay-back{font-size:17px!important;font-weight:700;color:#ffd98e!important}'
    '#visit-dialog[data-theme=gift]{border:2px solid #c9a866;border-top:8px solid #c9a866}'
    '.gf-head{display:grid;gap:4px;padding:16px;border-radius:12px;background:#3a3222;border:1px solid #d4b06a;text-align:center}'
    '.gf-head span{font-size:16px;color:#e8d9b8}.gf-head b{font-size:28px;color:#ffd98e;letter-spacing:.03em}'
    '#visit-dialog-body .gf-head p{font-size:16px;color:#f0e2c2;margin:0}'
    '#visit-dialog[data-theme=wreath]{background:#18212b;border:2px solid #8fb0d0;border-top:8px solid #8fb0d0}'
    '#visit-dialog[data-theme=wreath] #visit-title{color:#dbe8f5}'
    '.wr-head{display:grid;gap:4px;padding:16px;border-radius:12px;background:#22344a;border:1px solid #8fb0d0;text-align:center}'
    '.wr-head span{font-size:16px;color:#c3d4e6}.wr-head b{font-size:24px;line-height:1.35;color:#ffffff;word-break:keep-all}'
    '#visit-dialog-body .wr-warn{font-size:17px;font-weight:700;color:#ffe08a;line-height:1.55;word-break:keep-all}'
    '.wr-acct{background:#1f2c3a!important;border-color:#56708c!important}'
    '.wr-acct .pay-row{color:#c3d4e6}.wr-acct .pay-row.pay-amt b{color:#ffffff}'
    '#visit-dialog button.wr-done{background:#cfe0f2!important;color:#13202d!important;border:0!important}'
    '.wr-glow{animation:wrBlink 1.1s ease-in-out infinite}'
    '@keyframes wrBlink{0%,100%{filter:brightness(1);box-shadow:0 0 0 0 rgba(207,224,242,.85)}50%{filter:brightness(1.15);box-shadow:0 0 0 12px rgba(207,224,242,0)}}'
    '#closing #memorial-bgm-toggle{display:none!important}'
    '#hall-exit{display:flex;flex-direction:column;align-items:center;gap:8px;margin:18px 0 6px}'
    '.hall-exit-btn{min-width:260px;min-height:62px;padding:0 30px;border-radius:14px;border:0;background:linear-gradient(145deg,#ecd59e,#c9a866);color:#1a1d18;font-size:21px;font-weight:800;cursor:pointer}'
    '.hall-exit-note{margin:0;font-size:16px;color:#cfc6b3}'
    '#closing #again{margin-top:30px!important;min-height:44px;padding:0 18px;font-size:16px;opacity:.85;background:transparent;border:1px solid #5b564a}'
    '.pay-demo{')

# ── 8-2) 로딩 그림: 체험관 그림(마음관·예시 고인)이 아니라, 실제 조문관용 그림(간판 '빈소', 안내판 흐림) ──
import base64 as _b64
_hp = 'data:image/jpeg;base64,' + _b64.b64encode((Path(__file__).resolve().parent / 'hall_poster.jpg').read_bytes()).decode()
rep(r'(<img alt="온라인조문관 먼길 로비" fetchpriority="high" src=")data:image/[a-z]+;base64,[A-Za-z0-9+/=]+(")', lambda m: m.group(1) + _hp + m.group(2), regex=True)

# ── 9) 3D 모델·영정 경로 ──
s = re.sub(r'"models/(\w+\.glb)":"models/\1"', r'"models/\1":"../../joomun8/models/\1"', s)
m = re.search(r'<script>window\.memorialAssets=\{.*?\}', s, re.S)
if not m:
    sys.exit('memorialAssets 를 찾지 못함')
k = s.index('</script>', m.end())
s = s[:k] + ';if(window.__HALL&&window.__HALL.portrait)window.memorialAssets["textures/sample-portrait.jpg"]=window.__HALL.portrait;' + s[k:]

# 제목·설명
s = re.sub(r'<title>[^<]*</title>', '<title>온라인조문관 먼길</title>', s, count=1)
s = s.replace('<meta property="og:title" content="온라인조문관 먼길 · 체험관">', '<meta property="og:title" content="온라인조문관 먼길">')
s = s.replace('온라인조문관 먼길 체험 (예시)', '온라인조문관 먼길')
s = s.replace('장례식장에 오지 못하신 분들을 위한 3D 온라인 조문 체험입니다. (예시)', '장례식장에 오지 못하신 분들을 위한 온라인 조문관입니다.')

# 옛 주소(빛고을장례119.com/baeung/…, /meongil/…) → meongil.kr 자동 이동  MEONGIL_MOVE
_m = re.search(r'<head[^>]*>', s)
_R = "<script>(function(){var h=location.hostname;if(h==='xn--119-hd8l686b5tiiiqgwa.com'||h==='www.xn--119-hd8l686b5tiiiqgwa.com'||h==='빛고을장례119.com'){location.replace('https://meongil.kr'+location.pathname.replace(/^\\/(meongil|baeung)/,'')+location.search+location.hash);}})();</script>"
s = s[:_m.end()] + '\n' + _R + s[_m.end():]

# 조의금·화환 화면 2단계(보내기 → 확인)
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pay_twostep
s = pay_twostep.apply(s, False)

for _bad in ('마음관', '\\uB9C8\\uC74C\\uAD00', '\\uB9C8 \\uC74C'):
    if _bad in s:
        sys.exit('실제 조문관에 체험관 이름(마음관)이 남아 있습니다: ' + _bad)
OUT_DIR.mkdir(parents=True, exist_ok=True)
(OUT_DIR / 'index.html').write_text(s, encoding='utf-8')

load = '''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>온라인조문관 먼길</title>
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
    document.getElementById('m').innerHTML='링크를 다시 확인해 주세요.<br>도움이 필요하시면<br><a href="tel:15339459">온라인조문관 먼길<br>1533-9459</a>';}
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
<meta name="robots" content="noindex,nofollow"><title>온라인조문관 먼길</title>
<style>
body{margin:0;min-height:100vh;display:grid;place-items:center;background:#111312;color:#f3eee4;font-family:'Noto Sans KR',sans-serif;text-align:center}
.box{padding:36px 26px;max-width:440px}.f{font-size:56px;color:#d4b06a;line-height:1}
h1{font-family:'Noto Serif KR',serif;font-size:28px;font-weight:600;margin:22px 0 14px;letter-spacing:.04em}
p{font-size:19px;line-height:1.75;color:#d9cfba;margin:0 0 10px}.sm{font-size:17px;color:#b9b09b;margin-top:22px}
.logo{margin-top:34px}.logo img{height:64px;width:auto}.tel{margin-top:8px;font-size:17px;color:#cfc6b3}.tel a{color:#e6cb8f}
</style></head><body><div class="box"><div class="f">✿</div>
<h1>조문해 주셔서 감사합니다</h1>
<p>보내 주신 마음은<br>유가족께 잘 전하겠습니다.</p>
<p class="sm">이제 이 화면을 닫으셔도 됩니다.<br>카카오톡에서 여셨다면 화면 위 <b>X</b>(닫기)를 눌러 주세요.</p>
<div class="logo"><img src="../img/logo/meongil-header-dark.svg" width="206" height="92" alt="온라인조문관 먼길"></div><div class="tel">문의 <a href="tel:15339459">1533-9459</a></div>
</div></body></html>
"""
(OUT_DIR / 'bye.html').write_text(bye, encoding='utf-8')
print('완성:', OUT_DIR / 'index.html', len(s), '자')


# 옛 주소 → meongil.kr 자동 이동 (load.html · bye.html)  MEONGIL_MOVE2
for _f in ('load.html', 'bye.html'):
    _p = OUT_DIR / _f
    if _p.exists():
        _t = _p.read_text(encoding='utf-8')
        if 'https://meongil.kr' not in _t:
            _m = re.search(r'<head[^>]*>', _t)
            _t = _t[:_m.end()] + '\n' + _R + _t[_m.end():]
            _p.write_text(_t, encoding='utf-8')
