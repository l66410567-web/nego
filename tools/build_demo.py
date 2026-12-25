# -*- coding: utf-8 -*-
"""
체험관(meongil/demo) 만들기 — 원본 joomun8/index.html 은 고치지 않습니다.
실제 조문관(build_hall.py)과 같은 화면 흐름을 '체험 모드'로 넣습니다.
- 돈이 움직이지 않음: 토스·카카오페이 버튼은 안내만, 계좌는 모두 가짜
- 시트로 아무것도 보내지 않음
- 예시 고인·화환·조문객 이름·○○ 가림은 그대로
실행: python3 tools/build_demo.py
"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'joomun8' / 'index.html'
OUT_DIR = ROOT / 'meongil' / 'demo'
s = SRC.read_text(encoding='utf-8')


def rep(old, new, count=1, regex=False):
    global s
    n = len(re.findall(old, s)) if regex else s.count(old)
    if n != count:
        sys.exit(f'[중단] {n}곳 발견 (기대 {count}): {old[:80]!r}')
    s = re.sub(old, new, s) if regex else s.replace(old, new)


FAKE_ACCT = '체험은행'
FAKE_NO = '000-0000-0000'

# ── 1) 전광판: 체험하신 분 이름은 국화 올린 뒤 한 번만, 예시 이름은 계속 천천히 ──
rep('p==="offer"?y(d[f%d.length],', 'p==="offer"?y(window.__tk||d[f%d.length],')
rep('d.splice(f%d.length+1,0,(_||"\\uC775\\uBA85\\uC758 \\uC870\\uBB38\\uAC1D")+" \\uB2D8"),R()',
    '(window.__tk=(_||"\\uC775\\uBA85\\uC758 \\uC870\\uBB38\\uAC1D")+" \\uB2D8",p="offer",x(),setTimeout(function(){window.__tk=null},5200)),R()')

# ── 2) 마지막 화면: 문구, 번호 바로잡기, 나가기 버튼 ──
rep('G(V+" · 댁으로 보내 드립니다")', 'G("조문을 마치셨습니다")')
rep('상담 1533-9657', '상담 1533-9459')
rep("finishHint.textContent='고인께 남겨주신 마음에 감사드립니다.';",
    "finishHint.textContent='고인께 남겨주신 마음에 감사드립니다.';window.__showExit&&window.__showExit();")
rep("finishHint.textContent='추모관을 방문해 주셔서 감사합니다.';",
    "finishHint.textContent='추모관을 방문해 주셔서 감사합니다.';window.__showExit&&window.__showExit();")

# ── 3) 모달 테마 초기화, 성함 기억(화환 리본 이름 미리 채우기) ──
rep("body.replaceChildren();", "body.replaceChildren();dialog.removeAttribute('data-theme');")
rep("nameField.placeholder='성함 (예: 홍길동)';",
    "nameField.placeholder='성함 (예: 홍길동)';nameField.addEventListener('input',()=>{window.__guestName=nameField.value.trim();});")

# ── 4) 조의금 화면 (금색) — 체험 모드 ──
rep(r"const FAMILY_ACCOUNT=\{demo:true[^}]*\};",
    "const FAMILY_ACCOUNT={demo:true,holder:'홍철수',bank:'" + FAKE_ACCT + "',accountNo:'" + FAKE_NO + "',kakaoLink:''};",
    regex=True)
rep("function sendSheet(author,value){\n        const A=FAMILY_ACCOUNT, acct=A.bank+' '+A.accountNo;",
    "function sendSheet(author,value){\n        const A=FAMILY_ACCOUNT, acct=A.bank+' '+A.accountNo;let doneBtn=null;")
rep("modal('조의금 보내기',p=>{\n          const box=element('div','',p,{className:'pay-acct'});",
    "modal('조의금 보내기',p=>{\n          dialog.dataset.theme='gift';"
    "element('p','체험 화면 · 실제로 송금되지 않습니다',p,{className:'demo-tag'});"
    "const hd=element('div','',p,{className:'gf-head'});element('span','받는 분',hd);element('b','상주 '+A.holder,hd);"
    "element('p','조의금은 먼길을 거치지 않고 상주 계좌로 바로 갑니다.',hd);\n          const box=element('div','',p,{className:'pay-acct'});")
rep("          row('받는 분','상주 '+A.holder);\n", "")
rep("element('p','조의금은 먼길을 거치지 않고 상주 계좌로 바로 갑니다. 수수료가 없습니다.',p,{className:'pay-note'});",
    "element('p','수수료가 없습니다.',p,{className:'pay-note'});")
rep("if(A.demo){status.textContent='실제 조문관에서는 이 버튼을 누르면 토스 앱이 열리고, 상주 계좌와 '+won(value)+'이 입력된 송금 화면으로 이동합니다.';return;}",
    "if(A.demo){window.__demoSend(status,doneBtn,'토스',won(value),'gift');return;}")
rep("if(A.demo){status.textContent='실제 조문관에서는 이 버튼을 누르면 카카오페이 송금 화면이 열리고, 상주에게 바로 보낼 수 있습니다.';return;}",
    "if(A.demo){window.__demoSend(status,doneBtn,'카카오페이',won(value),'gift');return;}")
rep("const done=()=>{if(!silent)status.textContent='계좌번호를 복사했습니다. 은행 앱에서 붙여 넣어 보내 주세요. ('+acct+')';};",
    "const done=()=>{if(!silent)status.textContent='체험용 가짜 계좌번호를 복사했습니다. 실제 조문관에서는 상주 계좌번호가 복사됩니다.';};")
rep("if(A.demo)element('p','체험관에서는 실제로 송금되지 않습니다.',p,{className:'pay-demo'});", "")
rep("button('송금을 마쳤습니다 · 조문 계속',p,e=>{e.currentTarget.disabled=true;hasSentCondolence=true;close();submit(author);},true);",
    "doneBtn=button('송금을 마쳤습니다 · 조문 계속',p,e=>{e.currentTarget.disabled=true;hasSentCondolence=true;close();submit(author);},true);"
    "doneBtn.classList.add('pay-done');")

# ── 5) 화환·꽃바구니 (파란색, 조의금과 분리) — 체험 모드 ──
rep("const name=element('input','',element('label','보내는 분',form),{required:true,maxLength:18,placeholder:'성함 또는 단체명'});",
    "const name=element('input','',element('label','보내는 분 (리본에 적힐 이름)',form),{required:true,maxLength:18,placeholder:'성함 또는 단체명'});if(window.__guestName)name.value=window.__guestName;")
rep("element('strong','결제 전 확인',box,{className:'fx-title'});", "element('strong','보내기 전 확인',box,{className:'fx-title'});")
rep("row('유가족 확인','유가족 화면에서 보내신 분과 문구를 확인하실 수 있습니다');",
    "row('전시','실제 조문관에서는 빈소를 찾는 모든 조문객에게 보입니다');")
i = s.index("function confirmOrder(order,onExit) {")
j = s.index("function receipt(order,onExit=null,persisted=true){", i)
s = s[:i] + r"""function confirmOrder(order,onExit) {
      const P=products[order.kind], amt=P.price, payee='먼길(주식회사 푸르미르)', acct='""" + FAKE_ACCT + ' ' + FAKE_NO + r"""';
      let doneBtn=null;
      modal(P.label+' 대금 보내기',p=>{
        dialog.dataset.theme='wreath';
        element('p','체험 화면 · 실제로 결제되지 않습니다',p,{className:'demo-tag demo-tag-blue'});
        const hd=element('div','',p,{className:'wr-head'});
        element('span','받는 곳',hd);element('b','화환 대금 · '+payee,hd);
        element('p','이 돈은 상주께 드리는 조의금이 아닙니다. 화환 대금으로 '+payee+' 계좌에 입금됩니다.',p,{className:'wr-warn'});
        const box=element('div','',p,{className:'pay-acct wr-acct'});
        const row=(k,v,cls)=>{const r=element('div','',box,{className:'pay-row'+(cls?' '+cls:'')});element('span',k,r);element('b',v,r);};
        row('상품',P.label);row('리본',order.sender);row('예금주','주식회사 푸르미르');row('계좌',acct+' (체험용)');row('보낼 금액',won(amt),'pay-amt');
        const status=element('p','',p,{className:'pay-status',role:'status'});
        const toss=button('토스로 보내기',p,()=>window.__demoSend(status,doneBtn,'토스',won(amt),'wreath'));
        toss.classList.add('pay-toss');
        const copy=button('계좌번호 복사',p,()=>{try{navigator.clipboard.writeText(acct);}catch(e){}status.textContent='체험용 가짜 계좌번호를 복사했습니다. 실제 조문관에서는 먼길 계좌번호가 복사됩니다.';});
        copy.classList.add('pay-copy');
        doneBtn=button('입금을 마쳤습니다 · 화환 올리기',p,()=>{
          if(saved.orders.some(item=>item.id===order.id))return;
          saved.orders.push(order);const persisted=save();display(order);receipt(order,onExit,persisted);
        },true);
        doneBtn.classList.add('pay-done','wr-done');
        button('리본 수정',p,()=>checkout(order.kind,onExit));
      },onExit);
    }
    """ + s[j:]
rep("element('p',persisted?'가상 결제 완료 · 전시 완료 · 이 기기의 가족 기록에 추가됨':'가상 전시 완료 · 브라우저 설정으로 재방문 저장이 제한됩니다.',p);",
    "element('p','체험이 끝났습니다. 실제 조문관에서는 입금이 확인되면 빈소를 찾는 모든 분께 이 화환이 보입니다.',p);")

# ── 6) 체험 송금 흉내 + 나가기 버튼 ──
tail = '''<script>
window.__demoSend=function(status,btn,app,amount,theme){
  if(!status)return;
  status.classList.remove('pay-back');
  status.textContent='실제로는 여기서 '+app+' 앱이 열리고, '+amount+'이 입력된 송금 화면으로 넘어갑니다. (체험)';
};
window.__showExit=function(){
  var c=document.getElementById('closing'),again=document.getElementById('again');
  if(!c||!again||document.getElementById('hall-exit'))return;
  var w=document.createElement('div');w.id='hall-exit';
  w.innerHTML='<button type="button" class="hall-exit-btn">체험관 나가기</button><p class="hall-exit-note">누르시면 먼길 홈페이지로 돌아갑니다.</p>';
  again.before(w);
  w.querySelector('button').addEventListener('click',function(){location.href='../experience.html';});
};
</script>
'''
rep('</body>', tail + '</body>')

css = ('.demo-tag{display:inline-block;margin:0 0 10px!important;padding:5px 14px;border-radius:999px;border:1px solid rgba(212,176,106,.7);color:#ecd193!important;font-size:15px!important;font-weight:700}'
       '.demo-tag-blue{border-color:rgba(143,176,208,.8);color:#cfe0f2!important}'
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
       '#visit-dialog[data-theme=wreath] .pay-back{color:#ffe08a!important}'
       '#visit-dialog button.wr-done{background:#cfe0f2!important;color:#13202d!important;border:0!important}'
       '.wr-glow{animation:wrBlink 1.1s ease-in-out infinite}'
       '@keyframes wrBlink{0%,100%{filter:brightness(1);box-shadow:0 0 0 0 rgba(207,224,242,.85)}50%{filter:brightness(1.15);box-shadow:0 0 0 12px rgba(207,224,242,0)}}'
       '#closing #memorial-bgm-toggle{display:none!important}'
       '#hall-exit{display:flex;flex-direction:column;align-items:center;gap:8px;margin:18px 0 6px}'
       '.hall-exit-btn{min-width:260px;min-height:62px;padding:0 30px;border-radius:14px;border:0;background:linear-gradient(145deg,#ecd59e,#c9a866);color:#1a1d18;font-size:21px;font-weight:800;cursor:pointer}'
       '.hall-exit-note{margin:0;font-size:16px;color:#cfc6b3}'
       '#closing #again{margin-top:30px!important;min-height:44px;padding:0 18px;font-size:16px;opacity:.85;background:transparent;border:1px solid #5b564a}'
       '@media (prefers-reduced-motion:reduce){.pay-done-glow,.wr-glow{animation:none}}')
rep('.pay-demo{', css + '.pay-demo{')

# ── 7) 모델 경로 (원본 폴더의 모델을 그대로 사용) ──
n = len(re.findall(r'"models/(\w+\.glb)":"models/\1"', s))
if n == 0:
    sys.exit('[중단] 모델 경로를 찾지 못함')
s = re.sub(r'"models/(\w+\.glb)":"models/\1"', r'"models/\1":"../../joomun8/models/\1"', s)

# 옛 주소(빛고을장례119.com/baeung/…, /meongil/…) → meongil.kr 자동 이동  MEONGIL_MOVE
_m = re.search(r'<head[^>]*>', s)
s = s[:_m.end()] + '\n' + "<script>(function(){var h=location.hostname;if(h==='xn--119-hd8l686b5tiiiqgwa.com'||h==='www.xn--119-hd8l686b5tiiiqgwa.com'||h==='빛고을장례119.com'){location.replace('https://meongil.kr'+location.pathname.replace(/^\\/(meongil|baeung)/,'')+location.search+location.hash);}})();</script>" + s[_m.end():]

# 조의금·화환 화면 2단계(보내기 → 확인)
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pay_twostep
s = pay_twostep.apply(s, True)

OUT_DIR.mkdir(parents=True, exist_ok=True)
(OUT_DIR / 'index.html').write_text(s, encoding='utf-8')
print('완성:', OUT_DIR / 'index.html', len(s), '자, 모델', n, '개')
