document.documentElement.classList.add("rv");
/* 온라인조문관 먼길 홈페이지 — 설정은 아래 CONFIG 한 곳에서만 바꾸세요. 빈칸('')인 항목은 화면에 〔 〕 표시로 남습니다. */
const CONFIG = {
  phone: '1533-9459',   // 먼길 대표전화
  kakao: '',            // 카카오톡 채널 주소 예: 'https://pf.kakao.com/_xxxx'
  email: 'prumirinfo@gmail.com',
  ceo: '이정록',         // 대표자명
  address: '광주광역시 서구 천변좌로 260, 2층',  // 사업장 주소 (사업자등록증명 기준)
  ecommerce: '2022-광주서구-0721',  // 통신판매업 신고번호
  retention: '',        // 개인정보 보관 기간 예: '발인 후 6개월'
  callback: '',         // 사전신청 후 연락 시간 예: '1시간'
  openTime: '',         // 상 발생 후 조문관 개설 소요 시간 안내 문장
  shipTime: '',         // 답례품 배송 기간 안내 문장
  staff: '',            // 상담 인력 소개 문장 (사실만)
  demoUrl: 'https://xn--119-hd8l686b5tiiiqgwa.com/baeung/demo/',   // 체험관 주소 (새 도메인으로 옮기면 여기만 바꾸면 됨)
  videoUrl: '',         // 유가족 안내 영상: 유튜브 주소 또는 mp4 주소
  formEndpoint: 'https://script.google.com/macros/s/AKfycbyvV6yUy_zbrwQvhwNqurj1AqfKIxAG8-93uQzBBxGrHnyUmxqt75sXo5zGODemhN16sg/exec',     // 사전신청·상담 신청을 받는 구글 시트 주소 (조의금 시트와 같은 주소)
  ga4: '',              // GA4 측정 ID 예: 'G-XXXXXXX'
  clarity: ''           // Microsoft Clarity 프로젝트 ID
};

(function () {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];

  /* 1) 설정값 채우기 */
  $$('[data-cfg]').forEach(el => {
    const v = CONFIG[el.dataset.cfg];
    if (v) el.textContent = v; else el.classList.add('todo');
  });
  $$('[data-todo]').forEach(el => el.classList.add('todo'));
  const tel = CONFIG.phone ? 'tel:' + CONFIG.phone.replace(/[^\d+]/g, '') : null;
  $$('.js-call').forEach(a => { if (tel) a.href = tel; });

  /* 2) 분석 도구 (ID가 있을 때만) */
  function track(name) {
    if (window.gtag) gtag('event', name);
    if (window.clarity) clarity('event', name);
  }
  if (CONFIG.ga4) {
    const s = document.createElement('script'); s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + CONFIG.ga4; document.head.appendChild(s);
    window.dataLayer = window.dataLayer || []; window.gtag = function () { dataLayer.push(arguments); };
    gtag('js', new Date()); gtag('config', CONFIG.ga4);
  }
  if (CONFIG.clarity) {
    (function (c, l, a, r, i, t, y) { c[a] = c[a] || function () { (c[a].q = c[a].q || []).push(arguments) };
      t = l.createElement(r); t.async = 1; t.src = 'https://www.clarity.ms/tag/' + i;
      y = l.getElementsByTagName(r)[0]; y.parentNode.insertBefore(t, y); })(window, document, 'clarity', 'script', CONFIG.clarity);
  }
  document.addEventListener('click', e => { const t = e.target.closest('[data-track]'); if (t) track(t.dataset.track); });

  /* 3) 조문관 체험 — 누를 때만 불러옴 (약 3MB) */
  const modal = $('#demo'), frame = modal ? $('.demo-frame', modal) : null;
  let lastFocus = null;
  function openDemo() {
    lastFocus = document.activeElement;
    if (!frame.firstChild) {
      const f = document.createElement('iframe');
      f.src = CONFIG.demoUrl; f.title = '온라인조문관 먼길 체험';
      f.allow = 'autoplay; fullscreen'; f.setAttribute('allowfullscreen', '');
      frame.appendChild(f);
    }
    modal.hidden = false; document.body.style.overflow = 'hidden';
    $('.demo-x', modal).focus();
  }
  function closeDemo() {
    modal.hidden = true; document.body.style.overflow = '';
    frame.innerHTML = '';                 // 닫으면 소리·3D 정지
    if (lastFocus) lastFocus.focus();
  }
  if (modal) {
  $$('.js-demo').forEach(b => b.addEventListener('click', openDemo));
  $('.demo-x', modal).addEventListener('click', closeDemo);
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && !modal.hidden) closeDemo(); });
  }

  /* 4) 유가족 안내 영상 */
  if (CONFIG.videoUrl && $('#video-box')) {
    const box = $('#video-box'); const u = CONFIG.videoUrl;
    const yt = u.match(/(?:youtu\.be\/|v=|shorts\/|embed\/)([\w-]{11})/);
    const ph = $('.video-ph', box);
    ph.querySelector('small').textContent = '눌러서 보기';
    box.style.cursor = 'pointer';
    box.addEventListener('click', function play() {
      box.removeEventListener('click', play);
      if (yt) { const f = document.createElement('iframe'); f.src = 'https://www.youtube-nocookie.com/embed/' + yt[1] + '?autoplay=1&rel=0'; f.allow = 'autoplay; encrypted-media; fullscreen'; f.title = '유가족 안내 영상'; box.appendChild(f); }
      else { const v = document.createElement('video'); v.src = u; v.controls = true; v.autoplay = true; v.playsInline = true; box.appendChild(v); }
      ph.remove(); track('video_play');
    });
  }

  /* 5) 사전신청 양식 */
  const form = $('#apply-form');
  if (form) {
  const err = $('.f-err', form);
  const telOk = v => /^(01[016789]\d{7,8}|0\d{1,2}\d{7,8})$/.test(v.replace(/\D/g, ''));
  form.addEventListener('submit', async e => {
    e.preventDefault();
    const d = Object.fromEntries(new FormData(form));
    let msg = '';
    $$('[aria-invalid]', form).forEach(x => x.removeAttribute('aria-invalid'));
    const bad = (name, m) => { const x = form.elements[name]; x.setAttribute('aria-invalid', 'true'); if (!msg) { msg = m; x.focus(); } };
    if (!d.name || d.name.trim().length < 2) bad('name', '성함을 적어 주세요.');
    if (!d.tel || !telOk(d.tel)) bad('tel', '연락처를 정확히 적어 주세요. 예) 010-1234-5678');
    if (!d.region) bad('region', '지역을 선택해 주세요.');
    if (!d.agree && !msg) { msg = '개인정보 수집·이용에 동의해 주세요.'; }
    if (msg) { err.textContent = msg; err.hidden = false; return; }
    err.hidden = true;
    const btn = $('button[type=submit]', form); btn.disabled = true; btn.textContent = '보내는 중…';
    try {
      if (CONFIG.formEndpoint) {
        const r = await fetch(CONFIG.formEndpoint, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' },
          body: JSON.stringify({ action: 'apply', ...d, agree: true, at: new Date().toISOString(), page: location.href }) });
        const j = await r.json();          // 시트가 저장했다고 답해야만 '접수'로 보여 줌
        if (!j || !j.ok) throw new Error(j && j.error || 'fail');
      }
      $$('.f, .f2, .agree, button[type=submit]', form).forEach(x => x.hidden = true);
      const done = $('.f-done', form); done.hidden = false;
      if (!CONFIG.formEndpoint) done.querySelector('span').textContent = '(미리 보기) 아직 접수 연결 전이라 실제로 전송되지는 않았습니다.';
      track('apply_done');
    } catch (x) {
      btn.disabled = false; btn.textContent = '무료로 미리 신청하기';
      err.textContent = '접수되지 않았습니다. 번거로우시겠지만 1533-9459로 전화 주시면 바로 도와드리겠습니다.'; err.hidden = false;
    }
  });

  }

  /* 모바일 하단 고정 바: 첫 화면을 지난 뒤에만 보이기 */
  const mbar = $('.mbar'), heroEl = $('.hero');
  if (mbar && heroEl && 'IntersectionObserver' in window) {
    const io2 = new IntersectionObserver(es => es.forEach(en => mbar.classList.toggle('show', !en.isIntersecting)), { threshold: 0.05 });
    io2.observe(heroEl);
  } else if (mbar) mbar.classList.add('show');

  /* "경황없는 그날…" 빛 연출: 화면에 들어오면 한 번 */
  const we = $('.worry-end'), tw = $('.turn2');
  if (we && 'IntersectionObserver' in window) {
    const io3 = new IntersectionObserver(es => es.forEach(en => {
      if (!en.isIntersecting) return;
      io3.disconnect();
      setTimeout(() => we.classList.add('glow'), 300);
      if (tw) setTimeout(() => tw.classList.add('draw'), 1400);
    }), { threshold: 0.6 });
    io3.observe(we);
  } else if (tw) tw.classList.add('draw');

  /* 6) 은은한 등장 효과 */
  if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const io = new IntersectionObserver(es => es.forEach(en => { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } }), { rootMargin: '0px 0px -8% 0px' });
    $$('.sec .wrap > *').forEach(el => { el.classList.add('reveal'); io.observe(el); });
  }
})();

/* 영상 보기 유도: 화살표 문구·가운데 재생 버튼 → 영상 재생 */
(function(){
  document.querySelectorAll('.hero-phone').forEach(function(box){
    var fr=box.querySelector('.vframe'),v=box.querySelector('video');if(!fr||!v)return;
    function play(){fr.classList.add('playing');try{v.play();}catch(e){}if(window.innerWidth<=900)fr.scrollIntoView({behavior:'smooth',block:'center'});}
    box.querySelectorAll('.vguide,.vplay,.vside').forEach(function(b){b.addEventListener('click',play);});
    v.addEventListener('play',function(){fr.classList.add('playing');});
  });
})();

/* 준비 체크리스트: 나타나기 + 체크 진행률 */
(function(){
  var kit=document.querySelector('.ready-kit');if(!kit)return;
  if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){kit.classList.add('in');io.disconnect();}});},{threshold:.2});io.observe(kit);}else kit.classList.add('in');
  var ins=kit.querySelectorAll('.rk-in'),bar=kit.querySelector('.rk-bar i'),prog=kit.querySelector('.rk-prog'),cnt=kit.querySelector('.rk-count');
  function upd(){var n=0;ins.forEach(function(i){if(i.checked)n++;});bar.style.width=(n/ins.length*100)+'%';
    if(n===ins.length){prog.classList.add('done');cnt.innerHTML='모두 준비되셨습니다. 상담 때 확인만 하시면 됩니다.';}
    else{prog.classList.remove('done');cnt.innerHTML='준비된 항목 <b>'+n+'</b> / '+ins.length;}}
  ins.forEach(function(i){i.addEventListener('change',upd);});
  kit.querySelectorAll('.rk-tx a').forEach(function(a){a.addEventListener('click',function(e){e.stopPropagation();});});
})();

/* 비용 섹션 등장 연출 */
(function(){var f=document.querySelector('.fee');if(!f)return;
  if(!('IntersectionObserver' in window)){f.classList.add('in');return;}
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){f.classList.add('in');io.disconnect();}});},{threshold:.25});io.observe(f);})();
(function(){var k=document.querySelector('.ready-kit');if(!k)return;k.addEventListener('change',function(){k.classList.add('touched');});})();

/* 3분 영상 자세히 보기: 누르면 그 자리에서 열고 재생 */
(function(){
  var b=document.querySelector('.more-vid-btn'),fr=document.querySelector('.more-vid-frame');if(!b||!fr)return;
  var v=fr.querySelector('video');
  b.addEventListener('click',function(){
    var open=fr.hidden;fr.hidden=!open;b.setAttribute('aria-expanded',String(open));
    b.textContent=open?'영상 닫기':'▶ 3분 영상으로 자세히 보기';
    if(open){fr.scrollIntoView({behavior:'smooth',block:'center'});try{v.play();}catch(e){}}else{try{v.pause();}catch(e){}}
  });
})();

/* 이용 순서: 하나씩 나타나기 + 진행선 */
(function(){
  var items=[].slice.call(document.querySelectorAll('.fs,.fs-split,#how .h3>li:not(.harrow),.who-c,.gus'));
  if(!items.length)return;
  function show(e){e.classList.add('in');}
  if('IntersectionObserver' in window&&!matchMedia('(prefers-reduced-motion:reduce)').matches){
    var io=new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){var el=x.target,d=+(el.dataset.d||0);setTimeout(function(){show(el)},d);io.unobserve(el);}});},{threshold:.25,rootMargin:'0px 0px -8% 0px'});
    var how=document.querySelectorAll('#how .h3>li:not(.harrow)');[].forEach.call(how,function(el,i){el.dataset.d=i*220;});[].forEach.call(document.querySelectorAll('.who-c'),function(el,i){el.dataset.d=i*180;});
    items.forEach(function(el){io.observe(el);});
  }else items.forEach(show);
  var list=document.querySelector('.fsteps'),line=list&&list.querySelector('.fs-line');
  if(list&&line&&!matchMedia('(prefers-reduced-motion:reduce)').matches){
    var tick=function(){var r=list.getBoundingClientRect(),vh=innerHeight,p=(vh*.7-r.top)/r.height;p=Math.max(0,Math.min(1,p));line.style.setProperty('--fsp',(p*100).toFixed(1)+'%');};
    addEventListener('scroll',tick,{passive:true});addEventListener('resize',tick);tick();
  }
})();

/* 휴대폰 메뉴 열기·닫기 */
(function(){
  var btn=document.querySelector('.m-menu-btn'),menu=document.getElementById('m-menu');if(!btn||!menu)return;
  function open(){menu.hidden=false;btn.setAttribute('aria-expanded','true');document.documentElement.style.overflow='hidden';var c=menu.querySelector('.m-menu-close');c&&c.focus();}
  function close(){menu.hidden=true;btn.setAttribute('aria-expanded','false');document.documentElement.style.overflow='';}
  btn.addEventListener('click',open);
  menu.addEventListener('click',function(e){if(e.target===menu||e.target.closest('.m-menu-close')||e.target.closest('a'))close();});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!menu.hidden){close();btn.focus();}});
})();
