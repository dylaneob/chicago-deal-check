#!/usr/bin/env python3
"""Chicago 2-4 flat deal check. Python 3.9+, standard library only.

Answers three questions for a Chicago 2-4 unit building:
  1. What is it worth after the rehab?   (from recorded Cook County sales and real flips nearby)
  2. Does the work create value?         (worth minus everything spent to get there)
  3. How much is kept each month after renting it and refinancing?

Every line of the report says where the number came from: Verified (a public record),
Estimate (the tool's arithmetic on records or a sourced default) or Unverified (typed in, or not in any record).

Commands
  check  "ADDRESS" [ZIP] --price N   live county lookup + full deal numbers (needs internet)
  check  REDFIN_URL --price N        same, address read from a redfin.com or redf.in link
  lookup "ADDRESS" [ZIP] | --pin N   county facts, sale history, violations, permits, nearby sales
  run    --area NAME | --zip N  --units N --sf N --price N   deal numbers offline (no lookup)
  comps  --area NAME | --zip N  --units N                     nearby sales and flips offline
  areas                                                       list community areas with data

Add --json to any command for machine output. Every default is in data/facts.json with its source.
"""
import argparse, datetime as dt, json, math, os, re, statistics as st, sys, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
COOK = 'https://datacatalog.cookcountyil.gov/resource/'
CHI = 'https://data.cityofchicago.org/resource/'
UA = {'User-Agent': 'chicago-deal-check/1.0'}
UNITWORD = {'Two': 2, 'Three': 3, 'Four': 4, 'Five': 5, 'Six': 6}
STORYWORD = {'1 Story': 1, '1.5 Story': 1.5, '2 Story': 2, '3 Story +': 3, 'Split Level': 2}
NUMWORD = {'ONE': 1, 'TWO': 2, 'THREE': 3, 'FOUR': 4, 'FIVE': 5, 'SIX': 6}

_cache = {}
TUNE = {}   # the backtest overrides 'growth' and 'size_beta' here; normal runs leave it empty


def load(name):
    if name not in _cache:
        _cache[name] = json.loads((DATA / name).read_text())
    return _cache[name]


def title(s):
    return ' '.join(w.capitalize() if not w.isdigit() else w for w in str(s or '').split())


def pct(v, q):
    v = sorted(v)
    if not v:
        return None
    i = (len(v) - 1) * q
    lo = int(i)
    hi = min(lo + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (i - lo)


def miles(a_lat, a_lon, b_lat, b_lon):
    # flat-earth distance, fine at city scale (1 deg lat = 69 mi, 1 deg lon = 51.4 mi at Chicago)
    return math.hypot((a_lat - b_lat) * 69.0, (a_lon - b_lon) * 51.4)


# ---------------------------------------------------------------- worth after rehab

def _pick(units):
    """Sales data covers 2, 3 and 4 unit buildings. 5-6 units borrow the 4-unit set."""
    return 4 if units and units > 4 else (units or 2)


def nearby(units, lat=None, lon=None, area=None, radius=1.0, excl_pin=None):
    """Return (sales, flips) of the same unit count within `radius` miles, or in the community area."""
    C = load('comps.json')
    u = _pick(units)
    if lat is not None and lon is not None:
        def ok(r):
            return r['units'] == u and r['pin'] != excl_pin and miles(lat, lon, r['lat'], r['lon']) <= radius
    else:
        a = (area or '').upper()

        def ok(r):
            return r['units'] == u and r['pin'] != excl_pin and r['ca'] == a
    return [r for r in C['market'] if ok(r)], [f for f in C['flips'] if f.get('reno', True) and ok(f)]


def flag_renovated(market, flips):
    """Mark each flip renovated=True unless it resold in the bottom quarter of its area's prices.
    A resale that cheap is a wholesale flip (bought low, sold as-is), not a renovation."""
    groups = {}
    for r in market:
        groups.setdefault((r['ca'], r['units']), []).append(r['price'])
    for f in flips:
        g = groups.get((f['ca'], f['units']), [])
        f['reno'] = len(g) < 5 or f['price'] >= pct(g, .25)
    return sum(f['reno'] for f in flips)


def _days(d):
    return dt.date.fromisoformat(d[:10]).toordinal()


def comp_value(r, sf=None, asof=None):
    """One comparable's price, moved to the `asof` date with the measured price trend and scaled to the
    subject's size. Both steps are small on purpose: see references/method.md for the test that set them."""
    v = r['price']
    g = TUNE.get('growth', load('comps.json')['meta'].get('growth', 0)) / 100.0
    if g and asof:
        v *= (1 + g) ** ((_days(asof) - _days(r['date'])) / 365.0)
    b = TUNE.get('size_beta', load('facts.json')['DEF'].get('size_beta', 0))
    if b and sf and r.get('sf'):
        v *= min(1.5, max(.67, sf / r['sf'])) ** b
    return v


def one_estimate(sales, flips, sf=None, asof=None):
    """The rule: middle resale price of nearby renovated flips if there are 3+, else the top-quarter line of nearby sales.
    Each price is first moved to today's price level and scaled part of the way to the subject's size."""
    if len(flips) >= 3:
        return st.median([comp_value(f, sf, asof) for f in flips]), 'flips'
    if len(sales) >= 5:
        return pct([comp_value(r, sf, asof) for r in sales], .75), 'p75'
    return None, None


def estimate_arv(units, lat=None, lon=None, area=None, excl_pin=None, method='blend', sf=None, asof=None, before=None):
    """Worth after rehab. method: 'mile' (1-mile circle), 'area' (community area) or 'blend' (average of both).
    sf = the subject's size on the same measure as the comps (county living area). asof = the date the prices
    are moved to (default: the day the sales file was built). before = only use sales recorded before this
    date (the backtest uses it so a prediction never sees the future)."""
    M = load('comps.json')['meta']
    asof = asof or M.get('built')
    out = {'units_used': _pick(units), 'asof': asof, 'size_used': sf}
    est = {}

    def side(s, f):
        if before:
            s, f = [r for r in s if r['date'] < before], [r for r in f if r['date'] < before]
        v, b = one_estimate(s, f, sf, asof)
        raw, _ = one_estimate_plain(s, f)
        return dict(value=v, basis=b, plain=raw, n_sales=len(s), n_flips=len(f), sales=s, flips=f)
    if lat is not None and lon is not None:
        out['mile'] = side(*nearby(units, lat, lon, excl_pin=excl_pin))
        if out['mile']['value']:
            est['mile'] = out['mile']['value']
    if area:
        out['area'] = side(*nearby(units, area=area, excl_pin=excl_pin))
        if out['area']['value']:
            est['area'] = out['area']['value']
    if method in est:
        arv, used = est[method], method
    elif method == 'blend' and len(est) == 2:
        arv, used = (est['mile'] + est['area']) / 2, 'blend'
    elif est:
        used = next(iter(est))
        arv = est[used]
    else:
        arv, used = None, None
    out['arv'] = round(arv, -3) if arv else None
    out['method'] = used
    plain = [out[k]['plain'] for k in (('mile', 'area') if used == 'blend' else (used,)) if out.get(k) and out[k]['plain']]
    out['arv_plain'] = round(sum(plain) / len(plain), -3) if plain else None   # the old rule: unit count only
    return out


def one_estimate_plain(sales, flips):
    """The rule before the trend and size steps: used to show how much those two steps moved the number."""
    if len(flips) >= 3:
        return st.median([f['price'] for f in flips]), 'flips'
    if len(sales) >= 5:
        return pct([r['price'] for r in sales], .75), 'p75'
    return None, None


def basis_text(e):
    names = {'flips': 'middle resale price of {n_flips} renovated-and-resold buildings',
             'p75': 'top-quarter line of {n_sales} recorded sales'}
    parts = []
    for k, where in (('mile', 'within 1 mile'), ('area', 'in the community area')):
        d = e.get(k)
        if d and d['value']:
            parts.append(f"${d['value']:,.0f} = " + names[d['basis']].format(**d) + ' ' + where)
    if e.get('method') == 'blend':
        txt = 'Average of: ' + '; and '.join(parts)
    else:
        txt = parts[0] if len(parts) == 1 else '; '.join(parts) + f" (using the {e.get('method')} figure)"
    g = load('comps.json')['meta'].get('growth', 0)
    b = load('facts.json')['DEF'].get('size_beta', 0)
    steps = []
    if g:
        steps.append(f"each sale moved to {(e.get('asof') or '')[:7]} prices at {g:g}% a year (the trend measured in these sales)")
    if b and e.get('size_used'):
        steps.append(f"each sale scaled part of the way to this building's {e['size_used']:,.0f} sq ft of county living area "
                     f"(a building 10% bigger counts {((1.1 ** b) - 1) * 100:.1f}% higher)")
    if steps and e.get('arv_plain'):
        txt += '. Before those sums: ' + '; '.join(steps) + f". Without them the number would be {usd(e['arv_plain'])}"
    return txt


# ---------------------------------------------------------------- the money

def pmt(loan, rate, years):
    m = rate / 1200.0
    n = years * 12
    return loan * m / (1 - (1 + m) ** -n) if m else loan / n


def rent_for(beds, basis, area):
    F = load('facts.json')['DEF']
    if basis == 's8':
        return F['s8'][str(beds)]
    z = load('rents_zillow.json')
    base = z['areas'].get(title(area)) or z['city']
    return round(base * F['bf'][str(beds)] / 25) * 25


def calc(S, o=None):
    """S = inputs dict (see defaults()). o = what-if tweaks. Same math as the web page, plus two things only a
    live lookup can know: today's tax bill (used while holding) and priced open violations (added to the rehab)."""
    o = o or {}
    F = load('facts.json')['DEF']
    arv = S['arv'] * o.get('arvF', 1)
    P = S['price']
    base = S['rehab_total'] if S.get('rehab_total') is not None else S['sf'] * S['psf'] * (1 + S['cont'] / 100)
    R = base + S.get('viol_add', 0)
    cc = P * S['close'] / 100
    rate = S['rate'] + o.get('rateAdd', 0)
    tax_full = arv * S['tax'] / 100                       # after the next reassessment
    now = S.get('tax_now')
    tax = now if (o.get('tax_now') and now is not None) else tax_full
    ins = S['ins']
    hold_tax = now if now is not None else P * S['tax'] / 100
    hold = S['hold'] * ((P + R) * S['hm'] / 1200 + (hold_tax + ins) / 12 + F['holdUtil'])
    all_in = P + cc + R + hold
    rr = [r * o.get('rentF', 1) for r in S['rents']]
    gm = sum(rr)
    gross = gm * 12
    vac = gross * (o.get('vac', S['vac']) / 100)
    egi = gross - vac
    mg = egi * S['mgmt'] / 100
    mn = gross * S['mnt'] / 100
    cx = gross * S['capex'] / 100
    wa = S['units'] * 12 * (S['gal'] / 1000 * F['wrate'] + F['garb'])
    ot = S['other'] * 12
    opex = mg + mn + cx + tax + ins + wa + ot
    noi = egi - opex
    ltv_loan = arv * S['ltv'] / 100
    piti_max = gm / (S['dmin'] or 1) - (tax_full + ins) / 12     # the lender sizes the loan on the full tax
    m = rate / 1200
    n = S['term'] * 12
    dscr_loan = (piti_max * (1 - (1 + m) ** -n) / m if m else piti_max * n) if piti_max > 0 else 0
    loan = max(0, min(ltv_loan, dscr_loan))
    pay = pmt(loan, rate, S['term'])
    ds = pay * 12
    cash = loan * (1 - S['rc'] / 100) - all_in        # + = cash pulled out, - = cash left in the deal
    keep = (noi - ds) / 12
    ldscr = gm / (pay + (tax_full + ins) / 12) if loan else 0
    return dict(arv=arv, price=P, rehab=R, rehab_base=base, rehab_violations=S.get('viol_add', 0), buy_closing=cc, holding=hold,
                hold_tax=hold_tax, all_in=all_in, value_created=arv - all_in, rent_month=gm, gross=gross,
                vacancy=vac, collected=egi, management=mg, repairs=mn, reserve=cx, tax=tax, tax_full=tax_full, insurance=ins, water=wa,
                other=ot, costs=opex, noi=noi, loan=loan, ltv_loan=ltv_loan, dscr_capped=dscr_loan < ltv_loan,
                mortgage_year=ds, cash=cash, keep=keep, lender_dscr=ldscr, rate=rate,
                income_value=noi / (S['capr'] / 100) if S['capr'] else None)


def max_price_all_cash_back(S):
    """Highest purchase price at which the refinance returns every dollar put in."""
    F = load('facts.json')['DEF']
    y = calc(S)
    net = y['loan'] * (1 - S['rc'] / 100)
    R = y['rehab']
    h = S['hold']
    if S.get('tax_now') is not None:    # holding tax is today's bill, whatever we pay
        k = 1 + S['close'] / 100 + h * S['hm'] / 1200
        fixed = h * (R * S['hm'] / 1200 + (S['tax_now'] + S['ins']) / 12 + F['holdUtil'])
    else:
        k = 1 + S['close'] / 100 + h * S['hm'] / 1200 + h * S['tax'] / 1200
        fixed = h * (R * S['hm'] / 1200 + S['ins'] / 12 + F['holdUtil'])
    return (net - R - fixed) / k


def worth_needed(S):
    """The worth after rehab at which the refinance hands back every dollar put in.
    Returns (worth, None), or (None, biggest loan) when the lender's income test caps the loan first."""
    y = calc(S)
    w = y['all_in'] / (S['ltv'] / 100 * (1 - S['rc'] / 100))
    z = calc(dict(S, arv=w))
    if z['cash'] >= -1:
        return w, None
    return None, z['loan']


def verdict(S, y, worst):
    """One plain sentence: does the deal work as entered? Value created comes first, monthly cash second."""
    vc = y['value_created']
    if y['arv'] <= y['price']:
        return 'no', 'Does not work as entered: after the rehab the building would be worth less than the purchase price'
    if vc <= 0:
        return 'no', 'Does not work as entered: it costs more to buy and fix than the building will be worth'
    if y['keep'] < 0:
        return 'no', 'Does not work as entered: it loses money every month after the refinance'
    if vc < .15 * y['arv']:
        return 'thin', ('Thin as entered: the value created is smaller than the usual miss in the worth number, '
                        'so it could just as easily be zero')
    if worst['keep'] < 0:
        return 'ok-fragile', 'Works on paper, but loses money each month if rents, rate and worth all go wrong together'
    return 'ok', 'Works on paper'


def investor_buys(e):
    """What investors paid for the nearby buildings they then renovated and resold (the comps behind the worth)."""
    for k in ('mile', 'area'):
        d = (e or {}).get(k)
        if d and len(d['flips']) >= 3:
            b = [f['buy_price'] for f in d['flips']]
            ps = [f['buy_price'] / f['sf'] for f in d['flips'] if f.get('sf')]
            return dict(n=len(b), where='within 1 mile' if k == 'mile' else 'in the community area', median=st.median(b),
                        low=min(b), high=max(b), median_psf=st.median(ps) if ps else None)
    return None


SCEN = [('As entered', {}), ('Rents 10% lower', {'rentF': .9}), ('Rate 1 point higher', {'rateAdd': 1}),
        ('Worth 10% less', {'arvF': .9}), ('Vacancy 10%', {'vac': 10}),
        ('All three bad', {'rentF': .9, 'rateAdd': 1, 'arvF': .9})]


def defaults():
    F = load('facts.json')['DEF']
    d = dict(F['start'])
    for k in ('ca', 'arvo', 'basis', 'tier', 'units', 'sf', 'price'):
        d.pop(k, None)
    return d


def check_inputs(a, units, sf):
    """Stop on inputs that cannot be a real deal, with a plain message."""
    bad = []
    if a.price is None or a.price <= 0:
        bad.append('--price must be more than 0')
    if not 2 <= units <= 6:
        bad.append('--units must be 2 to 6 (this tool is built for 2-4 flats; 5-6 units borrow 4-unit sales)')
    if sf < 400:
        bad.append('--sf (building square feet) looks too small')
    if sf > 30000:
        bad.append('--sf (building square feet) looks too big for a 2-6 unit building')
    for k in ('rents', 'beds'):
        v = getattr(a, k, None)
        if v:
            try:
                nums = [float(x) for x in v.split(',')]
            except ValueError:
                bad.append(f'--{k} must be numbers separated by commas, e.g. ' + ('1900,1900' if k == 'rents' else '3,3,2'))
                continue
            if k == 'rents' and any(x <= 0 for x in nums):
                bad.append('--rents must all be more than 0')
            if k == 'beds' and any(not 0 <= x <= 8 for x in nums):
                bad.append('--beds must be 0 to 8 per unit')
    for k in ('ins', 'gal', 'other', 'close', 'hm', 'mgmt', 'mnt', 'capex', 'tax', 'rc', 'capr', 'tax_now'):
        v = getattr(a, k, None)
        if v is not None and v < 0:
            bad.append('--' + k.replace('_', '-') + ' cannot be negative')
    lim = dict(ltv=(1, 100, '--ltv is a percent from 1 to 100'), hold=(1, 60, '--hold is months from 1 to 60'),
               rate=(0.1, 25, '--rate is a percent from 0.1 to 25'), term=(1, 40, '--term is years from 1 to 40'),
               vac=(0, 60, '--vac is a percent from 0 to 60'), cont=(0, 100, '--cont is a percent from 0 to 100'),
               dmin=(0, 3, '--dmin is a ratio from 0 to 3'))
    for k, (lo, hi, msg) in lim.items():
        v = getattr(a, k, None)
        if v is not None and not lo <= v <= hi:
            bad.append(msg)
    for k in ('arv', 'rehab_psf', 'rehab_total'):
        v = getattr(a, k, None)
        if v is not None and v < 0:
            bad.append('--' + k.replace('_', '-') + ' cannot be negative')
    if bad:
        raise SystemExit('Check the inputs:\n  ' + '\n  '.join(bad))


def build_inputs(a, units, sf, area, arv, sub=None):
    F = load('facts.json')['DEF']
    S = defaults()
    for k in S:
        v = getattr(a, k, None)
        if v is not None:
            S[k] = v
    S['ins_auto'] = getattr(a, 'ins', None) is None
    if S['ins_auto']:    # insurance follows building size
        S['ins'] = max(F['ins_min'], F['ins_psf'] * sf)
    S['tax_now'] = getattr(a, 'tax_now', None)
    S['tax_now_src'] = 'entered' if S['tax_now'] is not None else None
    if S['tax_now'] is None and sub and sub.get('tax_now'):
        S['tax_now'], S['tax_now_src'] = sub['tax_now'], 'assessed'
    S['viol'] = price_violations(sub.get('city'), (sub.get('footprint') or {}).get('area')) if sub else None
    S['viol_add'] = S['viol']['total'] if S['viol'] and a.rehab_total is None and not getattr(a, 'no_violation_costs', False) else 0
    S['units'] = units
    S['sf'] = sf
    S['price'] = a.price
    S['arv'] = arv
    tier = a.rehab or F['start']['tier']
    S['tier'] = tier
    S['psf'] = a.rehab_psf if a.rehab_psf is not None else F['rehab'][tier]
    S['rehab_total'] = a.rehab_total
    beds = [int(x) for x in a.beds.split(',')] if a.beds else [F['beds']] * units
    if len(beds) == 1:
        beds = beds * units
    beds = (beds + [beds[-1]] * units)[:units]
    basis = a.basis or F['start']['basis']
    S['beds'] = beds
    S['basis'] = basis
    if a.rents:
        r = [float(x) for x in a.rents.split(',')]
        if len(r) == 1:
            r = r * units
        S['rents'] = (r + [r[-1]] * units)[:units]
        S['rent_source'] = 'entered by hand'
    else:
        S['rents'] = [rent_for(min(max(b, 1), 4), basis, area) for b in beds]
        S['rent_source'] = ("HUD Fair Market Rent for the Chicago metro (what a CHA voucher is built on)" if basis == 's8'
                            else 'Zillow typical rent for the area, scaled by bedroom count')
    return S


# ---------------------------------------------------------------- live county lookup

def soda(base, ds, where, select=None, order=None, limit=500):
    p = {'$where': where, '$limit': str(limit)}
    if select:
        p['$select'] = select
    if order:
        p['$order'] = order
    head = dict(UA)
    tok = os.environ.get('SOCRATA_APP_TOKEN')   # optional and free: lifts the portals' speed limit. Never required.
    if tok:
        head['X-App-Token'] = tok
    url = base + ds + '.json?' + urllib.parse.urlencode(p)
    err = None
    for wait in (0, 3, 8):     # the open-data portals drop or slow a request now and then
        time.sleep(wait)
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=60))
        except urllib.error.HTTPError as e:
            if e.code == 400:
                raise
            if e.code in (401, 403) and 'X-App-Token' in head:
                head.pop('X-App-Token')       # this portal does not accept the token: go on without it
            err = e
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            err = e
    raise err


def from_link(s):
    """Read (street address, zip) from a redfin.com or zillow.com listing link.
    redf.in short links are followed (headers only; the listing page itself is never downloaded)."""
    if 'redf.in/' in s:
        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, *a, **k):
                return None
        try:
            urllib.request.build_opener(NoRedirect).open(
                urllib.request.Request(s, headers={'User-Agent': 'Mozilla/5.0'}, method='HEAD'), timeout=20)
        except urllib.error.HTTPError as e:
            s = e.headers.get('Location') or s
    m = re.search(r'redfin\.com/[A-Z]{2}/[^/]+/([^/]+)-(\d{5})/', s)
    if not m:  # zillow.com/homedetails/4330-W-Wilcox-St-Chicago-IL-60624/123_zpid/
        m = re.search(r'zillow\.com/homedetails/(.+?)-Chicago-IL-(\d{5})', s, flags=re.I)
    if not m:
        return None
    street = m.group(1).replace('-', ' ')
    street = re.sub(r'\s+(Unit|Apt|#).*$', '', street, flags=re.I)
    return street, m.group(2)


def norm_addr(a):
    a = re.sub(r'[.,#]', ' ', a.upper())
    a = re.sub(r'\s+(CHICAGO|IL|ILLINOIS)\b.*$', '', a)
    for long, short in (('STREET', 'ST'), ('AVENUE', 'AVE'), ('BOULEVARD', 'BLVD'), ('PLACE', 'PL'), ('ROAD', 'RD'),
                        ('DRIVE', 'DR'), ('COURT', 'CT'), ('PARKWAY', 'PKWY'), ('TERRACE', 'TER'), ('LANE', 'LN'),
                        ('WEST', 'W'), ('EAST', 'E'), ('NORTH', 'N'), ('SOUTH', 'S')):
        a = re.sub(r'\b%s\b' % long, short, a)
    return re.sub(r'\s+', ' ', a).strip()


def lookup(address=None, zipc=None, pin=None):
    """Live facts for one building from Cook County and City of Chicago open data."""
    addr = None
    notes = []
    if not pin:
        a = norm_addr(address).replace("'", '')
        w = f"upper(cmpaddabrv) like '{a}%' AND post_comm='CHICAGO'"
        if zipc:
            w += f" AND post_code='{zipc}'"
        hits = soda(COOK, '78yw-iddh', w, select='pin,cmpaddabrv,post_code')
        if not hits:  # try without the street suffix (BLVD vs BL etc.)
            short = ' '.join(a.split()[:-1])
            if len(short.split()) >= 3:
                w2 = f"upper(cmpaddabrv) like '{short}%' AND post_comm='CHICAGO'" + (f" AND post_code='{zipc}'" if zipc else '')
                hits = soda(COOK, '78yw-iddh', w2, select='pin,cmpaddabrv,post_code')
        pins = sorted({h['pin'] for h in hits})
        if not pins:
            raise SystemExit(f'No City of Chicago address match for "{a}". This tool covers the City of Chicago only. '
                             'Check the spelling, or try the 14-digit PIN with --pin (find it at cookcountyassessoril.gov), '
                             'or use the run command with --zip.')
        pin = pins[0]
        addr = hits[0]['cmpaddabrv']
        zipc = zipc or hits[0].get('post_code')
        if len(pins) > 1:
            notes.append(f'Several parcels at that address ({", ".join(pins)}); used {pin}.')
    pin = re.sub(r'\D', '', pin)
    if len(pin) != 14:
        raise SystemExit(f'A Cook County PIN has 14 digits; got {len(pin)} ("{pin}"). Check it at cookcountyassessoril.gov.')
    with ThreadPoolExecutor(4) as ex:
        j = [ex.submit(soda, COOK, 'x54s-btds', f"pin='{pin}'", None, 'year DESC', 1),
             ex.submit(soda, COOK, 'pabr-t5kh', f"pin='{pin}'",
                       'pin,class,zip_code,chicago_community_area_name,cook_municipality_name,lat,lon,year', 'year DESC', 1),
             ex.submit(soda, COOK, 'uzyt-m557', f"pin='{pin}'", None, 'year DESC', 3),
             ex.submit(soda, COOK, 'wvhk-k5uv', f"pin='{pin}'", 'sale_date,sale_price,deed_type,mydec_deed_type,class',
                       'sale_date DESC', 10)]
        ch, un, av, hist = [x.result() for x in j]
    c = ch[0] if ch else {}
    u = un[0] if un else {}
    if not addr:
        try:
            h = soda(COOK, '78yw-iddh', f"pin='{pin}'", select='cmpaddabrv,post_code', limit=1)
            addr = h[0]['cmpaddabrv'] if h else None
        except Exception:
            pass
    units = UNITWORD.get(c.get('char_apts'))
    if not c and not u:
        raise SystemExit(f'Cook County has no parcel with PIN {pin}. Check the number at cookcountyassessoril.gov.')
    if u and (u.get('cook_municipality_name') or 'CITY OF CHICAGO').upper() != 'CITY OF CHICAGO':
        notes.append(f"This parcel is in {title(u.get('cook_municipality_name'))}, not the City of Chicago. The sales data, "
                     'the tax rate and the city records in this tool cover Chicago only.')
    if not c:
        notes.append('The Assessor has no residential-characteristics record for this parcel (class '
                     f"{u.get('class', '?')}): it may not be a 2-6 unit residential building. Enter units and sq ft by hand.")
    elif not units:
        notes.append(f"The Assessor lists apartments as \"{c.get('char_apts')}\": check the unit count by hand.")
    fnum = lambda x: float(x) if x not in (None, '') else None
    assessed = av_year = av_stage = None
    for r in av:
        for k, stage in (('board_tot', 'after appeals'), ('certified_tot', 'certified'), ('mailed_tot', 'first notice')):
            if r.get(k):
                assessed, av_year, av_stage = float(r[k]), r['year'][:4], stage
                break
        if assessed:
            break
    D = load('facts.json')['DEF']
    tax_now = round(assessed * D['eq'] * D['taxrate'] / 100) if assessed else None
    out = dict(pin=pin, address=title(addr) if addr else None, zip=u.get('zip_code') or zipc,
               community_area=title(u.get('chicago_community_area_name')), units=units,
               bldg_sf=fnum(c.get('char_bldg_sf')), land_sf=fnum(c.get('char_land_sf')),
               beds_total=fnum(c.get('char_beds')), full_baths=fnum(c.get('char_fbath')),
               half_baths=fnum(c.get('char_hbath')),
               year_built=int(float(c['char_yrblt'])) if c.get('char_yrblt') else None,
               exterior=c.get('char_ext_wall'), basement=c.get('char_bsmt'), basement_finish=c.get('char_bsmt_fin'),
               attic=c.get('char_attic_type'), heat=c.get('char_heat'), garage=c.get('char_gar1_size'),
               stories_county=STORYWORD.get(c.get('char_type_resd')), stories_county_text=c.get('char_type_resd'),
               county_record_year=c.get('year', '')[:4] or None,
               assessor_class=u.get('class') or c.get('class'),
               lat=fnum(u.get('lat')), lon=fnum(u.get('lon')),
               assessed_value=assessed, assessed_year=av_year, assessed_stage=av_stage,
               assessor_market_value=assessed * 10 if assessed else None, tax_now=tax_now,
               sale_history=[dict(date=h['sale_date'][:10], price=float(h['sale_price']),
                                  deed=h.get('mydec_deed_type') or h.get('deed_type')) for h in hist],
               notes=notes)
    has_pt = out['lat'] is not None
    with ThreadPoolExecutor(3) as ex:      # city records, zoning and footprint at the same time
        jc = ex.submit(city_records, addr) if addr else None
        jz = ex.submit(zoning, out['lat'], out['lon']) if has_pt else None
        jf = ex.submit(footprint, out['lat'], out['lon'], addr) if has_pt else None
        out['city'] = jc.result() if jc else {}
        out['zoning'] = jz.result() if jz else None
        out['footprint'] = jf.result() if jf else {}
    out['size'] = size_evidence(out)
    out['links'] = {
        'Assessor record': f'https://www.cookcountyassessoril.gov/pin/{pin}',
        'Unpaid taxes (Treasurer, search this PIN)': 'https://www.cookcountytreasurer.com/setsearchparameters.aspx',
        'Deeds and liens (Clerk recordings, search this PIN)': 'https://crs.cookcountyclerkil.gov/Search',
        'Building permits and inspections': 'https://webapps1.chicago.gov/buildingrecords/',
    }
    return out


def city_records(addr):
    """Building-code violations and permits from the City of Chicago, by street address."""
    out = {}
    m = re.match(r'(\d+)\s+([NSEW])\s+(.+?)\s+(\w+)$', addr.upper())
    if not m:
        return out
    num, d, name, suf = m.groups()
    name = name.replace("'", "''")
    ex = ThreadPoolExecutor(2)
    jv = ex.submit(soda, CHI, '22u3-xenr', f"address like '{num} {d} {name}%'",
                   'violation_date,violation_status,violation_code,violation_description,violation_inspector_comments,'
                   'inspection_category,violation_status_date', 'violation_date DESC', 500)
    jp = ex.submit(soda, CHI, 'ydr8-5enu', f"street_number='{num}' AND street_direction='{d}' AND upper(street_name) like '{name}%'",
                   'issue_date,permit_type,reported_cost,work_description,permit_', 'issue_date DESC', 100)
    ex.shutdown(wait=False)
    try:
        v = jv.result()
        rows = [dict(date=(x.get('violation_date') or '')[:10], status=(x.get('violation_status') or '').upper(),
                     code=x.get('violation_code') or '', what=(x.get('violation_description') or '').strip(),
                     note=' '.join((x.get('violation_inspector_comments') or '').split())[:300]) for x in v]
        open_v = [x for x in rows if x['status'] == 'OPEN']
        out['violations_total'] = len(rows)
        out['violations_open'] = len(open_v)
        out['violations_open_list'] = open_v
        out['violations_latest'] = [dict(date=x['date'], status=x['status'], what=x['what'][:80]) for x in rows[:5]]
    except Exception as e:
        out['violations_error'] = str(e)[:120]
    try:
        p = jp.result()
        out['permits_total'] = len(p)
        out['permits'] = [dict(date=(x.get('issue_date') or '')[:10], type=x.get('permit_type'), number=x.get('permit_'),
                               cost=float(x['reported_cost']) if x.get('reported_cost') not in (None, '') else None,
                               what=' '.join((x.get('work_description') or '').split())) for x in p]
        out['permits_latest'] = [dict(date=x['date'], type=x['type'], cost=x['cost'], what=x['what'][:100])
                                 for x in out['permits'][:5]]
    except Exception as e:
        out['permits_error'] = str(e)[:120]
    return out


def zoning(lat, lon):
    """The zoning district at the parcel's map point (City of Chicago zoning map)."""
    try:
        r = soda(CHI, 'dj47-wfun', f"intersects(the_geom,'POINT ({lon} {lat})')", select='zone_class', limit=1)
        return r[0]['zone_class'] if r else None
    except Exception:
        return None


def zoning_note(z):
    """What the district means for the unit count, in one line (Chicago Zoning Ordinance 17-2-0100)."""
    z = (z or '').upper()
    if z.startswith(('RS-1', 'RS-2')):
        return 'a detached-house district: more than one unit is legal only if it was legally there before the zoning'
    if z.startswith('RS-3'):
        return 'houses and two-flats: a third unit is legal only if it was legally there before the zoning'
    if z.startswith('RT'):
        return 'two-flats, townhouses and small multi-unit buildings; the lot size sets how many units'
    if z.startswith('RM'):
        return 'multi-unit residential; the lot size sets how many units'
    return 'not a plain residential district: ask the Zoning department what is allowed' if z else ''


def parse_permit_text(text):
    """Stories, units and basement as a permit's work description states them. Returns {} if it says nothing.
    Skips numbers that describe a porch, stair, deck, garage or addition rather than the building."""
    t = (text or '').upper()
    out = {}
    for m in re.finditer(r'(?<![\d.])\(?(\d|ONE|TWO|THREE|FOUR)\)?[\s-]*(?:&|AND)?[\s-]*(?:1/2|HALF)?[\s-]*STOR(?:Y|IES)\b', t):
        tail = t[m.end():m.end() + 34]
        part = re.search(r'PORCH|STAIR|DECK|ADDITION|GARAGE|COACH|BALCON', tail)
        if part and not re.search(r'BUILDING|BLDG|RESIDEN|DWELLING|FLAT|UNIT|HOUSE|HOME', tail[:part.start()]):
            continue
        n = m.group(1)
        out['stories'] = int(n) if n.isdigit() else NUMWORD[n]
        out['stories_quote'] = t[max(0, m.start() - 30):m.end() + 30].strip()
        break
    m = re.search(r'(?<![\d.,$])\(?(\d{1,2}|TWO|THREE|FOUR|FIVE|SIX)\)?[\s-]*(?:DWELLING[\s-]*UNITS?|D\.?U\.?S?\b|UNITS?\b|FLATS?\b|APARTMENTS?\b)'
                  r'(?!\(S\))', t)
    if m and 'RESIDENTIAL UNIT' not in t[max(0, m.start() - 4):m.end() + 4]:
        n = m.group(1)
        n = int(n) if n.isdigit() else NUMWORD[n]
        if 1 <= n <= 12:
            out['units'] = n
            out['units_quote'] = t[max(0, m.start() - 30):m.end() + 30].strip()
    if re.search(r'\bBASEMENT\b|\bBSMT\b', t):
        out['basement'] = True
    return out


def _in_ring(x, y, ring):
    c = False
    n = len(ring)
    for i in range(n):
        x1, y1 = ring[i][0], ring[i][1]
        x2, y2 = ring[(i + 1) % n][0], ring[(i + 1) % n][1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def footprint(lat, lon, addr=None):
    """The city's building footprint for this address: the outline of the roof traced from aerial photos,
    in square feet. Matched by street number first, then by which outline contains the parcel's map point."""
    try:
        rows = soda(CHI, 'syp8-uezg', f'within_circle(the_geom,{lat},{lon},40)',
                    select='bldg_id,f_add1,t_add1,pre_dir1,st_name1,stories,no_of_unit,year_built,bldg_sq_fo,shape_area,the_geom', limit=60)
    except Exception as e:
        return {'error': str(e)[:120]}
    rows = [r for r in rows if r.get('shape_area')]
    pick = how = None
    m = re.match(r'(\d+)\s+([NSEW])\s+(.+?)\s+\w+$', (addr or '').upper())
    if m:
        num, name = int(m.group(1)), m.group(3)

        def at(r):
            try:
                return (r.get('st_name1') or '').upper() == name and int(float(r.get('f_add1') or 0)) <= num <= int(float(r.get('t_add1') or 0))
            except ValueError:
                return False
        c = [r for r in rows if at(r)]
        if c:
            pick, how = max(c, key=lambda r: float(r['shape_area'])), 'street number'
    if not pick:
        c = [r for r in rows if r.get('the_geom') and any(_in_ring(lon, lat, poly[0]) for poly in r['the_geom'].get('coordinates', []))]
        if c:
            pick, how = max(c, key=lambda r: float(r['shape_area'])), 'map point'
    if not pick:
        return {'error': 'no city footprint found at this address'}
    n = lambda k: float(pick[k]) if pick.get(k) not in (None, '') else 0
    return dict(area=round(n('shape_area')), matched_by=how, bldg_id=pick.get('bldg_id'), stories_city=n('stories') or None,
                units_city=int(n('no_of_unit')) or None, sf_city=round(n('bldg_sq_fo')) or None, year_built_city=int(n('year_built')) or None)


def size_evidence(sub):
    """Every public clue to how big the building is, side by side, with a flag when they disagree.
    The county's figure is living area above ground as the Assessor measured it. The footprint is the
    roof outline. On the Chicago 2-4 flats in the sales file, county living area runs about
    `fp_ratio` of footprint x stories (walls, stairwells and porches are the difference)."""
    ratio = load('facts.json')['DEF'].get('fp_ratio') or {}
    mid, lo, hi = ratio.get('med', .9), ratio.get('p10', .7), ratio.get('p90', 1.3)
    fp = (sub.get('footprint') or {}).get('area')
    rows, flags = [], []
    if sub.get('bldg_sf'):
        rows.append(dict(source='Cook County Assessor record', sf=sub['bldg_sf'], stories=sub.get('stories_county'),
                         tag='Verified', note='living area above ground, recorded as "%s"' % (sub.get('stories_county_text') or '?')))
    st_permit = units_permit = None
    for pm in (sub.get('city') or {}).get('permits', []):
        got = parse_permit_text(pm['what'])
        if got.get('stories') and not st_permit:
            st_permit = dict(stories=got['stories'], date=pm['date'], quote=got['stories_quote'], basement=got.get('basement'))
        if got.get('units') and not units_permit and 'EXPRESS' not in (pm.get('type') or '').upper():
            units_permit = dict(units=got['units'], date=pm['date'], quote=got['units_quote'])
    stories_seen = {}
    if sub.get('stories_county'):
        stories_seen['county record'] = sub['stories_county']
    if st_permit:
        stories_seen[f"city permit {st_permit['date']}"] = st_permit['stories']
    if (sub.get('footprint') or {}).get('stories_city'):
        stories_seen['city footprint file'] = sub['footprint']['stories_city']
    if fp:
        for src, n in stories_seen.items():
            rows.append(dict(source=f'City footprint {fp:,.0f} sq ft x {n:g} stories ({src})', sf=round(fp * n * mid, -1), stories=n,
                             gross=round(fp * n), tag='Estimate',
                             note=f'roof outline x stories x {mid:.2f} (the usual share that is living area)'))
    if (sub.get('footprint') or {}).get('sf_city'):
        rows.append(dict(source='City footprint file, building sq ft field', sf=sub['footprint']['sf_city'], tag='Verified',
                         note='an older city figure, often copied from the county'))
    vals = sorted({v for v in stories_seen.values()})
    if len(vals) > 1:
        flags.append('Sources disagree on the number of stories: ' + ', '.join(f'{k} says {v:g}' for k, v in stories_seen.items())
                     + '. Count the floors in the listing photos or on Street View before trusting any size.')
    if fp and sub.get('bldg_sf') and sub.get('stories_county'):
        r = sub['bldg_sf'] / (fp * sub['stories_county'])
        if not lo <= r <= hi:
            flags.append(f"The county's {sub['bldg_sf']:,.0f} sq ft is {r:.2f} of footprint x county stories; 8 in 10 buildings "
                         f'fall between {lo:.2f} and {hi:.2f}. The county size or story count is probably off.')
    sfs = [r['sf'] for r in rows if r.get('sf')]
    spread = max(sfs) / min(sfs) if len(sfs) > 1 and min(sfs) > 0 else 1
    if spread > 1.25:
        flags.append(f'Size estimates run from {min(sfs):,.0f} to {max(sfs):,.0f} sq ft ({(spread - 1) * 100:.0f}% apart). '
                     'Rehab cost and worth both move with size: run the check at both.')
    return dict(rows=rows, flags=flags, footprint=fp, stories=stories_seen, permit_stories=st_permit, permit_units=units_permit,
                low=min(sfs) if sfs else None, high=max(sfs) if sfs else None)


# ---------------------------------------------------------------- open violations as rehab line items

VCAT = [  # (category, what the violation text must contain, what a permit must contain to count as covering it)
    ('admin', r'ARRANGE|PLANS & PERMITS|PERMIT REQ|OBTN PERMIT|WORK NOT ALLOWED|STOP WORK|^POST |NO ENTRY|REGISTER|LICENSED|SUBMIT|CITE CODE|SEE INSPECTOR|^OPEN|^PROVIDE$|^REMOVE$|^REPAIR OR REPLACE$', None),
    ('porch_rebuild', r'REPLACE.*PORCH', r'PORCH'),
    ('porch_repair', r'PORCH|BALCONY', r'PORCH|BALCON'),
    ('stairs', r'EXTERIOR STAIR', r'STAIR'),
    ('chimney', r'CHIMNEY', r'CHIMNEY'),
    ('parapet', r'PARAPET|COPING', r'PARAPET|COPING'),
    ('foundation', r'FOUNDATION', r'FOUNDATION|RETAINING'),
    ('masonry', r'EXTERIOR WALL|LINTEL|WINDOW SILL|CORNICE|MASONRY|TUCK', r'MASONRY|TUCK|LINTEL'),
    ('roof', r'\bROOF', r'ROOF'),
    ('gutters', r'GUTTER|DOWNSPOUT|EAVES', r'GUTTER|DOWNSPOUT'),
    ('garage', r'GARAGE|SHED', r'GARAGE'),
    ('fence', r'FENCE', r'FENCE'),
    ('windows', r'WINDOW', r'WINDOW'),
    ('doors', r'DOOR', r'DOOR'),
    ('heating', r'\bHEAT', r'BOILER|FURNACE|HEAT'),
    ('interior', r'INTERIOR|INT WALL|CEILING|PLASTER|PAINT|FLOOR|CARPET', None),
    ('housekeeping', r'SMOKE|CARB MONOX|DETECT|SCREEN|WEEDS|DEBRIS|RODENT|MICE|RATS|ROACH|NUISANCE|CLEAN|EXTNGSHR|ILLUMINAT|EXIT|OBSTRUCTION|GARBAGE|ADDRESS', None),
]
VNAME = dict(porch_rebuild='Rebuild the porch', porch_repair='Repair the porch', stairs='Rebuild the exterior stairs',
             chimney='Rebuild or tuckpoint the chimney', parapet='Rebuild the parapet', foundation='Foundation or retaining wall',
             masonry='Tuckpointing and masonry repair', roof='Replace the roof', gutters='Gutters and downspouts',
             garage='Rebuild the garage', fence='Replace the fence', windows='Replace windows', doors='Exterior doors',
             heating='Furnace or boiler', interior='Interior walls, ceilings, paint, floors',
             housekeeping='Detectors, screens, clean-up, pests', electric_repair='Electrical repairs', plumbing='Plumbing repairs',
             admin='Paperwork or access (no repair cost by itself)', other='Not priced: read the violation')


def violation_category(v):
    code, what = (v.get('code') or '').upper(), (v.get('what') or '').upper()
    if code.startswith('EL'):
        return 'electric_repair'
    if code.startswith('PL'):
        return 'plumbing'
    for cat, pat, _ in VCAT:
        if re.search(pat, what):
            return cat
    return 'other'


def price_violations(city, fp_area=None):
    """Turn the open violations into rehab line items. Price order: (1) the reported cost on a permit pulled
    at this address after the violation for that work, (2) the middle reported cost of recent city permits
    for the same kind of job, (3) a labeled allowance where no permit price exists."""
    F = load('facts.json')['DEF']
    RC = load('repair_costs.json')
    cats = {}
    for v in (city or {}).get('violations_open_list', []):
        cats.setdefault(violation_category(v), []).append(v)
    permits = [dict(p, used=False) for p in (city or {}).get('permits', []) if p.get('cost')]
    items = []
    pmatch = dict((c, pm) for c, _, pm in VCAT)
    pmatch.update(electric_repair=r'ELECTRIC', plumbing=r'PLUMB')
    for cat, vs in cats.items():
        first = min(v['date'] for v in vs)
        it = dict(category=cat, name=VNAME.get(cat, cat), violations=[f"{v['date']} {v['what']}" for v in vs],
                  notes=[v['note'] for v in vs if v.get('note')])
        hit = None
        if pmatch.get(cat):
            for p in permits:   # newest first
                if p['date'] >= first and re.search(pmatch[cat], p['what'].upper()):
                    hit = p
                    break
        if cat == 'admin':
            it.update(cost=0, tag='Verified', basis='no repair cost by itself; it means an inspection, a permit or access is outstanding')
        elif hit:
            shared = hit['used']
            hit['used'] = True
            it.update(cost=0 if shared else hit['cost'], tag='Verified',
                      basis=(f"city permit {hit.get('number') or ''} issued {hit['date']} for this work, reported cost {usd(hit['cost'])}"
                             + (' (counted once, on the line above)' if shared else '')
                             + '. The violation is still open in city records, so the work is unfinished or was never re-inspected'))
        elif cat == 'roof' and fp_area and RC.get('roof_psf'):
            r = RC['roof_psf']
            it.update(cost=round(fp_area * r['med'], -2), tag='Estimate', low=round(fp_area * r['p25'], -2), high=round(fp_area * r['p75'], -2),
                      basis=f"{fp_area:,.0f} sq ft footprint x ${r['med']:.2f} a sq ft, the middle of {r['n']:,} city roof permits {RC['window']}")
        elif cat in RC.get('jobs', {}):
            r = RC['jobs'][cat]
            it.update(cost=r['med'], tag='Estimate', low=r['p25'], high=r['p75'],
                      basis=f"middle reported cost of {r['n']:,} city permits for this job {RC['window']} (middle half {usd(r['p25'])} to {usd(r['p75'])})")
        elif cat in F['allow']:
            it.update(cost=F['allow'][cat], tag='Estimate', basis='allowance: no public price for this work, replace with a bid')
        else:
            it.update(cost=0, tag='Unverified', basis='not priced: read the violation and get a bid')
        items.append(it)
    items.sort(key=lambda x: -x['cost'])
    return dict(items=items, total=sum(i['cost'] for i in items), n_open=sum(len(v) for v in cats.values()))


# ---------------------------------------------------------------- output

DEEDS = {'Special Warranty Deed': 'special warranty deed', 'Judicial Sale': 'foreclosure auction', "Sheriff's Deed": 'sheriff sale',
         'Tax Deed': 'tax deed', 'Warranty Deed': 'regular sale', 'Warranty': 'regular sale', 'Trustee Deed': 'trust sale',
         'Trustee': 'trust sale', "Administrator's Deed": 'estate sale', 'Executor Deed': 'estate sale',
         'Quit Claim Deed': 'quit claim', 'Deed in lieu of Foreclosure': 'deed in lieu of foreclosure'}


def deed_word(d):
    return DEEDS.get(d, str(d or 'other').lower())


def place(pin):
    a = load('comps.json')['addr'].get(pin)
    return title(a) if a else 'PIN ' + pin


def usd(n):
    return ('-' if n < 0 else '') + '${:,.0f}'.format(abs(n))


def comp_lines(e, lat=None, lon=None, k=6, sub_sf=None, sub_yb=None):
    d = e.get('mile') or e.get('area')
    lines = []
    if not d:
        return lines
    this_year = dt.date.today().year
    key = (lambda r: miles(lat, lon, r['lat'], r['lon'])) if lat is not None else (lambda r: r['date'])

    def extra(r):
        x = ''
        if r.get('sf'):
            x += f", {r['sf']:,.0f} sq ft"
        if r.get('yb'):
            x += f", built {r['yb']}"
            if r['yb'] >= this_year - 30 and (not sub_yb or sub_yb < this_year - 30):
                x += ' (NEWER BUILDING: not a rehab of an old one, weigh it less)'
        if sub_sf and r.get('sf') and not .67 <= r['sf'] / sub_sf <= 1.5:
            x += f" (SIZE: {r['sf'] / sub_sf:.1f}x this building)"
        return x
    fl = sorted(d['flips'], key=key, reverse=lat is None)[:k]
    if fl:
        lines.append('Renovated and resold nearby (same unit count):')
        for f in fl:
            dist = f" ({miles(lat, lon, f['lat'], f['lon']):.2f} mi)" if lat is not None else ''
            psf = f" = {usd(f['buy_price'] / f['sf'])}/sq ft" if f.get('sf') else ''
            lines.append(f"  - {place(f['pin'])}{dist}: bought {f['buy_date'][:7]} for {usd(f['buy_price'])}{psf}"
                         f" ({deed_word(f['buy_deed'])}), resold {f['date'][:7]} for {usd(f['price'])}" + extra(f))
    top = pct([r['price'] for r in d['sales']], .75) if d['sales'] else None
    if top:
        hi = sorted([r for r in d['sales'] if r['price'] >= top], key=key, reverse=lat is None)[:k]
        lines.append(f'Top-quarter sales nearby ({usd(top)} and up; most likely renovated):')
        for r in hi:
            dist = f" ({miles(lat, lon, r['lat'], r['lon']):.2f} mi)" if lat is not None else ''
            lines.append(f"  - {place(r['pin'])}{dist}: sold {r['date'][:7]} for {usd(r['price'])}" + extra(r))
    return lines


def accuracy_text(e):
    """The tested accuracy line. Uses the held-out test when the sales file has one."""
    bt = load('comps.json')['meta'].get('backtest', {})
    h = bt.get('holdout')
    if h and h.get('after'):
        a = h['after']
        return (f"Accuracy, tested on {a['n']} real flips resold after {h['cut']} using only sales recorded before each one: "
                f"typical miss {a['med_abs']}%, {a['in15']}% landed within 15%, {a['in25']}% within 25%. "
                f"It runs about {abs(h['bands'][-1]['bias']):.0f}% low on the most expensive quarter of resales and "
                f"about {abs(h['bands'][0]['bias']):.0f}% high on the cheapest. A starting point, not an appraisal.")
    b = bt.get((e or {}).get('method') or 'area', {})
    if b:
        return (f"Accuracy of this method, tested on {b['n']} real Chicago flips: typical miss {b['med_abs']}%, "
                f"{b['in15']}% landed within 15%, {b['in25']}% within 25%. Treat it as a starting point and check the closest sales.")
    return ''


def report(S, e, sub=None):
    F = load('facts.json')['DEF']
    C = load('comps.json')
    y = calc(S)
    worst = calc(S, SCEN[-1][1])
    L = []
    w = L.append
    V = lambda src: f'Verified ({src})'
    E = lambda why='': 'Estimate' + (f' ({why})' if why else '')
    U = lambda why='': 'Unverified' + (f' ({why})' if why else '')
    name = (sub or {}).get('address') or S.get('label') or 'Building'
    area = (sub or {}).get('community_area') or S.get('area') or ''
    arv_tag = U('worth entered by hand') if S.get('arv_manual') else E('county sales, method below')
    w(f"# Deal check: {name}" + (f", {area}" if area else ''))
    w('')
    kind, line = verdict(S, y, worst)
    vc = y['value_created']
    w(f"**Check result: {line}.** Worth after rehab about {usd(y['arv'])}, all in {usd(y['all_in'])}: the work "
      + (f"creates {usd(vc)} of value ({vc / y['arv'] * 100:.0f}% of worth)" if vc > 0 else f"destroys {usd(-vc)} of value")
      + f". Kept each month after the mortgage: {usd(y['keep'])}, with "
      + (f"{usd(y['cash'])} coming back out at the refinance." if y['cash'] >= 0 else f"{usd(-y['cash'])} of cash left in the deal."))
    if y['keep'] > 0 and vc < .15 * y['arv'] and y['cash'] < 0:
        w('')
        w(f"The monthly number looks fine only because {usd(-y['cash'])} of cash stays in the building. That cash is the price of the "
          f"monthly income: it earns {y['keep'] * 12 / -y['cash'] * 100:.1f}% a year and cannot be pulled out to do the next deal.")
    for n in S.get('warnings', []):
        w('')
        w(f'**WARNING: {n}**')
    w('')
    w('| What decides it | Number | Basis |')
    w('|---|---:|---|')
    w(f"| Value created (worth after rehab − all in) | {usd(vc)} | {E('worth − all in')} |")
    wn, cap = worth_needed(S)
    if wn:
        gap = (wn / y['arv'] - 1) * 100
        w(f"| Worth needed to get all cash back at the refinance | {usd(wn)} ({abs(gap):.0f}% {'above' if gap > 0 else 'below'} the estimate) | {E()} |")
    else:
        w(f"| Worth needed to get all cash back at the refinance | none: the lender's income test caps the loan near {usd(cap)} at these rents | {E()} |")
    ib = investor_buys(e) if e else None
    if ib:
        psf = f", {usd(ib['median_psf'])}/sq ft" if ib.get('median_psf') else ''
        mine = f" ({usd(y['price'] / S['sf'])}/sq ft)" if S.get('sf') else ''
        w(f"| This price vs what investors paid for the comps | {usd(y['price'])}{mine} vs {usd(ib['median'])}{psf}: the middle purchase price "
          f"of the {ib['n']} renovated flips {ib['where']} (they paid {usd(ib['low'])} to {usd(ib['high'])}). "
          f"This price is {y['price'] / ib['median']:.1f}x theirs | {V('county sales')} |")
    else:
        w(f"| This price vs what investors paid for the comps | fewer than 3 renovated flips nearby, no comparison | {U('too few flips')} |")
    w(f"| Worth after rehab | {usd(y['arv'])} (likely {usd(round(y['arv'] * .85, -3))} to {usd(round(y['arv'] * 1.15, -3))}) | {arv_tag} |")
    w(f"| Kept each month after the mortgage | {usd(y['keep'])} | {E()} |")
    w(f"| {'Cash back out at the refinance' if y['cash'] >= 0 else 'Cash left in the deal after the refinance'} | {usd(abs(y['cash']))} | {E()} |")
    w('')
    w('Basis: **Verified** = read from a public record (named). **Estimate** = the tool\'s arithmetic on records, or a sourced default. '
      '**Unverified** = typed in, or not in any public record: check it before relying on it.')
    w('')
    w('## How the worth number was built')
    if S.get('arv_manual'):
        w(f"Worth after rehab was entered by hand ({usd(S['arv'])}). " + (f"The county sales method gives {usd(e['arv'])}." if e and e.get('arv') else ''))
    else:
        w(basis_text(e) + '.')
    acc = accuracy_text(e)
    if acc:
        w('')
        w(acc)
    if y.get('income_value'):
        iv = y['income_value']
        say = ('agrees with the comps' if .85 * y['arv'] <= iv <= 1.15 * y['arv'] else
               'rent supports less than the comps: a buyer who only cares about rent would pay less' if iv < y['arv'] else
               'rent supports more than the comps')
        w('')
        w(f"Income cross-check: yearly income after costs {usd(y['noi'])} at a {S['capr']:g}% cap rate = {usd(iv)} ({say}). {E()}")
    w('')
    w('## The building')
    if sub:
        rec = f"Cook County Assessor, {sub.get('county_record_year') or 'latest'} record"
        w(f"- {sub.get('address')}, {sub.get('zip')} · {sub.get('community_area')} · PIN {sub.get('pin')} · {V('county address file')}")
        w(f"- County record: {sub.get('units') or '?'} units, {sub.get('bldg_sf') or 0:,.0f} sq ft, "
          f"{sub.get('stories_county_text') or '? stories'}, built {sub.get('year_built') or '?'}, "
          f"{sub.get('exterior') or '?'} exterior, {int(sub['beds_total']) if sub.get('beds_total') else '?'} bedrooms total, "
          f"basement: {sub.get('basement') or '?'}" + (f" ({sub['basement_finish']})" if sub.get('basement_finish') else '') + f" · {V(rec)}")
        if sub.get('zoning'):
            w(f"- Zoning: {sub['zoning']} ({zoning_note(sub['zoning'])}) · {V('City of Chicago zoning map')}. "
              f"The legal unit count for THIS building is on its zoning certificate: {U('not in open data')}")
        if S['units'] != sub.get('units') and sub.get('units'):
            w(f"- Units used in this check: {S['units']} · {U('entered; the county records ' + str(sub['units']))}")
        if sub.get('assessor_market_value'):
            w(f"- Assessor's market value ({sub['assessed_year']}, {sub.get('assessed_stage')}): {usd(sub['assessor_market_value'])} "
              f"(assessed value {usd(sub['assessed_value'])}) · {V('Cook County Assessor')}")
        for h in sub.get('sale_history', [])[:5]:
            w(f"- Sold {h['date']} for {usd(h['price'])} ({deed_word(h['deed'])}) · {V('county sales')}")
        if not sub.get('sale_history'):
            w(f"- No recorded sale in the county sales file · {V('county sales')}")
        c = sub.get('city') or {}
        if 'violations_total' in c:
            w(f"- City building violations on record: {c['violations_total']} ({c['violations_open']} open) · {V('City of Chicago')}")
        elif c.get('violations_error'):
            w(f"- City violations: lookup failed ({c['violations_error']}) · {U('not checked')}")
        if 'permits_total' in c:
            w(f"- City permits on record: {c['permits_total']} · {V('City of Chicago')}")
            for p in c.get('permits', [])[:4]:
                w(f"    - {p['date']} {p['type']}" + (f", reported cost {usd(p['cost'])}" if p.get('cost') else '') + f": {p['what'][:230]}")
        elif c.get('permits_error'):
            w(f"- City permits: lookup failed ({c['permits_error']}) · {U('not checked')}")
        for n in sub.get('notes', []):
            w(f'- NOTE: {n}')
        sz = sub.get('size') or {}
        if sz.get('rows'):
            w('')
            w('## How big is it? Every source')
            w('| Source | Living area | Basis |')
            w('|---|---:|---|')
            for r in sz['rows']:
                w(f"| {r['source']} | {r['sf']:,.0f} sq ft | {r['tag']}: {r['note']} |")
            w(f"| **Used in this check** | **{S['sf']:,.0f} sq ft** | {S['sf_tag']} |")
            if sz.get('permit_stories'):
                ps = sz['permit_stories']
                w('')
                w(f"Permit text ({ps['date']}): \"...{ps['quote']}...\"")
            if sz.get('permit_units'):
                pu = sz['permit_units']
                w(f"Permit text on units ({pu['date']}): \"...{pu['quote']}...\"")
            for fl in sz.get('flags', []):
                w('')
                w(f'**SIZE FLAG: {fl}**')
            alt = S.get('size_cases') or []
            if alt:
                w('')
                w('| If the living area is | Worth after rehab | Rehab at this level | Value created | Kept / month |')
                w('|---:|---:|---:|---:|---:|')
                for a in alt:
                    if a['sf'] == round(S['sf']):
                        a = dict(a, sf=a['sf'])
                    w(f"| {a['sf']:,.0f} sq ft{' (used)' if a['sf'] == round(S['sf']) else ''} | {usd(a['arv'])} | {usd(a['rehab'])} | {usd(a['value_created'])} | {usd(a['keep'])} |")
        elif (sub.get('footprint') or {}).get('error'):
            w(f"- City footprint: {sub['footprint']['error']} · {U('size rests on the county record alone')}")
        vi = S.get('viol')
        if vi and vi['items']:
            w('')
            w(f"## Open violations, priced ({vi['n_open']} open)")
            w('| Work | Cost | Basis |')
            w('|---|---:|---|')
            for it in vi['items']:
                rng = f" (likely {usd(it['low'])} to {usd(it['high'])})" if it.get('low') else ''
                w(f"| {it['name']}: {'; '.join(it['violations'])[:160]} | {usd(it['cost'])}{rng} | {it['tag']}: {it['basis']} |")
            w(f"| **Total** | **{usd(vi['total'])}** | "
              + ('added to the rehab below' if S.get('viol_add') else 'NOT added: a total rehab budget was entered, so make sure it covers these') + ' |')
            for it in vi['items']:
                for n in it['notes'][:2]:
                    w(f"- Inspector, {it['name'].lower()}: {n}")
            w('')
            w('Permit costs are what owners reported to the city, which tends to run low. Treat these as floors until a contractor bids.')
    else:
        w(f"- {S['units']} units, {S['sf']:,.0f} sq ft, {area} · {U('entered, no county lookup')}")
        for n in S.get('notes', []):
            w(f'- NOTE: {n}')
    w('')
    w('## Money in')
    w('| | | Basis |')
    w('|---|---:|---|')
    w(f"| Purchase price | {usd(y['price'])} | {U('entered: the asking or offer price')} |")
    w(f"| Buy closing costs ({S['close']:g}%) | {usd(y['buy_closing'])} | {E('sourced default') if not S.get('set', {}).get('close') else U('entered')} |")
    if S.get('rehab_total') is not None:
        w(f"| Rehab (entered) | {usd(y['rehab'])} | {U('a budget, not a bid')} |")
    else:
        w(f"| Rehab ({S['tier']}: ${S['psf']:g}/sq ft × {S['sf']:,.0f} sq ft + {S['cont']:g}% cushion) | {usd(y['rehab_base'])} | "
          f"{E('placeholder until a contractor walks it')} |")
        if S.get('viol_add'):
            w(f"| Open violations (priced above) | {usd(S['viol_add'])} | {E('city permits')} |")
    tn = (f"today's tax {usd(y['hold_tax'])}/yr" if S.get('tax_now') is not None else 'taxes')
    w(f"| Holding costs ({S['hold']:g} months: {S['hm']:g}% short-term loan, {tn}, insurance, utilities) | {usd(y['holding'])} | {E()} |")
    w(f"| **All in** | **{usd(y['all_in'])}** | {E()} |")
    w('')
    w('## Refinance')
    w('| | | Basis |')
    w('|---|---:|---|')
    w(f"| New loan ({S['ltv']:g}% of worth" + (', cut down by the lender\'s income test' if y['dscr_capped'] else '') + f") | {usd(y['loan'])} | {E('lender terms are defaults: get a quote')} |")
    w(f"| Refinance costs ({S['rc']:g}%) | {usd(y['loan'] * S['rc'] / 100)} | {E('sourced default')} |")
    w(f"| {'Cash back out' if y['cash'] >= 0 else 'Cash left in the deal'} | {usd(abs(y['cash']))} | {E()} |")
    w(f"| Lender coverage ratio (rent ÷ loan payment + taxes + insurance; lender wants {S['dmin']:g}+) | {y['lender_dscr']:.2f} | {E()} |")
    w('')
    w('## Each month, once rented')
    w('| | | Basis |')
    w('|---|---:|---|')
    beds = ', '.join(f"{b}-bed {usd(r)}" for b, r in zip(S['beds'], S['rents']))
    rent_tag = (U('entered') if S['rent_source'] == 'entered by hand' else
                V('HUD FY2027 Fair Market Rent') + '; the rent CHA will approve for this address is Unverified' if S['basis'] == 's8' else
                E('Zillow area rent scaled by bedrooms'))
    w(f"| Rent ({beds}) | {usd(y['rent_month'])} | {rent_tag} |")
    w(f"| Empty units ({S['vac']:g}%) | {usd(-y['vacancy'] / 12)} | {E('sourced default')} |")
    w(f"| Management ({S['mgmt']:g}%) | {usd(-y['management'] / 12)} | {E('sourced default')} |")
    w(f"| Repairs ({S['mnt']:g}%) + big-ticket reserve ({S['capex']:g}%) | {usd(-(y['repairs'] + y['reserve']) / 12)} | {E('sourced default')} |")
    w(f"| Property tax after the next reassessment ({S['tax']:g}% of worth = {usd(y['tax_full'])} a year) | {usd(-y['tax_full'] / 12)} | "
      f"{E('assessment level measured on county sales')} |")
    w(f"| Insurance ({usd(y['insurance'])} a year) | {usd(-y['insurance'] / 12)} | "
      + (E(f"${F['ins_psf']:g} per sq ft a year, {usd(F['ins_min'])} minimum: get a quote") if S.get('ins_auto') else U('entered')) + ' |')
    w(f"| Water, sewer, garbage (owner pays) | {usd(-y['water'] / 12)} | {E('city rates × default use')} |")
    w(f"| Common electric and other | {usd(-y['other'] / 12)} | {E('default')} |")
    w(f"| **Income after costs** | **{usd(y['noi'] / 12)}** | {E()} |")
    w(f"| Mortgage ({y['rate']:g}%, {S['term']:g} years) | {usd(-y['mortgage_year'] / 12)} | {E('default rate: get a quote')} |")
    w(f"| **Kept each month** | **{usd(y['keep'])}** | {E()} |")
    w('')
    w(f"Rents come from: {S['rent_source']}.")
    if S.get('tax_now') is not None:
        z = calc(S, {'tax_now': True})
        src = (f"assessed value {usd(sub['assessed_value'])} ({sub['assessed_year']}) × {F['eq']:g} state equalizer × {F['taxrate']:g}% Chicago rate"
               if S.get('tax_now_src') == 'assessed' and sub else 'the bill you entered')
        w('')
        w(f"Property tax, two steps. Today's bill is about {usd(S['tax_now'])} a year ({src}; "
          f"{E('no exemptions counted') if S.get('tax_now_src') == 'assessed' else U('entered')}: check the real bill by PIN at cookcountytreasurer.com). "
          f"The assessment follows the sale and the rehab at the next citywide reassessment ({F['reassess']['year']}, on the bill paid in {F['reassess']['bill']}); "
          f"in county data, Chicago 2-6 unit buildings sold in 2023 were then assessed at a middle {F['assess_ratio'] * 100:.1f}% of their sale price, "
          f"and renovated flips resold in 2025 were still assessed at about {F['flip_ratio'] * 100:.0f}% of their resale price in 2026. "
          f"So until the reassessment reaches the bill, kept each month is about {usd(z['keep'])}; after it, the {usd(y['keep'])} above.")
    w('')
    w('## What if we are wrong?')
    w('| Case | Kept / month | Cash at refinance | Value created |')
    w('|---|---:|---:|---:|')
    for label, o in SCEN:
        z = calc(S, o)
        w(f"| {label} | {usd(z['keep'])} | {usd(abs(z['cash']))} {'out' if z['cash'] >= 0 else 'left in'} | {usd(z['value_created'])} |")
    w('')
    w('## Price guides')
    mp = max_price_all_cash_back(S)
    w(f"- Most we could pay and still get every dollar back at the refinance: {usd(mp) if mp > 0 else 'no price: even at $0 cash would stay in'} · {E()}")
    w(f"- 70% rule (70% of worth minus rehab): {usd(max(.7 * y['arv'] - y['rehab'], 0))} · {E()}")
    w(f"- Price at which the value created is 15% of worth (the usual miss in the worth number): "
      f"{usd(max(y['price'] - (.15 * y['arv'] - vc) / (1 + S['close'] / 100 + S['hold'] * S['hm'] / 1200), 0))} · {E()}")
    if y['cash'] < 0 and y['keep'] > 0:
        w(f"- Return on the cash left in: {y['keep'] * 12 / -y['cash'] * 100:.1f}% a year · {E()}")
    w('')
    lines = comp_lines(e, (sub or {}).get('lat'), (sub or {}).get('lon'), sub_sf=S.get('sf'), sub_yb=(sub or {}).get('year_built')) if e else []
    if lines:
        w(f"## Sales behind the worth number · {V('Cook County Assessor sales, ' + C['meta']['window'])}")
        L.extend(lines)
        w('')
    w('## Unverified: check these before relying on the result')
    todo = list(S.get('unverified', []))
    todo.append(f"Rehab cost: ${S['psf']:g}/sq ft is a placeholder until a contractor walks it. It is the weakest input in every deal."
                if S.get('rehab_total') is None else 'Rehab cost: the total was entered. It is a budget until a contractor bids it.')
    todo.append('Finish level of the comps: the worth assumes this rehab matches the renovated buildings nearby. Open the 3 to 5 closest and compare.')
    if S['basis'] == 's8' and S['rent_source'] != 'entered by hand':
        todo.append('Rent: CHA must approve each rent as "reasonable" for the address, and it drops if tenants pay utilities.')
    todo.append('Unpaid taxes, liens and the real tax bill: search the PIN at the Treasurer and the Clerk (links in the lookup).')
    for t in todo:
        w(f'- {t}')
    w('')
    w(f"Sales data: Cook County Assessor, {C['meta']['window']}. Every default and its source: references/sources.md. Not an appraisal; not financial, legal or tax advice.")
    return '\n'.join(L)


# ---------------------------------------------------------------- commands

def cmd_check(a):
    target = a.address
    zipc = a.zip
    if target and re.match(r'(https?://|www\.)', target.strip(), flags=re.I):
        got = from_link(target.strip())
        if not got:
            raise SystemExit('Could not read a Chicago address from that link (Redfin and Zillow listing links work). '
                             'Pass the street address and ZIP instead.')
        target, zipc = got
    if zipc and not re.fullmatch(r'\d{5}', str(zipc)):
        raise SystemExit(f'"{zipc}" is not a 5-digit ZIP. Put the whole street address in quotes: deal.py check "3527 W Jackson Blvd" 60624 --price N')
    try:
        sub = lookup(target, zipc, a.pin)
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise SystemExit(f'County lookup failed ({e}). No internet here? Use: deal.py run --zip ZIP --units N --sf N --price N')
    if a.lookup_only:
        e = estimate_arv(sub['units'], sub['lat'], sub['lon'], sub['community_area'], excl_pin=sub['pin'], method=a.method,
                         sf=sub.get('bldg_sf'))
        if a.json:
            sub['worth_after_rehab'] = {k: (v if not isinstance(v, dict) else {kk: vv for kk, vv in v.items() if kk not in ('sales', 'flips')}) for k, v in e.items()}
            sub['violations_priced'] = price_violations(sub.get('city'), (sub.get('footprint') or {}).get('area'))
            print(json.dumps(sub, indent=1))
        else:
            print(json.dumps({k: v for k, v in sub.items()}, indent=1))
            print('\nWorth after rehab:', usd(e['arv']) if e['arv'] else 'not enough nearby sales', '|', basis_text(e) if e['arv'] else '')
            print('\n'.join(comp_lines(e, sub['lat'], sub['lon'], sub_sf=sub.get('bldg_sf'), sub_yb=sub.get('year_built'))))
        return
    units = a.units or sub['units']
    sf = a.sf or sub['bldg_sf']
    if not units or not sf:
        raise SystemExit('The county record has no unit count or building size for this parcel. Add --units N --sf N.\n' + json.dumps(sub, indent=1))
    if a.price is None:
        raise SystemExit('Add --price N (the purchase or list price).')
    check_inputs(a, units, sf)
    unv = []
    sz = sub.get('size') or {}
    if a.units and sub['units'] and a.units != sub['units']:
        unv.append(f"Unit count: you entered {a.units}, the county records {sub['units']}. Confirm the LEGAL unit count (zoning certificate, "
                   'city building records) before counting on every rent.')
    elif sz.get('permit_units') and sz['permit_units']['units'] != units:
        unv.append(f"Unit count: this check uses {units}, but a city permit ({sz['permit_units']['date']}) describes "
                   f"{sz['permit_units']['units']}. Confirm the legal unit count.")
    if a.sf and sub.get('bldg_sf') and abs(a.sf / sub['bldg_sf'] - 1) > .1:
        unv.append(f"Size: you entered {a.sf:,.0f} sq ft, the county records {sub['bldg_sf']:,.0f}. See the size table.")
    for fl in sz.get('flags', []):
        unv.append('Size: ' + fl)
    c = sub.get('city') or {}
    if c.get('violations_open'):
        unv.append(f"{c['violations_open']} open building-code violations: ask for the inspection report, whether there is a court case, "
                   'and proof of any work already done.')
    if 'violations_error' in c or 'permits_error' in c:
        unv.append('City violations or permits could not be read this time: run the check again or look them up by hand.')
    if sub['sale_history'] and sub['sale_history'][0]['price'] < 1000:
        unv.append('The last recorded transfer was for almost nothing: a transfer between related parties, not a market sale.')
    if not sub['sale_history']:
        unv.append('No sale on record since the county file starts: nothing shows what the seller paid.')
    e = estimate_arv(units, sub['lat'], sub['lon'], sub['community_area'], excl_pin=sub['pin'], method=a.method, sf=sf)
    if units > 4:
        sub['notes'].append('The sales data covers 2-4 unit buildings, so 4-unit sales were used for the worth number.')
    finish(a, units, sf, sub['community_area'], e, sub, unverified=unv)


def cmd_run(a):
    area = a.area
    if not area and a.zip:
        area = load('comps.json')['zip'].get(a.zip)
        if not area:
            raise SystemExit(f'No sales on file for ZIP {a.zip}. Pass --area (see: deal.py areas).')
    if not area or not a.units or not a.sf or a.price is None:
        raise SystemExit('run needs --area or --zip, --units, --sf and --price.')
    if a.area and a.area.upper() not in {r['ca'] for r in load('comps.json')['market']}:
        raise SystemExit(f'No community area called "{a.area}" in the sales file. See the names with: deal.py areas')
    notes = []
    if not a.area:
        notes.append(f'ZIP {a.zip} can span several community areas; used {title(area)}, where most of its sales are. '
                     'Pass --area to change it (see: deal.py areas).')
    check_inputs(a, a.units, a.sf)
    if a.units > 4:
        notes.append('The sales data covers 2-4 unit buildings, so 4-unit sales were used for the worth number.')
    e = estimate_arv(a.units, area=area, method='area', sf=a.sf)
    finish(a, a.units, a.sf, title(area), e, None, notes,
           unverified=['Units, size and condition were typed in: nothing about this building was checked against county or city records. '
                       'Run `check` with the address when there is internet.'])


def finish(a, units, sf, area, e, sub, notes=None, unverified=None):
    check_inputs(a, units, sf)
    arv = a.arv or e['arv']
    if not arv:
        raise SystemExit('Not enough nearby sales to estimate worth after rehab. Pass --arv N from your own comps.')
    S = build_inputs(a, units, sf, area, arv, sub)
    S['area'] = area
    S['arv_manual'] = bool(a.arv)
    S['notes'] = notes or []
    S['unverified'] = unverified or []
    S['set'] = {k: getattr(a, k, None) is not None for k in ('close', 'ltv', 'rate', 'vac')}
    county_sf = (sub or {}).get('bldg_sf')
    S['sf_tag'] = ('Verified (Cook County Assessor record)' if sub and not a.sf else
                   f"Unverified (entered{'; the county records %s' % format(county_sf, ',.0f') if county_sf else ''})")
    y = calc(S)
    S['warnings'] = []
    if y['arv'] < y['price']:
        S['warnings'].append(f"worth after rehab ({usd(y['arv'])}) is below the purchase price ({usd(y['price'])}). Either the price is far "
                             'above what renovated buildings sell for here, or the comps are wrong for this building.')
    if any(r <= 0 for r in S['rents']):
        S['warnings'].append('a rent of $0 or less is in the inputs.')
    if y['loan'] <= 0:
        S['warnings'].append('no refinance loan fits these rents: taxes and insurance alone use up the rent the lender counts.')
    # the same deal at every size the records suggest, so a wrong size cannot hide
    S['size_cases'] = []
    sz = (sub or {}).get('size') or {}
    sizes = [round(sf)] + sorted({round(r['sf']) for r in sz.get('rows', []) if r.get('sf')})
    if max(sizes) / min(sizes) > 1.1 and not a.arv:
        for x in sizes:
            if any(abs(x / z['sf'] - 1) < .05 for z in S['size_cases']):
                continue
            e2 = estimate_arv(units, (sub or {}).get('lat'), (sub or {}).get('lon'), area, excl_pin=(sub or {}).get('pin'),
                              method=e.get('method') or 'area', sf=x)
            S2 = dict(S, sf=x, arv=e2['arv'] or arv)
            if S['ins_auto']:
                S2['ins'] = max(load('facts.json')['DEF']['ins_min'], load('facts.json')['DEF']['ins_psf'] * x)
            z = calc(S2)
            S['size_cases'].append(dict(sf=x, arv=z['arv'], rehab=z['rehab'], value_created=z['value_created'], keep=z['keep'], cash=z['cash']))
        S['size_cases'].sort(key=lambda z: z['sf'])
    if a.json:
        strip = lambda d: {k: v for k, v in d.items() if k not in ('sales', 'flips')} if isinstance(d, dict) else d
        worst = calc(S, SCEN[-1][1])
        kind, line = verdict(S, y, worst)
        wn, cap = worth_needed(S)
        print(json.dumps(dict(check=dict(result=kind, sentence=line, value_created=y['value_created'], worth_needed_all_cash_back=wn,
                                         loan_cap_if_none=cap, investor_buys=investor_buys(e), warnings=S['warnings'],
                                         unverified=S['unverified']),
                              inputs=S, result=y, worth_basis={k: strip(v) for k, v in e.items()},
                              scenarios={l: {k: calc(S, o)[k] for k in ('keep', 'cash', 'value_created')} for l, o in SCEN},
                              until_reassessment=({k: calc(S, {'tax_now': True})[k] for k in ('keep', 'tax')} if S.get('tax_now') is not None else None),
                              max_price_all_cash_back=max_price_all_cash_back(S), subject=sub), indent=1))
    else:
        print(report(S, e, sub))
    return S


def cmd_comps(a):
    C = load('comps.json')
    area = a.area or C['zip'].get(a.zip or '')
    if a.area and a.area.upper() not in {r['ca'] for r in C['market']}:
        raise SystemExit(f'No community area called "{a.area}" in the sales file. See the names with: deal.py areas')
    if not area and a.zip:
        raise SystemExit(f'No sales on file for ZIP {a.zip}. Is it a City of Chicago ZIP? Try --area (see: deal.py areas).')
    if not area:
        raise SystemExit('comps needs --area or --zip (see: deal.py areas).')
    if not 2 <= a.units <= 6:
        raise SystemExit('--units must be 2 to 6.')
    e = estimate_arv(a.units, area=area, method='area')
    d = e['area']
    pr = [r['price'] for r in d['sales']]
    if a.json:
        print(json.dumps(dict(area=title(area), units=a.units, n_sales=len(pr), p25=pct(pr, .25), p50=pct(pr, .5),
                              p75=pct(pr, .75), p90=pct(pr, .9), n_flips=d['n_flips'], worth_after_rehab=e['arv'],
                              basis=d['basis']), indent=1))
        return
    print(f"{title(area)}, {a.units}-unit buildings, {C['meta']['window']}")
    if pr:
        print(f"{len(pr)} sales: bottom quarter {usd(pct(pr, .25))}, middle {usd(pct(pr, .5))}, top quarter {usd(pct(pr, .75))}, top tenth {usd(pct(pr, .9))}")
    print(f"{d['n_flips']} renovated-and-resold. Worth after rehab: {usd(e['arv']) if e['arv'] else 'not enough sales'}")
    print('\n'.join(comp_lines(e)))


def cmd_areas(a):
    C = load('comps.json')
    seen = {}
    for r in C['market']:
        seen.setdefault(title(r['ca']), [0, 0, 0])[r['units'] - 2] += 1
    for k in sorted(seen):
        print(f"{k:28s} 2-flats {seen[k][0]:4d}  3-flats {seen[k][1]:4d}  4-flats {seen[k][2]:4d}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)

    def money_args(p):
        p.add_argument('--price', type=float, help='purchase price')
        p.add_argument('--units', type=int)
        p.add_argument('--sf', type=float, help='building square feet')
        p.add_argument('--arv', type=float, help='worth after rehab, if you have your own number')
        p.add_argument('--rehab', choices=['light', 'medium', 'full', 'gut'],
                       help='rehab level, sets $ per sq ft: light = paint and floors, medium = plus kitchens and baths, '
                            'full = plus new systems, roof, windows, gut = everything new behind the walls')
        p.add_argument('--rehab-psf', type=float, dest='rehab_psf', help='rehab $ per sq ft')
        p.add_argument('--rehab-total', type=float, dest='rehab_total', help='total rehab budget, overrides per-sq-ft')
        p.add_argument('--beds', help='bedrooms per unit, e.g. 3,3 or 2')
        p.add_argument('--rents', help='monthly rent per unit, e.g. 1900,1900 (overrides the rent tables)')
        p.add_argument('--basis', choices=['s8', 'mkt'], help='rent table: s8 = Section 8 voucher, mkt = market')
        for k, h in (('close', 'buy closing costs %'), ('cont', 'rehab cushion %'), ('hold', 'months to rehab and rent'),
                     ('hm', 'short-term loan rate %'), ('capr', 'cap rate % for the income cross-check'),
                     ('vac', 'vacancy %'), ('mgmt', 'management % of collected rent'), ('mnt', 'repairs % of rent'),
                     ('capex', 'big-ticket reserve % of rent'), ('tax', 'property tax % of worth per year'),
                     ('ins', 'insurance $ per year (default: by building size)'),
                     ('tax_now', "today's yearly tax bill, if you looked it up (default: figured from the assessed value)"), ('gal', 'water gallons per unit per month'),
                     ('other', 'common electric and other $ per month'), ('ltv', 'refinance loan % of worth'),
                     ('rate', 'refinance rate %'), ('term', 'loan years'), ('rc', 'refinance costs % of loan'),
                     ('dmin', 'lender minimum coverage ratio')):
            p.add_argument('--' + k.replace('_', '-'), dest=k, type=float, help=h.replace('%', '%%'))
        p.add_argument('--no-violation-costs', action='store_true', dest='no_violation_costs',
                       help='do not add priced open violations to the per-sq-ft rehab')
        p.add_argument('--json', action='store_true')

    c = sp.add_parser('check', help='live lookup + deal numbers')
    c.add_argument('address', nargs='?')
    c.add_argument('zip', nargs='?')
    c.add_argument('--pin')
    c.add_argument('--method', choices=['blend', 'mile', 'area'], default='blend')
    money_args(c)
    c.set_defaults(fn=cmd_check, lookup_only=False)
    l = sp.add_parser('lookup', help='live county and city facts only')
    l.add_argument('address', nargs='?')
    l.add_argument('zip', nargs='?')
    l.add_argument('--pin')
    l.add_argument('--method', choices=['blend', 'mile', 'area'], default='blend')
    l.add_argument('--json', action='store_true')
    l.set_defaults(fn=cmd_check, lookup_only=True)
    r = sp.add_parser('run', help='deal numbers offline')
    r.add_argument('--area')
    r.add_argument('--zip')
    money_args(r)
    r.set_defaults(fn=cmd_run)
    k = sp.add_parser('comps', help='area sales offline')
    k.add_argument('--area')
    k.add_argument('--zip')
    k.add_argument('--units', type=int, default=2)
    k.add_argument('--json', action='store_true')
    k.set_defaults(fn=cmd_comps)
    sp.add_parser('areas', help='list areas').set_defaults(fn=cmd_areas)
    a = ap.parse_args()
    if a.cmd in ('check', 'lookup') and not (a.address or a.pin):
        ap.error('give an address, a Redfin link, or --pin')
    a.fn(a)


if __name__ == '__main__':
    main()
