# Car Papers website

The public site for the Car Papers iPhone app: landing page, privacy policy and support page. Plain HTML, one stylesheet and one small script, served by GitHub Pages. No analytics, no cookies, no outside requests: fonts, images and the video are all served from this repository.

- `index.html`: the landing page.
- `privacy.html`: the privacy policy. The App Store listing and the app's Settings link to it, so keep its address.
- `support.html`: the support page. The App Store listing links to it.
- `states.html` and `state/*.html`: what each state's law says about showing an insurance card or a registration on a phone, as an overview (carpapers.org/states) and as a page per state (carpapers.org/state/texas). Never edit them by hand: change `_states/states.json` and run `python3 _states/build.py`. It takes the head, the bar and the footer from `support.html`, so run it again after changing that page, and it writes the pages' lines in `sitemap.xml`. A state goes in only after its law was read twice, on an official site or in a copy of the code that the page names, and only with what the law says.
- `vin.html`: checks a VIN in the browser (carpapers.org/vin): check digit, model year and maker. Written by the same script from `_vin/main.html` (words and program) and `_vin/makers.json` (the first three characters, read from NHTSA's public decoder). The rules are 49 CFR 565.12 to 565.15. Every summer raise `NEWEST` in the script to the newest model year on sale. Nothing typed there may ever be sent, stored or put into an address.
- `checklists.html` and `checklist/*.html`: six checklists for the car (carpapers.org/checklists), written by the same script from `_lists/lists.json`. Each has a one-page sheet to print in `assets/print/` and its pictures in `assets/lists/`. The sheets are made from the same file by a tool outside this repository: after changing a word, make them again, so that a page and its sheet never disagree. Advice carries its condition ("if it’s safe", "once you’re parked"), and every source is on the page with the day it was read.
- `404.html`: shown for an address that doesn't exist, written by the same script. It sends short and mistyped addresses such as /tx, /Texas or /State/Texas to the state's page, and /glovebox or /crash to the checklist.
- `sitemap.xml`, `robots.txt`: for search engines. Add a new page to the sitemap.
- `apple.css`: everything visual, including every animation.
- `apple.js`: the scroll effects, the devices sequence, the sticky "How it works" phone, the highlights gallery and the film player. Nothing is sent anywhere.

## Version 1.3

This branch (`site/version-1.3`) goes live on the day version 1.3 is on the App Store, not before: the VIN section, the support steps, the renewal notices and two privacy sentences (when recalls and ratings are asked for, and what sharing a VIN check sends) describe 1.3. Set the date at the top of `privacy.html` to that day.

## Version 1.2

The "Shopping for a car?" section (`#vehicle`), the Roadside line in the widgets tile, the "Can Car Papers check a used car?" question and the VIN wording in the page descriptions all describe version 1.2. Put them live only once 1.2 is on the App Store. Vehicle tools do not look up owners, search plates nationwide or sell history reports, and the page says so; keep that sentence.

## Design

The page follows the conventions of Apple's product pages (system font, white and light grey sections with one black section, centred headlines, a frosted bar at the top, pill buttons, footnotes) in Car Papers' own colours, with its own "Seal" logo and no Apple logos, artwork or slogans. Colours are the app's design tokens (`docs/BRIEF.md`, section 5, in the app's repository).

Type is the visitor's system font, so SF Pro on Apple devices. Elsewhere Instrument Sans stands in; it is under the SIL Open Font License, and the licence is next to the files in `assets/fonts/`.

## Motion

- **The setup** (`#ready`): five screens of the app's first run, drawn in HTML in the app's colours and type, pushed in one after another inside an iPhone, with the car name typed and each tap shown. It loops every 15 seconds and restarts with a crossfade.
- **The devices** (`#devices`): on wide screens the section stays pinned while you scroll. The iPhone turns to face you, the iPhone Duo arrives folded (its outer screen shows the Car Papers Lock Screen widgets) and opens, and the Android preview turns in. Each device has a body: ten thin slices behind its face (`.slab`), so it shows a metal edge as it turns, and they rest turned a little towards the middle, the Duo a little open. On small screens each device plays as it scrolls into view. `apple.js` sets `--a`, `--d`, `--u` and `--b` from 0 to 1 on each figure and eases them towards the scroll position, so a mouse wheel's steps still look smooth; the CSS turns them into motion. The Duo is drawn flat in paint order (the lid always over the right half), which avoids 3D depth-sorting glitches where the two halves meet at the hinge.
- Headlines and cards rise in once as they arrive, the privacy statement lights up word by word, and the "How it works" phone follows the steps.

Looping animations pause while they are off screen. Without the script every section shows its finished state, and with Reduce Motion turned on nothing moves.

## Assets

- `assets/screens/`: real screens of the app in demo mode with the made-up sample documents (from `docs/screenshots/raw/` in the app's repository), at 450 and 900 pixels wide.
- `assets/screens/vin-*.webp`: three screens of Vehicle tools from version 1.2 (the VIN breakdown, the NHTSA model estimate and the fuel budget), showing the public sample VIN, with the same 9:41 status bar as the other screens.
- `assets/gallery/`: the seven pictures in the highlights gallery, the same as the App Store screenshots.
- `assets/devices/`: the two halves of the iPhone Duo's inner screen (the home screen and a registration, cropped from screenshots of the app), and three screens of the Android version in development. The Duo's folded Lock Screen with its widgets, and the status bars on the Duo and the Android phone, are drawn on the page (9:41, 14 days, matching the screens).
- `assets/video/`: the 38-second film, made from this site by `_film/` (its README says how), with the app's voiceover and a music bed of Apple Loops; its poster frame; and captions of the voiceover. It downloads only when someone presses play.
- `assets/og-image.jpg`: the 1200 × 630 picture shown when the page is shared. `assets/og-states.jpg` belongs to the overview of the states, `assets/state/` to the page of each state, `assets/lists/*.jpg` to the checklists.
- `assets/favicon.svg`, `favicon-32.png`, `apple-touch-icon.png`: the app icon.

## Wording rules

- Never say "digital license", "digital ID", "official", "legal in all 50 states" or "never get a ticket", or suggest any tie to a DMV or a government. The license photo is always "a backup copy". Keep the "Good to know" paragraph.
- The app is free to download, and Car Papers Plus is sold inside it since version 1.2.1. Say "Free to download", never plain "Free", and never show the price. Say "Your papers stay on your phone", never "Nothing leaves your phone": a VIN check asks NHTSA.
- The Android version is only ever "in development" or a "preview": no store badge, no date.

## The App Store link

The app is on the App Store. The page links to https://apps.apple.com/app/id6838867229 in three places: the "Get the app" button in the bar at the top, the badge under the phones, and the badge in the "Private" section. The badge is `assets/app-store-badge.svg`, Apple's own "Download on the App Store" file as supplied (black, US English). Keep it at least 40 pixels tall with a quarter of its height clear around it, never recolour or redraw it, and keep Apple's credit line in the footer. To count downloads that come from the site, swap the address for a campaign link made in App Store Connect.

If the app stops being free, change the "Free. No sign-in." line at the top, the "Free." point in the setup section, the "Free" section, the first question, the page and share descriptions, and the JSON-LD `price` in `index.html`. The film says it is free too, in its voiceover and its captions.

## Domain

The site is served at https://carpapers.org. GitHub Pages reads the domain from `CNAME`; GoDaddy holds the DNS (four A records and four AAAA records for `@` pointing at GitHub Pages, and a `www` CNAME to `javajaiden.github.io`). With the domain set, the old `javajaiden.github.io/car-papers/` addresses redirect to it, so links already in the App Store listing and the app keep working.
