# -*- coding: utf-8 -*-
"""
nego/baeung (원본) → meongil 저장소(meongil.kr) 로 옮겨 싣기. (sync_baeung.py 와 같고 주소만 다름)
- 원본은 계속 nego/baeung 에서 고치고, 이 스크립트로 새 저장소에 반영합니다.
- 주소 바꾸기: 모델 경로, 대표 주소(canonical·og), 체험관 주소, robots·sitemap
실행: python3 tools/sync_baeung.py [새 저장소 경로]
"""
import re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # nego
SRC = ROOT / 'baeung'
DST = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / 'meongil'
DOMAIN = 'https://meongil.kr'

if not (DST / '.git').exists():
    sys.exit(f'[중단] 새 저장소가 없습니다: {DST}')

# 1) 새 저장소 비우기(.git 제외) 후 복사
for p in DST.iterdir():
    if p.name == '.git':
        continue
    shutil.rmtree(p) if p.is_dir() else p.unlink()
shutil.copytree(SRC, DST, dirs_exist_ok=True)
shutil.copytree(ROOT / 'joomun8' / 'models', DST / 'models', dirs_exist_ok=True)
(DST / 'CNAME').write_text('meongil.kr\n', encoding='utf-8')
(DST / '.nojekyll').write_text('', encoding='utf-8')

PAGES = {'index.html': '/', 'family.html': '/family.html', 'experience.html': '/experience.html',
         'privacy.html': '/privacy.html', 'terms.html': '/terms.html'}


def fix(path, fn):
    p = DST / path
    if not p.exists():
        return
    s = p.read_text(encoding='utf-8')
    s2 = fn(s)
    if s2 != s:
        p.write_text(s2, encoding='utf-8')


# 2) 조문관·체험관: 모델 경로, 공유 미리보기 주소
for sub in ['hall/index.html', 'demo/index.html']:
    def f(s, sub=sub):
        s = s.replace('../../joomun8/models/', '../models/')
        s = s.replace('https://xn--119-hd8l686b5tiiiqgwa.com/joomun8/og.jpg', DOMAIN + '/img/og.jpg')
        s = s.replace('https://xn--119-hd8l686b5tiiiqgwa.com/joomun8/', DOMAIN + '/' + sub.split('/')[0] + '/')
        return s
    fix(sub, f)

# 3) 일반 페이지: 대표 주소·공유 이미지
for name, path in PAGES.items():
    def f(s, path=path):
        s = re.sub(r'<!-- 배웅 도메인이 정해지면 canonical·og:url을 넣으세요:.*?-->',
                   f'<link rel="canonical" href="{DOMAIN}{path}">\n<meta property="og:url" content="{DOMAIN}{path}">', s)
        s = s.replace('<meta property="og:image" content="img/og.jpg">',
                      f'<meta property="og:image" content="{DOMAIN}/img/og.jpg">')
        return s
    fix(name, f)

# 4) 체험관 주소
fix('script.js', lambda s: s.replace("demoUrl: 'https://xn--119-hd8l686b5tiiiqgwa.com/baeung/demo/',",
                                     "demoUrl: '" + DOMAIN + "/demo/',"))

# 5) robots · sitemap
for name in ['robots.txt', 'sitemap.xml']:
    fix(name, lambda s: s.replace('https://〔배웅 도메인〕', DOMAIN)
        .replace('# 배웅 도메인이 정해지면 아래 주소를 바꾸세요\n', '')
        .replace('<!-- 배웅 도메인이 정해지면 〔배웅 도메인〕을 실제 주소로 바꾸세요 -->\n', ''))

# 6) 남은 옛 주소 점검
left = []
for p in DST.rglob('*'):
    if p.suffix in ('.html', '.js', '.xml', '.txt') and '.git' not in p.parts:
        t = p.read_text(encoding='utf-8', errors='ignore')
        t = re.sub(r'<script>\(function\(\)\{var h=location\.hostname;.*?</script>', '', t)  # 옛 주소 이동 스크립트는 제외
        for k in ('xn--119-hd8l686b5tiiiqgwa.com', '〔배웅 도메인〕', '../../joomun8'):
            if k in t:
                left.append(f'{p.relative_to(DST)}: {k}')
print('완료:', DST)
print('남은 옛 주소:', left or '없음')
