"""Writes states.html, a page for every state in state/, their lines in sitemap.xml and 404.html from states.json,
vin.html from _vin/main.html (words and script) and _vin/makers.json,
and checklists.html with a page for every list in checklist/ from _lists/lists.json.
Run it from anywhere: python3 _states/build.py

The pages take their head, bar and footer from support.html, so they change with the rest of the site.
A state belongs in states.json only after its law was read twice, on an official site or in a copy of the
code that the page names, and only with what the law says. Never write that a copy kept in the app is accepted anywhere.
"""
import html
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = HERE.parent
DATA = json.loads((HERE / 'states.json').read_text())
STATES = sorted(DATA['states'], key=lambda s: s['name'])
NAME = {s['code']: s['name'] for s in STATES}
WORD = {'yes': 'Yes', 'no': 'No', 'unsaid': 'Not said', 'notneeded': 'No card needed'}
ALL = '''Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|District of Columbia|Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington|West Virginia|Wisconsin|Wyoming'''.split('|')
SAYS = {'yes': 'yes', 'no': 'no, keep the paper', 'unsaid': 'no official yes, so keep the paper', 'notneeded': 'no need to carry the card'}
ICON = {'yes': '<svg aria-hidden="true"><use href="#i-check"/></svg>', 'no': '<svg aria-hidden="true"><use href="#i-close"/></svg>', 'unsaid': '', 'notneeded': ''}
STORE = 'https://apps.apple.com/app/apple-store/id6838867229?pt=128819172&amp;ct=states_page&amp;mt=8'
STORE_VIN = STORE.replace('states_page', 'vin_page')
STORE_LISTS = STORE.replace('states_page', 'checklists')
# The neighbors of a state. Corners and borders across the Great Lakes are left out; Alaska has none.
NEXT = {k: v.split() for k, v in (x.split(':') for x in """AL:FL GA MS TN|AK:|AZ:CA NV NM UT|AR:LA MS MO OK TN TX|CA:AZ NV OR|CO:KS NE NM OK UT WY|CT:MA NY RI|DE:MD NJ PA|DC:MD VA|FL:AL GA|GA:AL FL NC SC TN
ID:MT NV OR UT WA WY|IL:IN IA KY MO WI|IN:IL KY MI OH|IA:IL MN MO NE SD WI|KS:CO MO NE OK|KY:IL IN MO OH TN VA WV|LA:AR MS TX|ME:NH|MD:DE DC PA VA WV|MI:IN OH WI|MS:AL AR LA TN|MO:AR IL IA KS KY NE OK TN
MT:ID ND SD WY|NE:CO IA KS MO SD WY|NV:AZ CA ID OR UT|NJ:DE NY PA|NY:CT MA NJ PA VT|NC:GA SC TN VA|ND:MN MT SD|OH:IN KY MI PA WV|OK:AR CO KS MO NM TX|OR:CA ID NV WA|PA:DE MD NJ NY OH WV|RI:CT MA|SC:GA NC
SD:IA MN MT NE ND WY|TN:AL AR GA KY MS MO NC VA|TX:AR LA NM OK|UT:AZ CO ID NV WY|VT:MA NH NY|VA:DC KY MD NC TN WV|WA:ID OR|WV:KY MD OH PA VA|WI:IL IA MI MN|WY:CO ID MT NE SD UT""".replace('\n', '|').split('|'))}
AWAY = {'HI': 'Hawaii', 'MA': 'Massachusetts', 'MN': 'Minnesota', 'NH': 'New Hampshire', 'NM': 'New Mexico'}
e = html.escape


def slug(s):
    return s['name'].lower().replace(' ', '-')


def names(codes):
    return series(sorted('DC' if c == 'DC' else NAME.get(c, c) for c in codes))


def series(n, last='and'):
    return ', '.join(n[:-1]) + f' {last} ' + n[-1] if len(n) > 1 else n[0]


def answer(part):
    note = f'<small>{e(part["note"])}</small>' if part['note'] else ''
    return f'<span class="ans {part["answer"]}">{ICON[part["answer"]]}{WORD[part["answer"]]}</span>{note}'


def day(iso):
    y, m, d = iso.split('-')
    return f'{ {"12": "December", "01": "January"}[m] } {int(d)}, {y}'


def link(t, u):
    return f'<a href="{e(u)}">{e(t)}</a>'


def file(s):
    return f'state/{slug(s)}.html'


def row(s):
    return (f'        <tr><th scope="row"><a href="{file(s)}">{e(s["name"])}</a></th>'
            f'<td>{answer(s["insurance"])}</td><td>{answer(s["registration"])}</td></tr>')


def app():
    return f'''    <aside class="states-app">
      <svg aria-hidden="true"><use href="#logo"/></svg>
      <div>
        <h2>Keep a copy of both</h2>
        <p>Car Papers keeps your registration and insurance card on your iPhone and can remind you before they expire. Your copies are backups. A photo may not count as proof, so carry what your state asks for. Free to download.</p>
        <a class="badge" href="{STORE}"><img src="assets/app-store-badge.svg" width="150" height="50" alt="Download on the App Store"></a>
      </div>
    </aside>'''


GLOVE = '''    <h2>What else belongs in the glove box?</h2>
    <p><a href="checklist/glove-box.html">Our checklist</a> fits on one page to print: nine things to keep in it, and six to take out of the car.</p>'''
LEGAL = 'This is general information, not legal advice. Laws change, and an officer or a court may read them differently.'
n = len(STATES)
ins = [s for s in STATES if s['insurance']['answer'] == 'yes']
reg = [s for s in STATES if s['registration']['answer'] == 'yes']
image = [s['code'] for s in ins if 'image' in s['insurance']['note']]
insurer = [s['code'] for s in ins if 'insurer' in s['insurance']['note'] or s['insurance'].get('from_insurer')]
photo = [s['code'] for s in reg if 'photo' in s['registration']['note']]
own = [s['code'] for s in reg if 'DMV' in s['registration']['note']]
free = [s['code'] for s in STATES if s['registration']['answer'] == 'notneeded']
rest = DATA['rest_of_the_phone']
missing = [x for x in ALL if x not in NAME.values()]
assert sorted(AWAY.values()) == sorted(missing) and sorted(NEXT) == sorted(NAME), 'a new state needs its neighbors in NEXT'
assert all(a in NEXT[b] for a in NEXT for b in NEXT[a] if b in NAME), 'neighbors go both ways'
assert set(NAME.values()) <= set(ALL)
assert sorted(DATA['renew_missing']) == sorted(missing), 'a renewal link for every state that is still missing'
assert sorted(sum(rest.values(), [])) == sorted(NAME), 'every state needs its place in rest_of_the_phone'
# These sentences are written out by hand below. If one of these fails, read the new state's law and change the text with it.
assert photo == ['MI', 'UT'] and own == ['ND', 'WV'] and free == ['IL', 'NC', 'WI']
assert rest['warrant_or_consent'] == ['SC'] and rest['warrant_or_cause'] == ['AR'] and 'DC' in NAME and 'KY' in insurer and 'TN' in rest['no_consent']
last = max(s['read'] for s in STATES)
many = f'{n - 1} states and DC'
pick = '\n'.join(f'<option value="{"state/" + x.lower().replace(" ", "-") + ".html" if x in NAME.values() else "#missing"}">{x}</option>' for x in ALL)

main = f'''<main id="main" class="doc states">
  <div class="doc-head">
    <h1>Can you show your car papers on&nbsp;your&nbsp;phone?</h1>
    <p class="meta">Insurance card and registration in {many}, with links to the official sources.</p>
  </div>
  <div class="doc-body">
    <div class="pick" hidden>
      <label for="pick">Go to your state</label>
      <select id="pick"><option value="">Choose a state</option>
{pick}
      </select>
    </div>
    <script>(function(p){{var s=p.querySelector('select'),old='state/'+location.hash.slice(1)+'.html';p.hidden=false;s.onchange=function(){{if(this.value)location.href=this.value}};for(var i=0;i<s.options.length;i++)if(s.options[i].value===old)location.replace(old)}})(document.querySelector('.pick'))</script>
    <div class="score">
      <p><b>{len(ins)} of {n}</b> let you show your insurance card on a phone.</p>
      <p><b>{len(reg)} of {n}</b> say the same about your registration.</p>
    </div>
    <table>
      <caption>The answers, state by state</caption>
      <thead><tr><th scope="col">State</th><th scope="col">Insurance card on a phone</th><th scope="col">Registration on a phone</th></tr></thead>
      <tbody>
{chr(10).join(row(s) for s in STATES)}
      </tbody>
    </table>
    <p class="hint">“Not said” means that we found no official word that a phone counts. Keep the paper in the car there, and wherever the answer is no. “No card needed” means that you don’t have to carry the card in an ordinary car. The car itself still has to be registered. Choose a state for its page with the details and the official sources.</p>

    <h2>Does a photo of the insurance card count?</h2>
    <p>In Kentucky it doesn’t: the electronic card has to come from your insurer. {series(sorted(NAME[c] for c in insurer if c != "KY"))} also speak of what your insurer gives you. The rules of {names(image)} name an image of the card. The other states with a yes allow an electronic card without saying whether a photo you took is enough. Your insurer’s own version is the safer choice everywhere.</p>
    <h2>And a photo of the registration?</h2>
    <p>Michigan and Utah name a photo of it, and DC names an image of it. North Dakota and West Virginia name only the electronic version that the state itself provides. The other states with a yes don’t say whether a photo you took is enough.</p>
    <h2>Where don’t I have to carry the registration card?</h2>
    <p>Wisconsin doesn’t ask it of cars. The Illinois rule covers only trucks and other second-division vehicles over 8,000 pounds or towing a trailer. And in North Carolina you don’t need the card for a registration applied for since October 1, 2026.</p>
    <h2>Can an officer look through my phone?</h2>
    <p>That depends on the state. When you show your insurance card on it:</p>
    <ul>
      <li><b>Only the card.</b> In {names(rest["only_the_card"])} the officer may look only at your proof of insurance during that check, at nothing else on the phone.</li>
      <li><b>No consent to more.</b> In {names(c for c in rest["no_consent"] if c != "TN")} showing it doesn’t count as your consent to look at the rest. Tennessee says the same about the registration.</li>
      <li><b>No search because of it.</b> Showing it doesn’t allow a search of the phone. That takes a search warrant or your written consent in South Carolina, and a search warrant or probable cause in Arkansas.</li>
      <li><b>No rule found.</b> For {names(rest["nothing_found"])} we found nothing about it.</li>
    </ul>
    <h2 id="missing">Why is my state missing?</h2>
    <p>We add a state only after reading its rules twice. For {series(missing)} we’re still missing an answer. Until yours is here, keep both papers in the car.</p>
    <p>To renew your registration in one of them, start here: {series([f'<a href="{e(u)}">{e(s)}</a>' for s, u in sorted(DATA['renew_missing'].items())])}.</p>

{app()}
{GLOVE}
    <p class="hint">{LEGAL} Last read {day(last)}. Found a mistake? <a href="support.html">Tell us</a>.</p>
  </div>
</main>'''

def swap(pattern, new, text):
    out, k = re.subn(pattern, lambda _: new, text, count=1, flags=re.S)
    assert k == 1, pattern
    return out


def write(name, address, title, desc, heading, picture, main, store=STORE):
    """One page: support.html's head, bar and footer around `main`. Links in `main` are written as seen from the site's top folder."""
    page = (SITE / 'support.html').read_text()
    page = swap(r'<title>.*?</title>', f'<title>{title}</title>', page)
    page = swap(r'<meta name="description"[^>]*>', f'<meta name="description" content="{desc}">', page)
    page = swap(r'<link rel="canonical"[^>]*>', f'''<link rel="canonical" href="https://carpapers.org/{address}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Car Papers">
<meta property="og:url" content="https://carpapers.org/{address}">
<meta property="og:title" content="{heading}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://carpapers.org/assets/{picture}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">''', page)
    page = page.replace(' aria-current="page"', '')
    page = swap(r'<a class="pill-small".*?</a>', f'<a class="pill-small" href="{store}">Get the app</a>', page)
    page = swap(r'<main .*?</main>', main, page)
    if '/' in name:
        page = re.sub(r'\b(href|src)="(?!https?:|mailto:|#|/)(?:\./)?', r'\1="../', page)
    (SITE / name).parent.mkdir(exist_ok=True)
    (SITE / name).write_text(page)
    return len(page)


size = write('states.html', 'states', 'Insurance card and registration on your phone: the law by state',
             f'Can you show your insurance card or registration on your phone? What the law says in {many}, with links to the official sources.',
             'Can you show your car papers on your phone?', 'og-states.jpg', main)


# ---- a page for every state
def phone(s):
    """What an officer may look at besides the card, in the words of the overview."""
    c = s['code']
    if c in rest['only_the_card']:
        return 'During the insurance check the officer may look only at your proof of insurance, at nothing else on the phone.'
    if c in rest['no_consent']:
        return f'Showing your {"registration" if c == "TN" else "insurance card"} on it doesn’t count as your consent to look at the rest.'
    if c in rest['nothing_found']:
        return 'We found no rule about it.'
    more = {'SC': 'your written consent', 'AR': 'probable cause'}[c]
    return f'Showing your insurance card on it doesn’t allow a search. That takes a search warrant or {more}.'


def card(name, part):
    keep = 'Keep the paper in the car.' if part['answer'] in ('no', 'unsaid') and 'keep the card' not in part['text'] else ''
    note = f'<small>{e(part["note"])}</small>' if part['note'] else ''
    return (f'      <p><span>{name}</span><b class="{part["answer"]}">{WORD[part["answer"]]}</b>{note}{e(part["text"])}'
            + (f' <strong>{keep}</strong>' if keep else '') + '</p>')


def months(w):
    """The table of a state that goes by last names, as a small grid."""
    if 'months' not in w:
        return ''
    cells = ''.join(f'<li><b>{m}</b> {x}</li>' for m, x in w['months'])
    return f'\n    <ul class="months">{cells}</ul>' + (f'\n    <p>{e(w["after"])}</p>' if w['after'] else '')


def beside(c):
    if c in NAME:
        return row(next(s for s in STATES if s['code'] == c))
    return f'        <tr><th scope="row">{AWAY[c]}</th><td colspan="2"><a href="states.html#missing">We’re still missing an answer</a></td></tr>'


def one(s):
    place = 'DC' if s['code'] == 'DC' else s['name']
    heading = f'Can you show insurance and registration on your phone in {place}?'
    part = []
    part.append(f'''    <h2>Can an officer look through the rest of your phone?</h2>
    <p>{phone(s)}</p>''')
    if s['moving']:
        part.append(f'''    <h2>Just moved to {place}?</h2>
    <p>{e(s["moving"])}</p>''')
    if 'when' in s:
        part.append(f'''    <h2>{s["when"].get("title", "When does your registration run out?")}</h2>
    <p>{e(s["when"]["text"])}</p>{months(s["when"])}''')
    note = ' ' + e(s['type_note']) if s['type_note'] else ''
    part.append(f'''    <h2>Where do you renew your registration?</h2>
    <p>Start on <a href="{e(s["renew"])}">this official page</a>, or type <b class="type">{e(s["type_in"])}</b> yourself.{note} Look-alike sites can come first in a search and add a fee.</p>''')
    near = sorted(NEXT[s['code']], key=lambda c: NAME.get(c) or AWAY[c])
    if near:
        part.append(f'''    <table>
      <caption>What the neighboring states say</caption>
      <thead><tr><th scope="col">State</th><th scope="col">Insurance card on a phone</th><th scope="col">Registration on a phone</th></tr></thead>
      <tbody>
{chr(10).join(beside(c) for c in near)}
      </tbody>
    </table>''')
    part += [app(), GLOVE]
    read = [f'      <li>{link(*x)}, read {day(s["read"])}</li>' for x in s['sources']]
    read += [f'      <li>{link(*x)}, read {day(s["when"]["read"])}</li>' for x in s.get('when', {}).get('sources', [])]
    trail = json.dumps({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'State by state', 'item': 'https://carpapers.org/states'},
        {'@type': 'ListItem', 'position': 2, 'name': s['name']}]})
    body = f'''<main id="main" class="doc states">
  <div class="doc-head">
    <p class="back"><a href="states.html"><svg aria-hidden="true"><use href="#i-chevron-left"/></svg>All states</a></p>
    <h1>{heading}</h1>
  </div>
  <div class="doc-body">
    <div class="score answers">
{card("Insurance card", s["insurance"])}
{card("Registration", s["registration"])}
    </div>
{chr(10).join(part)}
    <h2>Sources</h2>
    <ul>
{chr(10).join(read)}
    </ul>
    <p class="hint">{LEGAL} “Not said” means that we found no official word that a phone counts. Found a mistake? <a href="support.html">Tell us</a>.</p>
  </div>
  <script type="application/ld+json">{trail}</script>
</main>'''
    says = lambda part: SAYS[part['answer']] + ((' ' if part['note'].startswith('if ') else ', ') + part['note'] if part['note'] else '')
    desc = e(f'Insurance card on your phone in {place}: {says(s["insurance"])}. Registration: {says(s["registration"])}. With the official sources and where to renew.')
    return write(file(s), f'state/{slug(s)}', f'{s["name"]}: insurance card and registration on your phone', desc, heading, f'state/{slug(s)}.jpg', body)


sizes = [one(s) for s in STATES]
(SITE / 'state' / 'index.html').write_text('''<!doctype html>
<html lang="en-US">
<meta charset="utf-8">
<title>State by state: Car Papers</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="https://carpapers.org/states">
<meta http-equiv="refresh" content="0; url=../states.html">
<a href="../states.html">State by state</a>
</html>
''')
# ---- the page that checks a VIN
makers = json.loads((SITE / '_vin/makers.json').read_text())
packed = lambda d: json.dumps(d, ensure_ascii=False, separators=(',', ':'))
NEWEST = 2027  # the newest model year on sale: raise it every summer, then a code such as W gets its second year
code = [f'      <li id="code-{c}"><b>{c}</b>{1980 + i}' + (f' or {2010 + i}' if 2010 + i <= NEWEST else '') + '</li>' for i, c in enumerate('ABCDEFGHJKLMNPRSTVWXY123456789')]
vin = (SITE / '_vin/main.html').read_text()
for a, b in (('<!--codes-->', chr(10).join(code)), ('<!--store-->', STORE_VIN), ('<!--makes-->', packed({g: {series(n.split(' / '), 'or'): p for n, p in d.items()} for g, d in makers.items()}))):
    assert vin.count(a) == 1, a
    vin = vin.replace(a, b)
write('vin.html', 'vin', 'VIN check digit calculator and model year chart',
      'Type a VIN to see if its check digit fits, and which make and model year it stands for. Free, in your browser, nothing is sent. With a chart of all year codes.',
      'Does your VIN add up?', 'og-vin.jpg', vin, STORE_VIN)
# ---- checklists to print
LISTS = json.loads((SITE / '_lists/lists.json').read_text())
ICONS = {  # the symbols of 49 CFR 571.101, table 1, in the shapes of our 3D scenes (y grows downwards here)
    'oil': '<path d="M-.8-.12H.06L.2.03 1.02-.34.42.52H-.8ZM-.8-.06-1.22-.24-1.3.06-.8.24M-.36-.12V-.34M-.58-.38H-.14"/><path d="M1.22-.14C1.27 0 1.325.07 1.325.16a.105.105 0 0 1-.21 0c0-.09.055-.16.105-.3Z" fill="currentColor" stroke="none"/>',
    'heat': '<path d="M0 .28V-.92" stroke-width=".2"/><circle cy=".28" r=".215" fill="currentColor" stroke="none"/><path d="M.1-.74H.38M.1-.46H.38M.1-.18H.38M-1.06.3q.117-.11.233 0t.234 0 .233 0M.36.3q.117-.11.233 0t.234 0 .233 0M-.94.7q.157-.13.313 0t.314 0 .313 0 .313 0 .314 0 .313 0" stroke-width=".115"/>',
    'battery': '<path d="M-1-.46H1V.62H-1Z"/><path d="M-.73-.6H-.37M.37-.6H.73" stroke-width=".2" stroke-linecap="butt"/><path d="M-.72-.02H-.38M.38-.02H.72M.55-.19V.15" stroke-width=".12"/>',
    'engine': '<path d="M-.62-.42H-.34L-.2-.58H.42L.62-.34H.8V-.12H1.04V.62H.8V.4H.62L.44.66H-.24L-.44.42H-.62ZM-.62-.02H-.92M-.94-.34V.3M.1-.58V-.82M-.22-.86H.42"/>',
    'tire': '<path d="M-.56-.96V-.82L-.72-.56-.86-.28-.9 0-.86.26-.74.52-.56.78H.56L.74.52.86.26.9 0 .86-.28.72-.56.56-.82V-.96M0-.68V0"/><path d="M-.56.84V.98M-.28.84V.98M0 .84V.98M.28.84V.98M.56.84V.98" stroke-linecap="butt"/><circle cy=".36" r=".11" fill="currentColor" stroke="none"/>',
    'brake': '<text y=".26" text-anchor="middle" font-size=".78" font-weight="700" textLength="2.3" lengthAdjust="spacingAndGlyphs" fill="currentColor" stroke="none">BRAKE</text>',
}
TALL = {'glove-box': 923, 'take-out': 797, 'winter': 923, 'new-driver': 923, 'crash': 797, 'used-car': 923, 'dash-lights': 797}
APPS = {
    'papers': ('Keep a copy on your iPhone', 'Car Papers keeps your registration and insurance card on your iPhone and can remind you before they expire. Your copies are backups. A photo may not count as proof, so carry what your state asks for. Free to download.'),
    'vin': ('Scan a VIN with your&nbsp;iPhone', 'Car Papers reads it with the camera and checks it on your iPhone. If you tap for it, it looks up the model in NHTSA’s public data, with recalls and crash ratings for that model. For recalls on one very car, use nhtsa.gov/recalls. Checking a VIN is free. Free to download.'),
}


def words(t):
    """Text with [words](address) as links."""
    return re.sub(r'\[([^]]+)\]\(([^)]+)\)', lambda m: f'<a href="{m[2]}">{m[1]}</a>', html.escape(t, quote=False))


def shelf(name, alt, lazy=True):
    return f'<img class="shelf" src="assets/lists/{name}.webp" width="900" height="{TALL[name]}"{" loading=lazy" if lazy else ""} alt="{e(alt)}">'


def boxes(items):
    return '\n'.join(f'      <li><label><input type="checkbox"><span><b>{e(i["t"])}</b>{words(i["n"])}</span></label></li>' for i in items)


def lined(items):
    return '\n'.join(f'      <li><b>{e(i["t"])}{"" if i["t"][-1] in ".?!" else ":"}</b>{" " + words(i["n"]) if i["n"] else ""}</li>' for i in items)


def tile(x):
    name = x['groups'][0]['picture'] if 'groups' in x else x['picture']
    return f'      <li><a href="checklist/{x["id"]}.html">{shelf(name, "")}<b>{e(x["name"])}</b><span>{e(x["line"])}</span></a></li>'


def ad(kind):
    head, text = APPS[kind]
    return f'''    <aside class="states-app">
      <svg aria-hidden="true"><use href="#logo"/></svg>
      <div>
        <h2>{head}</h2>
        <p>{text}</p>
        <a class="badge" href="{STORE_LISTS}"><img src="assets/app-store-badge.svg" width="150" height="50" alt="Download on the App Store"></a>
      </div>
    </aside>'''


def steps(x):
    return f'    <h2>{e(x["steps"]["h"])}</h2>\n    <ol class="steps">\n{lined(x["steps"]["items"])}\n    </ol>'


def checklist(x):
    part = [f'''    <p class="get"><a class="button" href="assets/print/{x["id"]}.pdf">Print it</a><span>One page, as a PDF</span></p>''']
    if x['id'] == 'crash':                       # there, what to do comes before the photos
        part.append(steps(x))
    for i, g in enumerate(x.get('groups', [])):
        part.append(f'''    <h2>{e(g["h"])}</h2>
    {shelf(g["picture"], g["alt"], i > 0 or x["id"] == "crash")}
    <ul class="boxes">
{boxes(g["items"])}
    </ul>''')
    if 'lights' in x:
        rows = '\n'.join(f'      <li class="{l["colour"]}"><svg viewBox="-1.45 -1.1 2.9 2.2" aria-hidden="true">{ICONS[l["icon"]]}</svg><div><b>{e(l["t"])}</b> <small>{l["colour"]} light</small><p>{words(l["n"])}</p></div></li>' for l in x['lights'])
        part.append(f'    {shelf(x["picture"], x["alt"], False)}\n    <ul class="lights">\n{rows}\n    </ul>')
    if 'write' in x:
        part.append(f'    <h2>{e(x["write"]["h"])}</h2>\n    <ul>\n{lined(x["write"]["items"])}\n    </ul>\n    <p>The PDF has room for all of it, for two other cars and for a sketch.</p>')
    if 'steps' in x and x['id'] != 'crash':
        part.append(steps(x))
    if 'try' in x:
        part.append(f'    <h2>{e(x["try"]["h"])}</h2>\n    <ul class="boxes">\n{boxes(x["try"]["items"])}\n    </ul>')
    if 'fields' in x:
        rows = '\n'.join(f'      <li>{e(f)}</li>' for r in x['fields']['rows'] for f in r)
        part.append(f'    <h2>{e(x["fields"]["h"])}</h2>\n    <ul>\n{rows}\n    </ul>\n    <p>The PDF has lines to write them down.</p>')
    part += [f'    <h2>{e(q["h"])}</h2>\n    <p>{words(q["p"])}</p>' for q in x['more']]
    part.append(ad(x['app']))
    others = '\n'.join(tile(y) for y in LISTS['lists'] if y is not x)
    part.append(f'    <h2 class="no-print">More checklists</h2>\n    <ul class="tiles small">\n{others}\n    </ul>')
    read = '\n'.join(f'      <li>{link(s[0], s[1])}, {e(s[2])}, read {day(s[3] if len(s) > 3 else LISTS["read"])}</li>' for s in x['sources'])
    part.append(f'    <h2>Sources</h2>\n    <ul class="read">\n{read}\n    </ul>\n    <p class="hint">Facts and safety advice come from these sources, everyday tips from us. General information, not legal advice. Found a mistake? <a href="support.html">Tell us</a>.</p>')
    trail = json.dumps({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Checklists', 'item': 'https://carpapers.org/checklists'},
        {'@type': 'ListItem', 'position': 2, 'name': x['name']}]})
    body = f'''<main id="main" class="doc list">
  <div class="doc-head">
    <p class="back"><a href="checklists.html"><svg aria-hidden="true"><use href="#i-chevron-left"/></svg>All checklists</a></p>
    <h1>{e(x["h1"])}</h1>
    <p class="meta">{e(x["meta"])}</p>
  </div>
  <div class="doc-body">
{chr(10).join(part)}
  </div>
  <script type="application/ld+json">{trail}</script>
</main>'''
    return write(f'checklist/{x["id"]}.html', f'checklist/{x["id"]}', e(x['title']), e(x['desc']), e(x['h1']), f'lists/{x["id"]}.jpg', body, STORE_LISTS)


assert all(len(x['desc']) <= 165 for x in LISTS['lists'])
pages = [checklist(x) for x in LISTS['lists']]
write('checklists.html', 'checklists', 'Car checklists to print: glove box, winter, used car, after a crash',
      'Six one-page checklists to print for your car: glove box, winter kit, new driver, used car, after a crash and dashboard lights. Free, no sign-up, with the sources.',
      'Car checklists to print', 'lists/all.jpg', f'''<main id="main" class="doc list">
  <div class="doc-head">
    <h1>Car checklists to&nbsp;print</h1>
    <p class="meta">Six lists of one page each, for the glove box or the fridge door. Free, no sign-up, with the sources.</p>
  </div>
  <div class="doc-body">
    <ul class="tiles">
{chr(10).join(tile(x) for x in LISTS["lists"])}
    </ul>
    <h2>Which papers belong in the car?</h2>
    <p>That depends on your state. We looked up what the law says about showing your insurance card and registration on a phone, <a href="states.html">state by state</a>.</p>
{ad("papers")}
  </div>
</main>''', STORE_LISTS)
extra = {p.name for p in (SITE / 'checklist').glob('*.html')} - {'index.html'} - {f'{x["id"]}.html' for x in LISTS['lists']}
assert not extra, f'pages of checklists that are no longer in lists.json: {extra}'
(SITE / 'checklist' / 'index.html').write_text((SITE / 'state' / 'index.html').read_text().replace('State by state', 'Checklists').replace('states', 'checklists'))
# ---- an address that doesn't exist. GitHub Pages shows 404.html for it; the script sends /tx, /Texas and /State/Texas to the right page, because the server tells capital letters apart.
short = {k: f'/state/{slug(s)}' for s in STATES for k in (s['code'].lower(), slug(s))}
short.update({k: '/states#missing' for c, x in AWAY.items() for k in (c.lower(), x.lower().replace(' ', '-'))})
short.update({'dc': short['district-of-columbia'], 'washington-dc': short['district-of-columbia'], 'states': '/states', 'state': '/states', 'vin': '/vin', 'vins': '/vin', 'vin-check': '/vin', 'vincheck': '/vin', 'links': '/links', 'link': '/links', 'support': '/support.html', 'help': '/support.html', 'privacy': '/privacy.html'})
short.update({k: f'/checklist/{i}' for i, ks in {'glove-box': 'glove-box glovebox', 'winter': 'winter winter-kit', 'new-driver': 'new-driver newdriver first-car', 'crash': 'crash accident', 'used-car': 'used-car usedcar', 'dashboard-lights': 'dashboard-lights dash-lights lights dashboard'}.items() for k in ks.split()})
short.update({k: '/checklists' for k in ('checklists', 'checklist', 'lists', 'list', 'print')})
page = (SITE / 'support.html').read_text()
page = swap(r'<title>.*?</title>', '<title>Page not found: Car Papers</title>', page)
page = swap(r'<meta name="description"[^>]*>\n<link rel="canonical"[^>]*>', '<meta name="robots" content="noindex">', page)
page = page.replace(' aria-current="page"', '')
page = swap(r'<main .*?</main>', f'''<main id="main" class="doc">
  <script>(function(k){{var a=decodeURIComponent(location.pathname).toLowerCase().replace(/\\/+$/,'').replace(/\\.html$/,'').split('/').pop().replace(/[ _.]+/g,'-');if(k.hasOwnProperty(a)&&k[a]!==location.pathname)location.replace(k[a])}})({json.dumps(short, separators=(",", ":"))})</script>
  <div class="doc-head">
    <h1>This page doesn’t exist.</h1>
    <p class="meta">Maybe a letter got lost in the address.</p>
  </div>
  <div class="doc-body">
    <h2>Looking for your state?</h2>
    <p><a href="/states">Insurance card and registration on your phone, state by state</a></p>
    <h2>Looking for something to print?</h2>
    <p><a href="/checklists">Car checklists: glove box, winter kit, used car and more</a></p>
    <h2>Looking for the app?</h2>
    <p><a href="/">Car Papers for iPhone</a></p>
  </div>
</main>''', page)
(SITE / '404.html').write_text(re.sub(r'\b(href|src)="(?!https?:|mailto:|#|/)(?:\./)?', r'\1="/', page))
left = {p.name for p in (SITE / 'state').glob('*.html')} - {'index.html'} - {f'{slug(s)}.html' for s in STATES}
assert not left, f'pages of states that are no longer in states.json: {left}'
map_ = (SITE / 'sitemap.xml').read_text()
map_ = re.sub(r'  <url><loc>https://carpapers\.org/state/[^\n]*\n', '', map_)
map_ = re.sub(r'  <url><loc>https://carpapers\.org/checklist[^\n]*\n', '', map_)
map_ = swap(r'(?=  <url><loc>https://carpapers\.org/states</loc>)', ''.join(f'  <url><loc>https://carpapers.org/{a}</loc></url>\n' for a in ['checklists'] + [f'checklist/{x["id"]}' for x in LISTS['lists']]), map_)
map_ = swap(r'(?<=/states</loc></url>\n)', ''.join(f'  <url><loc>https://carpapers.org/state/{slug(s)}</loc></url>\n' for s in STATES), map_)
(SITE / 'sitemap.xml').write_text(map_)
print(f'states.html: {many}, still missing {len(missing)}, insurance {len(ins)}, registration {len(reg)}, {size} characters; {len(sizes)} state pages, {min(sizes)} to {max(sizes)} characters; {len(pages)} checklists, {min(pages)} to {max(pages)}')
