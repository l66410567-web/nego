# -*- coding: utf-8 -*-
"""조의금·화환 보내기 화면을 2단계(보내기 → 확인)로 나누는 공통 부분.
build_hall.py 와 build_demo.py 가 함께 씁니다. 기존 모양(색·카드)은 그대로 두고 순서만 나눕니다."""
import sys

JS = r'''<script>
window.__payTwoStep=function(kind,demo){
  var body=document.getElementById('visit-dialog-body');if(!body)return;
  var done=body.querySelector('.pay-done');if(!done||body.querySelector('.pay-s2'))return;
  var dlg=document.getElementById('visit-dialog');
  var amtEl=body.querySelector('.pay-row.pay-amt b'),amt=amtEl?amtEl.textContent:'';
  var head=body.querySelector(kind==='wreath'?'.wr-head':'.gf-head'),who='';
  if(head){var hb=head.querySelector('b');
    if(hb){if(kind!=='wreath'&&!/님께$/.test(hb.textContent))hb.textContent=hb.textContent+' 님께';who=hb.textContent;
      var big=document.createElement('strong');big.className='pay-big';big.textContent=amt;hb.after(big);}
    var hp=head.querySelector('p');if(hp&&kind!=='wreath')hp.textContent='상주 계좌로 바로 갑니다 · 수수료 없음';}
  if(amtEl)amtEl.closest('.pay-row').remove();
  body.querySelectorAll('.pay-note').forEach(function(n){n.remove();});
  var status=body.querySelector('.pay-status');
  var first=body.querySelector('.pay-toss')||body.querySelector('.pay-copy');
  var guide=document.createElement('p');guide.className='pay-guide';guide.textContent='아래 중 편한 것 하나를 누르세요';
  if(first)first.before(guide);
  var copy=body.querySelector('.pay-copy');if(copy)copy.textContent='은행 앱으로 보내기 (계좌 복사)';
  var nx=document.createElement('button');nx.type='button';nx.className='pay-next';nx.textContent='이미 보내셨나요? 다음으로 →';
  (copy||first).after(nx);
  var s2=document.createElement('div');s2.className='pay-s2';s2.hidden=true;
  var q=kind==='wreath'?'화환 대금을 보내셨나요?':'조의금을 보내셨나요?';
  var sub=kind==='wreath'?('먼길(주식회사 푸르미르) · '+amt):(who.replace(/ 님께$/,'')+' 님께 · '+amt);
  s2.innerHTML='<div class="pay-ok" aria-hidden="true">✓</div><p class="pay-q"></p><p class="pay-qs"></p>';
  s2.querySelector('.pay-q').textContent=q;s2.querySelector('.pay-qs').textContent=sub;
  done.textContent=kind==='wreath'?'네, 보냈습니다 · 화환 올리기':'네, 보냈습니다 · 조문 계속';
  s2.appendChild(done);
  var back=document.createElement('button');back.type='button';back.className='pay-again';back.textContent='아직이요, 다시 보낼게요';
  s2.appendChild(back);
  body.appendChild(s2);
  var kids=[].slice.call(body.children).filter(function(c){return c!==s2&&c!==status&&!c.classList.contains('demo-tag');});
  function show2(){
    if(!done.isConnected||!s2.hidden)return;
    kids.forEach(function(c){c.dataset.ph=c.hidden?'1':'';c.hidden=true;});
    if(status){status.textContent='';status.classList.remove('pay-back');s2.insertBefore(status,done);}
    s2.hidden=false;done.classList.add(kind==='wreath'?'wr-glow':'pay-done-glow');
    if(dlg)dlg.scrollTop=0;
  }
  function show1(){
    kids.forEach(function(c){c.hidden=c.dataset.ph==='1';});
    s2.hidden=true;done.classList.remove('wr-glow','pay-done-glow');
    if(status){status.textContent='';status.classList.remove('pay-back');guide.before(status);}
    if(dlg)dlg.scrollTop=0;
  }
  var armed=false;
  [body.querySelector('.pay-toss'),body.querySelector('.pay-kakao'),copy].forEach(function(b){
    if(b)b.addEventListener('click',function(){armed=true;if(demo)setTimeout(show2,2300);});
  });
  nx.addEventListener('click',show2);back.addEventListener('click',show1);
  var onBack=function(){if(document.visibilityState==='visible'&&armed&&done.isConnected)show2();};
  document.addEventListener('visibilitychange',onBack);window.addEventListener('pageshow',onBack);
  window.__payCur={show1:show1,show2:show2};
};
</script>
'''

CSS = ('.pay-big{display:block;margin:4px 0 2px;font-size:40px;font-weight:900;line-height:1.15;color:#ffffff;letter-spacing:.01em}'
       '.pay-guide{margin:18px 0 10px!important;font-size:19px!important;font-weight:700;color:#f6efe0!important;text-align:center}'
       '#visit-dialog button.pay-next{background:none!important;border:0!important;box-shadow:none!important;min-height:48px;margin-top:6px;color:#ecd193!important;font-size:18px!important;font-weight:700;text-decoration:underline;text-underline-offset:5px}'
       '#visit-dialog[data-theme=wreath] button.pay-next{color:#cfe0f2!important}'
       '.pay-s2{text-align:center;padding:8px 0 4px}'
       '.pay-ok{width:88px;height:88px;margin:8px auto 16px;border-radius:50%;display:grid;place-items:center;font-size:48px;font-weight:900;line-height:1;background:linear-gradient(145deg,#f3dc9f,#c9a866);color:#1a1d18;animation:payOkPop .5s cubic-bezier(.3,1.6,.5,1)}'
       '#visit-dialog[data-theme=wreath] .pay-ok{background:linear-gradient(145deg,#e6f0fa,#9fbcd8);color:#13202d}'
       '@keyframes payOkPop{from{transform:scale(.4);opacity:0}to{transform:scale(1);opacity:1}}'
       '#visit-dialog-body .pay-q{margin:0 0 8px;font-size:27px;font-weight:800;line-height:1.35;color:#fffaf0}'
       '#visit-dialog-body .pay-qs{margin:0 0 22px;font-size:19px;color:#e8d9b8}'
       '#visit-dialog[data-theme=wreath] .pay-qs{color:#c3d4e6}'
       '.pay-s2 .pay-done{width:100%;min-height:66px!important;font-size:20px!important}'
       '#visit-dialog button.pay-again{width:100%;min-height:54px;margin-top:12px;background:transparent!important;border:1px solid #6b6452!important;color:#e8dfcc!important;font-size:17.5px!important}'
       '.pay-s2 .pay-status{margin:0 0 14px}'
       '@media (prefers-reduced-motion:reduce){.pay-ok{animation:none}}')


def apply(s, demo):
    def one(old, new):
        if s.count(old) != 1:
            sys.exit(f'[2단계] {s.count(old)}곳: {old[:70]!r}')
        return s.replace(old, new)
    d = 'true' if demo else 'false'
    s = one("doneBtn.classList.add('pay-done');",
            "doneBtn.classList.add('pay-done');setTimeout(function(){window.__payTwoStep&&window.__payTwoStep('gift'," + d + ")},0);")
    s = one("doneBtn.classList.add('pay-done','wr-done');",
            "doneBtn.classList.add('pay-done','wr-done');setTimeout(function(){window.__payTwoStep&&window.__payTwoStep('wreath'," + d + ")},0);")
    s = one('.pay-demo{', CSS + '.pay-demo{')
    s = one('</body>', JS + '</body>')
    return s
