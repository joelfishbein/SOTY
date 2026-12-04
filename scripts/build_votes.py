"""Turn Qualtrics SOTY vote exports into aggregate-only votes.csv and awards.csv.

Usage: python scripts/build_votes.py YEAR path/to/qualtrics_export.csv [YEAR path ...]
(Pass every voted year each run: picker_stats.csv is rebuilt from the years given.)
Raw exports contain IP addresses and locations: never commit them. Only totals are written.
Counting rule: only ballots that rated at least one song count (previews, blank and
partial re-submissions are dropped), for every question.
"""
import csv, sys, re, unicodedata, statistics, collections, os

# (column in votes.csv, award name); survey wording varies by year, see LABEL_ALIASES
LABELS = [('Brave', 'Bravest'), ('Challenging', 'Most challenging'), ('Joke pick', 'Biggest joke pick'),
          ('Good joke pick', 'Best joke pick'), ('Bad joke pick', 'Worst joke pick'), ('Surprising', 'Most surprising'),
          ('This song sucks!', 'This song sucks!'), ('Ineligible', 'Most ineligible')]
LABEL_ALIASES = {'Brave choice?': 'Brave', 'Challenging?': 'Challenging', 'Surprising?': 'Surprising',
                 'Good joke pick?': 'Good joke pick', 'Bad joke pick?': 'Bad joke pick'}
MIN_TAGS = 2  # a label award needs at least this many tags
ALIASES = {('2024', 'call'): 'おとずれ'}  # survey title -> songs.csv title, where they differ

def norm(s):
    s = unicodedata.normalize('NFKC', s).casefold().strip().replace('\u2019', "'")
    s = re.sub(r'\s*[\u2013-]\s*single version$', '', s)
    s = re.sub(r'\s*[\(\[](feat|ft)\.?[^\)\]]*[\)\]]', '', s)
    s = s.replace('[', '(').replace(']', ')').replace('tablet i)', 'tablet 1)')
    return re.sub(r'\s+', ' ', s)

here = os.path.dirname(os.path.abspath(__file__))
songs = list(csv.DictReader(open(os.path.join(here, '..', 'songs.csv'), encoding='utf-8')))

def read_export(path):
    rows = list(csv.reader(open(path, encoding='utf-8-sig')))
    # Qualtrics "values" exports have 3 header rows (keys, question text, import ids)
    if rows[2] and rows[2][0].startswith('{'):
        return rows[1], rows[3:]
    return rows[0], rows[1:]

def build(year, path):
    hdr, data = read_export(path)
    data = [r for r in data if r[2] != 'Survey Preview']
    rate = [i for i, h in enumerate(hdr) if h.startswith('Rate - ')]
    lab = [i for i, h in enumerate(hdr) if h.startswith('Apply labels')]
    jack = [i for i, h in enumerate(hdr) if 'Biggest Guitar Jackoff' in h]
    chest = [i for i, h in enumerate(hdr) if 'Chester' in h]
    ballots = [r for r in data if any(r[i].strip() for i in rate)]
    lookup = {norm(s['track']): s['track'] for s in songs if s['year'] == year}
    def match(title):
        t = ALIASES.get((year, norm(title)), None) or lookup.get(norm(title))
        if not t: sys.exit(f'{year}: no song in songs.csv matches survey title {title!r}')
        return t
    out = []
    ratings = {}  # songs.csv track -> list of individual ratings (kept in memory only)
    for i in rate:
        title = hdr[i].split(' - ')[1]
        v = [float(r[i]) for r in ballots if r[i].strip()]
        li = next(j for j in lab if hdr[j].endswith(' - ' + title))
        tags = collections.Counter(LABEL_ALIASES.get(t.strip(), t.strip()) for r in ballots for t in r[li].split(',') if t.strip())
        unknown = set(tags) - {l for l, _ in LABELS}
        if unknown: sys.exit(f'{year}: unknown label(s) {unknown}; add them to LABELS/LABEL_ALIASES')
        ratings[match(title)] = v
        out.append({'year': year, 'track': match(title), 'avg_rating': round(statistics.mean(v), 2),
                    'n_ratings': len(v), **{l: tags[l] for l, _ in LABELS}})
    awards = []
    ranked = sorted(out, key=lambda x: -x['avg_rating'])
    top = ranked[0]['avg_rating']
    for x in ranked:
        if x['avg_rating'] == top: awards.append([year, 'SOTY of the Year', x['track'], f"{x['avg_rating']:.2f} average"])
    for x in [x for x in ranked if x['avg_rating'] < top][:2]:
        awards.append([year, 'Runner-up', x['track'], f"{x['avg_rating']:.2f} average"])
    for l, name in LABELS:
        m = max(x[l] for x in out)
        if m >= MIN_TAGS:
            for x in out:
                if x[l] == m: awards.append([year, name, x['track'], f'tagged by {m} of {len(ballots)}'])
    if jack:
        c = collections.Counter(match(r[jack[0]]) for r in ballots if r[jack[0]].strip())
        m = max(c.values())
        for t, n in c.items():
            if n == m: awards.append([year, 'Biggest Guitar Jackoff in the Sky', t, f'{n} of {sum(c.values())} votes'])
    if chest:
        c = collections.Counter(r[chest[0]] for r in ballots if r[chest[0]].strip())
        awards.append([year, 'Damn I miss you Chester', '', ', '.join(f'{k}: {n}' for k, n in c.most_common())])
    return out, awards, len(ballots), ratings

def merge(fname, fields, new, years):
    p = os.path.join(here, '..', fname)
    old = [r for r in csv.DictReader(open(p, encoding='utf-8'))] if os.path.exists(p) else []
    old = [r for r in old if r['year'] not in years]
    with open(p, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
        w.writerows(sorted(old + new, key=lambda r: r['year']))

def picker_stats(all_ratings):
    """Mean and quartiles of every individual rating each picker's songs received."""
    rows = []
    for yr in sorted({y for y, _ in all_ratings}) + ['all']:
        by = collections.defaultdict(list); nsongs = collections.Counter()
        for (y, track), v in all_ratings.items():
            if yr != 'all' and y != yr: continue
            song = next(s for s in songs if s['year'] == y and s['track'] == track)
            for p in [x.strip() for x in song['picked_by'].split(',') if x.strip() and x.strip() != 'Everyone']:
                by[p] += v; nsongs[p] += 1
        for p, v in by.items():
            q1, med, q3 = statistics.quantiles(v, n=4, method='inclusive')
            rows.append({'year': yr, 'picker': p, 'n_songs': nsongs[p], 'n_ratings': len(v), 'mean': round(statistics.mean(v), 2),
                         'q1': round(q1, 2), 'median': round(med, 2), 'q3': round(q3, 2), 'min': min(v), 'max': max(v)})
    with open(os.path.join(here, '..', 'picker_stats.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

args = sys.argv[1:]
V, A, years, R = [], [], set(), {}
for year, path in zip(args[::2], args[1::2]):
    v, a, n, r = build(year, path); V += v; years.add(year)
    R.update({(year, t): x for t, x in r.items()})
    A += [dict(zip(['year', 'award', 'track', 'detail'], x)) for x in a]
    print(f'{year}: {n} ballots, {len(v)} songs, {len(a)} award rows')
merge('votes.csv', ['year', 'track', 'avg_rating', 'n_ratings'] + [l for l, _ in LABELS], V, years)
merge('awards.csv', ['year', 'award', 'track', 'detail'], A, years)
picker_stats(R)  # pass every voted year's export each run, or this file will only cover the years given
