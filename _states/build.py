"""Writes states.html from states.json. Run it from anywhere: python3 _states/build.py

The page takes its head, bar and footer from support.html, so it changes with the rest of the site.
A state belongs in states.json only after its law was read twice, on the state's own site, and only
with what the law says. Never write that a copy kept in the app is accepted anywhere.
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
WORD = {'yes': 'Yes', 'no': 'No', 'unsaid': 'Not said'}
ICON = {'yes': '<svg aria-hidden="true"><use href="#i-check"/></svg>', 'no': '<svg aria-hidden="true"><use href="#i-close"/></svg>', 'unsaid': ''}
STORE = 'https://apps.apple.com/app/apple-store/id6838867229?pt=128819172&amp;ct=states_page&amp;mt=8'
e = html.escape


def slug(s):
    return s['name'].lower().replace(' ', '-')


def names(codes):
    n = sorted(NAME[c] for c in codes)
    return ', '.join(n[:-1]) + ' and ' + n[-1] if len(n) > 1 else n[0]


def answer(part):
    note = f'<small>{e(part["note"])}</small>' if part['note'] else ''
    return f'<span class="ans {part["answer"]}">{ICON[part["answer"]]}{WORD[part["answer"]]}</span>{note}'


def day(iso):
    y, m, d = iso.split('-')
    return f'{ {"12": "December", "01": "January"}[m] } {int(d)}, {y}'


def row(s):
    return (f'        <tr><th scope="row"><a href="#{slug(s)}">{e(s["name"])}</a></th>'
            f'<td>{answer(s["insurance"])}</td><td>{answer(s["registration"])}</td></tr>')


def section(s):
    link = lambda t, u: f'<a href="{e(u)}">{e(t)}</a>'
    moving = f'\n        <div><dt>Moved there?</dt><dd>{e(s["moving"])}</dd></div>' if s['moving'] else ''
    return f'''    <section class="state" id="{slug(s)}">
      <h3>{e(s["name"])}</h3>
      <dl>
        <div><dt>Insurance card</dt><dd>{answer(s["insurance"])} <span>{e(s["insurance"]["text"])}</span></dd></div>
        <div><dt>Registration</dt><dd>{answer(s["registration"])} <span>{e(s["registration"]["text"])}</span></dd></div>{moving}
      </dl>
      <p class="source">{link("Renew your registration", s["renew"])}<br>Read {day(s["read"])}: {" · ".join(link(*x) for x in s["sources"])}</p>
    </section>'''


n = len(STATES)
ins = [s for s in STATES if s['insurance']['answer'] == 'yes']
reg = [s for s in STATES if s['registration']['answer'] == 'yes']
image = [s['code'] for s in ins if 'image' in s['insurance']['note']]
insurer = [s['code'] for s in ins if 'insurer' in s['insurance']['note']]
photo = [s['code'] for s in reg if 'photo' in s['registration']['note']]
rest = DATA['rest_of_the_phone']
assert sorted(sum(rest.values(), [])) == sorted(NAME), 'every state needs its place in rest_of_the_phone'
assert len(ins) == n, 'the text says every state on the page allows the insurance card'
last = max(s['read'] for s in STATES)

main = f'''<main id="main" class="doc states">
  <div class="doc-head">
    <h1>Can you show your car papers on&nbsp;your&nbsp;phone?</h1>
    <p class="meta">Insurance card and registration, state by state, with links to the official sources.</p>
  </div>
  <div class="doc-body">
    <div class="score">
      <p><b>{len(ins)} of {n}</b> let you show your insurance card on a phone.</p>
      <p><b>{len(reg)} of {n}</b> say the same about your registration.</p>
    </div>
    <table>
      <caption>What each state’s law says</caption>
      <thead><tr><th scope="col">State</th><th scope="col">Insurance card on a phone</th><th scope="col">Registration on a phone</th></tr></thead>
      <tbody>
{chr(10).join(row(s) for s in STATES)}
      </tbody>
    </table>
    <p class="hint">“Not said” means that the law doesn’t mention phones. Keep the paper in the car there, and wherever the answer is no.</p>

    <h2>Does a photo of the insurance card count?</h2>
    <p>The laws of {names(image)} name an image of the card. {names(insurer)} ask for the version your insurer gives you. The others allow an electronic card without saying whether a photo you took is enough. Your insurer’s own version is the safer choice everywhere.</p>
    <h2>And a photo of the registration?</h2>
    <p>Only {names(photo)} names a photo. West Virginia’s law names only the electronic card its DMV issues. And North Carolina, which isn’t in the table yet, <a href="https://www.ncdot.gov/dmv/title-registration/registration/pages/digital-vehicle-registration.aspx">doesn’t ask you to carry the card at all</a> for cars registered or renewed since October 1, 2026.</p>
    <h2>Can an officer look through my phone?</h2>
    <p>When you show your insurance card on it, the law in {names(rest["only_the_card"])} lets the officer look at nothing else. In {names(rest["no_consent"])} it says that showing the card is not permission to see the rest of the phone. {names(rest["warrant_or_consent"])} asks for a search warrant or your written consent. For {names(rest["nothing_found"])} we found no such rule.</p>
    <h2>Why is my state missing?</h2>
    <p>We add a state only after reading its law twice. Until yours is here, keep both papers in the car.</p>

    <aside class="states-app">
      <svg aria-hidden="true"><use href="#logo"/></svg>
      <div>
        <h2>Keep a copy of both</h2>
        <p>Car Papers keeps your registration and insurance card on your iPhone and reminds you before they expire. Your copies are backups, so keep the originals your state asks for. Free to download.</p>
        <a class="badge" href="{STORE}"><img src="assets/app-store-badge.svg" width="150" height="50" alt="Download on the App Store"></a>
      </div>
    </aside>

    <h2 id="states">The {n} states</h2>
{chr(10).join(section(s) for s in STATES)}

    <p class="hint">This is general information, not legal advice. Laws change, and an officer or a court may read them differently. Last read {day(last)}. Found a mistake? <a href="support.html">Tell us</a>.</p>
  </div>
</main>'''

page = (SITE / 'support.html').read_text()
title = 'Insurance card and registration on your phone: the law in %d states' % n
desc = 'Can you show your insurance card or registration on your phone? What the law says in %d states, with links to the official sources.' % n


def swap(pattern, new, text):
    out, k = re.subn(pattern, lambda _: new, text, count=1, flags=re.S)
    assert k == 1, pattern
    return out


page = swap(r'<title>.*?</title>', f'<title>{title}</title>', page)
page = swap(r'<meta name="description"[^>]*>', f'<meta name="description" content="{desc}">', page)
page = swap(r'<link rel="canonical"[^>]*>', f'''<link rel="canonical" href="https://carpapers.org/states">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Car Papers">
<meta property="og:url" content="https://carpapers.org/states">
<meta property="og:title" content="Can you show your car papers on your phone?">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://carpapers.org/assets/og-states.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">''', page)
page = page.replace(' aria-current="page"', '')
page = swap(r'<main .*?</main>', main, page)
(SITE / 'states.html').write_text(page)
print(f'states.html: {n} states, insurance {len(ins)}, registration {len(reg)}, {len(page)} characters')
