"""Builds every page of the Mitchie Cleaning concept from shared pieces.

Concept: Work order and wipe. The site speaks like her paperwork: condensed signage caps, the ring from her
logo around the word that matters, checkbox checklists, line-item tickets and a "Cleaned to standard" stamp. The page
opens fogged over and her gold squeegee wipes it clear. Card tops are cut at the angles of the four towers in
her logo, so the four doors on the home page line up into her mark.

Edit here, then run:  python3 scripts/build.py
Output is plain static HTML in the repo root, so Cloudflare Pages needs no build step.
Prices, services and contact details live in data/site.json (the Site Manager sheet lays over it once it exists).
"""
from pathlib import Path
import hashlib, json, html, re

ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "data/site.json").read_text())
C = D["contact"]
IG, TT, R = D["instagram"], D["tiktok"], D["rating"]
VER = hashlib.sha1(b"".join((ROOT / f).read_bytes() for f in ["styles.css", "app.js", "data/site.json"])).hexdigest()[:8]
SITE = "https://mitchie-cleaning.pages.dev"
e = html.escape
money = lambda n: f"${n:,}"

# ---------- Shared marks ----------
MARK_DEFS = """<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">
  <defs>
    <linearGradient id="mk-gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFD21F"/><stop offset="1" stop-color="#E9A10B"/></linearGradient>
    <symbol id="mark" viewBox="0 0 640 460">
      <path class="mk-back" d="M68 236 A250 62 0 0 1 568 236" fill="none" stroke="#F39C12" stroke-width="13"/>
      <g class="mk-towers">
        <path d="M95 87 L182 157 L182 332 L95 332Z" fill="url(#mk-gold)"/>
        <path d="M200 102 L310 0 L310 332 L200 332Z" fill="url(#mk-gold)"/>
        <path d="M327 0 L437 102 L437 332 L327 332Z" fill="url(#mk-gold)"/>
        <path d="M455 157 L542 87 L542 332 L455 332Z" fill="url(#mk-gold)"/>
      </g>
      <g class="mk-base" fill="#0A84E0">
        <rect x="95" y="320" width="87" height="138"/><rect x="200" y="320" width="110" height="138"/>
        <rect x="327" y="320" width="110" height="138"/><rect x="455" y="320" width="87" height="138"/>
      </g>
      <path class="mk-ring" d="M3 236 A315 112 0 0 0 633 236 L600 236 A282 70 0 0 1 36 236Z" fill="#0A84E0"/>
      <path class="mk-spark" d="M318 268 L326 318 L366 300 L330 326 L370 352 L326 334 L318 392 L310 334 L266 352 L306 326 L270 300 L310 318Z" fill="#fff"/>
    </symbol>
    <symbol id="spark" viewBox="0 0 24 24"><path d="M12 0 L14 9.2 L24 12 L14 14.8 L12 24 L10 14.8 L0 12 L10 9.2Z"/></symbol>
  </defs>
</svg>"""

def mark(cls="", label=None):
    a = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true" focusable="false"'
    return f'<svg class="mark {cls}" viewBox="0 0 640 460" {a}><use href="#mark"/></svg>'

SPARK = '<svg class="spark" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><use href="#spark"/></svg>'
ARROW = '<svg class="arr" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path d="M5 12h13M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
PHONE = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path fill="currentColor" d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25c1.1.37 2.3.57 3.6.57a1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg>'
PLAY = '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" focusable="false"><path fill="currentColor" d="M8 5.5v13l11-6.5z"/></svg>'
HEART = '<svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true" focusable="false"><path fill="currentColor" d="M12 21s-7.5-4.6-9.6-9.2C.9 8.5 3 5 6.4 5c2 0 3.3 1.1 4.1 2.3h3C14.3 6.1 15.6 5 17.6 5 21 5 23.1 8.5 21.6 11.8 19.5 16.4 12 21 12 21z"/></svg>'
STARS = '<span class="stars" aria-hidden="true">★★★★★</span>'
SLOGAN = f'<p class="slogan"><span>We Are Honest.</span>{SPARK}<span>We Are Reliable.</span>{SPARK}<span>We Are Open 24/7.</span></p>'

NAV = [("homes.html", "Homes"), ("business.html", "Businesses"), ("work.html", "The work"), ("about.html", "About")]

# The four doors: one for every reason someone lands here
DOORS = [
    ("homes.html", "My home", f"Four packages, from {money(D['packages'][0]['price'])}"),
    ("business.html", "My business", "A free walk-through, day or night"),
    ("estimate.html", "A free estimate", "An answer within 24 hours"),
    ("estimate.html#client", "I'm already a client", "Book again or pay a balance"),
]
def doors(cls=""):
    return f'<ul class="doors {cls}">' + "".join(f'<li><a class="door" href="{h}"><span class="door-t">{t}</span><span class="door-s">{s}</span>{ARROW}</a></li>' for h, t, s in DOORS) + "</ul>"

def head(title, desc, slug):
    url = SITE + ("/" if slug == "index" else f"/{slug}")
    full = "Mitchie Cleaning LLC" if slug == "index" else f"{title} | Mitchie Cleaning LLC"
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex, nofollow">
  <meta name="theme-color" content="#0E1B33">
  <title>{full} | Concept by Siani Creates</title>
  <meta name="description" content="{e(desc)}">
  <link rel="icon" href="favicon.svg" type="image/svg+xml">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Mitchie Cleaning LLC">
  <meta property="og:title" content="{full}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{SITE}/og.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="Mitchie Cleaning LLC. Spotless, the very first time.">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Anton&family=Archivo:wdth,wght@62..125,400..800&family=IBM+Plex+Mono:wght@400;600&family=Barlow+Condensed:wght@600;700&family=Barlow:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="styles.css?v={VER}">
  <script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@type": "HouseCleaningService", "name": "Mitchie Cleaning LLC", "founder": "Nasaa Henderson", "foundingDate": "2019", "telephone": C["phone"], "email": C["email"], "openingHours": "Mo-Su 00:00-23:59", "address": {"@type": "PostalAddress", "streetAddress": "34 Darby Road", "addressLocality": "Paoli", "addressRegion": "PA", "postalCode": "19301"}, "areaServed": ["PA", "NJ", "DE", "MD", "DC", "VA"], "aggregateRating": {"@type": "AggregateRating", "ratingValue": R["score"], "reviewCount": R["count"]}})}</script>
</head>"""

INTRO = f"""
<script>try{{if(sessionStorage.getItem("mc-intro")==="1"||matchMedia("(prefers-reduced-motion: reduce)").matches)document.documentElement.classList.add("intro-seen")}}catch(e){{}}</script>
<div class="intro" id="intro" aria-hidden="true">
  <div class="intro-in">
    {mark("intro-mark")}
    <p class="intro-word">Mitchie Cleaning</p>
    <p class="intro-line">Perfect Clean Up Solution</p>
  </div>
  <button class="intro-skip" type="button" tabindex="-1">Skip</button>
</div>"""

def header(fname):
    links = "".join(f'<a href="{h}"{" aria-current=\"page\"" if h == fname else ""}>{l}</a>' for h, l in NAV)
    return f"""
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap hdr">
    <a class="brand" href="index.html" aria-label="Mitchie Cleaning LLC, home">{mark("brand-mark")}<span class="brand-word">Mitchie Cleaning<small>Perfect Clean Up Solution</small></span></a>
    <nav class="nav" id="nav" aria-label="Main">
      {links}
      <a class="btn btn-gold btn-sm nav-cta" href="estimate.html"{" aria-current=\"page\"" if fname == "estimate.html" else ""}>Free estimate</a>
    </nav>
    <a class="hdr-call" href="tel:{C['tel']}">{PHONE}<span><small>Open 24/7</small>{C['phone']}</span></a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="nav"><span></span><span></span><span class="visually-hidden">Menu</span></button>
  </div>
</header>"""

def footer(fname):
    pages = "".join(f'<a href="{h}">{l}</a>' for h, l in NAV + [("estimate.html", "Free estimate"), ("accessibility.html", "Accessibility")])
    return f"""
<div class="callbar" id="callbar">
  <a class="cb-call" href="tel:{C['tel']}">{PHONE} Call 24/7</a>
  <a class="cb-est" href="estimate.html">Free estimate</a>
</div>
<footer class="site-footer">
  <p class="a11y-bar">We want this site to work for everyone. <a href="accessibility.html">Read the accessibility statement</a></p>
  <div class="wrap foot-doors">
    <p class="foot-ask">Where would you like to start?</p>
    {doors("doors-sm")}
  </div>
  <div class="wrap foot">
    <div class="foot-brand">{mark("foot-mark")}<p class="foot-word">Mitchie Cleaning LLC</p>{SLOGAN}</div>
    <div class="foot-col"><h2>Reach us</h2><p><a href="tel:{C['tel']}">{C['phone']}</a><br><a href="mailto:{C['email']}">{C['email']}</a><br><a href="{C['maps']}" target="_blank" rel="noopener">{C['address']}</a></p><p class="foot-open">Open 24/7. Emergency service available.</p></div>
    <div class="foot-col"><h2>Pages</h2><p class="foot-links">{pages}</p></div>
    <div class="foot-col"><h2>Follow the work</h2><p class="foot-links"><a href="{C['instagram']}" target="_blank" rel="noopener">Instagram, {IG['followers']}</a><a href="{TT['url']}" target="_blank" rel="noopener">TikTok, {TT['followers']}</a><a href="{C['facebook']}" target="_blank" rel="noopener">Facebook</a><a href="{C['maps']}" target="_blank" rel="noopener">Google, {R['score']} from {R['count']} reviews</a></p></div>
  </div>
  <p class="concept-line wrap">Concept site prepared by Siani Creates for Mitchie Cleaning LLC. Not the official website. The logo, words, photos and videos belong to Mitchie Cleaning LLC.</p>
</footer>
<dialog class="tt-dlg" id="tt-dlg" aria-label="Video">
  <div class="tt-bar"><a id="tt-open" href="{TT['url']}" target="_blank" rel="noopener">Open on TikTok</a><button type="button" class="tt-x" aria-label="Close video">×</button></div>
  <div class="tt-body" id="tt-body"></div>
</dialog>
<dialog class="link-dlg" id="link-dlg" aria-labelledby="link-dlg-h">
  <p class="label">Preview note</p>
  <h2 id="link-dlg-h"><span data-dlg="book">Booking Plugs In Here.</span><span data-dlg="pay">Payments Plug In Here.</span></h2>
  <div class="dlg-row"><h3>What your clients will see</h3>
    <p data-dlg="book">One tap on Book a cleaning opens your booking page, on whatever you use to schedule today. This note never shows.</p>
    <p data-dlg="pay">One tap on Pay a balance opens your payment page, PayPal or whatever you use to get paid. This note never shows.</p></div>
  <div class="dlg-row now"><h3>What you're seeing now</h3><p>The link isn't connected yet, so the button opens this note. Paste your link into the Site Manager once, and every button on the site uses it.</p></div>
  <p class="dlg-sub">Want to book or pay right now? Call <a href="tel:{C['tel']}">{C['phone']}</a></p>
  <button class="btn btn-gold" type="button" data-close-dlg>Got it</button>
</dialog>
{bts_block(fname)}
<script src="data/fallback.js?v={VER}"></script>
<script src="app.js?v={VER}"></script>
</body>
</html>"""


def cert(uid, cls=""):
    """The Cleaned to Standard seal: serrated gold rosette, navy center, ring text, her mark, ribbon tails."""
    import math
    pts = []
    for i in range(96):
        r = 100 if i % 2 == 0 else 92
        a = math.pi * 2 * i / 96
        pts.append(f"{r * math.sin(a):.1f},{-r * math.cos(a):.1f}")
    teeth = " ".join(pts)
    return f"""<svg class="cert {cls}" viewBox="-112 -112 224 262" aria-hidden="true" focusable="false">
      <defs><linearGradient id="cg-{uid}" x1="0" y1="-1" x2="0" y2="1"><stop offset="0" stop-color="#FFE27A"/><stop offset=".45" stop-color="#F5B800"/><stop offset="1" stop-color="#C98A06"/></linearGradient>
      <path id="cp-{uid}" d="M0,-64 A64,64 0 1,1 -0.01,-64"/></defs>
      <path d="M-46 62 L-70 146 L-48 132 L-34 152 L-12 76Z" fill="#0A84E0"/><path d="M46 62 L70 146 L48 132 L34 152 L12 76Z" fill="#0A63A8"/>
      <polygon points="{teeth}" fill="url(#cg-{uid})"/>
      <circle r="86" fill="none" stroke="#8A5E00" stroke-width="1.5" opacity=".55"/>
      <circle r="82" fill="#0E1B33"/>
      <circle r="77" fill="none" stroke="#F5B800" stroke-width="1.5"/>
      <circle r="51" fill="none" stroke="#F5B800" stroke-width="1.5"/>
      <text font-family="Barlow Condensed, Arial Narrow, sans-serif" font-weight="700" font-size="12.5" letter-spacing="1.6" fill="#fff"><textPath href="#cp-{uid}" textLength="398" lengthAdjust="spacing">CLEANED TO STANDARD ✦ MITCHIE CLEANING LLC ✦</textPath></text>
      <use href="#mark" x="-21" y="-40" width="42" height="30"/>
      <text y="16" text-anchor="middle" font-family="Anton, Impact, sans-serif" font-size="25" fill="#F5B800" letter-spacing=".5">STANDARD</text>
      <text y="33" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="600" font-size="8.5" fill="#C9D3E3" letter-spacing="1.5">EST. 2019</text>
    </svg>"""

# ---------- Components ----------
def ba(pid, label, cls="", start=50):
    return f"""<figure class="ba {cls}" data-ba style="--p:{start}%">
        <div class="ba-stage">
          <img class="ba-img" src="assets/{pid}-before.jpg" alt="{label} before cleaning" width="900" height="1125" loading="lazy">
          <div class="ba-after"><img class="ba-img" src="assets/{pid}-after.jpg" alt="{label} after cleaning" width="900" height="1125" loading="lazy"></div>
          <div class="ba-blade" aria-hidden="true"><span></span></div>
          <span class="ba-tag ba-tag-a" aria-hidden="true">After</span><span class="ba-tag ba-tag-b" aria-hidden="true">Before</span>
          <input class="ba-range" type="range" min="0" max="100" value="{start}" aria-label="{label}: slide to wipe from before to after">
        </div>"""

BA_ROW = "".join(f"""
      {ba(p['id'], p['label'])}
        <figcaption><b>{p['label']}.</b> {p['note']}</figcaption>
      </figure>""" for p in D["proof"])

def std_card(p, cta=True):
    """A package printed like the card a hotel leaves after turndown."""
    flag = f'<span class="sc-flag">{p["flag"]}</span>' if p["flag"] else ""
    inc = "".join(f"<li>{SPARK}{e(i)}</li>" for i in p["includes"])
    btn = f'<a class="btn {"btn-gold" if p["flag"] else "btn-line"} sc-cta" href="estimate.html?package={p["id"]}">Request {p["name"]}</a>' if cta else ""
    return f"""<article class="sc{' sc-pref' if p['flag'] else ''}" data-pkg="{p['id']}">
          <div class="sc-in">
            <p class="sc-top">{mark("sc-mark")}{flag}</p>
            <h3 class="sc-name">{p['name']}</h3>
            <p class="sc-price"><small>from</small>{money(p['price'])}</p>
            <p class="sc-line">{e(p['line'])}</p>
            <p class="sc-rooms">{e(p['rooms'])}</p>
            <ul class="sc-list">{inc}</ul>
            {btn}
          </div>
        </article>"""

def quote(r, cls=""):
    return f'<figure class="qt {cls}"><blockquote><p>{e(r["q"])}</p></blockquote><figcaption>{STARS}{e(r["src"])}</figcaption></figure>'

def tile(t):
    if t["kind"] == "tt":
        href, extra, where = f'https://www.tiktok.com/@{TT["handle"]}/video/{t["id"]}', f' data-tt="{t["id"]}"', "TikTok"
    else:
        href, extra, where = C["instagram"], "", "Instagram"
    likes = f' · <span class="gt-likes">{HEART}{t["likes"]}<span class="visually-hidden"> likes</span></span>' if t.get("likes") else ""
    return f"""<li class="gt"><a href="{href}"{extra} target="_blank" rel="noopener">
            <img src="{t['img']}" alt="{e(t['alt'])}" loading="lazy" width="776" height="776">
            <span class="gt-play">{PLAY}</span>
            <span class="gt-cap"><b>{e(t['title'])}</b><span class="gt-src">{where}{likes}</span></span>
          </a></li>"""

def hl(h):
    href = C["maps"] if h.get("href") == "__MAPS__" else h.get("href", "")
    if h.get("tt"):
        href, extra, tgt = f'https://www.tiktok.com/@{TT["handle"]}/video/{h["tt"]}', f' data-tt="{h["tt"]}"', ' target="_blank" rel="noopener"'
    else:
        if href == "#estimate": href = "estimate.html"
        extra, tgt = "", ("" if href.endswith(".html") else ' target="_blank" rel="noopener"')
    if h.get("stars"): face = f'<span class="hl-face hl-stars"><b>{R["score"]}</b><span aria-hidden="true">★★★★★</span></span>'
    elif h.get("book"): face = f'<span class="hl-face hl-book">{SPARK}</span>'
    else: face = f'<img class="hl-face" src="{h["img"]}" alt="" width="120" height="120" loading="lazy">'
    return f'<li><a class="hl" href="{href}"{extra}{tgt}><span class="hl-ring">{face}</span><span class="hl-label">{h["label"]}</span></a></li>'

def steps(items):
    return '<ol class="steps">' + "".join(f'<li><span class="st-n">{i}</span><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(items, 1)) + "</ol>"

def page_hero(label, title, sub, img=None, alt="", extra="", ticket=None):
    pic = f'<figure class="arch ph-arch"><img src="{img}" alt="{alt}" width="700" height="875"></figure>' if img else (f'<div class="ticket ph-ticket"><div class="tk-h">{mark("tk-mark")}<p>Mitchie Cleaning LLC<br>{label}</p></div><dl class="tk-rows">' + "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in ticket) + '</dl></div>' if ticket else "")

    return f"""
  <section class="ph {'ph-img' if img or ticket else ''}" aria-labelledby="ph-h">
    <div class="wrap ph-grid">
      <div class="ph-copy">
        <p class="wo"><span class="wo-box">{label}</span><span>Mitchie Cleaning LLC · Open 24/7</span></p>
        <h1 id="ph-h">{title}</h1>
        <p class="ph-sub">{sub}</p>
        {extra}
      </div>
      {pic}
    </div>
  </section>"""

def cta_band(title, sub, btn_href="estimate.html", btn="Get a free estimate"):
    return f"""
  <section class="cta-band" aria-label="{e(title)}">
    <div class="wrap cta-in">
      <div><h2>{title}</h2><p>{sub}</p></div>
      <div class="cta-btns"><a class="btn btn-gold" href="{btn_href}">{btn}</a><a class="btn btn-ghost" href="tel:{C['tel']}">{PHONE} {C['phone']}</a></div>
    </div>
  </section>"""

# ---------- Pages ----------
G = D["packages"][1]  # Gold: the deep clean checklist

HOME = f"""
<main id="main">
  <section class="hero" aria-labelledby="hero-h">
    <div class="wipe" aria-hidden="true">
      <div class="clear"><img src="assets/nasaa-mopping.jpg" alt="" width="700" height="875" fetchpriority="high">{cert("hero", "hero-cert")}</div>
      <div class="fog"><img src="assets/nasaa-mopping.jpg" alt="" width="700" height="875"></div>
      <span class="streak s1"></span><span class="streak s2"></span><span class="streak s3"></span>
      <span class="blade"></span>
    </div>
    <div class="wrap hero-in">
      <div class="hero-copy">
        <p class="wo"><span class="wo-box">Work order</span><span>Family-owned · Paoli, PA · Since 2019</span></p>
        <h1 id="hero-h">Spotless.<br>The very<br><span class="hi">first time.</span></h1>
        <ul class="checks"><li><span class="cb" aria-hidden="true">✓</span>Inside the oven and fridge</li><li><span class="cb" aria-hidden="true">✓</span>Baseboards and vents</li><li><span class="cb" aria-hidden="true">✓</span>High and low dusting</li><li><span class="cb" aria-hidden="true">✓</span>Floors mopped and shined</li></ul>
        <div class="hero-cta">
          <a class="btn btn-navy" href="estimate.html">Get a free estimate</a>
          <a class="btn btn-line" href="tel:{C['tel']}">{C['phone']}</a>
          <a class="rate" href="{C['maps']}" target="_blank" rel="noopener"><b>{R['score']}</b><span><i aria-hidden="true">★★★★★</i><br>{R['count']} Google reviews</span></a>
        </div>
      </div>
      <div class="hero-ticket ticket" aria-label="At a glance">
        <div class="tk-h">{mark("tk-mark")}<p>Mitchie Cleaning LLC<br>Open 24/7</p></div>
        <dl class="tk-rows"><div><dt>Deep clean</dt><dd>from {money(D['packages'][0]['price'])}</dd></div><div><dt>Response</dt><dd>within 24 hrs</dd></div><div><dt>Serving</dt><dd>PA · NJ · DE · DMV</dd></div></dl>
      </div>
      <h2 class="visually-hidden">Where would you like to start?</h2>
      <ul class="towers">{"".join(f'''<li class="tw tw{i+1}"><a href="{h}"><span class="tw-edge"></span><span class="tw-in"><span class="tw-k">{k}</span><span class="tw-t"><span class="tw-long">{t}</span><span class="tw-short" aria-hidden="true">{short}</span></span><span class="tw-s">{sub}</span></span></a></li>''' for i, ((h, t, sub), k, short) in enumerate(zip(DOORS, ["For homes", "For businesses", "New here", "Welcome back"], ["Home", "Business", "Estimate", "Client"])))}</ul>
    </div>
  </section>
  <div class="ribbon" aria-label="Our promise">{SLOGAN}</div>

  <section class="standard" aria-labelledby="std-h">
    <div class="wrap std-grid">
      <div class="std-copy">
        <p class="label dark">The Mitchie Standard</p>
        <h2 id="std-h">Every clean is checked against <span class="hi">one list.</span></h2>
        <p>The goal Nasaa set in 2019 is the same one the crew works to now: spotless the very first time. This is what a Gold deep clean covers, room by room, before anyone calls it done.</p>
        <p>Green cleaning products. A trained crew. And the same care in a senior's apartment as in a commercial kitchen.</p>
        <a class="link-arrow" href="homes.html">Compare all four packages {ARROW}</a>
      </div>
      <div class="ticket std-ticket" aria-label="The Mitchie Standard checklist">
        <div class="tk-h">{mark("tk-mark")}<p>Work order<br>Gold deep clean</p></div>
        <ul class="tk-checks">{"".join(f'<li><span class="cb" aria-hidden="true">✓</span>{e(i)}</li>' for i in G['includes'])}</ul>
        <p class="tk-foot"><span>Checked before anyone calls it done</span><b>from {money(G['price'])}</b></p>
        {cert("std", "std-cert")}
      </div>
    </div>
  </section>

  <section class="proof" aria-labelledby="proof-h">
    <div class="wrap">
      <h2 id="proof-h" class="visually-hidden">What clients say</h2>
      <div class="proof-grid">
        {quote(D['reviews'][0], 'qt-lead')}
        <div class="proof-side">{"".join(quote(r) for r in D['reviews'][1:3])}</div>
      </div>
      <ul class="figures">
        <li><a href="{C['maps']}" target="_blank" rel="noopener"><b>{R['score']}</b><span>on Google, from {R['count']} reviews</span></a></li>
        <li><a href="{TT['url']}" target="_blank" rel="noopener"><b>{TT['followers']}</b><span>follow the work on TikTok</span></a></li>
        <li><a href="{C['instagram']}" target="_blank" rel="noopener"><b>{IG['followers']}</b><span>on Instagram</span></a></li>
        <li><b>24/7</b><span>open, with emergency service</span></li>
      </ul>
    </div>
  </section>

  <section class="watch" aria-labelledby="watch-h">
    <div class="wrap">
      <div class="watch-head">
        <h2 id="watch-h" class="sec-h">Watch the work.</h2>
        <p>{TT['followers']} people follow along on TikTok while Nasaa films the jobs. Tap any one to watch it here.</p>
      </div>
      <ul class="pgrid pgrid-3" aria-label="Videos">{"".join(tile(t) for t in D['grid'] if t['kind'] == 'tt')}</ul>
      <a class="link-arrow" href="work.html">See the full feed {ARROW}</a>
    </div>
  </section>

  <section class="gift" aria-labelledby="gift-h">
    <div class="wrap gift-grid">
      <div class="gift-card" aria-hidden="true">
        <span class="gc-edge"></span>
        {mark("gc-mark")}
        <span class="gc-k">A gift for you</span>
        <span class="gc-t">One Mitchie deep clean</span>
        <span class="gc-f">Spotless, the very first time.</span>
      </div>
      <div class="gift-copy">
        <p class="label">The gift that does the dishes</p>
        <h2 id="gift-h">Give someone a deep clean.</h2>
        <p>A new mom, a parent who does it all, a friend in a new home. You can gift a Mitchie deep clean, and the crew takes it from there.</p>
        <a class="btn btn-gold" href="estimate.html?gift=1">Ask about a gift</a>
      </div>
    </div>
  </section>

  <section class="meet" aria-labelledby="meet-h">
    <div class="wrap meet-grid">
      <figure class="arch meet-arch"><img src="assets/nasaa-mopping.jpg" alt="Nasaa Henderson in her navy Mitchie Cleaning scrubs, mopping a client's hardwood kitchen floor to a shine" width="700" height="875" loading="lazy"></figure>
      <div class="meet-copy">
        <p class="label dark">Black-owned, woman-owned, family-run</p>
        <h2 id="meet-h">Meet Nasaa. She still picks up <span class="hi">the mop.</span></h2>
        <blockquote class="her-words"><p>We are a family company, so when you book with us, we treat you as our family.</p><cite>Nasaa Henderson</cite></blockquote>
        <a class="link-arrow" href="about.html">Read Nasaa's story {ARROW}</a>
      </div>
    </div>
  </section>
  {cta_band("Ready when you are.", "Day or night. Your estimate is free, and every request gets an answer within 24 hours.")}
</main>"""

HOMES = page_hero("Home cleaning", "Your home, priced <span class='hi'>up front.</span>",
    "Four packages with starting prices you can see now. Send a few photos or book a walk-through, and your final number is set before any work begins.",
    ticket=[("Packages", "4"), ("Starting at", money(D["packages"][0]["price"])), ("Pets", "+$49"), ("Final price", "before work starts")],
    extra='<nav class="jump" aria-label="On this page"><a href="#packages">Packages</a><a href="#addons">Add-ons</a><a href="#how">How it works</a><a href="#results">Before and after</a><a href="#faq">Questions</a></nav>') + f"""
<main id="main">
  <section class="pk" id="packages" aria-labelledby="pk-h">
    <div class="wrap">
      <h2 id="pk-h" class="sec-h">Four packages.</h2>
      <div class="sc-grid" id="pk-grid">{"".join(std_card(p) for p in D['packages'])}</div>
      <p class="fine center">Starting prices for a typical home. Your walk-through or photos set the final number.</p>
    </div>
  </section>

  <section class="extras" id="addons" aria-labelledby="ex-h">
    <div class="wrap ex-grid">
      <div>
        <h2 id="ex-h" class="sec-h sm">Add-ons</h2>
        <ul class="menu" id="addons-list">{"".join(f'<li><span>{e(a["name"])}{f" <small>({e(a[chr(110)+chr(111)+chr(116)+chr(101)])})</small>" if a.get("note") else ""}</span><i aria-hidden="true"></i><b>{money(a["price"])}</b></li>' for a in D['addons'])}</ul>
        <p class="fine">Booking more than one cleaning? Ask about a discount.</p>
      </div>
      <div>
        <h2 class="sec-h sm">Also for homes</h2>
        <ul class="spark-list cols">{"".join(f"<li>{SPARK}{e(x)}</li>" for x in D['home_more'])}</ul>
      </div>
    </div>
  </section>

  <section class="how" id="how" aria-labelledby="how-h">
    <div class="wrap">
      <h2 id="how-h" class="sec-h">How it works.</h2>
      {steps([("Tell us about your home", "Rooms, pets and anything that needs extra care. Photos of the kitchen and bathrooms help most."), ("Get your price", "Nasaa looks over every job first, by photos or a walk-through, so the number you hear is the number you pay."), ("Your crew arrives", "A trained Mitchie crew with green products, on the day and time you chose. Open 24/7 if you need it sooner.")])}
    </div>
  </section>

  <section class="results" id="results" aria-labelledby="res-h">
    <div class="wrap">
      <h2 id="res-h" class="sec-h">Before and after.</h2>
      <p class="sec-sub">Real Mitchie jobs. Drag the gold blade.</p>
      <div class="ba-row">{BA_ROW}</div>
    </div>
  </section>

  <section class="faq" id="faq" aria-labelledby="faq-h">
    <div class="wrap faq-grid">
      <h2 id="faq-h" class="sec-h">Questions.</h2>
      <div class="faq-list">
        <details><summary>How is the final price set?</summary><p>The package price is where a typical home starts. After you send photos or Nasaa does a walk-through, you get your number before any work begins.</p></details>
        <details><summary>Do you clean homes with pets?</summary><p>Yes. Pets add $49, and Platinum includes it.</p></details>
        <details><summary>What products do you use?</summary><p>Green cleaning products, and the crew is trained in green cleaning.</p></details>
        <details><summary>How soon can you come?</summary><p>Mitchie Cleaning is open 24/7 with emergency service. One client called and had the crew there the next morning.</p></details>
        <details><summary>Where do you work?</summary><p>{", ".join(D['area'][:-1])} and {D['area'][-1]}.</p></details>
        <details><summary>How do I pay?</summary><p>Cash or PayPal. Ask about a discount when you book more than one cleaning.</p></details>
        <details><summary>Can I give a cleaning as a gift?</summary><p>Yes. <a href="estimate.html?gift=1">Ask about a gift</a> and tell us who it's for.</p></details>
      </div>
    </div>
  </section>
  {cta_band("Come home to clean.", "Pick a package or just tell us about the space. The estimate is free.")}
</main>"""

BIZ_QUOTES = [
    {"q": "To clean my 3000 square foot building … excellent service.", "src": "Thumbtack review, commercial building"},
    {"q": "Cleaned my office building for an affordable price! … Goes over and beyond!", "src": "Thumbtack review, office building"},
]
BUSINESS = page_hero("Business cleaning", "Your business, on your <span class='hi'>schedule.</span>",
    "One visit or a standing schedule, day or night. Every building runs differently, so every quote starts with a free walk-through.",
    "assets/crew-office.jpg", "A crew member in a blue Mitchie shirt vacuuming a long office corridor at night",
    extra=f'<div class="ph-btns"><a class="btn btn-gold" href="estimate.html?for=business">Book a free walk-through</a><a class="btn btn-ghost" href="tel:{C["tel"]}">{PHONE} {C["phone"]}</a></div>') + f"""
<main id="main">
  <section class="spaces" aria-labelledby="sp-h">
    <div class="wrap">
      <h2 id="sp-h" class="sec-h">The spaces we clean.</h2>
      <div class="sp-grid">{"".join(f'<div class="sp"><h3>{g["group"]}</h3><ul class="spark-list">' + "".join(f"<li>{SPARK}{e(i)}</li>" for i in g["items"]) + "</ul></div>" for g in D['business'])}</div>
    </div>
  </section>

  <section class="kitchen" aria-labelledby="kt-h">
    <div class="wrap kt-grid">
      <ul class="pgrid pgrid-1">{tile(D['grid'][0])}</ul>
      <div class="kt-copy">
        <p class="label">Watched by {D['grid'][0]['likes']} on TikTok</p>
        <h2 id="kt-h">A commercial kitchen, deep cleaned.</h2>
        <p>Steam on the ovens, degreaser under the range, and the floor scrubbed back to tile. This is the job Nasaa's followers ask about most.</p>
        {"".join(quote(r, 'qt-dark') for r in BIZ_QUOTES)}
      </div>
    </div>
  </section>

  <section class="how" aria-labelledby="bhow-h">
    <div class="wrap">
      <h2 id="bhow-h" class="sec-h">How it works.</h2>
      {steps([("Book a walk-through", "Pick a time that suits your building, during business hours or after close."), ("Get your quote", "Nasaa scopes every room and every need, then prices the work. Commercial clients get a discount."), ("Start on your schedule", "Daily, weekly or one time. The same trained crew, day or night.")])}
    </div>
  </section>

  <section class="who" aria-labelledby="who-h">
    <div class="wrap who-in">
      <h2 id="who-h">Who calls Mitchie</h2>
      <p class="who-list">{" ".join(f"<span>{e(x)}.</span>" for x in D['who'])} <span class="who-you">And YOU.</span></p>
    </div>
  </section>
  {cta_band("Let's walk your space.", "The walk-through is free. Tell us about the building and when works.", "estimate.html?for=business", "Book a free walk-through")}
</main>"""

WORK = page_hero("The work", "Follow along, job by <span class='hi'>job.</span>",
    f"Nasaa films the work as the crew goes: greasy commercial kitchens, homes reset top to bottom, and what a real deep clean includes. {TT['followers']} people watch on TikTok and {IG['followers']} on Instagram.",
    ticket=[("TikTok", TT["followers"]), ("Likes", TT["likes"]), ("Instagram", IG["followers"]), ("Posts", IG["posts_count"])]) + f"""
<main id="main">
  <section class="feed" aria-labelledby="feed-h">
    <div class="wrap">
      <h2 id="feed-h" class="visually-hidden">Mitchie Cleaning on Instagram and TikTok</h2>
      <div class="profile">
        <div class="pf-av">{mark("pf-mark", "Mitchie Cleaning LLC logo")}</div>
        <div class="pf-info">
          <p class="pf-handle">mitchie_cleaning</p>
          <ul class="pf-stats"><li><b>{IG['posts_count']}</b> posts</li><li><b>{IG['followers']}</b> Instagram followers</li><li><b>{TT['followers']}</b> on TikTok</li><li><b>{TT['likes']}</b> likes</li></ul>
          <p class="pf-bio"><b>{IG['name']}</b><br>Residential and commercial cleaning. Servicing PA, NJ, DE and the DMV.</p>
          <div class="pf-btns"><a class="btn btn-navy btn-sm" href="{C['instagram']}" target="_blank" rel="noopener">Follow on Instagram</a><a class="btn btn-line btn-sm" href="{TT['url']}" target="_blank" rel="noopener">Watch on TikTok</a></div>
        </div>
      </div>
      <ul class="highlights" aria-label="Highlights">{"".join(hl(h) for h in D['highlights'])}</ul>
      <ul class="pgrid" id="ig-grid" aria-label="Recent posts">{"".join(tile(t) for t in D['grid'])}</ul>
    </div>
  </section>

  <section class="results" aria-labelledby="wres-h">
    <div class="wrap">
      <h2 id="wres-h" class="sec-h">Before and after.</h2>
      <p class="sec-sub">From the Mitchie gallery. Drag the gold blade.</p>
      <div class="ba-row">{BA_ROW}</div>
    </div>
  </section>
  {cta_band("Seen enough?", "Your space could be next week's before and after.")}
</main>"""

ABOUT = page_hero("About", "Black-owned, woman-owned, <span class='hi'>family-run.</span>",
    "Nasaa Henderson started Mitchie Cleaning in 2019 and runs it with her family. The company was established in honor of Shaheed Henderson.",
    "assets/nasaa.jpg", "Nasaa Henderson, owner of Mitchie Cleaning, in her logo scrubs outside a job") + f"""
<main id="main">
  <section class="story" aria-labelledby="story-h">
    <div class="wrap story-grid">
      <div class="story-copy">
        <h2 id="story-h" class="sec-h">Spotless, the very first time.</h2>
        <p>That's the goal Nasaa set when she started, and the one the crew still works to. Mitchie Cleaning works fast and treats every home and business with care and respect, from a senior's apartment to a 3,000 square foot building.</p>
        <p>The products are green, the crew is trained, and every request gets an answer within 24 hours, any hour of the day.</p>
        <blockquote class="her-words"><p>We are a family company, so when you book with us, we treat you as our family.</p><cite>Nasaa Henderson</cite></blockquote>
        <p class="memorial">In memory of Shaheed Henderson<br><span>July 10, 1990 – October 6, 2015</span></p>
        <p class="values"><span>Integrity.</span> <span>Care.</span> <span>Excellence.</span></p>
      </div>
      <div class="story-photos">
        <figure class="ap"><img src="assets/crew-office.jpg" alt="A crew member vacuuming an office corridor at night" width="736" height="921" loading="lazy"><figcaption>An office, after hours</figcaption></figure>
        <figure class="ap"><img src="assets/crew-move.jpg" alt="A crew member in a blue Mitchie Cleaning LLC hoodie moving a pallet through a building mid-renovation" width="688" height="921" loading="lazy"><figcaption>A post-construction job</figcaption></figure>
      </div>
    </div>
  </section>

  <section class="night" aria-labelledby="night-h">
    <div class="wrap night-grid">
      <div class="night-copy">
        <h2 id="night-h">Open 24/7.</h2>
        <p>Emergency service day and night. A unit turnover on a deadline, a move-out that ran late, a parking lot buried in snow. Call any hour.</p>
        <a class="btn btn-gold" href="tel:{C['tel']}">{PHONE} Call {C['phone']}</a>
        <h3>Where the crew works</h3>
        <p class="area">{" · ".join(e(a) for a in D['area'])}</p>
        <p class="base">Based at <a href="{C['maps']}" target="_blank" rel="noopener">{C['address']}</a></p>
      </div>
      <figure class="arch night-arch"><img src="assets/night-flag.jpg" alt="A Mitchie Cleaning flag reading Need Cleaning, planted in the snow outside a row of townhomes at night" width="900" height="900" loading="lazy"></figure>
    </div>
  </section>

  <section class="consult" aria-labelledby="cons-h">
    <div class="wrap cons-in">
      <h2 id="cons-h">Starting a cleaning business of your own?</h2>
      <p>Nasaa offers 1:1 consulting over Zoom. Ask about it when you reach out.</p>
      <a class="btn btn-line" href="estimate.html?consult=1">Ask about consulting</a>
    </div>
  </section>
  {cta_band("Treated like family.", "Tell us about your home or business. The estimate is free.")}
</main>"""

FORM = f"""<form class="est-form" id="est-form" novalidate>
        <div class="err-sum" id="err-sum" tabindex="-1" hidden></div>
        <fieldset class="seg">
          <legend>This estimate is for</legend>
          <label><input type="radio" name="kind" value="home" checked> A home</label>
          <label><input type="radio" name="kind" value="business"> A business</label>
        </fieldset>
        <div class="row2">
          <div class="f"><label for="f-first">First name <span class="req">required</span></label><input id="f-first" name="first_name" autocomplete="given-name" required></div>
          <div class="f"><label for="f-last">Last name <span class="req">required</span></label><input id="f-last" name="last_name" autocomplete="family-name" required></div>
        </div>
        <div class="row2">
          <div class="f"><label for="f-email">Email <span class="req">required</span></label><input id="f-email" name="email" type="email" autocomplete="email" required></div>
          <div class="f"><label for="f-phone">Phone <span class="req">required</span></label><input id="f-phone" name="phone" type="tel" autocomplete="tel" required></div>
        </div>
        <div class="f"><label for="f-addr">Address to clean <span class="req">required</span></label><input id="f-addr" name="address" autocomplete="street-address" required></div>
        <div class="only-home">
          <div class="row2">
            <div class="f"><label for="f-rooms">Bedrooms and bathrooms <span class="req">required</span></label><input id="f-rooms" name="rooms" placeholder="For example, 3 bed, 2 bath" required></div>
            <div class="f"><label for="f-pkg">Package</label>
              <select id="f-pkg" name="package"><option value="">Not sure yet</option>{"".join(f'<option value="{p["id"]}">{p["name"]}, from {money(p["price"])}</option>' for p in D["packages"])}<option value="gift">A gift deep clean</option><option value="other">Something else</option></select></div>
          </div>
          <fieldset class="seg"><legend>Any pets? <span class="req">required</span></legend>
            <label><input type="radio" name="pets" value="yes" required> Yes</label>
            <label><input type="radio" name="pets" value="no"> No</label>
          </fieldset>
        </div>
        <div class="only-biz" hidden>
          <div class="row2">
            <div class="f"><label for="f-space">Type of space <span class="req">required</span></label><input id="f-space" name="space" placeholder="Office, medical, apartment building" required disabled></div>
            <div class="f"><label for="f-often">How often</label>
              <select id="f-often" name="often" disabled><option>One time</option><option>Weekly</option><option>Several times a week</option><option>Daily</option><option>Not sure yet</option></select></div>
          </div>
        </div>
        <div class="f"><label for="f-photos">Photos of the space</label><p class="f-hint" id="f-photos-hint">Kitchen and bathrooms help most. Up to 6 photos.</p><input id="f-photos" name="photos" type="file" accept="image/*" multiple aria-describedby="f-photos-hint"></div>
        <fieldset class="seg"><legend>Best way to reach you</legend>
          <label><input type="radio" name="reach" value="call" checked> Call</label>
          <label><input type="radio" name="reach" value="text"> Text</label>
          <label><input type="radio" name="reach" value="email"> Email</label>
        </fieldset>
        <div class="f"><label for="f-notes">Anything we should know?</label><textarea id="f-notes" name="notes" rows="4"></textarea></div>
        <button class="btn btn-gold btn-wide" type="submit">Send my estimate request</button>
        <p class="form-fine">Your details go only to Mitchie Cleaning, to answer this request.</p>
        <div class="sent" id="sent" tabindex="-1" hidden></div>
      </form>"""

ESTIMATE = page_hero("Free estimate", "Tell us about your <span class='hi'>space.</span>",
    "The same questions as a phone call, plus photos if you have them. Every request gets an answer within 24 hours.",
    ticket=[("Cost", "Free"), ("Response", "within 24 hrs"), ("Photos", "up to 6"), ("Hours", "Open 24/7")]) + f"""
<main id="main">
  <section class="est" aria-label="Estimate request">
    <div class="wrap est-grid">
      {FORM}
      <aside class="est-side" aria-label="Other ways to reach us">
        <div class="side-card">
          <h2>What happens next</h2>
          <ol class="mini-steps"><li>Nasaa reviews your request and photos.</li><li>You hear back within 24 hours, by your choice of call, text or email.</li><li>Your price is set before any work begins.</li></ol>
        </div>
        <div class="side-card">
          <h2>Rather talk it through?</h2>
          <p><a class="big-tel" href="tel:{C['tel']}">{C['phone']}</a></p>
          <p class="fine">Open 24/7. Emergency service available.<br><a href="mailto:{C['email']}">{C['email']}</a></p>
        </div>
        <div class="side-card client" id="client" tabindex="-1">
          <h2>Already a Mitchie client?</h2>
          <p>Book your next cleaning or pay a balance in a couple of taps.</p>
          <div class="client-btns"><a class="btn btn-navy" href="#book" data-link="book">Book a cleaning</a><a class="btn btn-line" href="#pay" data-link="pay">Pay a balance</a></div>
        </div>
      </aside>
    </div>
  </section>
</main>"""

ACCESS = page_hero("Accessibility", "A site <span class='hi'>everyone</span> can use.",
    "Mitchie Cleaning wants everyone to be able to see the services and prices, watch the work and request a free estimate here, including people who use a screen reader, a keyboard, magnification or voice control.",
    ticket=[("Standard", "WCAG 2.2 AA"), ("Checked", "every page"), ("Help", "by phone or email")]) + f"""
<main id="main">
  <section class="acc">
    <div class="wrap acc-grid">
      <div class="acc-copy">
        <h2>The standard</h2>
        <p>This site is built to the Web Content Accessibility Guidelines (WCAG) 2.2, Level AA. Every page is checked with automated testing, then by hand with a keyboard and a screen reader, before changes go live.</p>
        <h2>What's built in</h2>
        <ul>
          <li>A "Skip to content" link at the top of every page.</li>
          <li>Everything works by keyboard, with a visible outline on whatever you've selected.</li>
          <li>Each before and after slider is a labeled control you can move with the arrow keys, and every photo is described in words.</li>
          <li>Text and buttons meet AA color contrast.</li>
          <li>Animation stops when your device is set to reduce motion. Videos only play when you choose one, and close with Escape.</li>
          <li>Phone numbers tap to call. The address opens in your maps app.</li>
          <li>The estimate form says exactly what's missing, and nothing sends until it's complete.</li>
        </ul>
        <h2>Still being worked on</h2>
        <ul>
          <li>Videos play in TikTok's own player, and Instagram, Facebook and Google Maps are run by other companies too. We can't control everything they show, so every video has a written title and the work is described in words.</li>
          <li>Some job photos carry captions or the @mitchie_cleaning handle inside the image. The written descriptions next to them carry the same information.</li>
        </ul>
      </div>
      <aside class="side-card acc-side" aria-labelledby="acc-help-h">
        <h2 id="acc-help-h">Something not working?</h2>
        <p>Tell us what happened and where. We'll fix it, and help you get what you came for another way in the meantime, by phone or email.</p>
        <p class="acc-contact"><a href="mailto:{C['email']}?subject=Website%20accessibility">{C['email']}</a><br><a href="tel:{C['tel']}">{C['phone']}</a></p>
        <p class="fine">Last reviewed December 2026. Draft for Mitchie Cleaning LLC to confirm before launch.</p>
      </aside>
    </div>
  </section>
</main>"""

# ---------- Behind the scenes ----------
LIVE = {
    "index.html": "mitchiecleaning.com", "homes.html": "mitchiecleaning.com/product.html", "business.html": "mitchiecleaning.com (the What We Do list)",
    "work.html": "mitchiecleaning.com (the photo slideshow)", "about.html": "mitchiecleaning.com/about.html", "estimate.html": "mitchiecleaning.com/contact.html",
    "accessibility.html": "mitchiecleaning.com has no accessibility page",
}
GLANCE = [
    ("Pages", "Home, Contact, About, Product", "Home, Homes, Businesses, The work, About, Free estimate"),
    ("First thing on arrival", '<span class="bad">An email signup pop-up covers the page</span>', "Where would you like to start? Four doors, one for each reason people visit"),
    ("Phone numbers you can tap", '<span class="bad">0</span>', "Every page, plus a call bar on phones"),
    ("Prices", "On the Product page, marked Unavailable", "On the Homes page, as four printed cards"),
    ("Google, 4.9 from 190 reviews", '<span class="bad">Not mentioned</span>', "Up top on the home page, with real quotes"),
    ("TikTok 75K, Instagram 32.7K", '<span class="bad">One small icon</span>', "Videos play on the site, plus a page laid out like your profile"),
]
SAME = {
    "index.html": ["Your logo, its gold and blue, and Perfect Clean Up Solution", "Your words: We are honest. We are reliable. Open 24/7", "Spotless the very first time, from your own intro", "Your phone number, email and Paoli address"],
    "homes.html": ["All four packages, their starting prices and everything each includes", "Both add-ons: dishes $40 and pets $49", "Every home service from your site and listings"],
    "business.html": ["Every business service from your What We Do list", "Who you work with, ending with YOU, the way you write it", "Reviews from office and building clients on Thumbtack"],
    "work.html": ["Your Instagram handle, posts and follower count", "Your TikToks, played in TikTok's own player", "Before and afters from your gallery"],
    "about.html": ["Your mission: comfort, safety and confidence for every client", "The memorial to Shaheed Henderson, in your About page's words", "Integrity, care and excellence", "Your 1:1 consulting offer from your Instagram bio"],
    "estimate.html": ["Your contact form questions: name, email, phone, address, bedrooms and bathrooms, pets", "Your photo upload", "Phone, email and Open 24/7"],
    "accessibility.html": ["Phone, email and address from your site"],
}
NEW = {
    "index.html": ["The page opens fogged over, and your gold squeegee wipes it clear to show you at work", "Four doors cut at the angles of the towers in your logo: My home, My business, A free estimate and I'm already a client. Side by side they line up into your mark, and every visitor sees where to go before they scroll", "Your Google 4.9 and real quotes, with your TikTok and Instagram numbers", "Give someone a deep clean, from your own gift video", "Your three most-watched TikToks, playable here", "The Mitchie Standard: your Gold deep clean written up as a work order, checked off and stamped Cleaned to Standard"],
    "homes.html": ["Each package as its own Mitchie Standard card, with a Request button that fills in the estimate form for them", "A jump bar to packages, add-ons, how it works, before and after and questions", "How it works in three steps", "Answers to the questions people ask before booking", "The multi-booking discount from your Thumbtack profile"],
    "business.html": ["Services grouped by kind of space", "Your commercial kitchen video, 25.8K likes, with two building clients' reviews", "The walk-through process in three steps, and your commercial discount", "Book a free walk-through, which opens the form set to business"],
    "work.html": ["A page laid out like your Instagram profile: stats, bio, highlights and a grid of posts and TikToks", "Videos play right on the site"],
    "about.html": ["Your story in your own words: when you book with us, we treat you as our family", "Crew photos from your Google listing", "Open 24/7 with your service area", "A consulting section with its own button"],
    "estimate.html": ["The form changes its questions for homes or businesses", "Arrives already filled in from whichever package or button sent you", "What happens next, in three steps", "Book a cleaning and Pay a balance for returning clients"],
    "accessibility.html": ["A plain-language accessibility statement, linked from every footer"],
}
FIXED = {
    "index.html": ["A Join Our List pop-up covers the page before anyone sees a service.", "Two phone numbers: 800-613-7738 on most pages and 800-963-0225 on About. This demo uses 613-7738 everywhere. Tell me which is right.", "Proudly powered by Weebly in the footer."],
    "homes.html": ["The packages are marked Unavailable, with an Add to Cart button that can't be used.", "The Maintenance package ($399) is described but missing from the dropdown.", "The home packages say they suit small, medium and large businesses. Here, homes get packages and businesses get a walk-through."],
    "business.html": ["24 services in one all-caps list, homes and businesses mixed together."],
    "work.html": ["About 110 photos in one slideshow, with no way to tell before from after."],
    "about.html": ["The town is spelled Paolo.", "A second phone number, 800-963-0225, appears only here."],
    "estimate.html": ["Your email is hidden behind a protection script until the page fully loads.", "Required fields are marked with an asterisk only."],
    "accessibility.html": ["No accessibility statement and no way to report a problem."],
}
PAIRS = [
    ("Photos in the slideshow are labeled Picture, or not at all, so a screen reader hears nothing useful.", "Every photo says what it shows, and each slider is a labeled control that moves with the arrow keys."),
    ("No main headline, so screen reader users can't jump to what the page is about.", "One clear headline per page, with sections in order beneath it."),
    ("The email signup pop-up takes over the page and has to be found and closed first.", "Nothing interrupts. The four doors are plain links, first in line after the headline."),
    ("Phone numbers are plain text. On a phone, you copy them by hand.", "Every number taps to call, and a call bar stays within reach on phones."),
    ("No skip link. Keyboard users tab through the whole menu on every page.", "Skip to content is the first thing on every page."),
    ("Required fields on the Contact form are marked with an asterisk only.", "Required fields say required, and a missing answer is named in words before anything sends."),
]
BUILD = [
    ("Runs from one spreadsheet", "Packages, prices, add-ons, services, your phone and email, your service area, posts and links live in a Google Sheet. Change a cell and the site follows."),
    ("Every estimate in one place", "Requests land in a private Google Sheet, newest on top, and are emailed to you right away."),
    ("Every visitor gets a door", "Homeowners, businesses, people ready for a price and your regulars each get their own path, from the first screen."),
    ("Your videos, on your site", "Your TikToks play right on the page. 75K followers become proof for every new visitor."),
    ("Owned by Mitchie", "Custom code, kept in accounts you own. No platform subscription."),
]
COSTS = [
    ("Hosting", "The whole site on Cloudflare's network. Unlimited visitors.", "$0"),
    ("Estimate form", "Requests saved to your Inbox sheet and emailed to you.", "$0 up to 100 a day"),
    ("Domain", "mitchiecleaning.com, moved to Cloudflare's registrar, which charges the base price with no markup.", "$11.17 a year"),
    ("Your email", "service@mitchiecleaning.com keeps working as it does today. Its settings move with the domain.", "No change"),
    ("Videos", "Your TikToks, played in TikTok's own player.", "$0"),
    ("Booking and payments", "Book a cleaning and Pay a balance open the tools you already use. Thumbtack lists cash and PayPal for you. Cash costs nothing. PayPal keeps its own fee on each payment.", "Your tool's fees"),
    ("Routine updates", "Prices, packages, services, contact details, posts and links, from the Google Sheet. I'll teach you once.", "$0"),
    ("Bigger changes", "New pages, new sections and design changes, priced before any work starts.", "Quoted by scope"),
]
SHEET = {
    "homes.html": [("Packages", "Name, starting price, what's included, and which one carries the Preferred flag."), ("Add-ons", "Dishes, pets, and anything you add later."), ("Home services", "The Also for homes list.")],
    "business.html": [("Business services", "Each group of spaces and what's in it. Uncheck a row to hide it.")],
    "work.html": [("Posts and highlights", "Paste an Instagram or TikTok link and a photo to add a post. Highlights work the same way.")],
    "index.html": [("Reviews", "The quotes shown up top and your Google score."), ("Contact", "Phone, email, address, hours and the 24-hour response line.")],
    "estimate.html": [("Links", "Your booking link and your payment link. Paste each once and every Book and Pay button follows.")],
    "about.html": [("Service area", "One row per place you serve.")],
}

def bts_block(fname):
    ul = lambda cls, xs: f'<ul class="{cls}">' + "".join(f"<li><span>{x}</span></li>" for x in xs) + "</ul>"
    glance = ""
    if fname == "index.html":
        rows = "".join(f'<tr><th scope="row">{a}</th><td>{b}</td><td class="good">{c}</td></tr>' for a, b, c in GLANCE)
        glance = f'<h3>At a glance</h3><table class="snap"><thead><tr><th scope="col"><span class="visually-hidden">Check</span></th><th scope="col">Today</th><th scope="col">New</th></tr></thead><tbody>{rows}</tbody></table>'
        glance += """<h3>Shared and searched</h3>
      <p class="bts-sub">The image people see when this page is texted or posted, and how it reads in a Google result.</p>
      <div class="share-grid">
        <div class="share-card"><span class="bts-lbl old">Today</span><img src="assets/night-flag.jpg" alt="" loading="lazy"><div class="g-snip"><p class="g-url">mitchiecleaning.com</p><p class="g-title">MITCHIE CLEANING LLC - Home</p><p class="g-desc g-miss">No description set, so Google fills this line with whatever text it finds on the page.</p></div></div>
        <div class="share-card"><span class="bts-lbl new">New</span><img src="og.jpg" alt="" loading="lazy"><div class="g-snip"><p class="g-url">mitchiecleaning.com</p><p class="g-title">Mitchie Cleaning LLC</p><p class="g-desc">Family-owned home and business cleaning. Spotless the very first time. Open 24/7, rated 4.9 on Google. Serving PA, NJ, DE, MD, DC and VA.</p></div></div>
      </div>"""
    sheet = ""
    if fname in SHEET:
        sheet = '<h3>Update this page</h3><p class="bts-sub">From the Site Manager, the Google Sheet behind the site.</p><ul class="tabsl">' + "".join(f"<li><b>{a}</b><span>{b}</span></li>" for a, b in SHEET[fname]) + "</ul>"
        if fname == "estimate.html":
            sheet += '<h3>Where the form goes</h3><p class="bts-sub">To the Mitchie Inbox, a private Google Sheet only you can open, and to your email at the same moment. It switches on when the site moves to your accounts.</p>'
    pairs = "".join(f'<li><span class="bts-lbl old">Today</span><p>{a}</p><span class="bts-lbl new">New</span><p>{b}</p></li>' for a, b in PAIRS)
    build = "".join(f"<li><h4>{t}</h4><p>{d}</p></li>" for t, d in BUILD)
    costs = "".join(f'<tr><th scope="row">{a}<span>{b}</span></th><td>{c}</td></tr>' for a, b, c in COSTS)
    return f"""<aside class="badge" aria-label="Demo controls">
  <img class="badge-logo" src="assets/siani-creates-logo.png" alt="Demo by Siani Creates" width="265" height="130">
  <button type="button" id="bts-btn" aria-expanded="false" aria-controls="bts">Behind the scenes</button>
</aside>
<aside class="bts" id="bts" aria-label="Behind the scenes" hidden>
  <div class="bts-h"><h2>Behind the scenes</h2><button class="bts-x" type="button" aria-label="Close behind the scenes">×</button></div>
  <div class="bts-tabs" role="tablist" aria-label="Behind the scenes">
    <button role="tab" id="bt-page" aria-controls="bp-page" aria-selected="true">This page</button>
    <button role="tab" id="bt-a11y" aria-controls="bp-a11y" aria-selected="false" tabindex="-1">Accessibility</button>
    <button role="tab" id="bt-build" aria-controls="bp-build" aria-selected="false" tabindex="-1">The build</button>
  </div>
  <div class="bts-body">
    <section role="tabpanel" id="bp-page" aria-labelledby="bt-page" tabindex="0">
      <p class="bts-path">{LIVE[fname]}</p>
      {glance}
      <h3>Same as your site today</h3>{ul("samel", SAME[fname])}
      <h3>New in this demo</h3>{ul("checkl", NEW[fname])}
      {sheet}
      <h3>On your site today, fixed here</h3>{ul("issl", FIXED[fname])}
      <div class="bts-note">Details from mitchiecleaning.com, your Google listing, Thumbtack, Instagram and TikTok, checked December 4 to 10, 2026.</div>
    </section>
    <section role="tabpanel" id="bp-a11y" aria-labelledby="bt-a11y" tabindex="0" hidden>
      <p class="bts-sub">What changes for people using screen readers, keyboards or a phone.</p>
      <ol class="pairs">{pairs}</ol>
      <div class="bts-note">Automated scan with axe-core against WCAG 2.2 AA: 0 issues on all seven pages, desktop and phone, with form errors and this panel open.</div>
    </section>
    <section role="tabpanel" id="bp-build" aria-labelledby="bt-build" tabindex="0" hidden>
      <p class="bts-start">Everything here is a starting point. Words, photos, prices and sections all change to match how you actually run Mitchie, and you have the final say on each one.</p>
      <h3>Yours to run, yours to keep</h3>
      <ol class="buildl">{build}</ol>
      <h3>Who handles what</h3>
      <div class="who-runs">
        <div><h4>You, in the sheet</h4><ul class="checkl"><li>Package prices and what's included</li><li>Add-ons</li><li>Home and business services</li><li>Phone, email and hours</li><li>Service area</li><li>Posts, highlights and links</li></ul></div>
        <div><h4>Me, when you need it</h4><ul class="checkl"><li>New before and after pairs</li><li>New pages and sections</li><li>Design changes</li><li>Anything the sheet doesn't cover</li></ul></div>
      </div>
      <h3>What it costs to run</h3>
      <table class="costs"><thead><tr><th scope="col">What</th><th scope="col">Cost</th></tr></thead><tbody>{costs}</tbody></table>
      <p class="cost-total"><span>Total to run</span><b>$11.17 a year</b><small>Payment fees come from PayPal or whichever tool a client pays through, only on that payment. Bigger changes only come in if you ask for them.</small></p>
      <section class="own" aria-labelledby="own-h">
        <h3 class="own-beat" id="own-h">Pay Once. Own It. Keep It.</h3>
        <p>Your site is written in code from scratch, around how Mitchie works. There's no platform underneath it, so there's no monthly plan to keep paying and no template to outgrow. The domain is the one thing that renews, at $11.17 a year.</p>
        <table class="own-table">
          <caption>Keeping a site on your own domain, over time</caption>
          <thead><tr><th scope="col">Plan</th><th scope="col">A year</th><th scope="col">5 years</th><th scope="col">10 years</th></tr></thead>
          <tbody>
            <tr><th scope="row">Weebly Personal</th><td>$120</td><td>$600</td><td>$1,200</td></tr>
            <tr><th scope="row">Weebly Performance</th><td>$312</td><td>$1,560</td><td>$3,120</td></tr>
            <tr class="own-you"><th scope="row">Your build<small>One build fee, then</small></th><td>$11.17</td><td>$56</td><td>$112</td></tr>
          </tbody>
        </table>
        <p>Your current site runs on Weebly, where connecting your own domain starts at the Personal plan. Your domain renews separately today through Squarespace Domains. With this build, hosting is free and the domain is the only bill.</p>
        <p class="own-fine">Weebly prices as of December 2026, from its published yearly rates. Plan price only, before any domain or card fees.</p>
      </section>
      <div class="bts-note">Forms in this demo are not connected. Nothing you type is saved. Costs checked December 4, 2026.</div>
      <p class="bts-cta">Like what you see? Reply to Siani's message and let's talk.</p>
      <a class="bts-by" href="https://sianicreates.com" target="_blank" rel="noopener">Built by Siani Creates <span aria-hidden="true">↗</span></a>
    </section>
  </div>
</aside>"""

PAGES = {
    "index.html": ("Home", "Family-owned home and business cleaning. Spotless the very first time. Open 24/7, rated 4.9 on Google. Serving PA, NJ, DE, MD, DC and VA.", HOME),
    "homes.html": ("Home cleaning", "Four home cleaning packages from $399, with add-ons, how it works and answers to common questions.", HOMES),
    "business.html": ("Business cleaning", "Office, medical, kitchen, turnover and post construction cleaning, quoted after a free walk-through. Day or night.", BUSINESS),
    "work.html": ("The work", "Mitchie Cleaning on Instagram and TikTok, plus before and afters from real jobs.", WORK),
    "about.html": ("About", "Nasaa Henderson's family-run cleaning company, established in 2019 in honor of Shaheed Henderson.", ABOUT),
    "estimate.html": ("Free estimate", "Request a free cleaning estimate for your home or business. An answer within 24 hours.", ESTIMATE),
    "accessibility.html": ("Accessibility", "How the Mitchie Cleaning site is built to work for everyone, and who to contact if something doesn't.", ACCESS),
}

HALO_BACK = '<svg class="halo halo-b" viewBox="0 0 636 350" preserveAspectRatio="none" aria-hidden="true" focusable="false"><path d="M60 214 A258 120 0 0 1 576 214" fill="none" stroke="#F5B800" stroke-width="9" stroke-linecap="round" vector-effect="non-scaling-stroke"/></svg>'
HALO_FRONT = '<svg class="halo halo-f" viewBox="0 0 636 350" preserveAspectRatio="none" aria-hidden="true" focusable="false"><path d="M3 214 A315 128 0 0 0 633 214 L604 214 A286 86 0 0 1 32 214Z" fill="#0A84E0"/></svg>'
def halo(html_text):
    """Ring a headline's key word the way the ring in her logo wraps the towers."""
    return re.sub(r"<span class=[\"']hi[\"']>(.*?)</span>", lambda m: f'<span class="hi">{HALO_BACK}{m.group(1)}{HALO_FRONT}</span>', html_text)

for fname, (title, desc, body) in PAGES.items():
    slug = fname[:-5]
    out = head(title, desc, slug) + f'\n<body class="page-{slug}">\n' + MARK_DEFS + header(fname) + halo(body) + footer(fname)
    (ROOT / fname).write_text(out)
    print("wrote", fname)

(ROOT / "data/fallback.js").write_text("window.MC_DATA=" + json.dumps(D, separators=(",", ":")) + ";\n")
