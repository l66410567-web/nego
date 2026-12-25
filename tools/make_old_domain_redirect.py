# -*- coding: utf-8 -*-
"""옛 주소 baeung.net 저장소를 '이동 전용'으로 만들기.
어떤 경로로 들어와도 같은 경로·?h=코드·#까지 그대로 https://meongil.kr 로 보냅니다.
(이미 가족에게 보낸 조문관 링크 …/hall/?h=코드 가 끊기지 않게)
사용: python3 tools/make_old_domain_redirect.py /home/claude/baeung
"""
import sys, shutil
from pathlib import Path
DST = Path(sys.argv[1]); NEW = 'https://meongil.kr'
assert (DST / '.git').exists()
for p in DST.iterdir():
    if p.name in ('.git',): continue
    shutil.rmtree(p) if p.is_dir() else p.unlink()
PAGE = '''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<script>location.replace('%(new)s'+location.pathname+location.search+location.hash);</script>
<noscript><meta http-equiv="refresh" content="0;url=%(new)s%(path)s"></noscript>
<link rel="canonical" href="%(new)s%(path)s">
<title>온라인조문관 먼길로 이동합니다</title>
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#141813;color:#f3eee4;font-family:'Noto Sans KR',sans-serif;text-align:center}
p{font-size:20px;line-height:1.7;margin:0 0 12px}a{color:#e6cb8f;font-size:21px;font-weight:700}</style></head>
<body><div><p>주소가 바뀌었습니다.<br>잠시 후 새 주소로 이동합니다.</p><p><a href="%(new)s%(path)s">온라인조문관 먼길로 가기</a></p></div></body></html>
'''
pages = {'index.html': '/', '404.html': '/', 'family.html': '/family.html', 'experience.html': '/experience.html',
         'pre.html': '/pre.html', 'privacy.html': '/privacy.html', 'terms.html': '/terms.html',
         'demo/index.html': '/demo/', 'hall/index.html': '/hall/', 'hall/load.html': '/hall/load.html', 'hall/bye.html': '/hall/bye.html'}
for f, path in pages.items():
    p = DST / f; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(PAGE % {'new': NEW, 'path': path}, encoding='utf-8')
(DST / 'CNAME').write_text('baeung.net\n', encoding='utf-8')
(DST / '.nojekyll').write_text('', encoding='utf-8')
(DST / 'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: https://meongil.kr/sitemap.xml\n', encoding='utf-8')
print('완료', len(pages), '쪽')
