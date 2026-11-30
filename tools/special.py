"""특집 섹션(특정 호에만 싣는 기획 기사).

specials/YYYY-MM-DD.json 이 있으면 그 날짜 호에만 특집이 붙는다.
- 홈페이지(한국어·영문): build.py 가 window.AE_SP 로 넣고, 화면 스크립트가 보고 있는 호 날짜와 같을 때만 보여 준다.
- 호별 정적 페이지(issue/YYYY-MM-DD.html, en/issue/…): static.page 가 같은 날짜 특집을 본문에 넣는다.
- 메일(email.py)·호별 Markdown 에도 같은 날짜일 때만 들어간다.
다음 날 호에는 자동으로 빠지므로 매일 발행 작업은 아무것도 바꿀 필요가 없다.
"""
import glob, html, json, os, re
from urllib.parse import quote

e = html.escape
_ROOT = '.'


def load(date, root=None):
    p = os.path.join(root or _ROOT, 'specials', '%s.json' % date)
    if not os.path.exists(p):
        return None
    return json.load(open(p, encoding='utf-8'))


def load_all(root=None):
    out = {}
    for f in sorted(glob.glob(os.path.join(root or _ROOT, 'specials', '*.json'))):
        j = json.load(open(f, encoding='utf-8'))
        out[j['date']] = j
    return out


def _tr(u):
    return 'https://translate.google.com/translate?sl=auto&tl=ko&hl=ko&u=' + quote(u, safe='')


def _media(S, L):
    if S.get('ce' if L == 'en' else 'c'):
        return S['ce' if L == 'en' else 'c']
    t = S['te'] if L == 'en' and S.get('te') else S['t']
    return t.split(',')[0].strip()


def _href(S, L):
    return _tr(S['u']) if (L == 'ko' and S.get('tr')) else S['u']


def _src(sp, ids, L):
    S = sp['sources']
    return ''.join('<a class="spx-s" href="%s" target="_blank" rel="noopener">%s ↗</a>' % (e(_href(S[k], L)), e(_media(S[k], L))) for k in ids if k in S)


CSS = (
    '.spx{border:2px solid #0b0b0c;border-radius:18px;overflow:hidden;background:#fff;margin:6px 0 4px;word-break:keep-all;overflow-wrap:anywhere}'
    '.spx *{box-sizing:border-box}'
    '.spx-hd{background:#0b0b0c;color:#fff;padding:20px 20px 18px}'
    '.spx-k{display:inline-flex;align-items:center;gap:6px;font-size:12px;font-weight:800;letter-spacing:.06em;color:#fff;background:#e0301e;border-radius:999px;padding:4px 11px}'
    '.spx-hd h2{font-size:24px;line-height:1.3;font-weight:900;letter-spacing:-.03em;margin:10px 0 8px;color:#fff}'
    '.spx-hd p{margin:0;font-size:14.5px;line-height:1.65;color:#d9d9d9}'
    '.spx-b{padding:4px 20px 18px}'
    '.spx h3{font-size:17px;font-weight:900;letter-spacing:-.02em;margin:22px 0 10px;padding-bottom:6px;border-bottom:2px solid #0b0b0c}'
    '.spx h3 small{font-size:12.5px;font-weight:500;color:#777;margin-left:6px;letter-spacing:0}'
    '.spx-facts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-top:16px}'
    '.spx-f{background:#f4f4f2;border-radius:12px;padding:10px 12px}.spx-f .k{font-size:12px;color:#5d5d63;font-weight:700}.spx-f .v{font-size:14.5px;font-weight:800;line-height:1.45;margin:2px 0 4px}'
    '.spx-s{display:inline-block;font-size:11.5px;color:#5d5d63;text-decoration:none;border:1px solid #d8d8d4;border-radius:999px;padding:1px 8px;margin:2px 4px 0 0;background:#fff;white-space:nowrap}'
    '.spx-s:hover{color:#e0301e;border-color:#e0301e}'
    '.spx-tl{border:1px solid #e3e3e0;border-radius:12px;overflow:hidden}.spx-tl .hd,.spx-tl .r{display:grid;grid-template-columns:118px minmax(0,1fr);gap:10px;padding:8px 12px}'
    '.spx-tl .hd{background:#0b0b0c;color:#fff;font-size:12px;font-weight:700}.spx-tl .r{border-top:1px solid #eee;font-size:13.5px;line-height:1.5}.spx-tl .r:nth-child(odd){background:#fafaf8}'
    '.spx-tl .r b{color:#e0301e;font-weight:900;white-space:nowrap}.spx-tl .r small{display:block;font-size:11.5px;color:#888}'
    '.spx-more{margin-top:16px}.spx-more>summary{list-style:none;cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:2px;border:2px solid #0b0b0c;border-radius:12px;padding:12px 14px;text-align:center}'
    '.spx-more>summary::-webkit-details-marker{display:none}.spx-more>summary .o1{font-size:15px;font-weight:900}.spx-more>summary .o2{font-size:12.5px;color:#5d5d63}.spx-more[open]>summary{display:none}'
    '.spx-note{font-size:12.5px;color:#666;margin:8px 0 0;line-height:1.6}'
    '.spx-st{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}'
    '.spx-n{border:1px solid #e3e3e0;border-radius:12px;padding:12px}.spx-n .v{font-size:26px;font-weight:900;letter-spacing:-.03em;color:#e0301e;line-height:1.1}.spx-n .v small{font-size:13px;color:#0b0b0c;margin-left:3px;font-weight:800}'
    '.spx-n .l{font-size:13px;line-height:1.45;margin:6px 0 4px;color:#222}'
    '.spx-bl{display:grid;grid-template-columns:minmax(0,1fr);gap:8px}'
    '.spx-c{border:1px solid #e3e3e0;border-radius:12px;padding:10px 12px}.spx-c .ct{font-size:12px;font-weight:800;color:#e0301e}.spx-c .kr{font-size:11px;font-weight:800;color:#fff;background:#0b0b0c;border-radius:4px;padding:1px 6px;margin-left:6px;vertical-align:1px}'
    '.spx-c .pn{font-size:15.5px;font-weight:900;margin:3px 0 1px;line-height:1.4}.spx-c .co{font-size:13px;color:#5d5d63;font-weight:700}.spx-c p{margin:4px 0 2px;font-size:13.5px;line-height:1.55;color:#333}'
    '.spx-kc .n{display:inline-block;font-size:12px;font-weight:800;background:#fff1ef;color:#e0301e;border-radius:6px;padding:1px 7px;margin-left:6px}'
    '.spx-w{background:#f4f4f2;border-radius:12px;padding:12px 14px}.spx-w h4{margin:0 0 4px;font-size:15.5px;font-weight:900}.spx-w p{margin:0 0 6px;font-size:13.5px;line-height:1.6;color:#222}'
    '.spx-w .why{border-left:3px solid #e0301e;padding-left:9px;color:#333}.spx-w .why b{color:#e0301e;font-size:12px;display:block}'
    '.spx-ln{display:flex;flex-wrap:wrap;gap:8px}.spx-ln a{display:inline-flex;align-items:center;gap:4px;padding:10px 14px;border-radius:10px;background:#0b0b0c;color:#fff;text-decoration:none;font-size:13.5px;font-weight:800}'
    '.spx-sr{margin-top:14px;font-size:13px}.spx-sr summary{cursor:pointer;font-weight:800}.spx-sr ol{margin:8px 0 0;padding-left:20px;line-height:1.6}.spx-sr li{margin:3px 0}.spx-sr a{color:#333}.spx-sr .o{font-size:11.5px;color:#777;margin-left:6px}'
    '@media(min-width:760px){.spx-hd{padding:26px 28px 22px}.spx-hd h2{font-size:30px}.spx-b{padding:6px 28px 24px}.spx-facts{grid-template-columns:repeat(3,minmax(0,1fr))}'
    '.spx-st{grid-template-columns:repeat(3,minmax(0,1fr))}.spx-bl{grid-template-columns:repeat(2,minmax(0,1fr))}.spx-n .v{font-size:30px}}'
)


def web_html(sp, L='ko', fold=True):
    """특집 본문 HTML(스타일 제외). 홈페이지(fold=True: 뒷부분 접기)·호별 페이지(fold=False) 공용."""
    x = sp[L]
    S = sp['sources']
    h = '<div class="spx" id="spx-%s"><div class="spx-hd"><span class="spx-k">%s</span><h2>%s</h2><p>%s</p></div><div class="spx-b">' % (
        e(sp.get('slug', 'special')), e(x['kicker']), e(x['title']), e(x['lead']))
    h += '<div class="spx-facts">' + ''.join('<div class="spx-f"><div class="k">%s</div><div class="v">%s</div>%s</div>' % (e(f['k']), e(f['v']), _src(sp, f['s'], L)) for f in x['facts']) + '</div>'
    h += '<h3>%s</h3><div class="spx-st">' % e(x['st_h'])
    h += ''.join('<div class="spx-n"><div class="v">%s<small>%s</small></div><div class="l">%s</div>%s</div>' % (e(n['v']), e(n['u']), e(n['l']), _src(sp, n['s'], L)) for n in x['stats'])
    h += '</div><p class="spx-note">%s</p>' % e(x['st_note'])
    h += '<h3>%s <small>%s</small></h3><div class="spx-bl">' % (e(x['best_h']), e(x['best_sub']))
    h += ''.join('<div class="spx-c"><span class="ct">%s</span>%s<div class="pn">%s <span class="co">· %s</span></div>%s%s</div>' % (
        e(b['cat']), ('<span class="kr">%s</span>' % e(x['kr_tag'])) if b.get('kr') else '', e(b['p']), e(b['co']),
        ('<p>%s</p>' % e(b['d'])) if b.get('d') else '', _src(sp, b['s'], L)) for b in x['best'])
    h += '</div>'
    rest = '<h3>%s</h3><div class="spx-bl">' % e(x['watch_h'])
    rest += ''.join('<div class="spx-w"><h4>%s</h4><p>%s</p><p class="why"><b>%s</b>%s</p>%s</div>' % (
        e(w['t']), e(w['f']), e(x['why_l']), e(w['w']), _src(sp, w['s'], L)) for w in x['watch'])
    rest += '</div><h3>%s</h3><div class="spx-bl">' % e(x['kr_h'])
    rest += ''.join('<div class="spx-c spx-kc"><div class="pn">%s<span class="n">%s</span></div><p>%s</p>%s</div>' % (
        e(k['co']), e(k['n']), e(k['d']), _src(sp, k['s'], L)) for k in x['kr'])
    rest += '</div><h3>%s</h3><div class="spx-bl">' % e(x['home_h'])
    rest += ''.join('<div class="spx-c"><div class="pn">%s</div><p>%s</p>%s</div>' % (e(m['p']), e(m['d']), _src(sp, m['s'], L)) for m in x['home'])
    rest += '</div><h3>%s</h3><div class="spx-tl"><div class="hd"><span>%s</span><span>%s · %s</span></div>' % (e(x['tl_h']), e(x['tl_cols'][0]), e(x['tl_cols'][2]), e(x['tl_cols'][1]))
    rest += ''.join('<div class="r"><b>%s</b><span>%s<small>%s %s</small></span></div>' % (e(t['kst']), e(t['t']), e(x['tl_cols'][1]), e(t['lv'])) for t in x['tl'])
    _ids = []
    for t in x['tl']:
        _ids += [k for k in t['s'] if k not in _ids]
    rest += '</div><p class="spx-note">%s</p>%s' % (e(x['tl_note']), _src(sp, _ids, L))
    rest += '<h3>%s</h3><div class="spx-ln">' % e(x['more_h'])
    rest += ''.join('<a href="%s" target="_blank" rel="noopener">%s ↗</a>' % (e(_tr(l['u']) if L == 'ko' else l['u']), e(l['t'])) for l in x['links'])
    rest += '</div><details class="spx-sr"><summary>%s (%d)</summary><ol>' % (e(x['src_h']), len(S))
    for k, s_ in S.items():
        t = s_['te'] if L == 'en' and s_.get('te') else s_['t']
        rest += '<li><a href="%s" target="_blank" rel="noopener">%s ↗</a>%s</li>' % (
            e(_href(s_, L)), e(t), ('<a class="o" href="%s" target="_blank" rel="noopener">원문</a>' % e(s_['u'])) if (L == 'ko' and s_.get('tr')) else '')
    rest += '</ol></details><p class="spx-note">%s</p>' % e(x['note'])
    if fold:
        h += '<details class="spx-more"><summary><span class="o1">%s</span><span class="o2">%s</span></summary>%s</details>' % (
            e(x.get('more_open', '특집 이어 보기 ▾')), e(x.get('more_sub', '')), rest)
    else:
        h += rest
    return h + '</div></div>'


def page_html(sp, L='ko'):
    """호별 정적 페이지용(스타일 포함)."""
    return '<section id="special" style="margin:22px 0 6px"><style>%s</style>%s</section>' % (CSS, web_html(sp, L, fold=False))


def markdown(sp, L='ko'):
    x = sp[L]
    S = sp['sources']
    cite = lambda ids: ' ' + ' '.join('[%s](%s)' % (_media(S[k], L), S[k]['u']) for k in ids if k in S)
    o = ['', '## %s — %s' % (x['kicker'], x['title']), '', x['lead'], '']
    o += ['- **%s**: %s%s' % (f['k'], f['v'], cite(f['s'])) for f in x['facts']]
    o += ['', '### ' + x['tl_h'], ''] + ['- %s (%s %s): %s%s' % (t['kst'], x['tl_cols'][1], t['lv'], t['t'], cite(t['s'])) for t in x['tl']] + ['', x['tl_note']]
    o += ['', '### ' + x['st_h'], ''] + ['- **%s%s** %s%s' % (n['v'], n['u'], n['l'], cite(n['s'])) for n in x['stats']] + ['', x['st_note']]
    o += ['', '### ' + x['best_h'], ''] + ['- [%s] %s — %s%s%s' % (b['cat'], b['co'], b['p'], (': ' + b['d']) if b.get('d') else '', cite(b['s'])) for b in x['best']]
    o += ['', '### ' + x['kr_h'], ''] + ['- **%s** (%s): %s%s' % (k['co'], k['n'], k['d'], cite(k['s'])) for k in x['kr']]
    o += ['', '### ' + x['home_h'], ''] + ['- **%s**: %s%s' % (m['p'], m['d'], cite(m['s'])) for m in x['home']]
    o += ['', '### ' + x['watch_h'], ''] + ['- **%s** — %s %s: %s%s' % (w['t'], w['f'], x['why_l'], w['w'], cite(w['s'])) for w in x['watch']]
    o += ['', '### ' + x['more_h'], ''] + ['- [%s](%s)' % (l['t'], l['u']) for l in x['links']] + ['', x['note'], '']
    return '\n'.join(o)


def _esrc(sp, ids):
    S = sp['sources']
    return ' '.join('<a href="%s" target="_blank" style="font-size:11px;color:#777777;text-decoration:none">%s&nbsp;&rarr;</a>' % (e(_href(S[k], 'ko')), e(_media(S[k], 'ko'))) for k in ids if k in S)


def email_html(sp):
    """메일 본문에 넣는 표 행(인라인 스타일, 한국어). email.py 의 sec 와 같은 폭(600)."""
    x = sp['ko']
    td = 'style="padding:7px 0;border-bottom:1px solid #eeeeee;font-size:13px;line-height:1.55;color:#222222;vertical-align:top"'
    facts = ''.join('<tr><td width="108" %s><b>%s</b></td><td %s>%s<br>%s</td></tr>' % (td, e(f['k']), td, e(f['v']), _esrc(sp, f['s'])) for f in x['facts'])
    tl = ''.join('<tr><td width="96" %s><b style="color:#e0301e">%s</b></td><td %s>%s <span style="color:#888888;font-size:12px">(현지 %s)</span></td></tr>' % (td, e(t['kst']), td, e(t['t']), e(t['lv'])) for t in x['tl'])
    st = ''.join('<td width="33%%" valign="top" style="padding:8px 4px"><div style="font-size:19px;font-weight:900;color:#e0301e;line-height:1.15;white-space:nowrap">%s<span style="font-size:12px;color:#111111;margin-left:2px">%s</span></div><div style="font-size:12px;line-height:1.45;color:#333333;margin-top:4px">%s</div></td>' % (e(n['v']), e(n['u']), e(n['l'])) for n in x['stats'])
    cells = [c for c in re.split(r'(?=<td width="33%")', st) if c]
    st_rows = ''.join('<tr>' + ''.join(cells[i:i + 3]) + '</tr>' for i in range(0, len(cells), 3))
    best = ''.join('<tr><td %s><span style="font-size:11px;font-weight:800;color:#e0301e">%s</span>%s<br><b>%s</b> <span style="color:#666666">· %s</span></td></tr>' % (
        td, e(b['cat']), ' <span style="font-size:10px;font-weight:800;color:#ffffff;background:#111111;border-radius:3px;padding:0 4px">한국</span>' if b.get('kr') else '', e(b['p']), e(b['co'])) for b in x['best'])
    kr = ''.join('<tr><td %s><b>%s</b> <span style="color:#e0301e;font-weight:700">%s</span><br>%s</td></tr>' % (td, e(k['co']), e(k['n']), e(k['d'])) for k in x['kr'][:3])
    watch = ''.join('<tr><td %s><b>%s</b><br>%s<br><span style="color:#e0301e;font-weight:700">Why</span> %s</td></tr>' % (td, e(w['t']), e(w['f']), e(w['w'])) for w in x['watch'])
    sub = lambda t: '<div style="font-size:15px;font-weight:800;color:#111111;margin:18px 0 4px">%s</div>' % e(t)
    tbl = lambda rows: '<table role="presentation" cellpadding="0" cellspacing="0" width="100%%">%s</table>' % rows
    return ('<tr><td style="padding:22px 24px 6px"><table role="presentation" cellpadding="0" cellspacing="0" width="100%%" style="border:2px solid #111111;border-radius:12px">'
            '<tr><td bgcolor="#111111" style="background:#111111;padding:16px 18px;border-radius:10px 10px 0 0">'
            '<span style="display:inline-block;font-size:11px;font-weight:800;color:#ffffff;background:#e0301e;border-radius:999px;padding:3px 10px">%s</span>'
            '<div style="font-size:21px;font-weight:900;color:#ffffff;line-height:1.35;margin-top:8px">%s</div>'
            '<div style="font-size:13px;color:#dddddd;line-height:1.6;margin-top:6px">%s</div></td></tr>'
            '<tr><td style="padding:4px 18px 18px">%s%s%s%s<div style="font-size:12px;color:#666666">%s</div>%s%s%s%s%s%s%s'
            '<a href="%s" target="_blank" style="display:block;margin-top:16px;text-align:center;padding:12px;border-radius:8px;background:#111111;color:#ffffff;text-decoration:none;font-size:14px;font-weight:800">특집 전체 보기 · 출처 원문 링크 &rarr;</a>'
            '</td></tr></table></td></tr>') % (
        e(x['kicker']), e(x['title']), e(x['lead']),
        sub('개최 정보'), tbl(facts), sub(x['tl_h']), tbl(tl), e(x['tl_note']),
        sub(x['st_h']), tbl(st_rows),
        sub(x['best_h']), tbl(best), sub(x['kr_h']), tbl(kr), sub(x['watch_h']) + tbl(watch),
        'https://newyangs007.github.io/atelier-electro/issue/%s.html#special' % sp['date'])


def email_txt(sp):
    x = sp['ko']
    o = ['[%s] %s' % (x['kicker'], x['title']), x['lead'], '']
    o += ['- %s: %s' % (f['k'], f['v']) for f in x['facts']]
    o += ['', x['tl_h']] + ['- %s (현지 %s) %s' % (t['kst'], t['lv'], t['t']) for t in x['tl']]
    o += ['', x['best_h']] + ['- [%s] %s · %s' % (b['cat'], b['p'], b['co']) for b in x['best']]
    o += ['', '특집 전체: https://newyangs007.github.io/atelier-electro/issue/%s.html#special' % sp['date']]
    return '\n'.join(o)
