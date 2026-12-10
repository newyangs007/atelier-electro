"""검색 제외(noindex) 처리 — 애드센스 '가치가 별로 없는 콘텐츠' 대응 (운영자 요청 2026-12-10).

다른 매체 기사를 요약해 매일 자동으로 쌓는 페이지(호별 페이지·뉴스 전체·신제품 전체·과월호 목록)와
기계 번역 영문판(/en/), 본문이 거의 없는 목록 페이지는 검색 결과와 사이트맵에서 뺀다.
페이지는 지우지 않으며, 방문자는 그대로 볼 수 있다(링크 따라가기 follow 는 유지).
build.py 마지막에 실행되고, 단독 실행도 된다: python3 tools/seo_noindex.py
"""
import glob
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://newyangs007.github.io/atelier-electro/'
NOINDEX_FILES = ('news.html', 'launches.html', 'archive.html', 'brands.html', 'recommend.html', 'unsubscribe.html')
META = '<meta name="robots" content="noindex,follow">'
OPER = ('<p class="operln" style="margin:10px 0 0;font-size:13px">운영 Jake · <a href="/about.html">운영자 소개</a> · '
        '<a href="/contact.html">문의</a> · <a href="/">Jake의 가전 리서치 홈</a></p>')
_ROBOTS_RE = re.compile(r'<meta\s+name="robots"[^>]*>', re.I)


def is_noindex(rel):
    rel = rel.replace(os.sep, '/')
    return rel.startswith('en/') or rel.startswith('issue/') or rel.startswith('specials/') or rel in NOINDEX_FILES


def url_is_noindex(u):
    if not u.startswith(SITE):
        return False
    rel = u[len(SITE):]
    if rel in ('', 'index.html'):
        return False
    if rel.endswith('/'):
        rel += 'index.html'
    return is_noindex(rel)


def run():
    os.chdir(ROOT)
    n = 0
    for f in glob.glob('**/*.html', recursive=True):
        if f.startswith(('tools/', 'out/', 'mail/')) or not is_noindex(f):
            continue
        h = open(f, encoding='utf-8').read()
        if _ROBOTS_RE.search(h):
            new = _ROBOTS_RE.sub(META, h, count=1)
        elif '</head>' in h:
            new = h.replace('</head>', META + '</head>', 1)
        else:
            continue
        if new != h:
            open(f, 'w', encoding='utf-8').write(new)
            n += 1
    # 모든 한국어 페이지 맨 아래에 운영자 소개·문의 링크 (사이트 루트 newyangs007.github.io)
    for f in glob.glob('**/*.html', recursive=True):
        if f.startswith(('tools/', 'out/', 'mail/', 'en/', 'google', 'naver')):
            continue
        h = open(f, encoding='utf-8').read()
        if 'class="operln"' in h or '</footer>' not in h:
            continue
        i = h.rfind('</footer>')
        h = h[:i] + OPER + h[i:]
        open(f, 'w', encoding='utf-8').write(h)
    # 사이트맵: 검색 제외 페이지를 빼고, 영문판 대체 링크(hreflang)도 뺀다
    if os.path.exists('sitemap.xml'):
        s = open('sitemap.xml', encoding='utf-8').read()
        head, _, rest = s.partition('<url>')
        urls = re.findall(r'<url>.*?</url>', s, re.S)
        keep = []
        for x in urls:
            loc = re.search(r'<loc>([^<]+)</loc>', x).group(1)
            if url_is_noindex(loc):
                continue
            keep.append(re.sub(r'<xhtml:link[^>]*/>', '', x))
        out = head.rstrip() + '\n' + ''.join('  ' + k + '\n' for k in keep) + '</urlset>\n'
        open('sitemap.xml', 'w', encoding='utf-8').write(out)
        print('seo_noindex: %d pages noindex, sitemap %d -> %d urls' % (n, len(urls), len(keep)))


if __name__ == '__main__':
    run()
