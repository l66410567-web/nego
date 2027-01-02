/* 메인 화면 가운데 팝업: 온라인조문관 안내 */
(function(){
'use strict';
if(window.__mgPop) return;
window.__mgPop = true;

var HIDE = 'mg_hide_until', SEEN = 'mg_closed';
var SITE = 'https://meongil.kr/';
var Q = '?utm_source=bitgoeul&utm_medium=card&utm_content=main';

function hidden(){
  try { if((+localStorage.getItem(HIDE) || 0) > Date.now()) return true; } catch(e) {}
  try { if(sessionStorage.getItem(SEEN)) return true; } catch(e) {}
  return false;
}
function remember(today){
  try { sessionStorage.setItem(SEEN, '1'); } catch(e) {}
  if(!today) return;
  var end = new Date(); end.setHours(24, 0, 0, 0);
  try { localStorage.setItem(HIDE, String(end.getTime())); } catch(e) {}
}

var css = document.createElement('link');
css.rel = 'stylesheet';
css.href = 'mg-card.css?v=2';
document.head.appendChild(css);

var HTML =
'<div class="mg-pop" role="dialog" aria-modal="true" aria-label="온라인조문관 안내" tabindex="-1">' +
  '<button type="button" class="mg-x" aria-label="닫기" data-track="mg_card_close">&#10005;</button>' +
  '<div class="mg-scroll">' +
    '<section class="mg-v mg-v1">' +
      '<div class="mg-top">' +
        '<img class="mg-logo" src="' + SITE + 'img/logo/meongil-horizontal-light.svg" alt="온라인조문관 먼길" width="112" height="52">' +
        '<h2 class="mg-h">온라인조문관 <b>먼길</b> <em>론칭!</em></h2>' +
        '<img class="mg-photo" src="mg-popup-hall.webp" alt="온라인 조문관 화면. 나를 대신한 모습이 빈소로 들어갑니다." width="640" height="442">' +
      '</div>' +
      '<div class="mg-body">' +
        '<div class="mg-lead"><h3>직접 찾아뵙기 어려운 분도</h3>' +
          '<p>휴대전화로 분향·헌화·재배를 하고<br>유가족에게 위로의 마음을 전할 수 있습니다.</p></div>' +
        '<div class="mg-promise"><p><b>빛고을장례119</b>는 먼 곳에 계신 분들도<br>고인의 마지막 길에 함께하실 수 있도록<br><strong>정성을 다하겠습니다.</strong></p></div>' +
        '<button type="button" class="mg-main mg-to-guide">온라인조문 이용 안내 <i aria-hidden="true">&#8250;</i></button>' +
        '<p class="mg-by">온라인조문관 운영: 주식회사 푸르미르</p>' +
      '</div>' +
    '</section>' +
    '<section class="mg-v mg-v2" hidden>' +
      '<div class="mg-body">' +
        '<h2 class="mg-g-h">온라인조문 이용 안내</h2>' +
        '<div class="mg-box"><h3>무빈소250 <span>둘 중 하나를 고르세요</span></h3>' +
          '<div class="mg-two">' +
            '<div class="mg-a"><b>기본 온라인 조문관</b><p>헌화와 글로<br>마음을 전합니다.</p></div>' +
            '<div class="mg-b"><b>온라인조문관 먼길</b><p>나를 대신한 아바타가 분향·헌화·절을 올리고,<br>못 오신 분께는 식사 대신 답례품</p></div>' +
          '</div>' +
        '</div>' +
        '<div class="mg-box"><h3>가족장 · 제휴 장례식장</h3>' +
          '<p><b>부고 문자 대신</b> 온라인조문관 먼길을 선택하실 수 있습니다.</p></div>' +
        '<p class="mg-fine">먼길 개설·이용 무료 · 조의금은 상주 계좌로 바로<br>답례품 값은 가족 부담입니다.</p>' +
        '<a class="mg-main" target="_blank" rel="noopener" data-track="mg_card_experience" href="' + SITE + 'experience.html' + Q + '">먼길 체험해 보기 <i aria-hidden="true">&#8250;</i></a>' +
        '<div class="mg-sub">' +
          '<button type="button" class="mg-back">&#8249; 처음으로</button>' +
          '<a target="_blank" rel="noopener" data-track="mg_card_family" href="' + SITE + 'family.html' + Q + '">가족 이용 방법</a>' +
        '</div>' +
      '</div>' +
    '</section>' +
  '</div>' +
  '<div class="mg-bottom">' +
    '<label class="mg-today"><input type="checkbox"> 오늘 하루 보지 않기</label>' +
    '<button type="button" class="mg-close" data-track="mg_card_close">닫기</button>' +
  '</div>' +
'</div>';

var wrap = null, back = null, oldOverflow = '', timer = null;

function busy(){
  return !!document.querySelector('.modal.on, #pregisterModal.on, #botFab.hide, .m-menu.open');
}

function view(guide){
  wrap.querySelector('.mg-v1').hidden = guide;
  wrap.querySelector('.mg-v2').hidden = !guide;
  wrap.querySelector('.mg-scroll').scrollTop = 0;
}

function close(){
  if(!wrap) return;
  var el = wrap;
  wrap = null;
  remember(el.querySelector('.mg-today input').checked);
  el.classList.remove('mg-in');
  document.documentElement.style.overflow = oldOverflow;
  document.removeEventListener('keydown', onKey);
  if(back && back.focus) back.focus({preventScroll:true});
  setTimeout(function(){ if(el.parentNode) el.parentNode.removeChild(el); }, 300);
}

function onKey(e){
  if(e.key === 'Escape'){ close(); return; }
  if(e.key !== 'Tab') return;
  var list = Array.prototype.filter.call(
    wrap.querySelectorAll('button, a[href], input'),
    function(n){ return n.getClientRects().length > 0; });
  var first = list[0], last = list[list.length - 1], now = document.activeElement;
  if(e.shiftKey && (now === first || !wrap.contains(now))){ e.preventDefault(); last.focus(); }
  else if(!e.shiftKey && (now === last || !wrap.contains(now))){ e.preventDefault(); first.focus(); }
}

function open(guide){
  clearTimeout(timer);
  if(wrap) return;
  back = document.activeElement;
  wrap = document.createElement('div');
  wrap.className = 'mg-wrap';
  wrap.setAttribute('data-track', 'mg_card_view');
  wrap.innerHTML = HTML;
  wrap.addEventListener('click', function(e){ if(e.target === wrap) close(); });
  wrap.querySelector('.mg-x').addEventListener('click', close);
  wrap.querySelector('.mg-close').addEventListener('click', close);
  wrap.querySelector('.mg-to-guide').addEventListener('click', function(){ view(true); });
  wrap.querySelector('.mg-back').addEventListener('click', function(){ view(false); });
  document.body.appendChild(wrap);
  view(!!guide);
  oldOverflow = document.documentElement.style.overflow;
  document.documentElement.style.overflow = 'hidden';
  document.addEventListener('keydown', onKey);
  void wrap.offsetWidth;
  wrap.classList.add('mg-in');
  wrap.querySelector('.mg-pop').focus({preventScroll:true});
}

/* 닫은 뒤에도 다시 볼 수 있게 하단 '안내' 칸에 작은 링크 */
Array.prototype.forEach.call(document.querySelectorAll('.foot-col'), function(col){
  var head = col.querySelector('b');
  if(!head || head.textContent.trim() !== '안내') return;
  var a = document.createElement('a');
  a.href = '#';
  a.setAttribute('data-track', 'mg_menu');
  a.textContent = '온라인 조문관 안내';
  a.addEventListener('click', function(e){ e.preventDefault(); open(true); });
  col.appendChild(a);
});

function auto(){
  if(busy()){ timer = setTimeout(auto, 4000); return; }
  open(false);
}
if(!hidden()) timer = setTimeout(auto, 1200);
})();
