#!/usr/bin/env python3
"""Chicago 2-4 flat deal check. Python 3.9+, standard library only.

Answers two questions for a Chicago 2-4 unit building:
  1. What is it worth after the rehab?   (from recorded Cook County sales and real flips nearby)
  2. How much is kept each month after renting it and refinancing?

Commands
  check  "ADDRESS" [ZIP] --price N   live county lookup + full deal numbers (needs internet)
  check  REDFIN_URL --price N        same, address read from a redfin.com or redf.in link
  lookup "ADDRESS" [ZIP] | --pin N   county facts, sale history, violations, permits, nearby sales
  run    --area NAME | --zip N  --units N --sf N --price N   deal numbers offline (no lookup)
  comps  --area NAME | --zip N  --units N                     nearby sales and flips offline
  areas                                                       list community areas with data

Add --json to any command for machine output. Every default is in data/facts.json with its source.
"""
import argparse, datetime as dt, json, math, re, statistics as st, sys, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
COOK = 'https://datacatalog.cookcountyil.gov/resource/'
CHI = 'https://data.cityofchicago.org/resource/'
UA = {'User-Agent': 'chicago-deal-check/1.0'}
UNITWORD = {'Two': 2, 'Three': 3, 'Four': 4, 'Five': 5, 'Six': 6}

_cache = {}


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


def one_estimate(sales, flips):
    """The rule: middle resale price of nearby renovated flips if there are 3+, else the top-quarter line of nearby sales."""
    fs = [f['price'] for f in flips]
    pr = [r['price'] for r in sales]
    if len(fs) >= 3:
        return st.median(fs), 'flips'
    if len(pr) >= 5:
        return pct(pr, .75), 'p75'
    return None, None


def estimate_arv(units, lat=None, lon=None, area=None, excl_pin=None, method='blend'):
    """Worth after rehab. method: 'mile' (1-mile circle), 'area' (community area) or 'blend' (average of both)."""
    out = {'units_used': _pick(units)}
    est = {}
    if lat is not None and lon is not None:
        s, f = nearby(units, lat, lon, excl_pin=excl_pin)
        v, b = one_estimate(s, f)
        out['mile'] = dict(value=v, basis=b, n_sales=len(s), n_flips=len(f), sales=s, flips=f)
        if v:
            est['mile'] = v
    if area:
        s, f = nearby(units, area=area, excl_pin=excl_pin)
        v, b = one_estimate(s, f)
        out['area'] = dict(value=v, basis=b, n_sales=len(s), n_flips=len(f), sales=s, flips=f)
        if v:
            est['area'] = v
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
    return out


def basis_text(e):
    names = {'flips': 'middle resale price of {n_flips} renovated-and-resold buildings',
             'p75': 'top-quarter line of {n_sales} recorded sales'}
    parts = []
    for k, where in (('mile', 'within 1 mile'), ('area', 'in the community area')):
        d = e.get(k)
        if d and d['value']:
            parts.append(f"${d['value']:,.0f} = " + names[d['basis']].format(**d) + ' ' + where)
    if e.get('method') == 'blend':
        return 'Average of: ' + '; and '.join(parts)
    return parts[0] if len(parts) == 1 else '; '.join(parts) + f" (using the {e.get('method')} figure)"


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
    """S = inputs dict (see defaults()). o = what-if tweaks. Same math as the web page."""
    o = o or {}
    F = load('facts.json')['DEF']
    arv = S['arv'] * o.get('arvF', 1)
    P = S['price']
    R = S['rehab_total'] if S.get('rehab_total') is not None else S['sf'] * S['psf'] * (1 + S['cont'] / 100)
    cc = P * S['close'] / 100
    rate = S['rate'] + o.get('rateAdd', 0)
    tax = arv * S['tax'] / 100
    ins = S['ins']
    hold = S['hold'] * ((P + R) * S['hm'] / 1200 + (P * S['tax'] / 100 + ins) / 12 + F['holdUtil'])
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
    piti_max = gm / (S['dmin'] or 1) - (tax + ins) / 12
    m = rate / 1200
    n = S['term'] * 12
    dscr_loan = (piti_max * (1 - (1 + m) ** -n) / m if m else piti_max * n) if piti_max > 0 else 0
    loan = max(0, min(ltv_loan, dscr_loan))
    pay = pmt(loan, rate, S['term'])
    ds = pay * 12
    cash = loan * (1 - S['rc'] / 100) - all_in        # + = cash pulled out, - = cash left in the deal
    keep = (noi - ds) / 12
    ldscr = gm / (pay + (tax + ins) / 12) if loan else 0
    return dict(arv=arv, price=P, rehab=R, buy_closing=cc, holding=hold, all_in=all_in, rent_month=gm, gross=gross,
                vacancy=vac, collected=egi, management=mg, repairs=mn, reserve=cx, tax=tax, insurance=ins, water=wa,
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
    k = 1 + S['close'] / 100 + h * S['hm'] / 1200 + h * S['tax'] / 1200
    return (net - R - h * (R * S['hm'] / 1200 + S['ins'] / 12 + F['holdUtil'])) / k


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


def build_inputs(a, units, sf, area, arv):
    F = load('facts.json')['DEF']
    S = defaults()
    for k in S:
        v = getattr(a, k, None)
        if v is not None:
            S[k] = v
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
    req = urllib.request.Request(base + ds + '.json?' + urllib.parse.urlencode(p), headers=UA)
    return json.load(urllib.request.urlopen(req, timeout=60))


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
    ch = soda(COOK, 'x54s-btds', f"pin='{pin}'", order='year DESC', limit=1)
    un = soda(COOK, 'pabr-t5kh', f"pin='{pin}'", select='pin,class,zip_code,chicago_community_area_name,lat,lon,year',
              order='year DESC', limit=1)
    av = soda(COOK, 'uzyt-m557', f"pin='{pin}'", order='year DESC', limit=3)
    hist = soda(COOK, 'wvhk-k5uv', f"pin='{pin}'",
                select='sale_date,sale_price,deed_type,mydec_deed_type,class', order='sale_date DESC', limit=10)
    c = ch[0] if ch else {}
    u = un[0] if un else {}
    if not addr:
        try:
            h = soda(COOK, '78yw-iddh', f"pin='{pin}'", select='cmpaddabrv,post_code', limit=1)
            addr = h[0]['cmpaddabrv'] if h else None
        except Exception:
            pass
    units = UNITWORD.get(c.get('char_apts'))
    if not c:
        notes.append('The Assessor has no residential-characteristics record for this parcel (class '
                     f"{u.get('class', '?')}): it may not be a 2-6 unit residential building. Enter units and sq ft by hand.")
    elif not units:
        notes.append(f"The Assessor lists apartments as \"{c.get('char_apts')}\": check the unit count by hand.")
    fnum = lambda x: float(x) if x not in (None, '') else None
    assessed = av_year = None
    for r in av:
        for k in ('board_tot', 'certified_tot', 'mailed_tot'):
            if r.get(k):
                assessed, av_year = float(r[k]), r['year']
                break
        if assessed:
            break
    out = dict(pin=pin, address=title(addr) if addr else None, zip=u.get('zip_code') or zipc,
               community_area=title(u.get('chicago_community_area_name')), units=units,
               bldg_sf=fnum(c.get('char_bldg_sf')), land_sf=fnum(c.get('char_land_sf')),
               beds_total=fnum(c.get('char_beds')), full_baths=fnum(c.get('char_fbath')),
               year_built=int(float(c['char_yrblt'])) if c.get('char_yrblt') else None,
               exterior=c.get('char_ext_wall'), basement=c.get('char_bsmt'), heat=c.get('char_heat'),
               assessor_class=u.get('class') or c.get('class'),
               lat=fnum(u.get('lat')), lon=fnum(u.get('lon')),
               assessed_value=assessed, assessed_year=av_year,
               assessor_market_value=assessed * 10 if assessed else None,
               sale_history=[dict(date=h['sale_date'][:10], price=float(h['sale_price']),
                                  deed=h.get('mydec_deed_type') or h.get('deed_type')) for h in hist],
               notes=notes)
    out['city'] = city_records(addr) if addr else {}
    out['links'] = {
        'Assessor record': f'https://www.cookcountyassessoril.gov/pin/{pin}',
        'Unpaid taxes (Treasurer, search this PIN)': 'https://www.cookcountytreasurer.com/setsearchparameters.aspx',
        'Deeds and liens (Clerk recordings, search this PIN)': 'https://crs.cookcountyclerkil.gov/Search',
        'Building permits and inspections': 'https://webapps1.chicago.gov/buildingrecords/',
    }
    return out


def city_records(addr):
    """Open building-code violations and recent permits from the City of Chicago, by street address."""
    out = {}
    m = re.match(r'(\d+)\s+([NSEW])\s+(.+?)\s+(\w+)$', addr.upper())
    if not m:
        return out
    num, d, name, suf = m.groups()
    try:
        v = soda(CHI, '22u3-xenr', f"address like '{num} {d} {name}%'",
                 select='violation_date,violation_status,violation_description,inspection_category',
                 order='violation_date DESC', limit=200)
        open_v = [x for x in v if (x.get('violation_status') or '').upper() == 'OPEN']
        out['violations_total'] = len(v)
        out['violations_open'] = len(open_v)
        out['violations_latest'] = [dict(date=(x.get('violation_date') or '')[:10], status=x.get('violation_status'),
                                         what=(x.get('violation_description') or '')[:80]) for x in v[:5]]
    except Exception as e:
        out['violations_error'] = str(e)[:120]
    try:
        p = soda(CHI, 'ydr8-5enu', f"street_number='{num}' AND street_direction='{d}' AND upper(street_name) like '{name}%'",
                 select='issue_date,permit_type,reported_cost,work_description', order='issue_date DESC', limit=50)
        out['permits_total'] = len(p)
        out['permits_latest'] = [dict(date=(x.get('issue_date') or '')[:10], type=x.get('permit_type'),
                                      cost=x.get('reported_cost'), what=(x.get('work_description') or '')[:100]) for x in p[:5]]
    except Exception as e:
        out['permits_error'] = str(e)[:120]
    return out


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


def comp_lines(e, lat=None, lon=None, k=6):
    d = e.get('mile') or e.get('area')
    lines = []
    if not d:
        return lines
    key = (lambda r: miles(lat, lon, r['lat'], r['lon'])) if lat is not None else (lambda r: r['date'])
    fl = sorted(d['flips'], key=key, reverse=lat is None)[:k]
    if fl:
        lines.append('Renovated and resold nearby (same unit count):')
        for f in fl:
            dist = f" ({miles(lat, lon, f['lat'], f['lon']):.2f} mi)" if lat is not None else ''
            lines.append(f"  - {place(f['pin'])}{dist}: bought {f['buy_date'][:7]} for {usd(f['buy_price'])}"
                         f" ({deed_word(f['buy_deed'])}), resold {f['date'][:7]} for {usd(f['price'])}"
                         + (f", {f['sf']:,.0f} sq ft" if f.get('sf') else ''))
    top = pct([r['price'] for r in d['sales']], .75) if d['sales'] else None
    if top:
        hi = sorted([r for r in d['sales'] if r['price'] >= top], key=key, reverse=lat is None)[:k]
        lines.append(f'Top-quarter sales nearby ({usd(top)} and up; most likely renovated):')
        for r in hi:
            dist = f" ({miles(lat, lon, r['lat'], r['lon']):.2f} mi)" if lat is not None else ''
            lines.append(f"  - {place(r['pin'])}{dist}: sold {r['date'][:7]} for {usd(r['price'])}"
                         + (f", {r['sf']:,.0f} sq ft" if r.get('sf') else ''))
    return lines


def report(S, e, sub=None):
    F = load('facts.json')
    C = load('comps.json')
    bt = C['meta'].get('backtest', {}).get((e or {}).get('method') or 'area', {})
    y = calc(S)
    L = []
    w = L.append
    name = (sub or {}).get('address') or S.get('label') or 'Building'
    area = (sub or {}).get('community_area') or S.get('area') or ''
    w(f"# Deal check: {name}" + (f", {area}" if area else ''))
    w('')
    w(f"**Worth after rehab: about {usd(y['arv'])}** (likely range {usd(round(y['arv'] * .85, -3))} to {usd(round(y['arv'] * 1.15, -3))})")
    cash_txt = (f"{usd(y['cash'])} comes back out at the refinance" if y['cash'] >= 0
                else f"{usd(-y['cash'])} of our cash stays in the deal")
    w(f"**Kept each month after the mortgage: {usd(y['keep'])}** ({cash_txt})")
    w('')
    if S.get('arv_manual'):
        w('Worth after rehab was entered by hand.')
    else:
        w('How the worth number was built: ' + basis_text(e) + '.')
    if bt:
        w(f"Accuracy of this method, tested on {bt['n']} real Chicago flips: typical miss {bt['med_abs']}%, "
          f"{bt['in15']}% landed within 15%, {bt['in25']}% within 25%. Treat it as a starting point and check the closest sales.")
    if y.get('income_value'):
        w(f"Income cross-check: yearly income after costs {usd(y['noi'])} at a {S['capr']}% cap rate = {usd(y['income_value'])}.")
    w('')
    w('## The building')
    if sub:
        w(f"- {sub.get('address')}, {sub.get('zip')} · {sub.get('community_area')} · PIN {sub.get('pin')}")
        w(f"- County record: {sub.get('units') or '?'} units, {sub.get('bldg_sf') or 0:,.0f} sq ft, built {sub.get('year_built') or '?'}, "
          f"{sub.get('exterior') or '?'} exterior, {int(sub['beds_total']) if sub.get('beds_total') else '?'} bedrooms total")
        if sub.get('assessor_market_value'):
            w(f"- Assessor's market value ({sub['assessed_year']}): {usd(sub['assessor_market_value'])}")
        for h in sub.get('sale_history', [])[:5]:
            w(f"- Sold {h['date']} for {usd(h['price'])} ({deed_word(h['deed'])})")
        if not sub.get('sale_history'):
            w('- No recorded sale in the county sales file')
        c = sub.get('city') or {}
        if 'violations_total' in c:
            w(f"- City building violations on record: {c['violations_total']} ({c['violations_open']} open)")
            for v in c.get('violations_latest', [])[:3]:
                w(f"    - {v['date']} {v['status']}: {v['what']}")
        if 'permits_total' in c:
            w(f"- City permits on record: {c['permits_total']}")
            for p in c.get('permits_latest', [])[:3]:
                w(f"    - {p['date']} {p['type']}: {p['what']}")
        for n in sub.get('notes', []):
            w(f'- NOTE: {n}')
    else:
        w(f"- {S['units']} units, {S['sf']:,.0f} sq ft, {area}")
        for n in S.get('notes', []):
            w(f'- NOTE: {n}')
    w('')
    w('## Money in')
    w('| | |')
    w('|---|---:|')
    w(f"| Purchase price | {usd(y['price'])} |")
    w(f"| Buy closing costs ({S['close']}%) | {usd(y['buy_closing'])} |")
    if S.get('rehab_total') is not None:
        w(f"| Rehab (entered) | {usd(y['rehab'])} |")
    else:
        w(f"| Rehab ({S['tier']}: ${S['psf']:g}/sq ft × {S['sf']:,.0f} sq ft + {S['cont']:g}% cushion) | {usd(y['rehab'])} |")
    w(f"| Holding costs ({S['hold']:g} months: {S['hm']:g}% short-term loan, taxes, insurance, utilities) | {usd(y['holding'])} |")
    w(f"| **All in** | **{usd(y['all_in'])}** |")
    w('')
    w('## Refinance')
    w('| | |')
    w('|---|---:|')
    w(f"| New loan ({S['ltv']:g}% of worth" + (', cut down by the lender\'s income test' if y['dscr_capped'] else '') + f") | {usd(y['loan'])} |")
    w(f"| Refinance costs ({S['rc']:g}%) | {usd(y['loan'] * S['rc'] / 100)} |")
    w(f"| {'Cash back out' if y['cash'] >= 0 else 'Cash left in the deal'} | {usd(abs(y['cash']))} |")
    w(f"| Lender coverage ratio (rent ÷ loan payment + taxes + insurance; lender wants {S['dmin']:g}+) | {y['lender_dscr']:.2f} |")
    w('')
    w('## Each month, once rented')
    w('| | |')
    w('|---|---:|')
    beds = ', '.join(f"{b}-bed {usd(r)}" for b, r in zip(S['beds'], S['rents']))
    w(f"| Rent ({beds}) | {usd(y['rent_month'])} |")
    w(f"| Empty units ({S['vac']:g}%) | {usd(-y['vacancy'] / 12)} |")
    w(f"| Management ({S['mgmt']:g}%) | {usd(-y['management'] / 12)} |")
    w(f"| Repairs ({S['mnt']:g}%) + big-ticket reserve ({S['capex']:g}%) | {usd(-(y['repairs'] + y['reserve']) / 12)} |")
    w(f"| Property tax ({S['tax']:g}% of worth a year) | {usd(-y['tax'] / 12)} |")
    w(f"| Insurance | {usd(-y['insurance'] / 12)} |")
    w(f"| Water, sewer, garbage (owner pays) | {usd(-y['water'] / 12)} |")
    w(f"| Common electric and other | {usd(-y['other'] / 12)} |")
    w(f"| **Income after costs** | **{usd(y['noi'] / 12)}** |")
    w(f"| Mortgage ({y['rate']:g}%, {S['term']:g} years) | {usd(-y['mortgage_year'] / 12)} |")
    w(f"| **Kept each month** | **{usd(y['keep'])}** |")
    w('')
    w(f"Rents come from: {S['rent_source']}.")
    w('')
    w('## What if we are wrong?')
    w('| Case | Kept / month | Cash at refinance |')
    w('|---|---:|---:|')
    for label, o in SCEN:
        z = calc(S, o)
        w(f"| {label} | {usd(z['keep'])} | {usd(abs(z['cash']))} {'out' if z['cash'] >= 0 else 'left in'} |")
    w('')
    w('## Price guides')
    mp = max_price_all_cash_back(S)
    w(f"- Most we could pay and still get every dollar back at the refinance: {usd(max(mp, 0))}")
    w(f"- 70% rule (70% of worth minus rehab): {usd(max(.7 * y['arv'] - y['rehab'], 0))}")
    if y['cash'] < 0 and y['keep'] > 0:
        w(f"- Return on the cash left in: {y['keep'] * 12 / -y['cash'] * 100:.1f}% a year")
    w('')
    lines = comp_lines(e, (sub or {}).get('lat'), (sub or {}).get('lon')) if e else []
    if lines:
        w('## Sales behind the worth number')
        L.extend(lines)
        w('')
    w('## Before trusting this')
    w('- The worth number assumes the rehab matches the renovated buildings nearby. Open the 3 to 5 closest ones and compare finish and size.')
    w(f"- Rehab cost is the least certain input: ${S['psf']:g}/sq ft is a placeholder until a contractor walks it.")
    w('- Section 8 rent must pass the housing authority\'s "reasonable rent" test and drops if tenants pay utilities.')
    w('- Property tax here is figured on the after-rehab worth. Check the real bill and unpaid taxes by PIN.')
    w(f"- Sales data: Cook County Assessor, {C['meta']['window']}. Every default and its source: references/sources.md.")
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
    try:
        sub = lookup(target, zipc, a.pin)
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise SystemExit(f'County lookup failed ({e}). No internet here? Use: deal.py run --zip ZIP --units N --sf N --price N')
    if a.lookup_only:
        e = estimate_arv(sub['units'], sub['lat'], sub['lon'], sub['community_area'], excl_pin=sub['pin'], method=a.method)
        if a.json:
            sub['worth_after_rehab'] = {k: (v if not isinstance(v, dict) else {kk: vv for kk, vv in v.items() if kk not in ('sales', 'flips')}) for k, v in e.items()}
            print(json.dumps(sub, indent=1))
        else:
            print(json.dumps({k: v for k, v in sub.items()}, indent=1))
            print('\nWorth after rehab:', usd(e['arv']) if e['arv'] else 'not enough nearby sales', '|', basis_text(e) if e['arv'] else '')
            print('\n'.join(comp_lines(e, sub['lat'], sub['lon'])))
        return
    units = a.units or sub['units']
    sf = a.sf or sub['bldg_sf']
    if not units or not sf:
        raise SystemExit('The county record has no unit count or building size for this parcel. Add --units N --sf N.\n' + json.dumps(sub, indent=1))
    if a.price is None:
        raise SystemExit('Add --price N (the purchase or list price).')
    check_inputs(a, units, sf)
    if a.units and sub['units'] and a.units != sub['units']:
        sub['notes'].append(f"You entered {a.units} units but the county records {sub['units']}. Confirm the legal unit count "
                            '(zoning certificate, city building records) before counting on every rent. The county square footage '
                            'may also leave out the extra unit.')
    if (sub.get('city') or {}).get('violations_open'):
        sub['notes'].append('Open building-code violations: ask for the inspection report and whether there is a court case.')
    if sub['sale_history'] and sub['sale_history'][0]['price'] < 1000:
        sub['notes'].append('The last recorded transfer was for almost nothing: a transfer between related parties, not a market sale.')
    e = estimate_arv(units, sub['lat'], sub['lon'], sub['community_area'], excl_pin=sub['pin'], method=a.method)
    if units > 4:
        sub['notes'].append('The sales data covers 2-4 unit buildings, so 4-unit sales were used for the worth number.')
    finish(a, units, sf, sub['community_area'], e, sub)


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
    e = estimate_arv(a.units, area=area, method='area')
    finish(a, a.units, a.sf, title(area), e, None, notes)


def finish(a, units, sf, area, e, sub, notes=None):
    check_inputs(a, units, sf)
    arv = a.arv or e['arv']
    if not arv:
        raise SystemExit('Not enough nearby sales to estimate worth after rehab. Pass --arv N from your own comps.')
    S = build_inputs(a, units, sf, area, arv)
    S['area'] = area
    S['arv_manual'] = bool(a.arv)
    S['notes'] = notes or []
    if a.json:
        y = calc(S)
        strip = lambda d: {k: v for k, v in d.items() if k not in ('sales', 'flips')} if isinstance(d, dict) else d
        print(json.dumps(dict(inputs=S, result=y, worth_basis={k: strip(v) for k, v in e.items()},
                              scenarios={l: {k: calc(S, o)[k] for k in ('keep', 'cash')} for l, o in SCEN},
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
                     ('ins', 'insurance $ per year'), ('gal', 'water gallons per unit per month'),
                     ('other', 'common electric and other $ per month'), ('ltv', 'refinance loan % of worth'),
                     ('rate', 'refinance rate %'), ('term', 'loan years'), ('rc', 'refinance costs % of loan'),
                     ('dmin', 'lender minimum coverage ratio')):
            p.add_argument('--' + k, type=float, help=h.replace('%', '%%'))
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
