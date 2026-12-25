/** @OnlyCurrentDoc */
/**
 * 온라인조문관 먼길 조의금 명단 — Google Apps Script
 * ------------------------------------------------------------
 * 하는 일
 *  1) 시트 양식 만들기: '조의금명단' 탭(전체 기록) + '가족확인명단' 탭(주소 뺀 확인용)
 *  2) 조문관에서 "송금을 마쳤습니다"를 누르면, 이 시트에 한 줄씩 자동 저장 (상태: 확인 대기)
 *  3) 발송이 끝났거나 입금이 확인되지 않은 분의 주소·연락처 지우기 (개인정보 정리)
 *
 * 붙여 넣는 곳: 구글 시트 > 확장 프로그램 > Apps Script
 * 처음 한 번: 시트 위 메뉴 [먼길] > [① 처음 설정하기]
 */

const SHEET_NAME = '조의금명단';
const CHECK_NAME = '가족확인명단';
// 조문관 페이지와 같은 값을 써야 저장됩니다. 바꾸시면 먼길 담당자(Claude)에게 알려 주세요.
const SECRET = 'baeung-2026-condolence';

const HEADERS = ['접수번호', '조문관', '고인', '조문객', '관계', '확인 코드', '금액', '보낸 방법',
                 '신고 시각', '받는 분', '연락처', '주소', '상태', '메모'];
const STATUS = ['확인 대기', '입금 확인', '미확인', '발송 완료'];
const STATUS_COLORS = { '확인 대기': '#fff4cc', '입금 확인': '#d9ead3', '미확인': '#f4cccc', '발송 완료': '#d0e0f5' };
const COL = name => HEADERS.indexOf(name) + 1;

// 조문관목록: 상이 나면 직원이 한 줄 적는 곳 (조문관 페이지가 이 줄을 읽어 갑니다)
const HALL_NAME = '조문관목록';
const HALL_HEADERS = ['조문관 코드', '운영', '고인 성함', '상주', '장례식장·호실', '입관', '발인', '장지',
                      '예금주', '은행', '계좌번호', '카카오페이 송금 링크', '영정 사진 주소', '메모'];
const HCOL = name => HALL_HEADERS.indexOf(name) + 1;
const HALL_PAGE = 'https://meongil.kr/hall/?h=';

// 화환: 대금은 상주가 아니라 먼길(주식회사 푸르미르) 계좌로 받습니다. B열만 채우시면 됩니다.
const WSET_NAME = '화환설정';
const WSET = [
  ['받는 곳 표시', '먼길(주식회사 푸르미르)'],
  ['예금주', '주식회사 푸르미르'],
  ['은행', ''],
  ['계좌번호', ''],
  ['근조화환 금액', ''],
  ['꽃바구니 금액', ''],
  ['카카오페이 송금 링크 (없으면 비워 두기)', '']
];
const WORDER_NAME = '화환주문';
const WHEADERS = ['접수번호', '조문관', '고인', '품목', '리본 이름', '리본 문구', '입금자(조문객)', '금액',
                  '보낸 방법', '신고 시각', '상태', '메모'];
const WSTATUS = ['확인 대기', '입금 확인', '미확인', '취소'];
const WSTATUS_COLORS = { '확인 대기': '#fff4cc', '입금 확인': '#d9ead3', '미확인': '#f4cccc', '취소': '#e0e0e0' };
const WCOL = name => WHEADERS.indexOf(name) + 1;
const WKIND = { wreath: '근조화환', basket: '꽃바구니' };

/* 시트를 열 때 위쪽에 [먼길] 메뉴를 만듭니다 */
function onOpen() {
  SpreadsheetApp.getUi().createMenu('먼길')
    .addItem('① 처음 설정하기', 'setup')
    .addItem('새 조문관 만들기 (코드 발급)', 'newHall')
    .addItem('시험용 1줄 넣어 보기', 'testInsert')
    .addSeparator()
    .addItem('발송 끝난 분·미확인 분 주소 지우기', 'clearAddresses')
    .addToUi();
}

/* ① 처음 설정하기 — 탭, 머리줄, 상태 선택칸, 색, 필터를 만듭니다 (여러 번 눌러도 안전) */
function setup() {
  const ss = SpreadsheetApp.getActive();
  ss.setSpreadsheetTimeZone('Asia/Seoul');

  const sh = ss.getSheetByName(SHEET_NAME) || ss.insertSheet(SHEET_NAME, 0);
  sh.getRange(1, 1, 1, HEADERS.length).setValues([HEADERS])
    .setFontWeight('bold').setFontSize(12).setFontColor('#ffffff')
    .setBackground('#23362f').setVerticalAlignment('middle').setHorizontalAlignment('center');
  sh.setFrozenRows(1);
  sh.setRowHeight(1, 38);
  [120, 160, 90, 90, 100, 110, 100, 90, 140, 90, 130, 340, 100, 180]
    .forEach((w, i) => sh.setColumnWidth(i + 1, w));

  const rows = sh.getMaxRows() - 1;
  sh.getRange(2, 1, rows, HEADERS.length).setFontSize(12).setVerticalAlignment('middle');
  sh.getRange(2, COL('금액'), rows, 1).setNumberFormat('#,##0"원"');
  sh.getRange(2, COL('신고 시각'), rows, 1).setNumberFormat('yyyy-mm-dd hh:mm');
  sh.getRange(2, COL('연락처'), rows, 1).setNumberFormat('@');

  const statusRange = sh.getRange(2, COL('상태'), rows, 1);
  statusRange.setDataValidation(
    SpreadsheetApp.newDataValidation().requireValueInList(STATUS, true).setAllowInvalid(false).build());
  sh.setConditionalFormatRules(Object.keys(STATUS_COLORS).map(s =>
    SpreadsheetApp.newConditionalFormatRule().whenTextEqualTo(s)
      .setBackground(STATUS_COLORS[s]).setRanges([statusRange]).build()));
  if (!sh.getFilter()) sh.getRange(1, 1, sh.getMaxRows(), HEADERS.length).createFilter();

  // 가족확인명단: 조문관 이름을 B1에 적으면 그 가족 명단만, 주소·연락처 없이 보여 줍니다
  const ck = ss.getSheetByName(CHECK_NAME) || ss.insertSheet(CHECK_NAME, 1);
  ck.clear();
  ck.getRange('A1').setValue('조문관 이름 →').setFontWeight('bold').setFontSize(13);
  ck.getRange('B1').setBackground('#fff4cc').setFontSize(13).setFontWeight('bold');
  ck.getRange('A2').setValue('주소·연락처가 빠진 확인용 명단입니다. 유가족에게는 이 탭 내용만 보내세요.')
    .setFontColor('#7a6a48');
  ck.getRange('A4').setFormula(
    "=IF(B1=\"\",\"\",IFERROR(QUERY('" + SHEET_NAME + "'!A:N," +
    "\"select D, E, F, G, H, M where B contains '\"&SUBSTITUTE(B1,\"'\",\"''\")&\"' order by I\",1),\"이 조문관 이름으로 접수된 기록이 없습니다\"))");
  ck.getRange('A4:F4').setFontWeight('bold').setBackground('#23362f').setFontColor('#ffffff');
  ck.getRange('A4:F400').setFontSize(12);
  ck.getRange('D5:D400').setNumberFormat('#,##0"원"');
  [120, 100, 120, 110, 100, 100].forEach((w, i) => ck.setColumnWidth(i + 1, w));
  ck.setFrozenRows(4);

  // 조문관목록 탭
  const hs = ss.getSheetByName(HALL_NAME) || ss.insertSheet(HALL_NAME, 2);
  hs.getRange(1, 1, 1, HALL_HEADERS.length).setValues([HALL_HEADERS])
    .setFontWeight('bold').setFontSize(12).setFontColor('#ffffff')
    .setBackground('#23362f').setVerticalAlignment('middle').setHorizontalAlignment('center');
  hs.setFrozenRows(1);
  hs.setRowHeight(1, 38);
  [110, 70, 100, 150, 170, 150, 150, 130, 90, 100, 170, 200, 200, 200]
    .forEach((w, i) => hs.setColumnWidth(i + 1, w));
  const hrows = hs.getMaxRows() - 1;
  hs.getRange(2, 1, hrows, HALL_HEADERS.length).setFontSize(12).setNumberFormat('@');
  hs.getRange(2, HCOL('운영'), hrows, 1).setDataValidation(
    SpreadsheetApp.newDataValidation().requireValueInList(['운영', '종료'], true).setAllowInvalid(false).build());

  // 화환설정 탭: 이미 적어 두신 값은 지우지 않습니다
  const ws = ss.getSheetByName(WSET_NAME) || ss.insertSheet(WSET_NAME);
  WSET.forEach((r, i) => {
    ws.getRange(i + 1, 1).setValue(r[0]);
    const b = ws.getRange(i + 1, 2);
    if (b.getDisplayValue() === '' && r[1] !== '') b.setValue(r[1]);
  });
  ws.getRange(1, 1, WSET.length, 1).setFontWeight('bold').setBackground('#1f3346').setFontColor('#ffffff');
  ws.getRange(1, 2, WSET.length, 1).setNumberFormat('@').setBackground('#eef3f8');
  ws.getRange(1, 1, WSET.length, 2).setFontSize(13).setVerticalAlignment('middle');
  ws.setColumnWidth(1, 300); ws.setColumnWidth(2, 300);
  ws.getRange(WSET.length + 2, 1).setValue('은행·계좌번호·금액을 채우시면 조문관에 화환 주문이 열립니다. 금액은 숫자만 적어 주세요 (예: 30000).')
    .setFontColor('#55697d');

  // 화환주문 탭
  const wo = ss.getSheetByName(WORDER_NAME) || ss.insertSheet(WORDER_NAME);
  wo.getRange(1, 1, 1, WHEADERS.length).setValues([WHEADERS])
    .setFontWeight('bold').setFontSize(12).setFontColor('#ffffff')
    .setBackground('#1f3346').setVerticalAlignment('middle').setHorizontalAlignment('center');
  wo.setFrozenRows(1);
  wo.setRowHeight(1, 38);
  [120, 160, 90, 90, 140, 200, 110, 100, 90, 140, 100, 180].forEach((w, i) => wo.setColumnWidth(i + 1, w));
  const wrows = wo.getMaxRows() - 1;
  wo.getRange(2, 1, wrows, WHEADERS.length).setFontSize(12).setVerticalAlignment('middle');
  wo.getRange(2, WCOL('금액'), wrows, 1).setNumberFormat('#,##0"원"');
  wo.getRange(2, WCOL('신고 시각'), wrows, 1).setNumberFormat('yyyy-mm-dd hh:mm');
  const wst = wo.getRange(2, WCOL('상태'), wrows, 1);
  wst.setDataValidation(SpreadsheetApp.newDataValidation().requireValueInList(WSTATUS, true).setAllowInvalid(false).build());
  wo.setConditionalFormatRules(Object.keys(WSTATUS_COLORS).map(k =>
    SpreadsheetApp.newConditionalFormatRule().whenTextEqualTo(k).setBackground(WSTATUS_COLORS[k]).setRanges([wst]).build()));
  if (!wo.getFilter()) wo.getRange(1, 1, wo.getMaxRows(), WHEADERS.length).createFilter();
  // 신고 시각 칸 형식 통일 (조의금명단)
  sh.getRange(2, COL('신고 시각'), rows, 1).setNumberFormat('yyyy-mm-dd hh:mm');

  const def = ss.getSheetByName('시트1') || ss.getSheetByName('Sheet1');
  if (def && def.getLastRow() === 0 && ss.getSheets().length > 2) ss.deleteSheet(def);

  notify_('설정이 끝났습니다.\n\n다음 순서: [배포] > [새 배포] > 웹 앱 으로 배포해 주세요.');
}

/* 조문관에서 보내는 기록을 받는 곳 (웹 앱 주소로 POST) */
function doPost(e) {
  try {
    const d = JSON.parse((e && e.postData && e.postData.contents) || '{}');
    if (d.action === 'prereg' || d.action === 'apply') return json_(addPrereg_(d));   // 홈페이지 사전등록·상담 신청 (공개 양식)
    if (d.secret !== SECRET) return json_({ ok: false, error: 'auth' });
    if (d.action === 'address') return json_(setAddress_(d));
    if (d.action === 'wreath') return json_(addWreath_(d));
    return json_(addRow_(d));
  } catch (err) {
    return json_({ ok: false, error: 'server' });
  }
}

/* 주소창으로 열어 봤을 때 연결 확인용 */
function doGet(e) {
  const code = String((e && e.parameter && e.parameter.h) || '').trim().toUpperCase();
  if (!code) return json_({ ok: true, service: '먼길 조의금 명단', time: new Date().toISOString() });
  if (!/^[A-Z0-9]{4,12}$/.test(code)) return json_({ ok: false, error: 'notfound' });
  const hs = SpreadsheetApp.getActive().getSheetByName(HALL_NAME);
  if (!hs || hs.getLastRow() < 2) return json_({ ok: false, error: 'notfound' });
  const rows = hs.getRange(2, 1, hs.getLastRow() - 1, HALL_HEADERS.length).getDisplayValues();
  const r = rows.find(x => String(x[0]).trim().toUpperCase() === code);
  if (!r) return json_({ ok: false, error: 'notfound' });
  if (r[1] !== '운영') return json_({ ok: false, error: 'closed' });
  const v = n => String(r[HCOL(n) - 1] || '').trim();
  return json_({ ok: true, hall: {
    code: code, deceased: v('고인 성함'), mourners: v('상주'), place: v('장례식장·호실'),
    ip: v('입관'), bal: v('발인'), jangji: v('장지'),
    holder: v('예금주'), bank: v('은행'), accountNo: v('계좌번호'),
    kakaoLink: /^https:\/\//.test(v('카카오페이 송금 링크')) ? v('카카오페이 송금 링크') : '',
    photo: /^https:\/\//.test(v('영정 사진 주소')) ? v('영정 사진 주소') : '',
    wreath: wreathSettings_(), flowers: flowers_(code)
  } });
}

function addRow_(d) {
  const clean = (v, n) => String(v == null ? '' : v).replace(/[\r\n\t]+/g, ' ').trim().slice(0, n);
  const safe = s => (/^[=+\-@]/.test(s) ? "'" + s : s);          // 시트 수식으로 바뀌지 않게
  const name = clean(d.name, 30);
  const amount = Math.floor(Number(String(d.amount).replace(/[^0-9]/g, '')));
  if (!name) return { ok: false, error: 'name' };
  if (!(amount > 0 && amount <= 10000000)) return { ok: false, error: 'amount' };
  const phone = clean(d.phone, 20).replace(/[^0-9-]/g, '');

  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const sh = SpreadsheetApp.getActive().getSheetByName(SHEET_NAME);
    if (!sh) return { ok: false, error: 'setup' };
    const id = Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyMMdd-HHmmss') + '-' + (10 + Math.floor(Math.random() * 90));
    const row = [
      id,
      safe(clean(d.hall, 40)),
      safe(clean(d.deceased, 20)),
      safe(name),
      safe(clean(d.relation, 24)),
      safe(clean(d.code, 20)),
      amount,
      safe(clean(d.method, 12)),
      new Date(),
      safe(clean(d.recipient, 30)),
      phone ? "'" + phone : '',
      safe(clean(d.address, 200)),
      '확인 대기',
      ''
    ];
    sh.appendRow(row);
    return { ok: true, id: id };
  } finally {
    lock.releaseLock();
  }
}

/* 화환설정 탭 읽기 — 계좌·금액이 다 채워져야 ready */
function wreathSettings_() {
  const ws = SpreadsheetApp.getActive().getSheetByName(WSET_NAME);
  const m = {};
  if (ws) ws.getRange(1, 1, WSET.length, 2).getDisplayValues().forEach(r => { m[String(r[0]).trim()] = String(r[1]).trim(); });
  const num = k => Math.floor(Number(String(m[k] || '').replace(/[^0-9]/g, ''))) || 0;
  const link = m['카카오페이 송금 링크 (없으면 비워 두기)'] || '';
  const w = {
    payee: m['받는 곳 표시'] || '먼길(주식회사 푸르미르)', holder: m['예금주'] || '',
    bank: m['은행'] || '', accountNo: m['계좌번호'] || '',
    kakaoLink: /^https:\/\//.test(link) ? link : '',
    wreathPrice: num('근조화환 금액'), basketPrice: num('꽃바구니 금액')
  };
  w.ready = !!(w.holder && w.bank && /[0-9]{6,}/.test(w.accountNo.replace(/[^0-9]/g, '')) && w.wreathPrice > 0 && w.basketPrice > 0);
  return w;
}

/* 이 조문관에 올라온 화환 (미확인·취소는 빼고) — 모든 조문객 화면에 보입니다 */
function flowers_(code) {
  const wo = SpreadsheetApp.getActive().getSheetByName(WORDER_NAME);
  if (!wo || wo.getLastRow() < 2) return [];
  const rows = wo.getRange(2, 1, wo.getLastRow() - 1, WHEADERS.length).getDisplayValues();
  const out = [];
  rows.forEach(r => {
    if (!String(r[WCOL('조문관') - 1]).endsWith(' · ' + code)) return;
    const st = r[WCOL('상태') - 1];
    if (st === '미확인' || st === '취소') return;
    const item = r[WCOL('품목') - 1];
    const kind = item === WKIND.basket ? 'basket' : item === WKIND.wreath ? 'wreath' : '';
    if (!kind) return;
    out.push({ id: r[0], kind: kind, sender: String(r[WCOL('리본 이름') - 1]).replace(/^'/, ''),
               message: String(r[WCOL('리본 문구') - 1]).replace(/^'/, '') });
  });
  return out.slice(-40);
}

/* 화환 주문 한 줄 — 금액은 조문관이 보낸 값이 아니라 화환설정 금액으로 적습니다 */
function addWreath_(d) {
  const clean = (v, n) => String(v == null ? '' : v).replace(/[\r\n\t]+/g, ' ').trim().slice(0, n);
  const safe = s => (/^[=+\-@]/.test(s) ? "'" + s : s);
  const w = wreathSettings_();
  if (!w.ready) return { ok: false, error: 'wreath-off' };
  const kind = d.kind === 'basket' ? 'basket' : d.kind === 'wreath' ? 'wreath' : '';
  if (!kind) return { ok: false, error: 'kind' };
  const sender = clean(d.sender, 18), message = clean(d.message, 30);
  if (!sender || !message) return { ok: false, error: 'name' };
  const hall = clean(d.hall, 40);
  if (!/ · [A-Z0-9]{4,12}$/.test(hall)) return { ok: false, error: 'hall' };
  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const wo = SpreadsheetApp.getActive().getSheetByName(WORDER_NAME);
    if (!wo) return { ok: false, error: 'setup' };
    const id = Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyMMdd-HHmmss') + '-' + (10 + Math.floor(Math.random() * 90));
    wo.appendRow([id, safe(hall), safe(clean(d.deceased, 20)), WKIND[kind], safe(sender), safe(message),
                  safe(clean(d.payer, 30)), kind === 'basket' ? w.basketPrice : w.wreathPrice,
                  safe(clean(d.method, 12)), new Date(), '확인 대기', '']);
    return { ok: true, id: id };
  } finally {
    lock.releaseLock();
  }
}

/* 답례품 주소를 같은 접수번호 줄에 채웁니다 (비어 있을 때만) */
function setAddress_(d) {
  const id = String(d.id || '').trim();
  if (!/^\d{6}-\d{6}-\d{2}$/.test(id)) return { ok: false, error: 'id' };
  const clean = (v, n) => String(v == null ? '' : v).replace(/[\r\n\t]+/g, ' ').trim().slice(0, n);
  const safe = s => (/^[=+\-@]/.test(s) ? "'" + s : s);
  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const sh = SpreadsheetApp.getActive().getSheetByName(SHEET_NAME);
    const last = sh.getLastRow();
    if (last < 2) return { ok: false, error: 'id' };
    const ids = sh.getRange(2, 1, last - 1, 2).getDisplayValues();
    const i = ids.findIndex(x => x[0] === id && x[1] === clean(d.hall, 40));
    if (i < 0) return { ok: false, error: 'id' };
    const row = i + 2;
    if (sh.getRange(row, COL('주소')).getDisplayValue()) return { ok: false, error: 'exists' };
    const phone = clean(d.phone, 20).replace(/[^0-9-]/g, '');
    sh.getRange(row, COL('받는 분'), 1, 3).setValues([[safe(clean(d.recipient, 30)), phone ? "'" + phone : '', safe(clean(d.address, 200))]]);
    return { ok: true };
  } finally {
    lock.releaseLock();
  }
}

/* 새 조문관 만들기: 겹치지 않는 코드를 만들어 조문관목록에 한 줄 추가 */
function newHall() {
  const hs = SpreadsheetApp.getActive().getSheetByName(HALL_NAME);
  if (!hs) { notify_('먼저 [① 처음 설정하기]를 눌러 주세요.'); return; }
  const used = hs.getLastRow() > 1 ? hs.getRange(2, 1, hs.getLastRow() - 1, 1).getDisplayValues().map(x => x[0]) : [];
  const abc = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';
  let code = '';
  do { code = ''; for (let i = 0; i < 6; i++) code += abc[Math.floor(Math.random() * abc.length)]; } while (used.includes(code));
  hs.appendRow([code, '운영']);
  hs.getRange(hs.getLastRow(), 1).setFontWeight('bold');
  hs.activate();
  hs.getRange(hs.getLastRow(), 3).activate();
  notify_('새 조문관 코드: ' + code + '\n\n이 줄의 나머지 칸(고인 성함, 상주, 장례식장·호실, 일정, 계좌)을 채워 주세요.\n\n유가족에게 보낼 링크:\n' + HALL_PAGE + code);
  return code;
}

/* 시험용 1줄 — 연결이 잘 되는지 확인할 때만. 확인 후 그 줄은 지우셔도 됩니다 */
function testInsert() {
  const r = addRow_({
    hall: '시험 조문관', deceased: '시험', name: '시험 조문객', relation: '시험',
    code: '시험00', amount: 1000, method: '계좌', recipient: '시험', phone: '010-0000-0000',
    address: '시험 주소 (지워도 됩니다)'
  });
  notify_(r.ok ? '시험 1줄이 들어갔습니다. 접수번호 ' + r.id : '실패: ' + r.error + ' — 먼저 [① 처음 설정하기]를 눌러 주세요.');
}

/* 발송 완료·미확인 줄의 받는 분·연락처·주소를 지웁니다 (조문객 이름·금액 기록은 남김) */
function clearAddresses() {
  const ui = SpreadsheetApp.getUi();
  const ok = ui.alert('주소 지우기', '상태가 [발송 완료] 또는 [미확인]인 줄의\n받는 분·연락처·주소를 지웁니다. 되돌릴 수 없습니다.\n진행할까요?', ui.ButtonSet.YES_NO);
  if (ok !== ui.Button.YES) return;
  const sh = SpreadsheetApp.getActive().getSheetByName(SHEET_NAME);
  const last = sh.getLastRow();
  if (last < 2) return;
  const status = sh.getRange(2, COL('상태'), last - 1, 1).getValues();
  let n = 0;
  status.forEach((s, i) => {
    if (s[0] === '발송 완료' || s[0] === '미확인') {
      sh.getRange(i + 2, COL('받는 분'), 1, 3).clearContent();
      n++;
    }
  });
  ui.alert(n + '줄의 주소를 지웠습니다.');
}

/* 시트에서 누르면 알림 창, 편집기에서 실행하면 기록(로그)으로 */
function notify_(msg) {
  try { SpreadsheetApp.getUi().alert(msg); } catch (e) { Logger.log(msg); }
}

function json_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}


/* ───────── 홈페이지 사전등록·상담 신청 ─────────
   pre.html(사전등록)과 index.html(상담 신청) 양식이 보내는 내용을 '사전등록' 탭에 적습니다. */
const PRE_NAME = '사전등록';
const PRE_HEADERS = ['접수 시각', '구분', '신청자 이름', '휴대폰', '지역', '장례 형태', '유입', '보낸 페이지', '처리 상태', '메모'];
function addPrereg_(d) {
  const clean = (v, n) => String(v == null ? '' : v).replace(/[\r\n\t]/g, ' ').trim().slice(0, n);
  const name = clean(d.name, 20), tel = clean(d.tel, 20).replace(/[^\d-]/g, '');
  if (name.length < 2 || !/^(01[016789]-?\d{3,4}-?\d{4}|0\d{1,2}-?\d{3,4}-?\d{4})$/.test(tel) || d.agree !== true) return { ok: false, error: 'invalid' };
  const lock = LockService.getScriptLock(); lock.waitLock(10000);
  try {
    const ss = SpreadsheetApp.getActive();
    let sh = ss.getSheetByName(PRE_NAME);
    if (!sh) { sh = ss.insertSheet(PRE_NAME); sh.appendRow(PRE_HEADERS); sh.setFrozenRows(1); }
    sh.appendRow([new Date(), d.action === 'prereg' ? '사전등록' : '상담 신청', name, "'" + tel,
      clean(d.region, 10), clean(d.type, 10), clean(d.src, 40), clean(d.page, 200), '새 신청', '']);
  } finally { lock.releaseLock(); }
  return { ok: true };
}
