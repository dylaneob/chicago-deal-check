#!/usr/bin/env python3
"""Who takes Chicago houses through tax sales, and who sells them on.

When an owner leaves property taxes unpaid, the county sells the debt at its tax sale. If the owner never pays it back,
the buyer of that debt can ask a court for the property, and the county signs a tax deed over to them. Close to half of
what companies take this way is sold again within a year. This script lists the companies that take those deeds and the companies that sell
the houses afterwards: the people to call and ask "what do you have?".

    python3 scripts/taxdeeds.py                 # Chicago, companies with 2 or more, most first
    python3 scripts/taxdeeds.py --all-cook      # the suburbs too
    python3 scripts/taxdeeds.py --name "sabre"  # one company, property by property
    python3 scripts/taxdeeds.py --json out.json # everything, for a page or a spreadsheet

Two sources. (1) Tax deeds from 2021 on: the Cook County Clerk's own recordings index, read once and saved in
data/taxdeeds-clerk.json (organizations' names only; a person is kept as "a person"). How to read it again is in
references/deal-sources.md. (2) Older tax deeds, and every resale: the Assessor's public sales file, read live.
Only organization names are shown. No people, owners of companies or phone numbers are looked up.
Reads only datacatalog.cookcountyil.gov. Python standard library only.
"""
import argparse
import csv
import datetime as dt
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import deal  # noqa: E402

CLERK_FILE = HERE.parent / 'data' / 'taxdeeds-clerk.json'
SALES = 'wvhk-k5uv'          # Assessor - Parcel Sales (from the state's transfer declarations)
ADDR = '3723-97qp'           # Assessor - Parcel Addresses
UNIV = 'pabr-t5kh'           # Assessor - Parcel Universe (property class)
CHICAGO = {str(t) for t in range(70, 78)}   # the eight townships inside the City of Chicago
DEED_WHERE = ("(upper(seller_name) like '%COUNTY CLERK%' OR (upper(seller_name) like '%ORR%' AND upper(seller_name) like '%CLERK%') "
              "OR upper(seller_name) like '%YARBROUGH%' OR (upper(seller_name) like '%COOK COUNTY%' AND upper(seller_name) like '%CLERK%') "
              "OR mydec_deed_type='Tax Deed') AND upper(seller_name) not like '%CIRCUIT%'")
COLS = 'pin,year,township_code,class,sale_date,sale_price,doc_no,mydec_deed_type,seller_name,buyer_name,num_parcels_sale'
PUBLIC = re.compile(r'COUNTY OF COOK|COOK COUNTY|LAND BANK|LAND BK|CITY OF|VILLAGE OF|VLG OF|TOWN OF|HOUSING AUTH|PARK DIST|BOARD OF|'
                    r'SCHOOL DIST|COMMUNITY INITIATIVES|STATE OF ILLINOIS|UNITED STATES|\bCCLBA\b')   # public bodies and the City's own nonprofit buyer
SUFFIX = re.compile(r'\b(L ?L ?C|INC|INCORPORATED|LTD|CORP|CORPORATION|CO|COMPANY|LP|LLP|AN ILLINOIS.*|SERIES.*|DBA.*|D/B/A.*)$')
# the clerk's index shortens words ("WHEELER FIN", "FIRST NATL ACQUISITIONS"); both sources are cut to the same short words
ABBR = dict(FINANCIAL='FIN', FINANCE='FIN', NATIONAL='NATL', CAPITAL='CAP', FUNDING='FUNDG', FUNDIN='FUNDG', FUNDI='FUNDG',
            PROPERTIES='PROP', PROPERTY='PROP', PROPS='PROP', PROPERTIE='PROP', INVESTMENTS='INV', INVESTMENT='INV', INVESTORS='INV',
            INVEST='INV', INVESTMEN='INV', INVS='INV', GROUP='GRP', DEVELOPMENT='DEV', DEVELOPMENTS='DEV', DEVELOP='DEV',
            ACQUISITIONS='ACQ', ACQUISITION='ACQ', ACQUISITIO='ACQ', ACQUISITI='ACQ', CONSTRUCTION='CONST', CONS='CONST',
            GENERAL='GEN', MANAGEMENT='MGMT', MANAGE='MGMT', MANAGEMEN='MGMT', MGT='MGMT', HOLDINGS='HLDGS', HOLDING='HLDGS', HLDG='HLDGS',
            ASSOCIATES='ASSOC', ENTERPRISES='ENT', ENTERPRISE='ENT', PARTNERS='PTNRS', PARTNER='PTNRS', SERVICES='SVCS', REALTY='RLTY',
            AND='&', SOLUTIONS='SOL', AMERICAN='AMER', AMERICA='AMER', INTERNATIONAL='INTL', CHICAGO='CHGO', MORTGAGE='MTG')


def is_deed(r):
    """A tax deed in the sales file: the County Clerk is the seller, or the state form says Tax Deed."""
    s = ' '.join((r.get('seller_name') or '').upper().split())
    if 'CIRCUIT' in s:
        return False
    return ('COUNTY CLERK' in s or ('ORR' in s and 'CLERK' in s) or 'YARBROUGH' in s or ('COOK COUNTY' in s and 'CLERK' in s)
            or r.get('mydec_deed_type') == 'Tax Deed')


def core(name):
    """A company's name without punctuation and without LLC, INC and the like."""
    n = clean(name)
    n = re.sub(r'[.,"\']', ' ', n)
    n = re.sub(r'\s*&\s*', '&', ' '.join(n.split()))
    n = re.sub(r'\s*-?\s*\b\d+\s+SERIES\b|\s*-?\s*\bSERIES\b\s*[\w-]*', '', n).strip(' -')   # one series LLC is one company
    n = re.sub(r'\s*(L\s?L\s?\w?|LI\s?C)?WHICH\b.*$', '', n).strip()   # the Clerk's index sometimes runs "LLC" into the next word ("LLGWHICH")
    for _ in range(3):
        n = SUFFIX.sub('', n).strip(' ,-')
    return n


def key(name):
    """The name two sources share: core words, each cut to the clerk's short form, without & and AND."""
    return ' '.join(ABBR.get(w, w) for w in re.findall(r'[A-Z0-9]+', core(name)) if w != 'AND')


# business words, in full or as the clerk shortens them; never the short ones that are also first names (Dev, Cap, Fin)
ORGWORD = re.compile(r'\b(NATL|ACQ|HLDGS|FUNDG|MGMT|RLTY|GRP|PROP|INV|ASSOC|PTNRS)\b')
# the long business words in full, or cut short at the end of an old 25-letter record ("EDIFICE GENERAL CONSTRUCTI")
STEM = re.compile(r'\b(FINANCIAL|CAPITAL|DEVELOPMENTS?|CONSTRUCTION|ENTERPRISES?|SERVICES|INVESTMENTS?|PROPERTIES|HOLDINGS?|ACQUISITIONS?|'
                  r'MANAGEMENT|PARTNERS|ASSOCIATES|REALTY|VENTURES|EQUITY|ASSETS|FUNDING|LENDING|MORTGAGE|BUILDERS|RESTORATION|REAL ESTATE)\b')
CUT = re.compile(r'\b(FINANC|CAPITA|DEVELOP|CONSTRU|ENTERPR|SERVIC|INVESTM|PROPERT|HOLDIN|ACQUIS|MANAGEM|PARTNE|ASSOCIA|RESTORA)[A-Z]*$')


def clean(name):
    """A company's name with any person's name cut out. Records sometimes add who signed ("X LLC, SIGNED BY <name>, MANAGER"),
    name the manager first ("<name> AS MANAGER OF X LLC"), or list a person beside the company ("<name> AND X LLC"; "X LLC; <name> AND Y LLC")."""
    n = ' '.join((name or '').upper().replace('&AMP;', '&').split())
    n = re.sub(r',?\s*\b(SIGNED|EXECUTED|ACTING)\s+BY\b.*$', '', n).strip(' ,;')
    n = re.sub(r'^.*?\bAS\s+(SOLE\s+)?(MANAGER|MEMBER|MANAGING MEMBER|AGENT|PRESIDENT|OFFICER|NOMINEE)\b[^,;]*?\bOF\s+(?=\S)', '', n)
    if ';' in n:
        parts = [x.strip(' ,') for x in n.split(';')]
        n = next((x for x in parts if _org_part(x)), parts[0])
    m = re.match(r'^(.+?)\s+(?:AND|&)\s+(.+)$', n)
    if m and _person_part(m.group(1)) and _named_org(m.group(2)):
        n = m.group(2)
    return n


_BIZWORD = re.compile(r'\b(LLC|L L C|INC|CORP|CORPORATION|CO|COMPANY|LTD|LP|LLP|AN|A|ILLINOIS|DELAWARE|NOT FOR PROFIT|NOT-FOR-PROFIT|LIMITED|LIABILITY)\b|[.,]')
_NOTPERSON = re.compile(r'\b(BK|BANK|TRUST|DESIGN|CONST\w*|REMDL|BUILD\w*|HOMES?|GROUP|SOLUTIONS|REHAB|RENOVAT\w*|PLUMBING|ELECTRIC\w*|HEATING|'
                        r'MASONRY|ROOFING|INVEST\w*|PROPERT\w*|HOLDINGS?|CAPITAL|REALTY|EQUITY|FUND|MINISTR\w*|CHURCH|ACQUISITIONS?|DEVELOP\w*)\b')


def _org_part(x):
    return _kind_raw(x) == 'organization'


def _person_part(x):
    x = x.strip(' ,')
    return 2 <= len(x.split()) <= 3 and not _NOTPERSON.search(x) and not re.search(r'[\d&]', x) and _kind_raw(x) == 'person'


def _named_org(x):
    """A company in its own right: two or more words besides LLC and the like, at least one of them not a business word."""
    words = _BIZWORD.sub(' ', x).split()
    own = [w for w in words if not (ORGWORD.search(w) or STEM.search(w) or _NOTPERSON.search(w))]
    return len(words) >= 2 and bool(own) and _org_part(x)


def kind(name):
    """organization, person, land trust, government or unknown. Only an organization's name is ever shown."""
    return _kind_raw(clean(name))


def _kind_raw(name):
    """kind() on a name as written."""
    n = ' '.join((name or '').upper().replace('&AMP;', '&').split())
    if not n or n in ('A PERSON', 'PERSON'):
        return 'unknown' if not n else 'person'
    if PUBLIC.search(n):
        return 'government'
    if re.search(r'\bF\s?/?\s?B\s?/?\s?O\b|\bIRA\b|CUSTODIAN|\bCUST\b|FOR THE BENEFIT OF|\bROTH\b', n):
        return 'person'                       # a retirement account held for one person ("EQUITY TRUST CO CUSTODIAN FBO <name>")
    if re.search(r'LAND TRUST|TRUST NO|TRUST #|\bAS TRUSTEE\b|CHICAGO TITLE|\bTR\s*#|\bTRUST\s+\d', n):
        return 'land trust'
    k = deal.owner_kind(n)
    if k == 'government':
        return 'government'
    if k in ('company', 'lender') and deal.SURE.search(n):
        return 'organization'
    if ORGWORD.search(key(n)) or STEM.search(n) or (len(n) >= 24 and CUT.search(n)):   # a business word, in full, cut short, or as the clerk shortens it
        return 'organization'
    if re.search(r'\b(LLC|INC|CORP|LTD|L L C)\b', n):
        return 'organization'
    if k == 'trust':
        return 'land trust'
    return 'person'


def shown(name):
    """A name as it may be shown: an organization's, or a kind."""
    name = clean(name)
    k = _kind_raw(name)
    if k == 'organization':
        return name
    return {'person': 'a person', 'land trust': 'a land trust', 'government': 'a public body'}.get(k, 'not recorded')


def months(a, b):
    return (int(b[:4]) - int(a[:4])) * 12 + int(b[5:7]) - int(a[5:7])


def iso(us):
    """'4/17/2026' -> '2026-04-17'."""
    m, d, y = us.split('/')
    return f'{y}-{int(m):02d}-{int(d):02d}'


def class_word(c):
    c = (c or '')[:3]
    if c == '211':
        return '2-6 unit apartment building'
    if c == '212':
        return 'apartments over a store'
    if c in ('299', '297'):
        return 'condo'
    if c in ('295', '210'):
        return 'townhouse'
    if c.startswith('1') or c in ('241', '190', '290'):
        return 'vacant land'
    if c.startswith('2'):
        return 'house'
    if c.startswith('3') or c.startswith('9'):
        return 'apartment building, 7+ units'
    if c.startswith('5'):
        return 'commercial'
    return 'other' if c else 'not read'


def merge_keys(keys):
    """Old records cut names at 25 letters ("FIRST NATIONAL ACQUISITIO"): a cut name joins the longer one it starts."""
    full = sorted(set(k for k in keys if k), key=len, reverse=True)
    to = {}
    for k in full:
        hit = next((f for f in full if f != k and len(k) >= 10 and f.startswith(k)), None)
        to[k] = to.get(hit, hit) if hit else k
    return to


def load_clerk(path=CLERK_FILE):
    """Tax deeds from the clerk's recordings index: [{doc, rec, exe, to, pin, address, city}]."""
    if not Path(path).exists():
        return None
    D = json.loads(Path(path).read_text())
    out = []
    for r in D['deeds']:
        out.append(dict(pin=r['pin'], date=r['date'], taker=r['to'], address=r.get('address'), city=r.get('city'), doc=r.get('doc'), src='clerk'))
    return dict(read=D.get('read'), through=D.get('through'), searched_to=D.get('searched_to'), deeds=out)


def import_clerk(raw_path, out_path=CLERK_FILE, read=None):
    """Turn rows copied from the Clerk's Advanced Search into data/taxdeeds-clerk.json.

    raw rows: {doc, rec, exe, type, from, to, pin} as the result table shows them ("pin" = "16-14-214-008-0000 1234 W X ST, CHICAGO").
    Deeds from the Circuit Court Clerk are left out (whether they are tax deeds is not confirmed). A person is kept only as A PERSON."""
    raw = json.loads(Path(raw_path).read_text())
    out, seen = [], set()
    for r in raw:
        m = re.match(r'(\d{2}-\d{2}-\d{3}-\d{3}-\d{4})\s*(.*)', r.get('pin') or '')
        g = ' '.join((r.get('from') or '').upper().split())
        if not m or r.get('type') != 'DEED' or 'CIRC' in g or 'CERCUIT' in g or 'CLERK' not in g or r.get('doc') in seen:
            continue
        seen.add(r.get('doc'))
        street, _, city = m.group(2).rpartition(',') if ',' in m.group(2) else (m.group(2), '', '')
        k = kind(r.get('to'))
        to = {'organization': ' '.join((r.get('to') or '').upper().split()), 'government': ' '.join((r.get('to') or '').upper().split()),
              'person': 'A PERSON', 'land trust': 'A LAND TRUST'}.get(k, '')
        out.append(dict(doc=r.get('doc'), date=iso(r['exe']) if r.get('exe') else iso(r['rec']), recorded=iso(r['rec']), grantor=g, to=to,
                        pin=m.group(1).replace('-', ''), address=street.strip() or None, city=city.strip() or None))
    # the last day searched: the end of the last two-week window ("win" is each search's first day)
    wins = sorted(dt.date.fromisoformat(iso(r['win'])) for r in raw if r.get('win'))
    to = None
    if wins:
        w = wins[-1]
        nxt = (w.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
        to = (w.replace(day=15) if w.day < 16 else nxt - dt.timedelta(days=1)).isoformat()
    D = dict(read=read or dt.date.today().isoformat(), searched_to=to, through=max(o['recorded'] for o in out),
             source='crs.cookcountyclerkil.gov Advanced Search: grantor name COOK COUNTY CLERK, document type DEED, two weeks per search',
             note='Organizations and public bodies by name. A person is kept as A PERSON and a land trust as A LAND TRUST: no person is named here.',
             deeds=sorted(out, key=lambda o: (o['recorded'], o['doc'] or '')))
    Path(out_path).write_text(json.dumps(D, separators=(',', ':')))
    return D


def build(all_cook=False, clerk_path=CLERK_FILE, log=print):
    today = dt.date.today()
    # (1) the sales file: older tax deeds
    srows = deal.soda(deal.COOK, SALES, DEED_WHERE, COLS, None, 50000)
    ev = [dict(pin=r['pin'], date=(r.get('sale_date') or '')[:10], taker=r.get('buyer_name'), township=r.get('township_code'),
               cls=r.get('class'), doc=r.get('doc_no'), src='sales') for r in srows if is_deed(r)]
    # (2) the clerk's index: tax deeds from 2021 on
    C = load_clerk(clerk_path) if clerk_path else None
    if C:
        ev += C['deeds']
    # one deed per parcel per event: the two sources and re-recordings meet within 180 days
    ev.sort(key=lambda e: (e['pin'], e['date']))
    deeds = []
    for e in ev:
        last = deeds[-1] if deeds and deeds[-1]['pin'] == e['pin'] else None
        if last and abs((dt.date.fromisoformat(e['date']) - dt.date.fromisoformat(last['date'])).days) <= 180:
            for k, v in e.items():
                if v and not last.get(k):
                    last[k] = v
            if e['src'] == 'clerk':
                last['src'] = 'both' if last['src'] == 'sales' else last['src']
            continue
        deeds.append(dict(e))
    pins = sorted({d['pin'] for d in deeds})
    log(f'{len(deeds):,} tax deeds on {len(pins):,} parcels; reading the sales, addresses and classes of every one...')
    sales = defaultdict(list)
    for r in deal.by_pins(SALES, pins, COLS):
        sales[r['pin']].append(r)
    A = {r['pin']: r for r in deal.by_pins(ADDR, pins, 'pin,prop_address_full,prop_address_city_name,prop_address_zipcode_1,year', " AND year >= '2024'")}
    U = {}
    for r in deal.by_pins(UNIV, pins, 'pin,class,township_code,year', " AND year >= '2025'"):
        if r.get('year', '') >= U.get(r['pin'], {}).get('year', ''):
            U[r['pin']] = r
    for d in deeds:
        a, u = A.get(d['pin']) or {}, U.get(d['pin']) or {}
        d['address'] = deal.title(a.get('prop_address_full') or '') or deal.title(d.get('address') or '') or None
        d['city'] = deal.title(a.get('prop_address_city_name') or '') or deal.title(d.get('city') or '') or None
        d['zip'] = (a.get('prop_address_zipcode_1') or '')[:5] or None
        d['township'] = d.get('township') or u.get('township_code')
        d['type'] = class_word(u.get('class') or d.get('cls'))
        d['chicago'] = (str(d.get('township') or '').split('.')[0] in CHICAGO) if d.get('township') else (d['city'] or '').upper() == 'CHICAGO'
        ss = sorted(sales.get(d['pin'], []), key=lambda r: (r.get('sale_date') or '', r.get('doc_no') or ''))
        nxt = next((x for x in ss if not is_deed(x) and (x.get('sale_date') or '')[:10] > d['date']
                    and kind(x.get('seller_name')) != 'government'), None)
        d['sale'] = None
        if nxt:
            one = str(nxt.get('num_parcels_sale') or '1').split('.')[0] in ('1', '')
            pr = float(nxt.get('sale_price') or 0)
            d['sale'] = dict(date=nxt['sale_date'][:10], seller=nxt.get('seller_name'), buyer=nxt.get('buyer_name'),
                             price=round(pr) if one and pr >= 1000 else None,
                             parcels=None if one else int(float(nxt.get('num_parcels_sale'))))
    area = [d for d in deeds if all_cook or d['chicago']]
    gov = [d for d in area if kind(d['taker']) == 'government']
    inv = [d for d in area if kind(d['taker']) != 'government']
    sold = [d for d in inv if d['sale']]
    # companies: who took the deed, and who sold the house after it
    to = merge_keys([key(d['taker']) for d in inv if kind(d['taker']) == 'organization'] +
                    [key(d['sale']['seller']) for d in sold if kind(d['sale']['seller']) == 'organization'])
    took, sells, spell = defaultdict(list), defaultdict(list), defaultdict(Counter)
    for d in inv:
        if kind(d['taker']) == 'organization':
            k = to[key(d['taker'])]
            took[k].append(d)
            spell[k][(' '.join(d['taker'].upper().replace('&AMP;', '&').split()), d['src'])] += 1
        if d['sale'] and kind(d['sale']['seller']) == 'organization':
            k = to[key(d['sale']['seller'])]
            sells[k].append(d)
            spell[k][(' '.join(d['sale']['seller'].upper().replace('&AMP;', '&').split()), 'sales')] += 1

    def prop(d, k):
        s = d['sale'] or {}
        mine = bool(s) and kind(s.get('seller')) == 'organization' and to[key(s['seller'])] == k
        return dict(pin=d['pin'], address=d['address'], city=d['city'], zip=d['zip'], type=d['type'], deed_date=d['date'],
                    took=kind(d['taker']) == 'organization' and to[key(d['taker'])] == k,
                    sale_date=s.get('date'), months=months(d['date'], s['date']) if s else None, price=s.get('price'),
                    parcels=s.get('parcels'), sold_by=shown(s['seller']) if s and not mine else ('this company' if mine else None),
                    buyer=shown(s.get('buyer')) if s else None)

    orgs = []
    for k in set(took) | set(sells):
        ds = {id(d): d for d in took[k] + sells[k]}.values()
        ps = sorted((prop(d, k) for d in ds), key=lambda p: p['deed_date'], reverse=True)
        mine = [p for p in ps if p['sold_by'] == 'this company']
        # the name to show: the full spelling from the sales file when there is one
        sp = sorted(spell[k].items(), key=lambda kv: (kv[0][1] != 'sales', len(kv[0][0]) == 25, -kv[1], -len(kv[0][0])))
        name = re.sub(r',?\s+(A|AN)\s+[A-Z ]*(LIMITED LIABILITY COMPANY|CORPORATION|SERIES).*$', '', clean(sp[0][0][0])).strip(' ,')
        prices = [p['price'] for p in mine if p['price']]
        orgs.append(dict(name=name, key=k, spellings=sorted({clean(n) for (n, _src) in spell[k]}), n=len(ps), took=sum(p['took'] for p in ps),
                         took_2021=sum(1 for p in ps if p['took'] and p['deed_date'] >= '2021'),
                         last_deed=max((p['deed_date'] for p in ps if p['took']), default=None),
                         sold=len(mine), median_months=statistics.median([p['months'] for p in mine]) if mine else None,
                         median_price=statistics.median(prices) if prices else None,
                         last_sale=max((p['sale_date'] for p in mine), default=None),
                         types=dict(Counter(p['type'] for p in ps).most_common()), properties=ps))
    orgs.sort(key=lambda o: (-o['n'], -(o['sold']), o['name']))
    people = [d for d in inv if kind(d['taker']) == 'person']
    # how fast companies sell on: every company tax deed dated at least a year before the newest deed, so each had a full year
    co = [d for d in inv if kind(d['taker']) == 'organization']
    newest = max((d['date'] for d in area), default=None)
    year = None
    if newest:
        cut = (dt.date.fromisoformat(newest) - dt.timedelta(days=365)).isoformat()
        old = [d for d in co if d['date'] <= cut]
        year = dict(deeds_through=cut, took=len(old), sold_12=sum(1 for d in old if d['sale'] and months(d['date'], d['sale']['date']) <= 12),
                    sold_ever=sum(1 for d in old if d['sale']))
    return dict(within_year=year, read=today.isoformat(), area='Cook County' if all_cook else 'City of Chicago',
                clerk=dict(read=C['read'], through=C['through'], searched_to=C.get('searched_to')) if C else None,
                deeds=len(area), to_public=len(gov), to_others=len(inv),
                to_companies=sum(1 for d in inv if kind(d['taker']) == 'organization'), to_people=len(people),
                to_land_trusts=sum(1 for d in inv if kind(d['taker']) == 'land trust'),
                sold_after=len(sold), median_months=statistics.median([months(d['date'], d['sale']['date']) for d in sold]) if sold else None,
                median_price=statistics.median([d['sale']['price'] for d in sold if d['sale']['price']]) if sold else None,
                years=dict(sorted(Counter(d['date'][:4] for d in area).items())),
                types=dict(Counter(d['type'] for d in area).most_common()),
                types_to_others=dict(Counter(d['type'] for d in inv).most_common()),
                sold_types=dict(Counter(d['type'] for d in sold).most_common()), orgs=orgs)


def activity(orgs, since='2023-01-01'):
    """Is each company still buying or selling? Its recorded sales anywhere in Cook County since a date, by name."""
    def one(o):
        # every spelling seen in either source, cut to its first 14 letters: the clerk shortens words, the sales file does not
        pres = sorted({n[:14] for n in o.get('spellings') or [o['name']] if len(n) >= 6})
        pres = sorted(set(pres) | {p.replace('&', '&AMP;') for p in pres if '&' in p})   # the sales file sometimes keeps & as &AMP;
        if not pres:
            return o, None
        like = ' OR '.join(f"upper(seller_name) like '{p.replace(chr(39), chr(39) * 2)}%' OR upper(buyer_name) like '{p.replace(chr(39), chr(39) * 2)}%'"
                           for p in pres[:10])
        rs = deal.soda(deal.COOK, SALES, f"({like}) AND sale_date >= '{since}'", 'sale_date,seller_name,buyer_name', None, 20000)
        keys = {key(n) for n in o.get('spellings') or []} | {o['key']}
        hit = lambda n: bool(n) and (key(n) in keys or any(key(n).startswith(k) for k in keys if len(k) >= 10))
        rs = [r for r in rs if hit(r.get('seller_name')) or hit(r.get('buyer_name'))]
        return o, dict(since=since[:4], sold=sum(1 for r in rs if hit(r.get('seller_name'))), bought=sum(1 for r in rs if hit(r.get('buyer_name'))),
                       last=max((r['sale_date'][:10] for r in rs), default=None))
    with ThreadPoolExecutor(6) as ex:
        for o, a in ex.map(one, orgs):
            o['recent'] = a


def narrow(orgs, zip_code=None, kind_word=None):
    """Keep only properties in a ZIP and/or of a type, and recount each company on those. 'Recorded sales since 2023' stays county-wide."""
    out = []
    for o in orgs:
        ps = [p for p in o['properties'] if (not zip_code or p['zip'] == zip_code) and (not kind_word or kind_word in p['type'])]
        if not ps:
            continue
        mine = [p for p in ps if p['sold_by'] == 'this company']
        prices = [p['price'] for p in mine if p['price']]
        out.append(dict(o, n=len(ps), took=sum(p['took'] for p in ps), took_2021=sum(1 for p in ps if p['took'] and p['deed_date'] >= '2021'),
                        last_deed=max((p['deed_date'] for p in ps if p['took']), default=None), sold=len(mine),
                        median_months=statistics.median([p['months'] for p in mine]) if mine else None,
                        median_price=statistics.median(prices) if prices else None,
                        last_sale=max((p['sale_date'] for p in mine), default=None),
                        types=dict(Counter(p['type'] for p in ps).most_common()), properties=ps))
    out.sort(key=lambda o: (-o['n'], -o['sold'], o['name']))
    return out


SOS = 'https://apps.ilsos.gov/businessentitysearch/'
CSV_HEAD = ['Rank', 'Company', 'Took by tax deed', 'Sold after the deed', 'Sold since 2024', 'Typical months, deed to sale', 'Typical resale price',
            'Last active', 'Main ZIP codes', 'Property it still holds', 'City', 'State', 'Zip', 'PIN', 'Its documents at the County Clerk',
            'Who runs it (Illinois Secretary of State search)', 'Manager name (fill in from the Secretary of State)',
            'Manager address (fill in from the Secretary of State)']


def call_first(orgs, min_sold=5, since='2025-01-01'):
    """The operators to call first: sold at least `min_sold` of the properties it took by tax deed again itself (so it took at least
    that many), and at least half of all it took, and bought or sold anything since `since`. Ranked by those sales since 2024."""
    out = []
    for o in orgs:
        ps = o['properties']
        took = [p for p in ps if p['took']]
        mine = [p for p in ps if p['sold_by'] == 'this company']
        ts = [p for p in mine if p['took']]
        last = max([p['deed_date'] for p in took] + [p['sale_date'] for p in mine] + [(o.get('recent') or {}).get('last') or ''], default='')
        if len(ts) < min_sold or 2 * len(ts) < len(took) or last < since:
            continue
        held = sorted((p for p in took if not p['sale_date'] and p['address']), key=lambda p: p['deed_date'], reverse=True)
        zips = Counter(p['zip'] for p in ps if p['zip'])
        prices = [p['price'] for p in ts if p['price']]
        out.append(dict(name=o['name'], took=len(took), sold=len(ts), since_2024=sum(1 for p in ts if p['sale_date'] >= '2024-01-01'),
                        median_months=statistics.median([p['months'] for p in ts]), median_price=statistics.median(prices) if prices else None, last=last,
                        zips=[z for z, _ in zips.most_common(3)], held=held[0] if held else None))
    out.sort(key=lambda r: (-r['since_2024'], -r['sold'], -r['took'], r['name']))
    return out


def call_first_rows(rows):
    """One CSV row per company for a skip-trace upload: a property it still holds (address, parcel) and links to its records.
    Company names only: no person, no phone."""
    for i, r in enumerate(rows, 1):
        h = r['held'] or {}
        yield [i, r['name'], r['took'], r['sold'], r['since_2024'], '' if r['median_months'] is None else f"{r['median_months']:g}",
               '' if not r['median_price'] else round(r['median_price']), r['last'], ' '.join(r['zips']), h.get('address') or '',
               'Chicago' if h else '', 'IL' if h else '', h.get('zip') or '', h.get('pin') or '',
               f"https://crs.cookcountyclerkil.gov/Search/ResultByPin?id1={h['pin']}" if h else '', SOS, '', '']


def money(n):
    return '' if n is None else '$' + format(round(n), ',')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--all-cook', action='store_true', help='include the suburbs (default: City of Chicago only)')
    ap.add_argument('--min', type=int, default=2, help='companies with at least this many properties (default 2)')
    ap.add_argument('--top', type=int, default=40, help='rows in the printed table (default 40)')
    ap.add_argument('--name', help='show one company, property by property (part of its name)')
    ap.add_argument('--zip', help='only properties in this ZIP (the counts are then for that ZIP)')
    ap.add_argument('--type', help='only properties of this type: house, 2-6 unit, condo, vacant land, commercial, townhouse')
    ap.add_argument('--since', help='only companies with a tax deed or a sale since this year, e.g. 2025')
    ap.add_argument('--no-clerk', action='store_true', help='leave out the saved clerk index (sales file only)')
    ap.add_argument('--json', help='write everything to this file')
    ap.add_argument('--call-first', action='store_true', help='the operators to call first: 5+ sold after a tax deed, half or more of what they took, active since 2025')
    ap.add_argument('--csv', help='with --call-first: write the list for a skip-trace upload to this file (inside this folder)')
    ap.add_argument('--import-clerk', metavar='ROWS.json', help='rebuild data/taxdeeds-clerk.json from rows copied from the Clerk\'s search, then stop')
    a = ap.parse_args()
    if a.import_clerk:
        D = import_clerk(a.import_clerk)
        print(f"wrote {CLERK_FILE}: {len(D['deeds']):,} tax deeds recorded through {D['through']}")
        return
    R = build(a.all_cook, None if a.no_clerk else CLERK_FILE, log=lambda m: print(m, file=sys.stderr))
    orgs = narrow(R['orgs'], a.zip, a.type) if (a.zip or a.type) else R['orgs']
    keep = [o for o in orgs if o['n'] >= (1 if (a.zip or a.type) and a.min == 2 else a.min)]
    if a.name:
        q = key(a.name)
        hits = [o for o in R['orgs'] if q in o['key']]
        if not hits:
            print(f'No company with "{a.name}" in its name took or sold a tax-deed property here.')
        for o in hits:
            print(f"\n## {o['name']}: {o['took']} tax deeds taken, {o['sold']} sold after a tax deed\n")
            print('| Address | Type | Tax deed | Took it | Sold | Months | Price | Sold by | Bought by |\n|---|---|---|---|---|---|---|---|---|')
            for p in o['properties']:
                print(f"| {p['address'] or p['pin']} {p['zip'] or ''} | {p['type']} | {p['deed_date']} | {'yes' if p['took'] else 'no'} | "
                      f"{p['sale_date'] or 'not sold'} | {'' if p['months'] is None else p['months']} | "
                      f"{money(p['price']) or (str(p['parcels']) + ' parcels together' if p['parcels'] else '')} | {p['sold_by'] or ''} | {p['buyer'] or ''} |")
        return
    activity(keep)
    if a.call_first:
        rows = call_first(keep)
        print(f"# Call first: {len(rows)} operators who sell what they take ({R['area']}, read {R['read']})\n")
        print('Every company that took at least 5 properties by tax deed, sold at least 5 of those again itself and at least half of all '
              'it took, and bought or sold anything in 2025 or later. Ranked by those sales since 2024.\n')
        print('| # | Company | Took by tax deed | Sold after | Sold since 2024 | Months, deed to sale | Typical price | Last active | Main ZIPs | A property it still holds |')
        print('|---|---|---|---|---|---|---|---|---|---|')
        for row in call_first_rows(rows):
            print(f"| {row[0]} | {row[1]} | {row[2]} | {row[3]} | {row[4]} | {row[5]} | {money(row[6]) if row[6] else ''} | {row[7]} | {row[8]} | "
                  f"{(row[9] + ' ' + row[12]) if row[9] else 'sold every one'} |")
        if a.csv:
            out = Path(a.csv).resolve()
            if ROOT not in out.parents:
                sys.exit(f'--csv must be a file inside {ROOT}')
            with open(out, 'w', newline='') as f:
                w = csv.writer(f)
                w.writerow(CSV_HEAD)
                w.writerows(call_first_rows(rows))
            print(f"\nwrote {out}: one row per company, ready to upload to a skip-trace tool", file=sys.stderr)
        print("\nTo get the person and the phone: the Illinois Secretary of State's business search (" + SOS + ") shows each LLC's "
              "registered agent and the managers it filed, one search at a time (no bulk copying); fill the two manager columns in the CSV from it; a skip-trace tool (PropStream, DealMachine, "
              "BatchData) then takes the CSV and returns phones under the user's own account. Section 6 of references/deal-sources.md has costs "
              "and the calling rules. This script looks up no people and no phone numbers.")
        return
    if a.since:
        keep = [o for o in keep if max(o['last_deed'] or '', o['last_sale'] or '', (o.get('recent') or {}).get('last') or '') >= a.since]
    if a.json:
        R['orgs'] = keep
        Path(a.json).write_text(json.dumps(R, indent=1))
        print(f"wrote {a.json}", file=sys.stderr)
    c = R['clerk']
    print(f"# Who takes and sells tax-deed houses: {R['area']}, read {R['read']}\n")
    print(f"- Tax deeds found: {R['deeds']:,}. To the County Land Bank, a town or the City's nonprofit buyer: {R['to_public']:,}. "
          f"To companies: {R['to_companies']:,}. To people (names not shown): {R['to_people']:,}. To land trusts (owner hidden): {R['to_land_trusts']:,}.")
    print(f"- Sold again after the tax deed (a recorded sale): {R['sold_after']:,}, a median {R['median_months']:g} months later, "
          f"at a middle price of {money(R['median_price'])}.")
    y = R.get('within_year')
    if y and y['took']:
        print(f"- Companies that took a tax deed on or before {y['deeds_through']} (so each had a full year): {y['took']:,} properties; "
              f"{y['sold_12']:,} ({y['sold_12'] / y['took']:.0%}) sold again within 12 months, {y['sold_ever']:,} ({y['sold_ever'] / y['took']:.0%}) at any point so far.")
    scope = ' and '.join(x for x in [f'in ZIP {a.zip}' if a.zip else '', f'of type "{a.type}"' if a.type else ''] if x)
    if scope:
        print(f"- Counts in the table are for properties {scope} only. The totals above are for the whole area.")
    print(f"- Companies listed: {len(keep)}" + (f", active since {a.since}" if a.since else '') + ".\n")
    print('| # | Company | Tax deeds taken (since 2021) | Last tax deed | Sold after a tax deed | Months, deed to sale | Typical price | Recorded sales since 2023 |')
    print('|---|---|---|---|---|---|---|---|')
    for i, o in enumerate(keep[:a.top], 1):
        r = o.get('recent') or {}
        rec = f"{r.get('sold', 0)} sold, {r.get('bought', 0)} bought, last {r.get('last')}" if r.get('last') else 'none found'
        mm = '' if o['median_months'] is None else f"{o['median_months']:g}"
        print(f"| {i} | {o['name']} | {o['took']} ({o['took_2021']}) | {o['last_deed'] or ''} | {o['sold']} | {mm} | {money(o['median_price'])} | {rec} |")
    print(f"\nTax deeds since 2021 come from the County Clerk's recordings index"
          f"{', read ' + c['read'] + ' (searched through ' + str(c.get('searched_to')) + '; newest tax deed found recorded ' + c['through'] + ')' if c else ' (not loaded: data/taxdeeds-clerk.json is missing)'}. "
          "Older ones, and every resale, come from the Assessor's sales file, which holds only sales sent with a state transfer form, "
          "so a resale without one is missed. To find who runs a company, search its name at https://apps.ilsos.gov/businessentitysearch/ "
          "(Illinois Secretary of State). This script looks up no people and no phone numbers.")


if __name__ == '__main__':
    main()
