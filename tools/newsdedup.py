"""같은 소식을 다룬 뉴스(중복 기사)를 한 건만 남긴다.

중복으로 보는 경우(하나라도 해당):
  1) 출처 URL이 같고 같은 수치가 있거나 제목이 비슷하다(유사도 0.45 이상)
  2) 제목이 거의 같다(유사도 0.82 이상)
  3) 제목에 같은 핵심 수치가 2개 이상 있다
  4) 같은 핵심 수치가 1개 있고 제목 유사도가 0.5 이상이다
핵심 수치: 1,493만 대·14.3%·699.99달러·12월 10일처럼 기사를 특정하는 숫자.
연도(2026)·분기(3분기)·한 자리 숫자는 흔해서 제외한다.

남기는 기사: 중요 표시(imp·pt)가 있는 쪽 → 날짜가 최신인 쪽 → 본문이 긴 쪽.
영문판(en.news)은 뉴스와 같은 순서로 맞춰져 있어 같은 자리를 함께 지운다.
"""
import re
from difflib import SequenceMatcher

_UNIT = r'(?:만|억|조|천)?\s*(?:%|달러|원|엔|위안|유로|대|명|개|건|Pa|형|인치|W|mAh|Hz)?'
_NUM = re.compile(r'(\d[\d,]*(?:\.\d+)?)\s*(만|억|조|천)?(?:\s*(\d[\d,]*)\s*(천|백)?)?\s*(%|달러|원|엔|위안|유로|대|명|개|건|Pa|형|인치|W|mAh|Hz)?')
_DATE = re.compile(r'(\d{1,2})\s*월\s*(\d{1,2})\s*일')


def _norm(t):
    return re.sub(r'[^0-9a-z가-힣]', '', (t or '').lower())


def _tokens(h):
    h = h or ''
    out = set('D%s/%s' % m.groups() for m in _DATE.finditer(h))
    h2 = _DATE.sub(' ', h)
    for m in _NUM.finditer(h2):
        a, big, b, small, unit = m.groups()
        tail = h2[m.end():m.end() + 2]
        if tail.startswith('분기') or tail.startswith('년') or tail.startswith('월') or tail.startswith('위'):
            continue
        v = a.replace(',', '')
        if re.fullmatch(r'20\d\d', v) and not big and not unit:
            continue  # 연도
        if '.' not in v and len(v) < 2 and not big:
            continue  # 한 자리 숫자
        if big and b:  # 788만 5,000 / 788만 5천 → 같은 값
            sub = int(b.replace(',', '')) * (1000 if small == '천' else 100 if small == '백' else 1)
            v = '%s%s+%d' % (v, big, sub)
        elif big:
            v += big
        out.add(v + (unit or ''))
    return out


def _dup(a, b, ua, ub):
    r = SequenceMatcher(None, _norm(a), _norm(b)).ratio()
    if r >= 0.82:
        return True
    k = len(_tokens(a) & _tokens(b))
    if ua and ua == ub and (k or r >= 0.45):  # 한 기사(묶음 기사)에서 서로 다른 소식을 뽑은 경우는 살린다
        return True
    return k >= 2 or (k >= 1 and r >= 0.5)


def _rank(n):
    d = (n.get('d') or '').replace('.', '')
    return (1 if (n.get('imp') or n.get('pt')) else 0, d, len(n.get('p') or ''))


def dedup(issue):
    N = issue.get('news') or []
    S = issue.get('sources') or {}
    url = lambda n: (S.get(n.get('s')) or {}).get('u') or ''
    keep, drop = [], []  # keep: 원래 순서의 인덱스
    for i, n in enumerate(N):
        hit = None
        for j in keep:
            if _dup(n.get('h'), N[j].get('h'), url(n), url(N[j])):
                hit = j
                break
        if hit is None:
            keep.append(i)
        elif _rank(n) > _rank(N[hit]):
            keep[keep.index(hit)] = i
            drop.append((hit, i))
        else:
            drop.append((i, hit))
    if not drop:
        return []
    keep.sort()
    en = issue.get('en') or {}
    if isinstance(en.get('news'), list) and len(en['news']) == len(N):
        en['news'] = [en['news'][i] for i in keep]
    issue['news'] = [N[i] for i in keep]
    return [(N[a].get('h'), N[b].get('h')) for a, b in drop]


if __name__ == '__main__':
    import json, sys
    j = json.load(open(sys.argv[1], encoding='utf-8'))
    n0 = len(j['news'])
    for a, b in dedup(j):
        print('- 뺌:', a, '\n  남김:', b)
    print(n0, '→', len(j['news']))
