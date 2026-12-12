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
import argparse, collections, contextlib, datetime as dt, io, json, math, os, re, statistics as st, sys, time, urllib.error, urllib.parse, urllib.request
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


def estimate_arv(units, lat=None, lon=None, area=None, excl_pin=None, method='blend', sf=None, asof=None, before=None, drop=None):
    """Worth after rehab. method: 'mile' (1-mile circle), 'area' (community area) or 'blend' (average of both).
    sf = the subject's size on the same measure as the comps (county living area). asof = the date the prices
    are moved to (default: the day the sales file was built). before = only use sales recorded before this
    date (the backtest uses it so a prediction never sees the future). drop = a test that leaves a sale out
    (see make_drop): used when someone objects to particular comps, so the answer is a re-run and not an argument."""
    M = load('comps.json')['meta']
    asof = asof or M.get('built')
    out = {'units_used': _pick(units), 'asof': asof, 'size_used': sf}
    est, gone = {}, {}

    def side(s, f):
        if before:
            s, f = [r for r in s if r['date'] < before], [r for r in f if r['date'] < before]
        if drop:
            gone.update({r['pin']: r for r in f if drop(r)})
            s, f = [r for r in s if not drop(r)], [r for r in f if not drop(r)]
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
    if drop:
        full = estimate_arv(units, lat, lon, area, excl_pin, method, sf, asof, before)
        weaker = [w for k, w in (('mile', 'within 1 mile'), ('area', 'in the community area'))
                  if (full.get(k) or {}).get('basis') == 'flips' and (out.get(k) or {}).get('basis') != 'flips']
        out['dropped'] = dict(n=len(gone), arv_with_all=full['arv'], weaker=weaker, names=sorted(
            f"{place(r['pin'])} (built {r.get('yb') or 'year unknown'}, resold for {usd(r['price'])})" for r in gone.values()))
    return out


def make_drop(spec, sub_yb=None):
    """--drop-comps: 'newer' (renovated resales built in the last 30 years, when the subject is older), a street
    address or part of one, or a 14-digit PIN; several separated by commas. Returns a test for one sale, or None."""
    terms = [t.strip().upper() for t in (spec or '').split(',') if t.strip()]
    if not terms:
        return None
    this_year = dt.date.today().year

    def drop(r):
        for t in terms:
            if t == 'NEWER':
                if r.get('yb') and r['yb'] >= this_year - 30 and (not sub_yb or sub_yb < this_year - 30):
                    return True
            elif re.fullmatch(r'[\d-]{14,}', t):
                if r['pin'] == t.replace('-', ''):
                    return True
            elif t in (load('comps.json')['addr'].get(r['pin']) or '').upper():
                return True
        return False
    return drop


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
    priv = (cc + hold) * (S.get('pts') or 0) / 100       # a set percent of the private money, not a yearly rate. Its base holds holding costs, so it still rises with the months
    all_in = P + cc + R + hold + priv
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
                private_fee=priv,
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
    q = 1 + (S.get('pts') or 0) / 100   # the private-lender fee rides on the buying and holding costs
    if S.get('tax_now') is not None:    # holding tax is today's bill, whatever we pay
        k = 1 + q * (S['close'] / 100 + h * S['hm'] / 1200)
        fixed = q * h * (R * S['hm'] / 1200 + (S['tax_now'] + S['ins']) / 12 + F['holdUtil'])
    else:
        k = 1 + q * (S['close'] / 100 + h * S['hm'] / 1200 + h * S['tax'] / 1200)
        fixed = q * h * (R * S['hm'] / 1200 + S['ins'] / 12 + F['holdUtil'])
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


def smaller_loan(S, y):
    """When the full refinance loan loses money each month: the biggest loan the rent carries at break-even
    (kept each month = 0), and the cash that loan returns (+) or leaves in the deal (-). None if it does not apply."""
    if y['keep'] >= 0 or y['noi'] <= 0 or not y['loan'] or not y['mortgage_year']:
        return None
    loan = y['loan'] * y['noi'] / y['mortgage_year']        # the payment is proportional to the loan
    return dict(loan=loan, pct_of_worth=loan / y['arv'] * 100, cash=loan * (1 - S['rc'] / 100) - y['all_in'])


def verdict(S, y, worst):
    """One plain sentence: does the deal work as entered? Value created comes first, monthly cash second."""
    vc = y['value_created']
    if y['arv'] <= y['price']:
        return 'no', 'Does not work as entered: after the rehab the building would be worth less than the purchase price'
    if vc <= 0:
        return 'no', 'Does not work as entered: it costs more to buy and fix than the building will be worth'
    if y['keep'] < 0:
        # Negative monthly cash at the full loan is a loan-size problem when the work creates real value and the
        # rent covers the running costs: the owner can borrow less. It is a deal problem when the value is thin too.
        if vc >= .15 * y['arv'] and smaller_loan(S, y):
            return 'ok-smaller-loan', 'Works on paper only with a smaller loan: the full refinance loan loses money every month'
        return 'no', 'Does not work as entered: it loses money every month after the refinance'
    if vc < .15 * y['arv']:
        return 'thin', ('Thin as entered: the value created is smaller than the usual miss in the worth number, '
                        'so it could just as easily be zero')
    if worst['keep'] < 0:
        return 'ok-fragile', 'Works on paper, but loses money each month if rents, rate and worth all go wrong together'
    return 'ok', 'Works on paper'


def if_sold(S, y):
    """The same building sold when the work is done, not kept: the worth, less selling costs and the extra months it takes to sell."""
    sell = S.get('sell', EXTRA['sell'])
    costs = y['arv'] * sell / 100
    more = SALE_MONTHS * (y['holding'] / S['hold'] if S['hold'] else 0) * (1 + (S.get('pts') or 0) / 100)
    left = y['arv'] - costs - y['all_in'] - more
    spent = y['all_in'] + more
    return dict(sale_price=y['arv'], selling_costs=costs, selling_pct=sell, extra_holding=more, months=SALE_MONTHS, all_in=y['all_in'],
                left=left, pct_of_spent=left / spent * 100 if spent else 0)


def seller_terms(S, y):
    """Seller terms: part of the price is paid at closing and the rest years later. None unless --carry (or the team number) is set.
    Nothing here feeds the check result: it is the same deal paid for another way."""
    c = S.get('carry') or 0
    if not c:
        return None
    P, yrs, r = y['price'], S['carry_years'], S.get('carry_rate') or 0
    later = P * c / 100
    due = later * (1 + r / 100) ** yrs
    entered = S.get('terms_loan') is not None
    loan = S['terms_loan'] if entered else min(y['loan'], S['ltv'] / 100 * min(P, y['arv']))
    pay = pmt(loan, y['rate'], S['term']) if loan else 0
    cash = loan * (1 - S['rc'] / 100) - (y['all_in'] - later)        # + = left over at closing, - = cash needed at closing
    keep = (y['noi'] - pay * 12) / 12
    aside = due / (yrs * 12)
    m, k = y['rate'] / 1200, min(yrs * 12, S['term'] * 12)
    bal = max(0, loan * (1 + m) ** k - pay * ((1 + m) ** k - 1) / m if m else loan - pay * k)
    owed_then = bal + due
    need = owed_then / (S['ltv'] / 100)
    cover = y['rent_month'] / (pay + (y['tax_full'] + y['insurance']) / 12) if loan else None
    flags = []
    if cash < 0:
        flags.append(f"These terms still need {usd(-cash)} of cash at closing.")
    if keep < 0:
        flags.append(f"The rent does not cover the loan payment: {usd(-keep)} short each month.")
    elif keep < aside:
        flags.append(f"The rent covers the loan payment but not saving for the later part: {usd(aside - keep)} a month short of the "
                     f"{usd(aside)} it takes. The later part then has to come from a refinance or a sale.")
    if loan + later > y['arv']:
        flags.append(f"More is owed on day one ({usd(loan + later)}) than the worth used here ({usd(y['arv'])}).")
    if cover is not None and cover < (S['dmin'] or 1):
        flags.append(f"The lender's income test fails at this loan size: ratio {cover:.2f}, lender wants {S['dmin']:g} or more.")
    return dict(pct_later=c, years=yrs, rate=r, now=P - later, later=later, due=due, loan=loan, loan_entered=entered, payment=pay,
                cash_at_closing=cash, owed_day_one=loan + later, keep=keep, set_aside=aside, keep_after_set_aside=keep - aside,
                loan_balance_then=bal, owed_then=owed_then, worth_needed_then=need,
                growth_needed=((need / y['arv']) ** (1 / yrs) - 1) * 100 if y['arv'] and need > y['arv'] else 0,
                lender_ratio=cover, flags=flags)


def can_wait(sub):
    """What the public record says about whether this seller could take part of the price later. Never a name."""
    if not sub:
        return []
    out = []
    o = (sub.get('more') or {}).get('owner') or {}
    kind = o.get('kind')
    if kind in ('lender', 'government'):
        out.append(f"The tax bill goes to a {'lender' if kind == 'lender' else 'public body'}: those sell for the whole price at closing, not on terms.")
    elif kind == 'company':
        out.append('The tax bill goes to a company: an investor selling a finished or half-finished project usually needs the whole price to pay off its own lender.')
    elif kind in ('person', 'trust', 'estate'):
        out.append({'person': 'The tax bill goes to a person', 'trust': 'The tax bill goes to a trust', 'estate': 'The tax bill goes to an estate'}[kind]
                   + ': the kind of seller who can agree to wait, if little or nothing is still owed on the building.')
    h = sub.get('sale_history') or []
    if h and h[0].get('date'):
        yrs = (dt.date.today() - dt.date.fromisoformat(h[0]['date'][:10])).days / 365.25
        out.append(f"Last recorded sale or transfer: {h[0]['date'][:10]} ({yrs:.0f} years ago). " + ('A recent buyer may still owe most of a mortgage.' if yrs < 7 else
                   'An owner this long may have little or no mortgage left.'))
    else:
        out.append('No recorded sale in the county file (it starts in 1999): likely the same owner for 25 years or more, who may have little or no mortgage left.')
    out.append('Whether a mortgage is still owed, and how much, is not in open data: search the PIN at the Cook County Clerk recordings.')
    return out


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


TEAM_KEYS = {
    'rehab_light': 'rehab $ per sq ft, light (paint and floors)', 'rehab_medium': 'rehab $ per sq ft, medium (plus kitchens and baths)',
    'rehab_full': 'rehab $ per sq ft, full (plus systems, roof, windows)', 'rehab_gut': 'rehab $ per sq ft, gut',
    'tier': 'rehab level to assume when none is given: light, medium, full or gut', 'cont': 'rehab cushion %',
    'hold': 'months to rehab and rent', 'hm': 'short-term loan rate %', 'close': 'buy closing costs %',
    'ltv': 'refinance loan % of worth', 'rate': 'refinance rate %', 'term': 'loan years', 'rc': 'refinance costs % of loan',
    'dmin': 'lender minimum coverage ratio', 'vac': 'vacancy %', 'mgmt': 'management % of collected rent',
    'mnt': 'repairs % of rent', 'capex': 'big-ticket reserve % of rent', 'gal': 'water gallons per unit per month',
    'other': 'common electric and other $ per month', 'capr': 'cap rate % for the income cross-check',
    'basis': 'rent table: s8 (Section 8 voucher) or mkt (market)', 'beds': 'bedrooms per unit when the listing does not say',
    'carry': 'seller terms: % of the price the seller is paid later (0 = no seller terms)',
    'carry_years': 'seller terms: years until the later part is due', 'carry_rate': 'seller terms: yearly interest % on the later part',
    'pts': 'private lender fee: a set % of the buying and holding costs, not a yearly rate (0 = none)',
    'sell': 'selling costs % of the sale price, for the sell-it view',
}
# Inputs the web page does not have, so their defaults live here and not in data/facts.json. carry and pts are off until set.
# sell 7% is an allowance: about 5% agent commission (negotiable), 0.45% seller transfer taxes (Illinois $0.50, Cook County $0.25
# and the seller's $1.50 part of Chicago's tax, each per $500 of price), and the rest title and attorney. Set your own with --sell.
EXTRA = {'carry': 0, 'carry_years': None, 'carry_rate': 0, 'pts': 0, 'sell': 7.0}
SALE_MONTHS = 2      # extra months of holding while a finished building is listed and closed, in the sell-it view
LAND = {'100': 'vacant land', '190': 'a minor improvement on vacant land', '200': 'residential land', '201': 'a garage',
        '241': 'vacant land held with the house next door'}
TEAM_TEXT = {'tier': ('light', 'medium', 'full', 'gut'), 'basis': ('s8', 'mkt')}


def team():
    """Numbers the team gave (data/team.json, written by `deal.py team set`). Each replaces a public default in
    every run until it is cleared, and the report names who gave it. No file = public defaults only."""
    if 'team' not in _cache:
        p = DATA / 'team.json'
        try:
            d = json.loads(p.read_text()) if p.exists() else {}
        except ValueError:
            raise SystemExit('data/team.json is not valid JSON. Fix it, or delete it to go back to the public defaults.')
        _cache['team'] = {k: v for k, v in (d.get('numbers') or {}).items()
                          if k in TEAM_KEYS and isinstance(v, dict) and v.get('value') is not None}
    return _cache['team']


def team_who(v):
    return ', '.join(x for x in (v.get('who'), v.get('when')) if x) or 'no name given'


def defaults():
    F = load('facts.json')['DEF']
    d = dict(F['start'])
    for k in ('ca', 'arvo', 'basis', 'tier', 'units', 'sf', 'price'):
        d.pop(k, None)
    for k, v in team().items():
        if k in d:
            d[k] = v['value']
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
    T = team()
    g = lambda k: getattr(a, k, None) if getattr(a, k, None) is not None else (T.get(k) or {}).get('value', EXTRA[k])
    if g('carry'):
        if not 0 < g('carry') < 100:
            bad.append('--carry is the percent of the price the seller is paid later: 1 to 99')
        if not g('carry_years') or not 0 < g('carry_years') <= 40:
            bad.append('seller terms need the years until the later part is due: add --carry-years N (1 to 40), or save it once '
                       'with: deal.py team set carry_years N')
        if not 0 <= g('carry_rate') <= 30:
            bad.append('--carry-rate is a yearly percent, 0 to 30')
    if getattr(a, 'loan', None) is not None and (not g('carry') or a.loan < 0):
        bad.append('--loan is the loan taken at closing on seller terms: use it with --carry PCT --carry-years N')
    if not 0 <= g('pts') <= 100:
        bad.append('--pts is a flat percent fee, 0 to 100')
    if not 0 <= g('sell') < 50:
        bad.append('--sell is selling costs as a percent of the sale price, 0 to 49')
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
    T = team()
    used = {k: team_who(T[k]) for k in S if k in T and getattr(a, k, None) is None}   # team numbers in effect in this run
    for k in list(S):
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
    tier = a.rehab or (T.get('tier') or {}).get('value') or F['start']['tier']
    S['tier'] = tier
    S['psf'] = a.rehab_psf if a.rehab_psf is not None else (T.get('rehab_' + tier) or {}).get('value', F['rehab'][tier])
    S['rehab_total'] = a.rehab_total
    for k in EXTRA:                  # seller terms, the flat private-lender fee, selling costs: typed in, else the team's, else off
        v = getattr(a, k, None)
        if v is None and k in T:
            v = T[k]['value']
            used[k] = team_who(T[k])
        S[k] = EXTRA[k] if v is None else v
    S['typed'] = [k for k in EXTRA if getattr(a, k, None) is not None]
    if not S['carry']:
        used.pop('carry_years', None)
        used.pop('carry_rate', None)
    S['terms_loan'] = getattr(a, 'loan', None)
    if a.rehab_psf is None and a.rehab_total is None and 'rehab_' + tier in T:
        used['psf'] = team_who(T['rehab_' + tier])
    if not a.rehab and 'tier' in T:
        used['tier'] = team_who(T['tier'])
    if not a.beds and 'beds' in T:
        used['beds'] = team_who(T['beds'])
    if not a.basis and not a.rents and 'basis' in T:
        used['basis'] = team_who(T['basis'])
    S['team'] = used
    beds = [int(x) for x in a.beds.split(',')] if a.beds else [int((T.get('beds') or {}).get('value') or F['beds'])] * units
    if len(beds) == 1:
        beds = beds * units
    beds = (beds + [beds[-1]] * units)[:units]
    basis = a.basis or (T.get('basis') or {}).get('value') or F['start']['basis']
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

def soda(base, ds, where, select=None, order=None, limit=500, group=None):
    p = {'$where': where, '$limit': str(limit)}
    if group:
        p['$group'] = group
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
    if urllib.parse.urlsplit(s if '//' in s else 'https://' + s).hostname == 'redf.in':   # only this host is ever contacted
        s = s if '//' in s else 'https://' + s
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


QUICK = False     # set by `screen` for its first pass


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
                if hits:
                    # "71st Pl" and "71st St" are different streets. If the street as typed exists, the match
                    # on a different street type is another building, not a spelling difference.
                    street = ' '.join(a.split()[1:])
                    real = soda(COOK, '78yw-iddh', f"upper(cmpaddabrv) like '% {street}' AND post_comm='CHICAGO'",
                                select='cmpaddabrv', limit=1)
                    found = ', '.join(sorted({f"{h['cmpaddabrv']} (PIN {h['pin']})" for h in hits})[:4])
                    if real:
                        raise SystemExit(f'Cook County has no parcel recorded at "{a}". {street} is a real street, and the only '
                                         f'match by house number is on a different one: {found}. That is probably a different '
                                         'building, so nothing was run. The building may be recorded under a neighboring number: '
                                         'find its 14-digit PIN on the listing or at cookcountyassessoril.gov and use --pin.')
                    notes.append(f'The county has no "{a}". It records this address as {hits[0]["cmpaddabrv"]}; that parcel was '
                                 'used. Check the PIN against the listing.')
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
        kind = LAND.get(re.sub(r'\D', '', str(u.get('class') or '')))
        notes.append((f"The county classes this parcel as {kind} (class {u.get('class')}), not a building. If the building is on the "
                      'parcel next door, run its PIN. ' if kind else '') +
                     'The Assessor has no residential-characteristics record for this parcel (class '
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
    if QUICK:      # screening pass: county record only, the slower city portal is left for the short list
        out.update(city={}, zoning=None, footprint={}, more={}, quick=True)
        out['size'] = size_evidence(out)
        return out
    with ThreadPoolExecutor(4) as ex:      # city records, zoning, footprint and the smaller records at the same time
        jc = ex.submit(city_records, addr) if addr else None
        jm = ex.submit(more_records, addr, pin)
        jz = ex.submit(zoning, out['lat'], out['lon']) if has_pt else None
        jf = ex.submit(footprint, out['lat'], out['lon'], addr) if has_pt else None
        out['city'] = jc.result() if jc else {}
        out['zoning'] = jz.result() if jz else None
        out['footprint'] = jf.result() if jf else {}
        out['more'] = jm.result()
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


GOV = re.compile(r'CITY OF CHICAGO|COOK COUNTY|LAND BANK|CCLBA|CHICAGO HOUSING AUTH|STATE OF ILLINOIS|BOARD OF ED|UNITED STATES')
BANKY = re.compile(r'\b(OF|NA|N A|NATIONAL|SAVINGS|STATE|TRUST|FEDERAL|FSB|US|U S|FIRST|THIRD|COMMUNITY|AMERICA\w*|CHASE|PNC|HUNTINGTON|BMO|HARRIS)\b')
LENDER = re.compile(r'CITIBANK|SAVINGS|MORTGAGE|\bMTG\b|LOAN SERVIC|HOME LOAN|\bLOANS\b|FANNIE MAE|FREDDIE MAC|FEDERAL NATIONAL|FEDERAL HOME|'
                    r'SECRETARY OF|CREDIT UNION|SERVICING|SERVICER|TRUST COMPANY|WELLS FARGO|JPMORGAN|DEUTSCHE|NATIONAL ASS|\bFSB\b')
ESTATE = re.compile(r'\bESTATE OF\b|\bEST OF\b|\bHEIRS\b|\bDECEASED\b|\bDECD\b')
TRUSTY = re.compile(r'\bTRUST\b|\bTRUSTEE\b|\bTTEE\b|\bTRST\b|\bTR\b')
COMPANY = re.compile(r'\b(LLC|L\.L\.C|INC|CORP|CORPORATION|COMPANY|LP|LLP|LTD|FUND|GROUP|HOLDINGS?|PROPERTY|PROPERTIES|INVEST\w*|CAPITAL|REALTY|'
                     r'ENTERPRISES?|PARTNERS|VENTURES|MANAGEMENT|MGMT|DEVELOPMENT|HOMES|ASSOCIATES|CHURCH OF|BAPTIST|LUTHERAN|METHODIST|MINISTR\w+)\b')
# a name is shown only when it holds a word no person is called: a first name like Loan or Na, or a surname like Church or Bank, never prints
SURE = re.compile(r'\b(LLC|L\.L\.C|INC|CORP|CORPORATION|COMPANY|LLP|LTD|FUND|GROUP|HOLDINGS?|PROPERTIES|INVEST\w*|CAPITAL|REALTY|ENTERPRISES?|'
                  r'PARTNERS|VENTURES|MANAGEMENT|MGMT|DEVELOPMENT|ASSOCIATES|ASSOCIATION|AUTHORITY|NATIONAL|FEDERAL|SAVINGS|MORTGAGE|SERVICING|'
                  r'CITIBANK|JPMORGAN|DEUTSCHE|COUNTY|MINISTR\w+)\b|CITY OF|CREDIT UNION|FANNIE MAE|FREDDIE MAC|SECRETARY OF|LAND BANK|BANK OF')


def owner_kind(name):
    """Who the tax bill goes to, as a kind. A person's name is never shown or kept; an organization's is (see owner_name)."""
    n = ' '.join((name or '').upper().split())
    if not n:
        return None
    if ESTATE.search(n):
        return 'estate'
    if GOV.search(n):
        return 'government'
    if LENDER.search(n) or (re.search(r'\bBANK\b', n) and BANKY.search(n)):
        return 'lender'
    if TRUSTY.search(n):
        return 'trust'
    return 'company' if COMPANY.search(n) else 'person'


def owner_name(name):
    """The mailing name, only for an organization and only when the name holds a word that is never a person's."""
    n = ' '.join((name or '').upper().split())
    return n if owner_kind(n) in ('government', 'lender', 'company') and SURE.search(n) else None


def shown_name(n):
    """The county cuts mailing names at 22 letters: a cut name is shown as cut."""
    return n + '...' if len(n or '') >= 22 else (n or '')


def mail_facts(x):
    """Who a county tax bill goes to and where, from one row of the county address file. A person's name is never kept."""
    first3 = lambda t: ' '.join(re.sub(r'[^A-Z0-9 ]', ' ', (t or '').upper()).split()[:3])
    same = bool(x.get('mail_address_full')) and first3(x.get('mail_address_full')) == first3(x.get('prop_address_full'))
    z, st = (x.get('mail_address_zipcode_1') or '').strip(), (x.get('mail_address_state') or '').strip().upper()
    in_il = (z[:2] in ('60', '61', '62')) if z[:2].isdigit() else (st == 'IL' if st else None)
    city = ' '.join((x.get('mail_address_city_name') or '').split())
    return dict(year=x.get('year'), kind=owner_kind(x.get('mail_address_name')), name=owner_name(x.get('mail_address_name')),
                at_building=same, in_illinois=True if same else in_il,
                # the county cuts city names at 12 letters: a cut name is left out rather than printed wrong
                city=title(city) if in_il and not same and 0 < len(city) < 12 else None,
                state=st if in_il is False and st and st != 'IL' else None)


def mail_where(o):
    """Where the tax bill goes, in words. The county's state field can be wrong (a Texas ZIP marked IL), so the ZIP decides."""
    if not o:
        return ''
    if o.get('at_building'):
        return 'at the building'
    if o.get('in_illinois') is False:
        return 'out of state' + (f" ({o['state']})" if o.get('state') else '')
    return f"in {o['city']}, IL" if o.get('city') else 'at another address'


def more_records(addr, pin=None):
    """Four more public records, one small query each. None of them changes a number; any that fails is reported, never fatal.
    hearings: City administrative-hearing cases at the address and the fine imposed in each (not whether it was paid).
    scofflaw: the City's Building Code Scofflaw List (buildings in Circuit Court for serious, chronic violations).
    historic: an Orange or Red rating in the Chicago Historic Resources Survey (a demolition permit is held for review).
    owner:    who the county mails the tax bill to, as a kind (person, company, lender, trust, estate, government), and where."""
    out, jobs = {}, []
    m = re.match(r'(\d+)\s+([NSEW])\s+(.+?)\s+(\w+)$', (addr or '').upper())
    if m:
        num, d, name, suf = m.groups()
        q = name.replace("'", "''")

        def hearings():
            try:
                rows = soda(CHI, '6br9-quuz', f"street_number='{num}' AND street_direction='{d}' AND upper(street_name)='{q}'",
                            'docket_number,issuing_department,hearing_date,case_disposition,imposed_fine,admin_costs,street_type',
                            'hearing_date DESC', 1000)
                cases = {}
                for x in rows:
                    if (x.get('street_type') or suf).upper() != suf:      # 71st Pl is not 71st St
                        continue
                    c = cases.setdefault(x.get('docket_number') or '?', dict(dept=(x.get('issuing_department') or '').title(), fine=0.0, costs=0.0,
                                                                             date=(x.get('hearing_date') or '')[:10], result=x.get('case_disposition') or ''))
                    # the fine is the case's, repeated on each of its violation rows: count it once
                    c['fine'] = max(c['fine'], float(x.get('imposed_fine') or 0))
                    c['costs'] = max(c['costs'], float(x.get('admin_costs') or 0))
                if len(rows) >= 1000:
                    raise ValueError('more than 1,000 violation rows at this address: read the hearing cases on the City data portal')
                cs = sorted(cases.values(), key=lambda c: c['date'], reverse=True)
                out['hearings'] = dict(cases=len(cs), buildings=sum(1 for c in cs if c['dept'] == 'Buildings'), fines=sum(c['fine'] for c in cs),
                                       costs=sum(c['costs'] for c in cs), latest=cs[0]['date'] if cs else None,
                                       first=cs[-1]['date'] if cs else None, against=sum(1 for c in cs if c['result'] in ('Liable', 'Default')),
                                       list=cs[:6])
            except Exception as e:
                out['hearings_error'] = str(e)[:120]

        def scofflaw():
            try:
                # the list gives one address and often a range ("7945-7955 S DREXEL AVE"): match the number inside the range, same side of the street
                rows = soda(CHI, 'crg5-4zyp', f"upper(address) like '% {d} {q} %' OR upper(secondary_address) like '% {d} {q} %' "
                            f"OR upper(tertiary_address) like '% {d} {q} %'",
                            'address,secondary_address,tertiary_address,circuit_court_case_number,building_list_date', 'building_list_date DESC', 2000)
                if len(rows) >= 2000:
                    raise ValueError('too many scofflaw rows on this street to read')
                hits = []
                for x in rows:
                    for t in (x.get('address'), x.get('secondary_address'), x.get('tertiary_address')):
                        g = re.match(rf'(\d+)(?:\s*-\s*(\d+))?\s+{d}\s+{re.escape(name)}\s+(\w+)', (t or '').upper())
                        if not g or g.group(3) != suf:
                            continue
                        lo, hi = int(g.group(1)), int(g.group(2) or g.group(1))
                        if lo <= int(num) <= max(lo, hi) and lo % 2 == int(num) % 2 and x not in hits:
                            hits.append(x)
                if hits:
                    # the data set keeps every twice-a-year list since 2021: say whether the building is on the newest one
                    day = lambda x: (x.get('building_list_date') or '')[:10]
                    newest = max([day(x) for x in soda(CHI, 'crg5-4zyp', 'building_list_date is not null', 'building_list_date',
                                                      'building_list_date DESC', 1)] or [''])      # no date back: current is unknown
                    last = max(hits, key=day)
                    out['scofflaw'] = dict(case=last.get('circuit_court_case_number'), first=min(day(x) for x in hits), latest=day(last),
                                           current=(day(last) == newest) if newest else None, newest_list=newest or None)
                else:
                    out['scofflaw'] = None
            except Exception as e:
                out['scofflaw_error'] = str(e)[:120]

        def historic():
            try:
                rows = soda(CHI, '2u8t-236p', f"bldg_pre_d='{d}' AND upper(bldg_st_name)='{q}'", 'bldg_f_add,bldg_t_add,bldg_st_type,color,demolished', None, 3000)
                if len(rows) >= 3000:
                    raise ValueError('too many survey rows on this street to read')
                hit = None
                for x in rows:
                    try:
                        lo, hi = int(float(x.get('bldg_f_add') or 0)), int(float(x.get('bldg_t_add') or 0))
                    except ValueError:
                        continue
                    if lo <= int(num) <= max(hi, lo) and (lo % 2 == int(num) % 2) and (x.get('bldg_st_type') or suf).upper() == suf \
                            and (x.get('demolished') or 'N').upper() != 'Y':
                        hit = (x.get('color') or '').title()
                        break
                out['historic'] = hit
            except Exception as e:
                out['historic_error'] = str(e)[:120]
        jobs += [hearings, scofflaw, historic]
    else:
        for k in ('hearings', 'scofflaw', 'historic'):      # nothing to search by: say so, never stay silent
            out[k + '_error'] = 'the street address could not be read'
    if pin:
        def owner():
            try:
                rows = soda(COOK, '3723-97qp', f"pin='{pin}'", 'year,prop_address_full,mail_address_name,mail_address_full,mail_address_city_name,'
                            'mail_address_state,mail_address_zipcode_1', 'year DESC', 1)
                if rows:
                    x = rows[0]
                    first3 = lambda t: ' '.join(re.sub(r'[^A-Z0-9 ]', ' ', (t or '').upper()).split()[:3])
                    out['owner'] = mail_facts(x)
                    # a side lot or a garage on its own parcel number, billed to the same name at the same mailing address
                    try:
                        squash = lambda t: ' '.join((t or '').upper().split())
                        nm, ml = squash(x.get('mail_address_name')), first3(x.get('mail_address_full'))
                        found = []
                        if nm and ml:
                            blk = soda(COOK, '3723-97qp', f"pin like '{pin[:7]}%' AND year='{x.get('year')}'",
                                       'pin,prop_address_full,mail_address_name,mail_address_full', 'pin', 1000)
                            if len(blk) >= 1000:
                                raise ValueError('too many parcels on this block to read')
                            twin = [b for b in blk if b.get('pin') and b['pin'] != pin and b['pin'][10:] == '0000'
                                    and squash(b.get('mail_address_name')) == nm and first3(b.get('mail_address_full')) == ml][:20]
                            if twin:
                                cls = {}
                                for c in soda(COOK, 'pabr-t5kh', 'pin in (' + ','.join(f"'{b['pin']}'" for b in twin) + ')',
                                              'pin,class,year', 'year DESC', 400):
                                    cls.setdefault(c.get('pin'), re.sub(r'\D', '', str(c.get('class') or '')))
                                found = [dict(pin=b['pin'], what=LAND[cls[b['pin']]], address=title(squash(b.get('prop_address_full'))) or None)
                                         for b in twin if cls.get(b['pin']) in LAND]
                        out['next_door'] = found
                    except Exception as e:
                        out['next_door_error'] = str(e)[:120]
                else:
                    out['owner'] = None
            except Exception as e:
                out['owner_error'] = str(e)[:120]
        jobs.append(owner)
    else:
        out['owner_error'] = 'no PIN to look up'
    with ThreadPoolExecutor(4) as ex:      # four small queries at once: about 8 seconds, not 16
        list(ex.map(lambda f: f(), jobs))
    return out


def more_lines(sub):
    """The `more_records` facts as report lines: (text, tag kind, source)."""
    m = (sub or {}).get('more') or {}
    L = []
    o = m.get('owner')
    if o and o.get('kind'):
        where = mail_where(o)
        who = dict(person='a person', company='a company', lender='a bank or loan servicer', trust='a trust or land trust',
                   estate='an estate', government='a public body')[o['kind']] + (f" ({shown_name(o['name'])})" if o.get('name') else '')
        read = dict(person='The owner likely lives there or runs it from there' if o.get('at_building')
                    else 'The bill is mailed away from the building, so the owner likely does not live in it',
                    company='The seller is likely an investor, who knows what renovated buildings resell for',
                    lender='It was likely taken back by a lender, or a lender pays its taxes; ask which. Lender sales are usually as-is',
                    trust='Who is behind a trust is not in open data', estate='The owner has likely died; ask who can sign and whether a court must approve',
                    government='A public owner sells by its own rules')[o['kind']]
        L.append((f"Tax bill ({o.get('year')}) goes to {who} {where}. {read}.", 'V', 'Cook County Assessor mailing file; it can lag a sale'))
    elif m.get('owner_error'):
        L.append((f"Who the tax bill goes to: lookup failed ({m['owner_error']}).", 'U', 'not checked'))
    elif o:
        L.append(('Who the tax bill goes to: the county record has no mailing name.', 'U', 'not in the data'))
    elif 'owner' in m:
        L.append(('Who the tax bill goes to: no record for this PIN in the county mailing file.', 'U', 'not in the data'))
    h = m.get('hearings')
    if h and h.get('cases'):
        span = h['first'][:4] if h['first'][:4] == h['latest'][:4] else f"{h['first'][:4]} to {h['latest'][:4]}"
        L.append((f"City hearing cases at this address: {h['cases']} ({h['buildings']} from the Department of Buildings), {span}; "
                  f"{h['against']} decided against the respondent; fines imposed {usd(h['fines'])}"
                  + (f" plus {usd(h['costs'])} costs" if h.get('costs') else '')
                  + '. The fines are owed by whoever was named, but an unpaid judgment can be recorded against the building: '
                  'ask the title company for a judgment and lien search. Whether they were paid is not in the data.',
                  'V', 'City of Chicago, Department of Administrative Hearings'))
    elif h is not None:
        L.append(('City hearing cases at this address: none on record.', 'V', 'City of Chicago, Department of Administrative Hearings'))
    elif m.get('hearings_error'):
        L.append((f"City hearing cases: lookup failed ({m['hearings_error']}).", 'U', 'not checked'))
    sc = m.get('scofflaw')
    if sc and sc.get('current'):
        L.append((f"On the City's Building Code Scofflaw List (the {sc['latest']} list, first listed {sc['first']}; Circuit Court case {sc['case']}): "
                  'serious, chronic code violations, in court. Get the case file and the latest order before anything else.',
                  'V', 'City of Chicago'))
    elif sc and sc.get('current') is None:
        L.append((f"On a City Building Code Scofflaw List ({sc['first']} to {sc['latest']}; Circuit Court case {sc['case']}). Whether it is on the "
                  'newest list could not be read: look it up on the City data portal, and get the case file.', 'U', 'newest list not read'))
    elif sc:
        L.append((f"Was on the City's Building Code Scofflaw List ({sc['first']} to {sc['latest']}; Circuit Court case {sc['case']}) and is not on the "
                  f"newest list ({sc['newest_list']}). Ask how the case ended.", 'V', 'City of Chicago'))
    elif m.get('scofflaw_error'):
        L.append((f"Building Code Scofflaw List: lookup failed ({m['scofflaw_error']}).", 'U', 'not checked'))
    if m.get('historic') in ('Orange', 'Red'):
        L.append((f"Rated {m['historic']} in the Chicago Historic Resources Survey: a demolition permit is held for up to 90 days of review. "
                  'Renovation permits are not held.', 'V', 'City of Chicago'))
    elif m.get('historic_error'):
        L.append((f"Historic survey rating: lookup failed ({m['historic_error']}).", 'U', 'not checked'))
    for p in m.get('next_door') or []:
        L.append((f"The same tax-bill name and mailing address also get the bill for {p['what']} on this block: PIN {p['pin']}"
                  + (f" ({p['address']})" if p.get('address') else '') + '. A listing, a contract or an auction notice that names one parcel '
                  'number covers only that one: ask whether this parcel is in the sale.', 'V', 'Cook County parcel addresses and classes'))
    if m.get('next_door_error'):
        L.append((f"Side lot or garage on its own parcel number: lookup failed ({m['next_door_error']}).", 'U', 'not checked'))
    return L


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
        by_n = {}
        for src, n in stories_seen.items():          # one row per story count, naming every source that gives it
            by_n.setdefault(n, []).append(src)
        for n, srcs in by_n.items():
            src = ' and '.join(srcs)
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
DANGER = r'WRECK|DANGER|VACANT B|ABDN|ABANDON|MUST BOARD|BOARD UP|WATCHMAN|DEMOLI|UNSAFE|IMMINENT|COLLAPS|FIRE DAMAGE'   # a vacant or dangerous building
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


def with_all_comps(S, e):
    """When comps were left out: the check result with every comp back in, so a result that only got better
    because comps were removed cannot stand alone. None when nothing was dropped or a worth number was typed in."""
    dr = (e or {}).get('dropped')
    if not dr or not dr['n'] or not dr.get('arv_with_all') or S.get('arv_manual'):
        return None
    S2 = dict(S, arv=dr['arv_with_all'])
    y2 = calc(S2)
    kind, line = verdict(S2, y2, calc(S2, SCEN[-1][1]))
    return dict(result=kind, sentence=line, arv=y2['arv'], value_created=y2['value_created'], keep=y2['keep'])


def comp_quality(e, sub_sf=None, sub_yb=None):
    """How much the worth number leans on weak comps: flips that are newer buildings or a very different size."""
    d = e.get('mile') or e.get('area')
    if not d:
        return None
    this_year = dt.date.today().year
    fl = d.get('flips') or []
    newer = sum(1 for r in fl if r.get('yb') and r['yb'] >= this_year - 30 and (not sub_yb or sub_yb < this_year - 30))
    size = sum(1 for r in fl if sub_sf and r.get('sf') and not .67 <= r['sf'] / sub_sf <= 1.5)
    return dict(flips=len(fl), newer_building=newer, size_off=size, from_flips=d.get('basis') == 'flips',
                where='within 1 mile' if e.get('mile') else 'in the community area')


RENO_WORDS = re.compile(r'DRYWALL|KITCHEN|BATHROOM|FLOORING|CABINET|INTERIOR (?:ALTER|RENOV|REMODEL|REHAB|DEMO)|REHAB|REMODEL|GUT ', re.I)


def renovated_since_sale(sub):
    """Interior renovation permits filed since the last recorded sale (or in the last 8 years when no sale is on record).
    A sign the building may already be renovated, in which case its asking price, not the comps, is the evidence of worth."""
    pm = ((sub or {}).get('city') or {}).get('permits') or []
    sales = [x for x in (sub or {}).get('sale_history') or [] if x.get('date')]
    last = max((x['date'] for x in sales), default='')
    floor = max(last, f'{dt.date.today().year - 8}-01-01')
    hits = [x for x in pm if (x.get('date') or '') >= floor and RENO_WORDS.search(x.get('what') or '')]
    if not hits:
        return None
    hits.sort(key=lambda x: x['date'], reverse=True)
    cost = sum(float(x.get('cost') or 0) for x in hits)
    return dict(n=len(hits), since=last or None, latest=hits[0]['date'], what=(hits[0].get('what') or '')[:110].strip(), reported_cost=cost)


def story_lean(sub, units, arv=None):
    """Measured lean of the worth number on flips with this unit count and county story count (scripts/studies.py stories).
    Returned only when that group has 15 or more flips and leans 5% or more: a note beside the number, never a change to it."""
    k = (sub or {}).get('stories_county')
    if not k or not units:
        return None
    T = load('facts.json')['DEF'].get('story_lean') or {}
    g = 'under2' if k < 2 else '2' if k == 2 else '3plus'
    d, base = T.get(f'{int(units)}:{g}'), T.get(f'{int(units)}:2')
    if not d or d['n'] < 15 or abs(d['lean']) < 5:
        return None
    out = dict(d, units=int(units), stories=sub.get('stories_county_text') or f'{k:g} story',
               group={'under2': 'under 2 stories', '3plus': '3 stories or more', '2': '2 stories'}[g], two_story=base)
    if arv:
        out['arv_at_lean'] = round(arv / (1 + d['lean'] / 100), -3)
    return out


def story_text(sl):
    if not sl:
        return ''
    hi = sl['lean'] > 0
    t = (f"**Story count:** the county records this as a {sl['stories']} building. On the {sl['n']} renovated {sl['units']}-unit flips "
         f"the county records at {sl['group']}, this method ran a middle {abs(sl['lean']):g}% {'high' if hi else 'low'} "
         f"(typical miss {sl['miss']:g}%)")
    if sl.get('two_story'):
        b = sl['two_story']
        t += f"; on the {b['n']} recorded at 2 stories it ran {abs(b['lean']):g}% {'high' if b['lean'] > 0 else 'low'}"
    t += f". Read the worth number as more likely {'high' if hi else 'low'} than {'low' if hi else 'high'}"
    if sl.get('arv_at_lean'):
        t += f": at that lean it is about {usd(sl['arv_at_lean'])}"
    return t + f". {sl['n']} buildings is a small sample, so the number itself is not changed. Estimate (measured: scripts/studies.py stories)"


def split_info(e):
    """When the 1-mile number and the community-area number differ by 20% or more of their average, the worth number is
    much less sure (scripts/backtest.py split). Returns what to show, or None. Added Dec 12, 2026 after 4452 S Shields Ave."""
    m, a = ((e or {}).get('mile') or {}), ((e or {}).get('area') or {})
    if not (e and e.get('arv') and m.get('value') and a.get('value')):
        return None
    gap = abs(m['value'] - a['value']) / ((m['value'] + a['value']) / 2)
    if gap < .2:
        return None
    return dict(gap=gap, mile=m, area=a, test=load('comps.json')['meta'].get('backtest', {}).get('split'))


def split_text(sp):
    t = (f"**The two sets of sales disagree:** the {sp['mile']['n_sales']} sales within 1 mile say {usd(sp['mile']['value'])}; "
         f"the {sp['area']['n_sales']} sales in the community area say {usd(sp['area']['value'])}, {sp['gap']:.0%} apart. The worth number is their average")
    b = sp.get('test')
    if b:
        mi, ar = b['apart_mile']['med_abs'], b['apart_area']['med_abs']
        better = (f"the community-area number alone came closer (typical miss {ar:g}%, against {mi:g}% for 1 mile)" if ar < mi else
                  f"the 1-mile number alone came closer (typical miss {mi:g}%, against {ar:g}% for the community area)")
        t += (f". On {b['apart']['n']} real flips where the two disagreed this much (each hidden in turn), the average missed by a typical "
              f"{b['apart']['med_abs']:g}% ({b['apart']['in25']}% within 25%), against {b['agree']['med_abs']:g}% ({b['agree']['in25']}%) when they agree; "
              + better)
    return t + ('. Open the closest sales below and decide which ones match this building: then re-run with --arv, '
                'or leave out the ones that do not match with --drop-comps. Estimate (scripts/backtest.py split)')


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
    st = seller_terms(S, y)
    if st:
        w('')
        w(f"**On the seller terms entered** ({st['pct_later']:g}% of the price paid in year {st['years']:g}): "
          + (f"{usd(st['cash_at_closing'])} left at closing" if st['cash_at_closing'] >= 0 else f"{usd(-st['cash_at_closing'])} of cash needed at closing")
          + f", {usd(st['keep'])} kept each month after the loan, and {usd(st['due'])} due to the seller in year {st['years']:g}. "
          'Details in "Seller terms" below. Estimate.')
    wa = with_all_comps(S, e)
    if wa and wa['result'] != kind:
        w('')
        w(f"**That is with {e['dropped']['n']} comp{'s' if e['dropped']['n'] != 1 else ''} left out. With every comp in, the check result is: "
          f"{wa['sentence']}** (worth {usd(wa['arv'])}, value created {usd(wa['value_created'])}). The two results differ, so the answer "
          'depends on whether leaving those sales out is justified by the records. Until it is, the result with every comp in stands.')
    sl = smaller_loan(S, y)
    if sl:
        w('')
        w(f"At the full loan of {usd(y['loan'])} the building loses {usd(-y['keep'])} a month. The biggest loan the rent carries at "
          f"break-even is about {usd(round(sl['loan'], -3))} ({sl['pct_of_worth']:.0f}% of worth). With that loan "
          + (f"{usd(sl['cash'])} still comes back out at the refinance" if sl['cash'] >= 0 else f"{usd(-sl['cash'])} of cash stays in the deal")
          + ' and the monthly cash is zero. Estimate.')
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
    sp = None if S.get('arv_manual') else split_info(e)
    if sp:
        w(f"| Worth after rehab | {usd(y['arv'])} (less sure than usual: the two sets of sales behind it disagree, see below) | {arv_tag} |")
    else:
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
        dr = e.get('dropped')
        if dr is not None:
            w('')
            if dr['n']:
                w(f"**Left out at your request ({dr['n']}):** " + '; '.join(dr['names']) + f". With every comp in, the worth number is "
                  f"{usd(dr['arv_with_all']) if dr['arv_with_all'] else 'not available'}; with these left out it is {usd(e['arv']) if e.get('arv') else 'not available'}. "
                  'Tested on 153 resales the method had not seen: leaving out newer buildings as a rule gives about the same accuracy '
                  '(typical miss 11.0% against 11.2%, 80% against 82% within 25%), so it is a judgment call per building, not a fix.')
                if dr['weaker']:
                    w('')
                    w(f"**Weaker basis after leaving them out:** fewer than 3 renovated resales are left {' and '.join(dr['weaker'])}, so that "
                      'part of the number now comes from the top-quarter line of all sales there (or drops out), not from renovated resales. '
                      'Treat the new worth number as less reliable than the one with every comp in, and do not let a result '
                      'that got better only because comps were removed stand as the answer.')
            else:
                w('**Nothing was left out:** no comp behind this number matched what you asked to drop.')
    acc = accuracy_text(e)
    if acc:
        w('')
        w(acc)
    if sp:
        w('')
        w(split_text(sp))
        S['unverified'].append(f"Worth: the sales within 1 mile ({usd(sp['mile']['value'])}) and in the community area ({usd(sp['area']['value'])}) "
                               f"disagree by {sp['gap']:.0%}. Walk the closest comps and decide which match this building.")
    slt = story_text(story_lean(sub, S.get('units'), y.get('arv'))) if e else ''
    if slt:
        w('')
        w(slt)
        S['unverified'].append(slt.split('. Read the worth')[0].replace('**Story count:** ', 'Story count: ') + '. The worth number may be '
                               + ('high' if 'more likely high' in slt else 'low') + ' for that reason: walk the closest comps.')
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
        for text, kind, src in more_lines(sub):
            w(f"- {text} · {V(src) if kind == 'V' else U(src)}")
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
              + ('added to the rehab below' if S.get('viol_add')
                 else 'nothing here has a public price, so the rehab below does NOT include this work: get a bid' if not vi['total']
                 else 'NOT added: a total rehab budget was entered, so make sure it covers these' if S.get('rehab_total') is not None
                 else 'NOT added (left out with --no-violation-costs)') + ' |')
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
    tm = S.get('team') or {}

    def TG(keys, fallback):
        """The basis tag for an input: the team's number when one is in effect, else the public default's tag."""
        hit = [k for k in keys if k in tm]
        return E('team number: ' + tm[hit[0]]) if hit else fallback
    if tm:
        w(f"Team numbers in effect ({len(tm)}): " + '; '.join(f"{k} ({v})" for k, v in tm.items())
          + '. They replace the public defaults. See them with `deal.py team`, remove one with `deal.py team clear NAME`.')
        w('')
    w('## Money in')
    w('| | | Basis |')
    w('|---|---:|---|')
    w(f"| Purchase price | {usd(y['price'])} | {U('entered: the asking or offer price')} |")
    w(f"| Buy closing costs ({S['close']:g}%) | {usd(y['buy_closing'])} | {TG(['close'], E('sourced default')) if not S.get('set', {}).get('close') else U('entered')} |")
    if S.get('rehab_total') is not None:
        w(f"| Rehab (entered) | {usd(y['rehab'])} | {U('a budget, not a bid')} |")
    else:
        w(f"| Rehab ({S['tier']}: ${S['psf']:g}/sq ft × {S['sf']:,.0f} sq ft + {S['cont']:g}% cushion) | {usd(y['rehab_base'])} | "
          f"{TG(['psf'], E('placeholder until a contractor walks it')) + ('. Still not a bid for this building' if 'psf' in tm else '')} |")
        if S.get('viol_add'):
            w(f"| Open violations (priced above) | {usd(S['viol_add'])} | {E('city permits')} |")
    tn = (f"today's tax {usd(y['hold_tax'])}/yr" if S.get('tax_now') is not None else 'taxes')
    w(f"| Holding costs ({S['hold']:g} months: {S['hm']:g}% short-term loan, {tn}, insurance, utilities) | {usd(y['holding'])} | {TG(['hm', 'hold'], E())} |")
    if y['private_fee']:
        w(f"| Private lender fee ({S['pts']:g}% of the {usd(y['buy_closing'] + y['holding'])} of buying and holding costs: a set percent, "
          f"not a yearly rate) | {usd(y['private_fee'])} | {TG(['pts'], U('entered'))} |")
    w(f"| **All in** | **{usd(y['all_in'])}** | {E()} |")
    rp = load('facts.json')['DEF'].get('rehab_permits')
    if rp:
        r0 = y['rehab']
        where = ('below 9 in 10 of them' if r0 < rp['p10'] else 'in the lowest quarter of them' if r0 < rp['p25'] else
                 'below the middle of them' if r0 < rp['med'] else 'above the middle of them' if r0 <= rp['p75'] else
                 'in the top quarter of them' if r0 <= rp['p90'] else 'above 9 in 10 of them')
        w('')
        w(f"Rehab for scale: on {rp['n']} city permits since {rp['since'][:4]} for interior renovation of a 2 or 3 unit building, owners "
          f"reported a middle cost of {usd(rp['med'])} (middle half {usd(rp['p25'])} to {usd(rp['p75'])}; 1 in 10 above {usd(rp['p90'])}). "
          f"The {usd(r0)} used here is {where}. Owners report these figures themselves and they tend to run low, and a permit can cover "
          f"part of a building: a yardstick, not a price. {E('City of Chicago permits: scripts/studies.py rehab')}")
    w('')
    w('## Refinance')
    w('| | | Basis |')
    w('|---|---:|---|')
    w(f"| New loan ({S['ltv']:g}% of worth" + (', cut down by the lender\'s income test' if y['dscr_capped'] else '') + f") | {usd(y['loan'])} | {TG(['ltv'], E('lender terms are defaults: get a quote'))} |")
    w(f"| Refinance costs ({S['rc']:g}%) | {usd(y['loan'] * S['rc'] / 100)} | {TG(['rc'], E('sourced default'))} |")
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
    w(f"| Empty units ({S['vac']:g}%) | {usd(-y['vacancy'] / 12)} | {TG(['vac'], E('sourced default'))} |")
    w(f"| Management ({S['mgmt']:g}%) | {usd(-y['management'] / 12)} | {TG(['mgmt'], E('sourced default'))} |")
    w(f"| Repairs ({S['mnt']:g}%) + big-ticket reserve ({S['capex']:g}%) | {usd(-(y['repairs'] + y['reserve']) / 12)} | {TG(['mnt', 'capex'], E('sourced default'))} |")
    w(f"| Property tax after the next reassessment ({S['tax']:g}% of worth = {usd(y['tax_full'])} a year) | {usd(-y['tax_full'] / 12)} | "
      f"{E('assessment level measured on county sales')} |")
    w(f"| Insurance ({usd(y['insurance'])} a year) | {usd(-y['insurance'] / 12)} | "
      + (E(f"${F['ins_psf']:g} per sq ft a year, {usd(F['ins_min'])} minimum: get a quote") if S.get('ins_auto') else U('entered')) + ' |')
    w(f"| Water, sewer, garbage (owner pays) | {usd(-y['water'] / 12)} | {E('city rates × default use')} |")
    w(f"| Common electric and other | {usd(-y['other'] / 12)} | {E('default')} |")
    w(f"| **Income after costs** | **{usd(y['noi'] / 12)}** | {E()} |")
    w(f"| Mortgage ({y['rate']:g}%, {S['term']:g} years) | {usd(-y['mortgage_year'] / 12)} | {TG(['rate', 'term'], E('default rate: get a quote'))} |")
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
      f"{usd(max(y['price'] - (.15 * y['arv'] - vc) / (1 + (1 + (S.get('pts') or 0) / 100) * (S['close'] / 100 + S['hold'] * S['hm'] / 1200)), 0))} · {E()}")
    if y['cash'] < 0 and y['keep'] > 0:
        w(f"- Return on the cash left in: {y['keep'] * 12 / -y['cash'] * 100:.1f}% a year · {E()}")
    w('')
    fs = if_sold(S, y)
    w('## If it is sold when the work is done, not kept')
    w('| | | Basis |')
    w('|---|---:|---|')
    w(f"| Sale price (the worth after rehab) | {usd(fs['sale_price'])} | {arv_tag} |")
    w(f"| Selling costs ({fs['selling_pct']:g}%: agent, transfer taxes, title, attorney) | {usd(fs['selling_costs'])} | "
      f"{TG(['sell'], U('entered') if 'sell' in S.get('typed', ()) else E('an allowance: set yours with --sell'))} |")
    w(f"| {fs['months']} more months of holding while it is listed and closed"
      + (f" (with the {S['pts']:g}% private lender fee on them)" if y['private_fee'] else '') + f" | {usd(fs['extra_holding'])} | {E()} |")
    w(f"| All in (from Money in) | {usd(fs['all_in'])} | {E()} |")
    w(f"| **{'Left after the sale' if fs['left'] >= 0 else 'Lost on the sale'}** | **{usd(abs(fs['left']))}** | {E()} |")
    w('')
    share = 'under 1%' if abs(fs['pct_of_spent']) < 1 else f"{abs(fs['pct_of_spent']):.0f}%"
    w((f"That is {share} of everything spent, before income tax. " if fs['left'] >= 0 else f"That is a loss of {share} of everything spent. ")
      + "It leans on the worth number more than keeping does: "
      'a sale has to reach that price with a real buyer, and the worth number has the miss shown under "How the worth number was built".')
    w('')
    if st:
        yr = f"{st['years']:g}"
        w('## Seller terms: part now, part later')
        w(f"The same building, bought by paying the seller {100 - st['pct_later']:g}% of the price at closing and {st['pct_later']:g}% in year {yr}"
          + (f" with {st['rate']:g}% yearly interest" if st['rate'] else ' with no interest') + '. A loan taken at closing pays the first part. '
          'This does not change the check result above.')
        w('')
        w('| | | Basis |')
        w('|---|---:|---|')
        w(f"| Paid to the seller at closing | {usd(st['now'])} | {TG(['carry'], U('entered'))} |")
        w(f"| Paid to the seller in year {yr} | {usd(st['due'])} | {TG(['carry_years', 'carry'], U('entered'))} |")
        w(f"| Loan at closing | {usd(st['loan'])} | "
          + (U('entered') if st['loan_entered'] else E(f"{S['ltv']:g}% of the lower of price and worth, cut to what the rent carries: get a quote")) + ' |')
        w(f"| {'Cash left at closing' if st['cash_at_closing'] >= 0 else 'Cash needed at closing'} (loan, less loan costs, the first part, "
          f"buying costs, rehab{', holding and the private lender fee' if y['private_fee'] else ' and holding'}) | "
          f"{usd(abs(st['cash_at_closing']))} | {E()} |")
        share = f"{st['owed_day_one'] / y['price'] * 100:.0f}% of the price, {st['owed_day_one'] / y['arv'] * 100:.0f}% of the worth used here"
        w(f"| Owed on day one (loan + later part) | {usd(st['owed_day_one'])} | {E(share)} |")
        w(f"| Kept each month after the loan payment | {usd(st['keep'])} | {E()} |")
        w(f"| Set aside each month to have the later part by year {yr} | {usd(st['set_aside'])} | {E('no interest earned on the savings')} |")
        w(f"| Kept each month after setting that aside | {usd(st['keep_after_set_aside'])} | {E()} |")
        w(f"| Loan balance in year {yr} | {usd(st['loan_balance_then'])} | {E()} |")
        w(f"| Owed in year {yr} (loan balance + later part) | {usd(st['owed_then'])} | {E()} |")
        w(f"| Worth needed in year {yr} to refinance all of it at {S['ltv']:g}% | {usd(st['worth_needed_then'])} | "
          + E("today's worth already covers it" if not st['growth_needed'] else f"{st['growth_needed']:.1f}% a year above the worth used here") + ' |')
        w('')
        for f_ in st['flags']:
            w(f'- **{f_}**')
        if y['rehab'] < .05 * y['arv']:
            w(f"- The worth used here ({usd(y['arv'])}) comes from renovated buildings nearby. With little or no rehab that only holds if this "
              f"building is already in that condition. If it is not, pass your own as-is number with --arv. {U('condition not in any record')}")
        cw = can_wait(sub)
        if cw:
            w('')
            w('Could this seller wait for part of the price? What the records show:')
            for t in cw:
                w(f'- {t}')
        w('')
        w('Ask before relying on this:')
        w('- Does the lender allow a second debt to the seller behind its loan, and does it count it against its limits?')
        w(f"- How is the later part secured: a recorded second mortgage, or a note only? What can the seller do if it is not paid in year {yr}?")
        w(f"- What pays the later part in year {yr}: savings, a refinance or a sale?")
        w('- An attorney writes these terms. This is arithmetic, not legal advice.')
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

def missing_basics(sub, units, sf):
    """The county record lacks the unit count or the size: say what the other records show and what to pass."""
    sz, fp = sub.get('size') or {}, sub.get('footprint') or {}
    L = [f"Cannot run the numbers for {sub.get('address') or sub.get('pin')}: the Cook County record has no "
         + ' and no '.join(x for x, v in (('unit count', units), ('building size', sf)) if not v) + '.',
         'What the other records show (none of them settles it):']
    if sub.get('assessor_class'):
        k = re.sub(r'\D', '', str(sub['assessor_class']))
        L.append(f"  - Assessor class {sub['assessor_class']}" + (' (apartment building, 2 to 6 units)' if k == '211' else
                 f": {LAND[k]}, not a building. A listing, a contract or an auction notice that names only this parcel number does not "
                 'include the building next to it' if k in LAND else ''))
    if sub.get('bldg_sf'):
        L.append(f"  - County living area: {sub['bldg_sf']:,.0f} sq ft, {sub.get('stories_county_text') or 'stories not recorded'}, "
                 f"{sub.get('beds_total') or 0:g} bedrooms, {sub.get('full_baths') or 0:g} full baths")
    if fp.get('units_city'):
        L.append(f"  - City footprint file: {fp['units_city']} unit(s)" + (f", {fp['stories_city']:g} stories" if fp.get('stories_city') else ''))
    if sz.get('permit_units'):
        L.append(f"  - City permit {sz['permit_units']['date']}: \"{sz['permit_units']['quote']}\"")
    for r in sz.get('rows', []):
        if r.get('tag') == 'Estimate':
            L.append(f"  - {r['source']}: about {r['sf']:,.0f} sq ft")
    if sub.get('zoning'):
        L.append(f"  - Zoning {sub['zoning']}: {zoning_note(sub['zoning'])}")
    L.append('Get the unit count and size from the listing or a walkthrough, then add: '
             + ' '.join(x for x, v in (('--units N', units), ('--sf N', sf)) if not v)
             + '. They will be tagged Unverified in the report.')
    return '\n'.join(L)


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
                         sf=sub.get('bldg_sf'), drop=make_drop(a.drop_comps, sub.get('year_built')))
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
        raise SystemExit(missing_basics(sub, units, sf))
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
    e = estimate_arv(units, sub['lat'], sub['lon'], sub['community_area'], excl_pin=sub['pin'], method=a.method, sf=sf,
                     drop=make_drop(a.drop_comps, sub.get('year_built')))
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
    e = estimate_arv(a.units, area=area, method='area', sf=a.sf, drop=make_drop(a.drop_comps))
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
    rs = renovated_since_sale(sub)
    if rs:
        S['warnings'].append(f"city permits show interior renovation work since the last sale ({rs['latest']}: {rs['what']}"
                             + (f"; reported cost {usd(rs['reported_cost'])}" + (f" across {rs['n']} permits" if rs['n'] > 1 else '')
                                if rs['reported_cost'] else '')
                             + '). It may already be renovated, or part way through. Look at the listing photos: if it is renovated, '
                             'the asking price and the days on the market are the evidence of what it is worth as it stands, and '
                             'the worth number here (what renovated buildings like the comps resell for) is only upside if this '
                             'building can be made like them. Ask why it has not sold at this price.')
    danger = [f"{v['date']} {v['what']}" for v in ((sub or {}).get('city') or {}).get('violations_open_list', [])
              if re.search(DANGER, (v.get('what') or '').upper())]
    if danger:
        light = a.rehab_total is None and a.rehab_psf is None and (a.rehab or load('facts.json')['DEF']['start']['tier']) != 'gut'
        S['warnings'].append('city inspectors have cited this as a vacant or dangerous building (' + '; '.join(danger[:3])
                             + ('; and %d more' % (len(danger) - 3) if len(danger) > 3 else '') + '). That usually means a gut rehab '
                             'and often a demolition case in court. '
                             + ('The rehab level used here is too light until someone has been inside: run it with --rehab gut. ' if light else '')
                             + 'Ask for the court case number and the latest order before anything else.')
        S.setdefault('danger', danger)
    more = (sub or {}).get('more') or {}
    hear = more.get('hearings') or {}
    if (more.get('scofflaw') or {}).get('current'):
        S['warnings'].append(f"this building is on the City's Building Code Scofflaw List (Circuit Court case {more['scofflaw']['case']}, "
                             f"the {more['scofflaw']['latest']} list): get the case file and the latest order before anything else.")
    elif more.get('scofflaw') and more['scofflaw'].get('current') is None:
        S['unverified'].append(f"The building was on a City Building Code Scofflaw List ({more['scofflaw']['latest']}); whether it is on the newest "
                               'list could not be read.')
    for p in more.get('next_door') or []:
        S['unverified'].append(f"{p['what'].capitalize()} on its own parcel number (PIN {p['pin']}) is billed to the same name: whether it is in the sale is not in any record.")
    if hear.get('fines', 0) >= 10000:
        S['warnings'].append(f"the City imposed {usd(hear['fines'])} of hearing fines at this address ({hear['cases']} cases, latest "
                             f"{hear['latest']}). An unpaid judgment can be recorded against the building: get a title search first.")
    if hear.get('fines'):
        S['unverified'].append(f"City hearing fines of {usd(hear['fines'])} were imposed at this address (latest {hear['latest'][:4]}): "
                               'whether they were paid, and whether a judgment is recorded against the building, is for a title search.')
    # the same deal at every size the records suggest, so a wrong size cannot hide
    S['size_cases'] = []
    sz = (sub or {}).get('size') or {}
    sizes = [round(sf)] + sorted({round(r['sf']) for r in sz.get('rows', []) if r.get('sf')})
    if max(sizes) / min(sizes) > 1.1 and not a.arv:
        for x in sizes:
            if any(abs(x / z['sf'] - 1) < .05 for z in S['size_cases']):
                continue
            e2 = estimate_arv(units, (sub or {}).get('lat'), (sub or {}).get('lon'), area, excl_pin=(sub or {}).get('pin'),
                              method=e.get('method') or 'area', sf=x, drop=make_drop(a.drop_comps, (sub or {}).get('year_built')))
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
                                         break_even_loan=smaller_loan(S, y), with_all_comps=with_all_comps(S, e),
                                         comp_quality=comp_quality(e, S.get('sf'), (sub or {}).get('year_built')) if e else None,
                                         story_lean=story_lean(sub, S.get('units'), y.get('arv')) if e else None,
                                         renovated_since_sale=renovated_since_sale(sub),
                                         also_on_record=(sub or {}).get('more') or None,
                                         if_sold=if_sold(S, y), seller_terms=seller_terms(S, y),
                                         seller_could_wait=can_wait(sub) if S.get('carry') else None,
                                         loan_cap_if_none=cap, investor_buys=investor_buys(e), warnings=S['warnings'],
                                         unverified=S['unverified']),
                              inputs=S, result=y, worth_basis={k: strip(v) for k, v in e.items()},
                              scenarios={l: {k: calc(S, o)[k] for k in ('keep', 'cash', 'value_created')} for l, o in SCEN},
                              until_reassessment=({k: calc(S, {'tax_now': True})[k] for k in ('keep', 'tax')} if S.get('tax_now') is not None else None),
                              max_price_all_cash_back=max_price_all_cash_back(S), subject=sub), indent=1))
    else:
        print(report(S, e, sub))
    return S


RANK = {'ok': 'Works', 'ok-fragile': 'Works, fragile', 'ok-smaller-loan': 'Works with a smaller loan', 'thin': 'Thin', 'no': 'Does not work'}


def read_listings(path):
    """address | zip | price per line (or commas / tabs), or a JSON list of {address, zip, price}."""
    text = open(path).read()
    if text.lstrip()[:1] in '[{':
        d = json.loads(text)
        rows = d['listings'] if isinstance(d, dict) else d
        return [dict(address=r['address'], zip=str(r.get('zip') or ''), price=float(r['price'])) for r in rows]
    rows = []
    for line in text.splitlines():
        line = line.split('#')[0].strip()
        m = re.match(r'^(.+?)[\s,|]+(\d{5})[\s,|]+\$?\s*([\d,]+(?:\.\d+)?)\s*$', line)     # address, ZIP, price
        if m and not m.group(1).lower().startswith('undisclosed'):
            rows.append(dict(address=m.group(1).strip(' ,|'), zip=m.group(2), price=float(m.group(3).replace(',', ''))))
    return rows


def screen_one(row, rehab=None, quick=True):
    """One listing through `check`, numbers only. quick = county record only (no city violations, permits or footprint)."""
    global QUICK
    argv = ['check', row['address'], row['zip'], '--price', str(row['price']), '--json'] + (['--rehab', rehab] if rehab else [])
    buf, QUICK = io.StringIO(), quick
    try:
        with contextlib.redirect_stdout(buf):
            main(argv)
        d = json.loads(buf.getvalue())
    except SystemExit as e:
        return dict(row, error=str(e).split('\n')[0][:220])
    except Exception as e:        # a portal that will not answer should cost one row, not the whole screen
        return dict(row, error=f'{type(e).__name__}: {e}'[:220])
    finally:
        QUICK = False
    r, c, sub, S = d['result'], d['check'], d['subject'] or {}, d['inputs']
    q, ib, viol = c.get('comp_quality') or {}, c.get('investor_buys') or {}, S.get('viol') or {}
    flags = []
    if not q.get('from_flips'):
        flags.append('worth from the top-quarter line, fewer than 3 renovated flips nearby')
    elif q.get('flips') and (q['newer_building'] + q['size_off']) * 2 > q['flips']:
        flags.append(f"{q['newer_building']} of {q['flips']} flips are newer buildings, {q['size_off']} a very different size")
    if (sub.get('size') or {}).get('flags'):
        flags.append('records disagree on size or stories')
    sl = c.get('story_lean')
    if sl:
        flags.append(f"county records {sl['stories'].lower()}: the worth number ran {abs(sl['lean']):g}% "
                     f"{'high' if sl['lean'] > 0 else 'low'} on {sl['n']} such flips")
    if c.get('renovated_since_sale'):
        flags.append(f"renovation permits since the last sale ({c['renovated_since_sale']['latest'][:4]}): may already be renovated, "
                     'so the asking price is the evidence of worth')
    if S.get('danger'):
        flags.append('cited as vacant or dangerous')
    more = c.get('also_on_record') or {}
    if more.get('scofflaw'):
        flags.append("on the City's building code scofflaw list" if more['scofflaw'].get('current')
                     else f"on a City building code scofflaw list in {more['scofflaw']['latest'][:4]} (newest list not read)"
                     if more['scofflaw'].get('current') is None
                     else f"was on the City's building code scofflaw list ({more['scofflaw']['latest'][:4]})")
    if (more.get('hearings') or {}).get('fines'):
        flags.append(f"{more['hearings']['cases']} city hearing cases, {usd(more['hearings']['fines'])} in fines imposed")
    if (more.get('owner') or {}).get('kind') in ('lender', 'estate', 'government'):
        flags.append(dict(lender='tax bill goes to a lender', estate='tax bill goes to an estate', government='publicly owned')[more['owner']['kind']])
    if viol.get('n_open'):
        flags.append(f"{viol['n_open']} open violations" + (f" ({usd(viol['total'])} priced)" if viol.get('total') else ' (none priceable)'))
    if ib.get('median') and row['price'] > 1.5 * ib['median']:
        flags.append(f"price is {row['price'] / ib['median']:.1f}x what investors paid for the comps")
    if r['arv'] > 2.5 * row['price']:
        flags.append('priced under 40% of the worth number: on the open market that usually means it needs far more than '
                     f"the {S['tier']} rehab assumed (see the gut column), the unit count is wrong, or the building is not like "
                     'the comps (smaller, one story, a rear building, a legal problem)')
    F = load('facts.json')['DEF']
    yg = calc(dict(S, tier='gut', rehab_total=None, psf=(team().get('rehab_gut') or {}).get('value', F['rehab']['gut'])))
    flags += [n for n in sub.get('notes', []) if 'records this address as' in n or 'Several parcels' in n or '4-unit sales were used' in n]
    return dict(row, address=sub.get('address') or row['address'], pin=sub.get('pin'), area=sub.get('community_area'), units=S['units'], sf=S['sf'],
                year_built=sub.get('year_built'), result=c['result'], arv=r['arv'], all_in=r['all_in'], value_created=r['value_created'],
                value_pct=r['value_created'] / r['arv'] * 100 if r['arv'] else 0, keep=r['keep'], cash=r['cash'], rehab=r['rehab'],
                break_even=c.get('break_even_loan'), investor_median=ib.get('median'), flags=flags, full=not quick,
                value_gut=yg['value_created'], value_gut_pct=yg['value_created'] / yg['arv'] * 100 if yg['arv'] else 0)


def cmd_screen(a):
    """Rank many listings by value created as a share of worth. Every row gets the same assumptions, so it is a
    screen, not an answer: the short list still needs the full check with each listing's real facts."""
    if a.save and ROOT not in Path(a.save).resolve().parents:
        raise SystemExit(f'--save writes only inside the skill folder ({ROOT}). Give a path there, or use --json and redirect it yourself.')
    rows = read_listings(a.file)
    if a.zips:
        keep = set(re.findall(r'\d{5}', a.zips))
        rows = [r for r in rows if r['zip'] in keep]
    if a.max_price:
        rows = [r for r in rows if r['price'] <= a.max_price]
    if not rows:
        raise SystemExit('No listings read. One per line: address | zip | price')
    # progress is saved after every row, so a slow or dropped portal never costs the rows already done
    today = dt.date.today().isoformat()
    sig = f"{a.rehab or ''}|{json.dumps(team(), sort_keys=True)}|{load('comps.json')['meta'].get('built')}"
    prog = dict(date=today, sig=sig, quick={}, full={})
    out_path = Path(a.save).resolve() if a.save else None
    if out_path and out_path.exists():
        try:
            old = json.loads(out_path.read_text())
            age = (dt.date.today() - dt.date.fromisoformat(old['date'])).days if old.get('date') else 99
            if 0 <= age <= 7 and old.get('sig') == sig:     # rows are keyed by address, zip and price, so a repriced listing is run fresh
                prog['date'], prog['quick'], prog['full'] = old['date'], old.get('quick', {}), old.get('full', {})
                print(f"  resuming: {len(prog['quick'])} rows already screened on {old['date']}, {len(prog['full'])} already checked in full",
                      file=sys.stderr)
        except ValueError:
            pass
    temporary = lambda r: bool(r.get('error')) and not re.search('no unit count|no parcel recorded|No City of Chicago address|Not enough nearby sales|is not a', r['error'])

    def one(r, quick):
        k, bucket = f"{r['address']}|{r['zip']}|{r['price']:.0f}", prog['quick' if quick else 'full']
        if k not in bucket or temporary(bucket[k]):        # a row that failed on the network is tried again on a resume
            bucket[k] = screen_one(dict(address=r['address'], zip=r['zip'], price=r['price']), a.rehab, quick=quick)
            if out_path:
                out_path.write_text(json.dumps(prog))
        return bucket[k]
    out = []
    for i, r in enumerate(rows):
        out.append(dict(one(r, True), asked=r['address']))
        print(f"  quick pass {i + 1}/{len(rows)}: {r['address']}", file=sys.stderr, flush=True)
    good = sorted((r for r in out if not r.get('error') and r['result'] != 'no'), key=lambda r: -r['value_pct'])
    top = []
    for i, r in enumerate(good[:a.top]):
        full = one(dict(address=r['asked'], zip=r['zip'], price=r['price']), False)
        top.append(full if not full.get('error') else dict(r, flags=r['flags'] + ['full check failed: ' + full['error']]))
        print(f"  full check {i + 1}/{min(a.top, len(good))}: {r['address']}", file=sys.stderr, flush=True)
    ranked = sorted((r for r in top if r['result'] != 'no'), key=lambda r: -r['value_pct'])
    dropped = [r for r in top if r['result'] == 'no']
    rest = good[a.top:]
    full = dict(ranked=ranked, dropped_after_full_check=dropped, not_checked_in_full=rest,
                does_not_work=[r for r in out if not r.get('error') and r['result'] == 'no'],
                could_not_screen=[r for r in out if r.get('error')])
    if out_path:
        out_path.write_text(json.dumps(dict(prog, result=full), indent=1))
    if a.json:
        print(json.dumps(full, indent=1))
        return
    F = load('facts.json')['DEF']
    tier = a.rehab or F['start']['tier']
    C = load('comps.json')['meta']
    w = print
    w(f"# Listing screen: {len(rows)} listings")
    w('')
    n_no = sum(1 for r in out if not r.get('error') and r['result'] == 'no') + len(dropped)
    n_thin = sum(1 for r in ranked if r['result'] == 'thin')
    rest_thin = sum(1 for r in rest if r['result'] == 'thin')
    w(f"**Of the {len(top)} checked in full: {len(ranked) - n_thin} pass on these assumptions, {n_thin} are thin, {len(dropped)} do not work.** "
      f"Of all {len(rows)}: {n_no} do not work at list price, {len(rest)} were not checked in full ({len(rest) - rest_thin} pass the quick "
      f"pass, {rest_thin} are thin), and {sum(1 for r in out if r.get('error'))} could not be screened (reasons at the end). "
      f"Records read {prog['date']}.")
    w('')
    w(f"Every row uses the same assumptions: list price as the purchase price, a {tier} rehab at ${F['rehab'][tier]} a sq ft on the county's "
      'size, Section 8 rents for a guessed bedroom mix, and the default loan. Ranked by value created as a share of worth, which is the '
      'room for being wrong. **This is a screen, not an answer and not a recommendation:** the next step for any row is the full check with '
      "the listing's real unit mix, condition and a walk-through. Basis of every number: Estimate, from county sales "
      f"({C['window']}) and county and city records.")
    w('')
    w(f'| # | Listing | Price | County record | Worth after rehab | All in | Value created | Same, at a gut rehab | Kept each month | Cash at refinance | Check result | Look at first |')
    w('|---:|---|---:|---|---:|---:|---:|---:|---:|---:|---|---|')
    for i, r in enumerate(ranked):
        be = r.get('break_even')
        cash = (f"{usd(r['cash'])} back" if r['cash'] >= 0 else f"{usd(-r['cash'])} left in")
        if be:
            cash += f" (at a break-even loan: {usd(be['cash']) + ' back' if be['cash'] >= 0 else usd(-be['cash']) + ' left in'})"
        w(f"| {i + 1} | {r['address']}, {r['zip']} ({r['area']}) | {usd(r['price'])} | {r['units']} units, {r['sf']:,.0f} sq ft"
          + (f", built {r['year_built']}" if r.get('year_built') else '') + f" | {usd(r['arv'])} | {usd(r['all_in'])} | "
          f"{usd(r['value_created'])} ({r['value_pct']:.0f}%) | {usd(r['value_gut'])} ({r['value_gut_pct']:.0f}%) | {usd(r['keep'])} | {cash} | "
          f"{RANK[r['result']]} | {'; '.join(r['flags']) or 'nothing flagged'} |")
    if dropped:
        w('')
        w('Dropped after the full check (the priced violations or the city records turned the result): '
          + '; '.join(f"{r['address']} ({usd(r['price'])})" for r in dropped) + '.')
    if rest:
        w('')
        w(f"Passed the quick pass, not checked in full ({len(rest)}): "
          + '; '.join(f"{r['address']} {usd(r['price'])}, {r['value_pct']:.0f}%" for r in rest[:25]) + ('; ...' if len(rest) > 25 else '') + '.')
    errs = collections.Counter()
    for r in out:
        if r.get('error'):
            e = r['error']
            errs['the county record has no unit count (get it from the listing, then run check with --units)' if 'has no unit count' in e
                 else 'no parcel recorded at that address (use the PIN)' if 'no parcel recorded' in e or 'No City of Chicago address match' in e
                 else 'too few nearby sales for a worth number' if 'Not enough nearby sales' in e else e[:80]] += 1
    if errs:
        w('')
        w('Could not be screened: ' + '; '.join(f'{n} {k}' for k, n in errs.most_common()) + '.')
    w('')
    w('How to read it: a high value-created share with a flag beside it is a lead to check, not a find. The gut column is the same '
      f"building if it needs everything new behind the walls (${(team().get('rehab_gut') or {}).get('value', F['rehab']['gut']):g} a sq ft): a row that still "
      'creates 15% or more there has room for a bad surprise; a row that goes negative there depends on the building being in decent shape. '
      "Cheap listings are usually cheap for a reason the records do not show. Open every row's closest sales before trusting its worth number.")


def cmd_team(a):
    """Show, set or clear the team's own numbers (data/team.json)."""
    p = DATA / 'team.json'
    d = json.loads(p.read_text()) if p.exists() else {}
    nums = d.setdefault('numbers', {})
    F = load('facts.json')['DEF']

    def public(k):
        if k in EXTRA:
            return {'carry': 'off', 'pts': 'off', 'carry_years': 'none: say it when carry is set', 'carry_rate': 0}.get(k, EXTRA[k])
        return F['rehab'][k[6:]] if k.startswith('rehab_') else F['start'].get(k, F.get(k))
    if a.action == 'set':
        if not a.name or a.value is None:
            raise SystemExit('Use: deal.py team set NAME VALUE --who "who said it" [--note "context"]. Names: deal.py team names')
        if a.name not in TEAM_KEYS:
            raise SystemExit(f'"{a.name}" is not a number the tool takes. Names: ' + ', '.join(TEAM_KEYS))
        if a.name in TEAM_TEXT:
            if a.value not in TEAM_TEXT[a.name]:
                raise SystemExit(f'{a.name} must be one of: ' + ', '.join(TEAM_TEXT[a.name]))
            val = a.value
        else:
            try:
                val = float(a.value.replace('$', '').replace(',', '').replace('%', ''))
            except ValueError:
                raise SystemExit(f'"{a.value}" is not a number. Example: deal.py team set rate 7.5 --who "Arpan"')
            if val < 0 or (a.name in ('ltv', 'vac', 'mgmt', 'mnt', 'capex', 'close', 'rc', 'cont', 'carry', 'pts', 'sell') and val > 100):
                raise SystemExit(f'{val:g} cannot be right for {a.name} ({TEAM_KEYS[a.name]}).')
            if a.name == 'carry_years' and not 0 < val <= 40:
                raise SystemExit(f'{val:g} cannot be right for carry_years (years until the later part is due, 1 to 40).')
            if 0 < val < 1 and a.name in ('ltv', 'vac', 'mgmt', 'rate', 'hm', 'carry', 'pts'):
                raise SystemExit(f'{a.name} is a percent: write {val * 100:g}, not {val:g}.')
        nums[a.name] = dict(value=val, who=a.who or '', when=dt.date.today().isoformat(), note=a.note or '')
        d['_how'] = ('Numbers the team gave. Each replaces the public default in every run and the report names who gave it. '
                     'Written by: deal.py team set NAME VALUE --who "..." . Remove one: deal.py team clear NAME.')
        p.write_text(json.dumps(d, indent=1) + '\n')
        print(f"Saved: {a.name} = {val if isinstance(val, str) else format(val, 'g')} ({TEAM_KEYS[a.name]}), from {a.who or 'no name given'}. "
              f"The public default was {public(a.name)}. Every run now uses it; the report tags it as a team number.")
        return
    if a.action == 'clear':
        if a.name and a.name not in nums:
            raise SystemExit(f'No team number named "{a.name}" is saved. See: deal.py team')
        gone = [a.name] if a.name else list(nums)
        for k in gone:
            nums.pop(k, None)
        if nums:
            p.write_text(json.dumps(d, indent=1) + '\n')
        elif p.exists():
            p.unlink()
        print('Cleared: ' + (', '.join(gone) or 'nothing was saved') + '. Those inputs are back to the public defaults.')
        return
    if a.action == 'names':
        for k, h in TEAM_KEYS.items():
            print(f'  {k:13} {h}  (public default: {public(k)})')
        return
    if not nums:
        print('No team numbers saved: every run uses the public defaults.\n'
              'After a meeting: deal.py team set NAME VALUE --who "Arpan" --note "what he said". Names: deal.py team names')
        return
    print('| Number | Team value | Public default | From | Note |\n|---|---:|---:|---|---|')
    for k, v in nums.items():
        val = v['value'] if isinstance(v['value'], str) else format(v['value'], 'g')
        print(f"| {k}: {TEAM_KEYS.get(k, 'not used by the tool')} | {val} | {public(k) if k in TEAM_KEYS else ''} | {team_who(v)} | {v.get('note', '')} |")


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


# ---------------------------------------------------------------- leads: buildings whose public records give a reason the owner might sell
STREET_END = {'AVE', 'AV', 'ST', 'BLVD', 'RD', 'DR', 'DRIVE', 'PL', 'CT', 'PKWY', 'PKY', 'TER', 'LN', 'WAY', 'HWY', 'SQ'}
STREET_SAME = dict(AV='AVE', PKY='PKWY', DRIVE='DR')      # the county writes PKY where the City writes PKWY
LEAD_MONTHS = 24                   # violations and vacant-building reports this recent count
LEAD_HELD = 20                     # years since the last recorded sale that count as long-held
SALES_FROM = 1999                  # the county sales file starts in this year
# Points come from a measurement (scripts/studies.py leads, saved in data/studies.json): how many times the usual rate
# buildings with each reason had a recorded sale in the 23 months after. 3x or more = 3 points, 2x = 2, 1.25x = 1,
# and nothing for a reason seen on fewer than 50 buildings.
LEAD_POINTS = dict(vacant=3, lender=3, away=2, viol=1, company=1)
LEAD_WORDS = dict(vacant='a vacant-building report to the City', lender='the tax bill goes to a lender', no_name='the tax bill has no mailing name',
                  away='the tax bill is mailed out of state', viol='a building violation cited', company='the tax bill goes to a company',
                  elsewhere='the tax bill is mailed to another address in Illinois')


def lead_keys(o, viol, vacant, recent=False):
    """Which measured reasons apply to a building: the same rule in the live list and in the study behind the points.
    A building that changed hands in the last 24 months is usually a rehab in progress that sells again at full price,
    so it gets no reasons at all, unless the bill goes to a lender (a lender that took a building back sells it)."""
    kind = (o or {}).get('kind')
    if recent and kind != 'lender':
        return ['recent']
    k = []
    if vacant:
        k.append('vacant')
    if viol:
        k.append('viol')
    if o:
        if kind is None:
            k.append('no_name')
        elif kind in ('lender', 'company'):
            k.append(kind)
        if kind not in ('lender', 'government') and not o.get('at_building') and o.get('in_illinois') is not None:
            k.append('elsewhere' if o['in_illinois'] else 'away')      # no readable mailing address: neither
    return k


def addr_key(s):
    """'3527 W Jackson Blvd 2' -> '3527 W JACKSON BLVD': house number, direction, street name and street type, without a unit.
    The type stays in: E 71st St and E 71st Pl are two streets with the same house numbers."""
    t = re.sub(r'[^A-Z0-9 ]', ' ', (s or '').upper()).split()
    if len(t) < 3 or not t[0].isdigit() or t[1] not in ('N', 'S', 'E', 'W'):
        return None
    name = t[2:]
    for i in range(1, len(name)):
        if name[i] in STREET_END:
            name = name[:i] + [STREET_SAME.get(name[i], name[i])]
            break
    else:
        if len(name) > 1 and name[-1].isdigit():        # a street with no type and a unit after it: 'MIDWAY PARK 01'
            name = name[:-1]
    return ' '.join([t[0].lstrip('0') or '0', t[1]] + name)


def read_pins(path):
    """Parcel numbers from a text file: 14 digits (or 10, read as the whole lot), dashes and spaces allowed, anything after # ignored."""
    pins, bad = [], 0
    for line in Path(path).read_text(errors='replace').splitlines():
        for tok in re.split(r'[\s,;|]+', line.split('#')[0]):
            d = re.sub(r'\D', '', tok)
            if not tok.strip():
                continue
            if len(d) == 14 and re.fullmatch(r'[\d-]+', tok.strip()):
                pins.append(d)
            elif len(d) == 10 and re.fullmatch(r'[\d-]+', tok.strip()):
                pins.append(d + '0000')
            elif re.search(r'\d{6,}', tok):
                bad += 1
    return list(dict.fromkeys(pins)), bad


def by_pins(ds, pins, select, extra='', group=None, n=150):
    """One county data set for many parcel numbers: 150 to a request, a few requests at a time."""
    chunks = [pins[i:i + n] for i in range(0, len(pins), n)]

    def one(c):
        return soda(COOK, ds, 'pin in (' + ','.join(f"'{p}'" for p in c) + ')' + extra, select, None, 50000, group)
    with ThreadPoolExecutor(6) as ex:
        return [r for rows in ex.map(one, chunks) for r in rows]


def newest_year(ds, pins):
    """The newest year a county data set holds for any of these parcel numbers, or None when it holds none of them."""
    ys = [r.get('y') for r in by_pins(ds, pins, 'max(year) as y') if r.get('y')]
    return max(ys) if ys else None


def lead_feeds(zipc, rows, today):
    """City records for one ZIP, by address: open building violations and vacant-building reports. Each fails by itself and says so."""
    out = dict(viol={}, vacant={}, errors=[])
    pts = [(float(r['lat']), float(r['lon'])) for r in rows if r.get('lat') and r.get('lon')]
    since = (today - dt.timedelta(days=round(LEAD_MONTHS * 30.44))).isoformat()

    def viol():
        if not pts:
            raise ValueError('no map position for these parcels')
        a, b = min(p[0] for p in pts) - .0003, max(p[0] for p in pts) + .0003
        c, d = min(p[1] for p in pts) - .0003, max(p[1] for p in pts) + .0003
        got = soda(CHI, '22u3-xenr', f"violation_date > '{since}' AND latitude between {a} and {b} "
                   f"AND longitude between {c} and {d}", 'address,count(*) as n,max(violation_date) as last', None, 50000, 'address')
        if len(got) >= 50000:
            raise ValueError('too many rows to read')
        return got

    def vacant():
        got = soda(CHI, 'v6vf-nfxy', f"sr_type='Vacant/Abandoned Building Complaint' AND zip_code='{zipc}' AND created_date > '{since}'",
                   'street_address,count(*) as n,max(created_date) as last', None, 50000, 'street_address')
        if len(got) >= 50000:
            raise ValueError('too many rows to read')
        return got
    with ThreadPoolExecutor(2) as ex:
        for name, job, col in (('viol', ex.submit(viol), 'address'), ('vacant', ex.submit(vacant), 'street_address')):
            try:
                for r in job.result():
                    k = addr_key(r.get(col))
                    if k:
                        old = out[name].get(k)
                        out[name][k] = dict(n=int(r['n']) + (old['n'] if old else 0), last=max(r.get('last') or '', old['last'] if old else '')[:10])
            except Exception as e:
                out['errors'].append(('building violations' if name == 'viol' else 'vacant-building reports')
                                     + f' in {zipc}: lookup failed ({type(e).__name__}: {str(e)[:80]})')
    out['since'] = since
    return out


def lead_score(b, today):
    """Points and what the records show, in words. Only the measured reasons earn points (see LEAD_POINTS)."""
    o, v, c = b.get('owner') or {}, b.get('viol'), b.get('vacant')
    cut = (today - dt.timedelta(days=round(LEAD_MONTHS * 30.44))).isoformat()
    recent = bool(b.get('sales_read') and b.get('last_sale') and b['last_sale'] >= cut)
    keys = lead_keys(o, v, c, recent)
    text = dict(recent=f"changed hands {(b.get('last_sale') or '')[:7]}: usually a rehab in progress, so no points",
                lender='the tax bill goes to a lender, so the lender may have taken the building back', no_name='the tax bill has no mailing name',
                company='the tax bill goes to a company',
                away='the tax bill is mailed out of state' + (f" ({o['state']})" if o.get('state') else ''),
                elsewhere='the tax bill is mailed to another address' + (f" in {o['city']}, IL" if o.get('city') else ''))
    if c:
        text['vacant'] = f"{c['n']} vacant-building report{'s' if c['n'] != 1 else ''} to the City since {b['since'][:7]} (newest {c['last']})"
    if v:
        text['viol'] = f"{v['n']} building violation{'s' if v['n'] != 1 else ''} cited since {b['since'][:7]} (newest {v['last']})"
    why = [text[k] for k in keys if k == 'recent' or LEAD_POINTS.get(k)]
    held = None
    if b.get('sales_read') and not recent:
        yrs = (today.year - int(b['last_sale'][:4])) if b.get('last_sale') else None
        if yrs is None:
            held = f"no sale in the county sales file, which starts in {SALES_FROM} (likely a long-time owner)"
        elif yrs >= LEAD_HELD:
            held = f"last recorded sale {b['last_sale'][:4]}, {yrs} years ago (long-time owner)"
    return sum(LEAD_POINTS.get(k, 0) for k in keys), keys, why, held


def lead_numbers(pin):
    """Worth after a medium rehab and the most that could be paid, from the county record alone. Nobody has seen inside."""
    global QUICK
    buf, QUICK = io.StringIO(), True
    try:
        with contextlib.redirect_stdout(buf):
            main(['check', '--pin', pin, '--price', '100000', '--json'])   # the price typed here does not move either number
        d = json.loads(buf.getvalue())
        return dict(arv=d['result']['arv'], rehab=d['result']['rehab'], units=d['inputs']['units'], sf=d['inputs']['sf'],
                    max_price=d.get('max_price_all_cash_back'))
    except SystemExit as e:
        return dict(error=str(e).split('\n')[0][:200])
    except Exception as e:
        return dict(error=f'{type(e).__name__}: {e}'[:200])
    finally:
        QUICK = False


def find_leads(zips=None, pins=None, today=None):
    """Every 2 to 6 unit apartment building (two-flats up to six-flats, Assessor class 2-11) in the ZIPs or among the PINs,
    with what the records show about its owner and its condition."""
    today = today or dt.date.today()
    errors, note = [], {}
    sel = 'pin,class,lat,lon,chicago_community_area_name,census_zcta_geoid,cook_municipality_name'
    if pins is not None:
        yr = newest_year('pabr-t5kh', pins)
        if not yr:
            raise SystemExit(('That parcel number is not' if len(pins) == 1 else f"None of the {len(pins):,} parcel numbers are")
                             + ' in the county parcel file. Check the file: a Cook County parcel number '
                             '(PIN) has 14 digits, like 16-14-214-008-0000.')
        allrows = by_pins('pabr-t5kh', pins, sel, f" AND year='{yr}'")
        U = [r for r in allrows if r.get('class') == '211' and 'CHICAGO' in (r.get('cook_municipality_name') or '').upper()]
        note = dict(pins_read=len(pins), pins_found=len({r['pin'] for r in allrows}), flats=len(U))
    else:
        inz = ','.join(f"'{z}'" for z in zips)
        base = f"census_zcta_geoid in ({inz}) AND class='211'"
        yr = soda(COOK, 'pabr-t5kh', base, 'max(year) as y')[0].get('y')
        if not yr:
            raise SystemExit(f"The county parcel file has no 2 to 6 unit apartment buildings in {', '.join(zips)}. Check the ZIP: this tool covers the City of Chicago.")
        U = [r for r in soda(COOK, 'pabr-t5kh', f"{base} AND year='{yr}'", sel, None, 50000)
             if 'CHICAGO' in (r.get('cook_municipality_name') or '').upper()]
    B = {r['pin']: dict(pin=r['pin'], area=title(r.get('chicago_community_area_name') or ''), zcta=r.get('census_zcta_geoid'),
                        lat=r.get('lat'), lon=r.get('lon')) for r in U}
    if not B:
        return dict(read=today.isoformat(), zips=zips, year=yr, buildings=[], errors=errors, **note)
    plist = sorted(B)
    # who gets the tax bill, and the street address
    fields = 'pin,prop_address_full,prop_address_zipcode_1,mail_address_name,mail_address_full,mail_address_city_name,mail_address_state,mail_address_zipcode_1'
    try:
        ay = newest_year('3723-97qp', plist)
        if not ay:
            raise LookupError('the county mailing file has none of these buildings')
        rows = []
        if pins is None:
            rows = soda(COOK, '3723-97qp', f"prop_address_zipcode_1 in ({inz}) AND year='{ay}'", fields, None, 50000)
        have = {r['pin'] for r in rows}
        rest = [p for p in plist if p not in have]
        if rest:
            rows += by_pins('3723-97qp', rest, fields, f" AND year='{ay}'")
        for r in rows:
            b = B.get(r['pin'])
            if b is not None:
                t = (r.get('prop_address_full') or '').upper().split()
                ends = [i for i in range(3, len(t)) if t[i] in STREET_END]
                if ends:                                # the county adds a unit to some addresses: '3237 W HARRISON ST 2ND'
                    t = t[:ends[-1] + 1]
                b['address'] = title(' '.join(t))
                b['zip'] = (r.get('prop_address_zipcode_1') or '').strip() or b.get('zcta')
                b['key'] = addr_key(r.get('prop_address_full'))
                b['owner'] = mail_facts(dict(r, year=ay))       # the kind of owner and where the bill goes; a person's name is not kept
    except Exception as e:
        errors.append(f'who the tax bill goes to: lookup failed ({type(e).__name__}: {str(e)[:80]})')
    # the last recorded sale
    try:
        if pins is None:
            pre = sorted({p[:5] for p in plist})
            w = '(' + ' OR '.join(f"starts_with(pin,'{p}')" for p in pre) + ') AND sale_price >= 10000'
            got = soda(COOK, 'wvhk-k5uv', w, 'pin,max(sale_date) as last', None, 50000, 'pin') if len(pre) <= 60 else None
            if got is not None and len(got) >= 50000:
                got = None
            if got is None:
                got = by_pins('wvhk-k5uv', plist, 'pin,max(sale_date) as last', ' AND sale_price >= 10000', group='pin')
        else:
            got = by_pins('wvhk-k5uv', plist, 'pin,max(sale_date) as last', ' AND sale_price >= 10000', group='pin')
        for r in got:
            if r['pin'] in B and r.get('last'):
                B[r['pin']]['last_sale'] = r['last'][:10]
        for b in B.values():
            b['sales_read'] = True
    except Exception as e:
        errors.append(f'last recorded sale: lookup failed ({type(e).__name__}: {str(e)[:80]})')
    # city records, one ZIP at a time
    byzip = collections.defaultdict(list)
    for b in B.values():
        byzip[b.get('zip') or b.get('zcta') or ''].append(b)
    order = sorted((z for z in byzip if z), key=lambda z: -len(byzip[z]))
    skipped = order[12:]
    if skipped:
        errors.append(f"building violations and vacant-building reports were read for the 12 ZIP codes with the most buildings, not for "
                      f"{len(skipped)} more ({', '.join(skipped[:8])}{'...' if len(skipped) > 8 else ''}): run those with --zip")
    for z in order[:12]:
        f = lead_feeds(z, byzip[z], today)
        errors += f['errors']
        for b in byzip[z]:
            b['since'] = f['since']
            if b.get('key'):
                if f['viol'].get(b['key']):
                    b['viol'] = f['viol'][b['key']]
                if f['vacant'].get(b['key']):
                    b['vacant'] = f['vacant'][b['key']]
    out = []
    for b in B.values():
        b['points'], b['reasons'], b['why'], b['held'] = lead_score(b, today)
        b.pop('key', None)
        out.append(b)
    out.sort(key=lambda b: (-b['points'], b.get('last_sale') or '0000', b.get('address') or ''))
    return dict(read=today.isoformat(), zips=zips or order, year=yr, buildings=out, errors=errors, **note)


def cmd_leads(a):
    """Buildings whose public records give a reason the owner might sell. Not listings: nobody on the list has offered to sell."""
    if bool(a.zips) == bool(a.pins):
        raise SystemExit('Give one of: --zip 60624 (or several, 60624,60612), or --pins FILE with one parcel number per line.')
    pins, bad = None, 0
    if a.pins:
        if not Path(a.pins).is_file():
            raise SystemExit(f'No file at {a.pins}.')
        pins, bad = read_pins(a.pins)
        if not pins:
            raise SystemExit(f'No 14-digit parcel numbers (PINs) found in {a.pins}. One per line, dashes allowed: 16-14-214-008-0000.')
        if len(pins) > 6000:
            raise SystemExit(f'{len(pins):,} parcel numbers is too many for one run: split the file into parts of 6,000 or fewer.')
        zips = None
    else:
        zips = [z.strip() for z in a.zips.split(',') if z.strip()]
        if not zips or not all(re.fullmatch(r'\d{5}', z) for z in zips) or len(zips) > 6:
            raise SystemExit('--zip takes one to six 5-digit ZIP codes separated by commas: --zip 60624,60612')
    if a.top < 1 or a.numbers < 0:
        raise SystemExit('--top is 1 or more, --numbers is 0 or more.')
    R = find_leads(zips, pins)
    pool = [b for b in R['buildings'] if b['held']] if a.long_held else R['buildings']
    # a list someone handed over, and a list of long-time owners, are shown whole, best first; a ZIP shows only buildings with points
    hits = pool if (pins or a.long_held) else [b for b in pool if b['points'] > 0]
    top = hits[:a.top]
    for b in top[:a.numbers]:
        b['numbers'] = lead_numbers(b['pin'])
    study = (load('studies.json') if (DATA / 'studies.json').exists() else {}).get('leads')
    if a.json:
        print(json.dumps(dict(R, buildings=None, shown=top, with_a_reason=sum(1 for b in pool if b['points'] > 0),
                              all_buildings=len(R['buildings']), long_held_only=bool(a.long_held), lines_not_read=bad,
                              points=LEAD_POINTS, study=study), indent=1))
        return
    L, w = [], lambda s='': L.append(s)
    where = f"{len(pins):,} parcel number{'' if len(pins) == 1 else 's'} from {Path(a.pins).name}" if pins else ('ZIP ' if len(zips) == 1 else 'ZIPs ') + ', '.join(zips)
    w((f"# Long-time owners: 2 to 6 unit buildings with no recorded sale in {LEAD_HELD}+ years ({where})" if a.long_held else
       f"# Leads: 2 to 6 unit buildings whose records give a reason the owner might sell ({where})"))
    w(f"Read {R['read']} from Cook County and City of Chicago open data ({R['year']} parcel file).")
    w()
    w('**This is not a list of buildings for sale.** Nobody on it has offered to sell or asked to be contacted. It says where to look '
      'first, and why: each reason is read from the public record named under "What each reason means". A person\'s name is never shown. '
      'PIN is the county\'s 14-digit parcel number.')
    if a.long_held:
        w()
        w('Long-time owners sell a little less often than other owners, not more. This list is for finding an owner who could agree to be '
          'paid part of the price later. It is not a list of who is likely to sell.')
    w()
    if pins:
        w(f"- Parcel numbers read from the file: {R['pins_read']:,}" + (f" ({bad} entr{'y' if bad == 1 else 'ies'} could not be read as a parcel number)" if bad else ''))
        w(f"- Found in the county parcel file: {R['pins_found']:,}. Of those, 2 to 6 unit apartment buildings in Chicago (county class 2-11): "
          f"{R['flats']:,}. The rest are other kinds of property (houses, condos, land, mixed-use, larger buildings) or outside the city, "
          'and are left out.')
    else:
        w(f"- 2 to 6 unit apartment buildings in the ZIP{'s' if len(zips) > 1 else ''} (two-flats up to six-flats; county class 2-11): "
          f"{len(R['buildings']):,}")
    if a.long_held:
        w(f"- Buildings with no recorded sale in {LEAD_HELD}+ years: {len(pool):,}. They are listed with or without a reason that earns points.")
    w(f"- With at least one reason that earns points: {sum(1 for b in pool if b['points'] > 0):,}. Shown: {len(top)} of {len(hits):,}, most points first, then the longest held."
      + (f" `--top {len(hits)}` lists them all." if len(top) < len(hits) else ''))
    for e in R['errors']:
        w(f"- **Not read:** {e}. Buildings are scored without it.")
    w()
    if not top:
        w(f"No building in this set has gone {LEAD_HELD}+ years without a recorded sale." if a.long_held else
          'No building in this set shows any of the reasons below.')
    else:
        w('| # | Address | PIN | Area | Points | What the records show | Tax bill goes to | Last recorded sale |')
        w('|---:|---|---|---|---:|---|---|---|')
        for i, b in enumerate(top, 1):
            o = b.get('owner') or {}
            kind = dict(person='a person', company='a company', trust='a trust', estate='an estate', lender='a lender',
                        government='a public body').get(o.get('kind'), 'no name on the bill' if o else 'not read')
            who = kind + (f" ({shown_name(o['name'])})" if o.get('name') else '') + (', ' + mail_where(o) if o and mail_where(o) else '')
            sale = b['held'] or b.get('last_sale') or ('none on file' if b.get('sales_read') else 'not read')
            w(f"| {i} | {b.get('address') or 'address not read'} {b.get('zip') or ''} | {b['pin']} | {b.get('area') or ''} | {b['points']} | "
              f"{'; '.join(b['why']) or 'none of the reasons that earn points'} | {who} | {sale} |")
    shown = [b for b in top if b.get('numbers')]
    if shown:
        w()
        w(f"## Rough numbers for the top {len(shown)}, before anyone has seen inside")
        w('From the county record and nearby sales alone. The condition is unknown, so treat the rehab as a floor. Rehab is the '
          'renovation, priced here at the tool\'s medium level. The refinance is the long-term loan taken once the work is done and the '
          'building is rented. The last column is the price at which that loan would pay back every dollar put in.')
        w()
        w('| Address | County record | Worth after rehab | Rehab at a medium level | Most that could be paid and still get all cash back at the refinance |')
        w('|---|---|---:|---:|---:|')
        for b in shown:
            n = b['numbers']
            if n.get('error'):
                w(f"| {b.get('address') or b['pin']} | {n['error']} | | | |")
            else:
                mp = n.get('max_price')
                w(f"| {b.get('address') or b['pin']} | {n['units']} units, {n['sf']:,.0f} sq ft | {usd(n['arv'])} | {usd(n['rehab'])} | "
                  f"{usd(mp) if mp and mp > 0 else 'none: the rehab costs more than the refinance returns'} |")
        w()
        w('All Estimate. The worth number has a tested typical miss of 11.2%.')
    w()
    w('## What each reason means, and what was measured')
    if study:
        w(f"Tested on {study['buildings']:,} buildings of 2 to 6 units in {len(study['zips'])} ZIP codes ({', '.join(study['zips'])}). The records were read as they "
          f"stood at the end of {study['as_of'][:4]}, then each building was checked for a recorded sale of $10,000 or more from {study['sales_from']} to "
          f"{study['sales_to']}. {study['base_rate']:g}% had one. \"Times\" below is how many times that usual rate.")
        w()
        w('| Reason | Points | Buildings with it | Sold after | Times the usual rate |')
        w('|---|---:|---:|---:|---:|')
        sig = {k: g for k, g in study['signals'].items() if g}
        for k in sorted(sig, key=lambda k: (-LEAD_POINTS.get(k, 0), -sig[k]['times'])):
            g, pts = sig[k], LEAD_POINTS.get(k, 0)
            none = '0' + (' (too few buildings to trust)' if g['n'] < study.get('min_n', 50) and g['times'] >= 1.25 else '')
            w(f"| {LEAD_WORDS[k][0].upper() + LEAD_WORDS[k][1:]} | {pts or none} | {g['n']:,} | {g['rate']:g}% | {g['times']:g} |")
        w()
        bp = [f"{g['points']} point{'' if g['points'] == '1' else 's'}: {g['rate']:g}% of {g['n']:,}" for g in study.get('by_points', [])]
        w('By total points: ' + '; '.join(bp) + '.')
        lo = study.get('left_out')
        if lo and lo['by_points'] == study.get('by_points'):
            w(f"Scored on buildings the points had not seen (each ZIP with points set on the other {len(study['zips']) - 1}), the points "
              f"came out the same in all {lo['of']} runs, so the count above does not change.")
        elif lo:
            w('The same count on buildings the points had not seen (each ZIP scored with points set on the other '
              f"{len(study['zips']) - 1}): " + '; '.join(f"{g['points']} point{'' if g['points'] == '1' else 's'}: {g['rate']:g}% of {g['n']:,}"
                                                         for g in lo['by_points']) + '.')
        rc, hd = study.get('recent'), study.get('held')
        if rc:
            w(f"- **Changed hands in the last {LEAD_MONTHS} months: no points.** {rc['rate']:g}% of those {rc['n']:,} buildings sold again"
              + (f", at a middle price {rc['resale_ratio']:g} times what was paid" if rc.get('resale_ratio') else '')
              + ". That pattern usually means a rehab being resold, so these are not treated as leads unless the bill goes to a lender.")
        if hd:
            w(f"- **Long-time owners: no points.** Buildings with no recorded sale in {LEAD_HELD}+ years sold at {hd['times']:g} times the usual "
              'rate. They are marked because an owner who has held for decades may have little or no mortgage left, and that is who '
              'could agree to be paid part of the price later. The mortgage is not in these records: ask, or have the title searched.')
    else:
        w('The points are read from a measurement that is not in this copy (data/studies.json is missing): run `python3 scripts/studies.py leads`.')
    w()
    w(f"- **Vacant-building report.** A 311 report to the City in the last {LEAD_MONTHS} months that the building is vacant or abandoned. "
      'A report is a neighbor\'s call, not a finding.')
    w(f"- **Building violation cited.** Any City of Chicago building violation dated in the last {LEAD_MONTHS} months, open or closed, "
      'matched by street address.')
    w('- **Who the tax bill goes to, and where.** The Cook County mailing file for the tax bill. It can still show the last owner '
      'for some months after a sale.')
    w(f"- **Last recorded sale.** Cook County Assessor sales file, sales of $10,000 or more. It starts in {SALES_FROM}. "
      'A transfer with no price (between relatives, into a company, by a court) is not in it, so "long-time owner" is likely, not certain.')
    w()
    w('A sale after one of these reasons is not a sale to you, and most buildings on the list will not sell. The points add up reasons '
      'that were each measured alone. A building on a corner or with several street numbers can miss a violation or a report filed '
      'under its other address.')
    w()
    w('## Next')
    w('- Look at the building from the street, then run the full check: `deal.py check --pin PIN --price YOUR_OFFER`. '
      'For a long-time owner add `--carry PCT --carry-years N` to see the offer as part now, part later.')
    w('- What the owner owes and whether taxes are unpaid are not in open data. Search the PIN at the Cook County Clerk and Treasurer.')
    w('- Before writing to or visiting an owner, ask the team\'s attorney what Illinois requires when an owner is in foreclosure or '
      'behind on taxes. This list is public record, not legal advice.')
    print('\n'.join(L))


def cmd_areas(a):
    C = load('comps.json')
    seen = {}
    for r in C['market']:
        seen.setdefault(title(r['ca']), [0, 0, 0])[r['units'] - 2] += 1
    for k in sorted(seen):
        print(f"{k:28s} 2-flats {seen[k][0]:4d}  3-flats {seen[k][1]:4d}  4-flats {seen[k][2]:4d}")


def main(argv=None):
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
                     ('dmin', 'lender minimum coverage ratio'),
                     ('carry', 'seller terms: %% of the price the seller is paid later'.replace('%%', '%')),
                     ('carry_years', 'seller terms: years until the later part is due'),
                     ('carry_rate', 'seller terms: yearly interest % on the later part (default 0)'),
                     ('loan', 'seller terms: the loan taken at closing, in dollars (default: sized like the refinance)'),
                     ('pts', 'private lender fee: a set % of the buying and holding costs, not a yearly rate'),
                     ('sell', 'selling costs % of the sale price, for the sell-it view (default 7)')):
            p.add_argument('--' + k.replace('_', '-'), dest=k, type=float, help=h.replace('%', '%%'))
        p.add_argument('--drop-comps', dest='drop_comps',
                       help='leave sales out of the worth number: "newer" (renovated resales built in the last 30 years), '
                            'an address or part of one, or a PIN; several separated by commas')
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
    l.add_argument('--drop-comps', dest='drop_comps')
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
    t = sp.add_parser('team', help="the team's own numbers: show, set NAME VALUE, clear [NAME], names")
    t.add_argument('action', nargs='?', choices=['show', 'set', 'clear', 'names'], default='show')
    t.add_argument('name', nargs='?')
    t.add_argument('value', nargs='?')
    t.add_argument('--who', help='who gave the number, e.g. "Arpan"')
    t.add_argument('--note', help='what was said, in a few words')
    t.set_defaults(fn=cmd_team)
    g = sp.add_parser('leads', help='find 2 to 6 unit buildings whose public records give a reason the owner might sell (these are not listings)')
    g.add_argument('--zip', dest='zips', help='one to six ZIP codes, e.g. 60624 or 60624,60612')
    g.add_argument('--pins', help='a text file of parcel numbers (PINs), one per line, from any list: a tax sale, a foreclosure sale, a bank')
    g.add_argument('--top', type=int, default=25, help='how many to show (default 25)')
    g.add_argument('--long-held', dest='long_held', action='store_true', help='only buildings with no recorded sale in 20+ years, with or without points: where to look for an owner who could be paid part later (raise --top to see more)')
    g.add_argument('--numbers', type=int, default=5, help='how many of the top get rough worth and price numbers (default 5, 0 for none)')
    g.add_argument('--json', action='store_true')
    g.set_defaults(fn=cmd_leads)
    n = sp.add_parser('screen', help='rank many listings: a fast county pass on all, the full check on the best')
    n.add_argument('file', help='one listing per line: address | zip | price   (commas or tabs also work; # starts a comment)')
    n.add_argument('--top', type=int, default=12, help='how many of the best rows get the full check (default 12)')
    n.add_argument('--rehab', choices=['light', 'medium', 'full', 'gut'], help='rehab level used for every row (default medium)')
    n.add_argument('--max-price', type=float, dest='max_price')
    n.add_argument('--zips', help='only these ZIP codes, e.g. 60624,60612,60623')
    n.add_argument('--json', action='store_true')
    n.add_argument('--save', help='keep progress and every row in this JSON file (inside the skill folder); run the same command again to resume')
    n.set_defaults(fn=cmd_screen)
    a = ap.parse_args(argv)
    if a.cmd in ('check', 'lookup') and not (a.address or a.pin):
        ap.error('give an address, a Redfin link, or --pin')
    a.fn(a)


if __name__ == '__main__':
    main()
