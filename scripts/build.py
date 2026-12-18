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
import hashlib, json, html, re, math

ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "data/site.json").read_text())
C = D["contact"]
IG, TT, R = D["instagram"], D["tiktok"], D["rating"]
VER = hashlib.sha1(b"".join((ROOT / f).read_bytes() for f in ["styles.css", "app.js", "data/site.json", "bts.js", "sc-site.js"])).hexdigest()[:8]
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
ARROW_L = ARROW.replace('M5 12h13M13 6l6 6-6 6', 'M19 12H6M11 6l-6 6 6 6')
PHONE = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path fill="currentColor" d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25c1.1.37 2.3.57 3.6.57a1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg>'
PLAY = '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" focusable="false"><path fill="currentColor" d="M8 5.5v13l11-6.5z"/></svg>'
HEART = '<svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true" focusable="false"><path fill="currentColor" d="M12 21s-7.5-4.6-9.6-9.2C.9 8.5 3 5 6.4 5c2 0 3.3 1.1 4.1 2.3h3C14.3 6.1 15.6 5 17.6 5 21 5 23.1 8.5 21.6 11.8 19.5 16.4 12 21 12 21z"/></svg>'
STARS = '<span class="stars" aria-hidden="true">★★★★★</span>'
SLOGAN = f'<p class="slogan"><span>We Are Honest.</span>{SPARK}<span>We Are Reliable.</span>{SPARK}<span>We Are Open 24/7.</span></p>'

# The promise, repeated so it can run as a continuous band
RIBBON_GROUP = '<span class="rb-group">' + "".join(f'<span class="rb-item">{t}</span>{SPARK}' for t in ["We Are Honest.", "We Are Reliable.", "We Are Open 24/7.", "Spotless The Very First Time."] * 2) + '</span>'

NAV = [("homes.html", "Homes"), ("business.html", "Businesses"), ("work.html", "The work"), ("about.html", "About")]

# The four doors: one for every reason someone lands here
DOORS = [
    ("homes.html", "My home", f"Four packages, from {money(D['packages'][0]['price'])}"),
    ("business.html", "My business", "A free walk-through, day or night"),
    ("estimate.html", "A free estimate", "An answer within 24 hours"),
    ("clients.html", "I'm already a client", "Book again or pay a balance"),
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
  <meta property="og:image" content="{SITE}/og.jpg?v=2">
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
<div class="prop-bar"><p class="wrap"><span class="prop-tag">Concept for Mitchie Cleaning</span><span class="prop-msg">Your proposal is ready. One price, $600, every cost laid out.</span><a href="https://sianicreates.com/p/mitchie-bkiv9n/">Read it and accept<span aria-hidden="true"> →</span></a></p></div>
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
    pages = "".join(f'<a href="{h}">{l}</a>' for h, l in NAV + [("estimate.html", "Free estimate"), ("clients.html", "Clients: book or pay"), ("accessibility.html", "Accessibility"), ("privacy.html", "Privacy"), ("terms.html", "Terms")])
    return f"""
<div class="callbar" id="callbar">
  <a class="cb-call" href="tel:{C['tel']}">{PHONE} Call 24/7</a>
  <a class="cb-est" href="estimate.html">Free estimate</a>
</div>
<footer class="site-footer">
  <p class="a11y-bar">We want this site to work for everyone. <a href="accessibility.html">Read the accessibility statement</a></p>
  <section class="list" aria-labelledby="list-h">
    <div class="wrap list-in">
      <div class="list-copy">
        <p class="label">Join our list</p>
        <h2 id="list-h">News and offers, now and then.</h2>
        <p>Openings, seasonal deals and gift cleanings from Mitchie, by email. Leave anytime. <a href="privacy.html">Privacy</a></p>
      </div>
      <form class="list-form" id="list-form" novalidate>
        <div class="f"><label for="l-first">First name</label><input id="l-first" name="first_name" autocomplete="given-name"></div>
        <div class="f"><label for="l-last">Last name</label><input id="l-last" name="last_name" autocomplete="family-name"></div>
        <div class="f l-email"><label for="l-email">Email <span class="req">required</span></label><input id="l-email" name="email" type="email" autocomplete="email" required aria-describedby="l-msg"></div>
        <button class="btn btn-gold" type="submit">Join the list</button>
        <p class="l-msg" id="l-msg" role="status"></p>
      </form>
    </div>
  </section>
  <div class="wrap foot-doors">
    <p class="foot-ask">Where would you like to start?</p>
    {doors("doors-sm")}
  </div>
  <div class="wrap foot">
    <div class="foot-brand">{mark("foot-mark")}<p class="foot-word">Mitchie Cleaning LLC</p>{SLOGAN}</div>
    <div class="foot-col"><h2>Reach us</h2><p><a href="tel:{C['tel']}">{C['phone']}</a><br><a href="mailto:{C['email']}">{C['email']}</a><br><a href="{C['maps']}" target="_blank" rel="noopener">{C['address']}</a></p><p class="foot-open">Open 24/7. Emergency service available.</p></div>
    <div class="foot-col"><h2>Pages</h2><p class="foot-links">{pages}</p></div>
    <div class="foot-col"><h2>Follow the work</h2><p class="foot-links"><a href="{C['instagram']}" target="_blank" rel="noopener">Instagram, {IG['followers']}</a><a href="{TT['url']}" target="_blank" rel="noopener">TikTok, {TT['followers']}</a><a href="{C['facebook']}" target="_blank" rel="noopener">Facebook</a><a href="{R['url']}" target="_blank" rel="noopener">Google, {R['score']} from {R['count']} reviews</a></p></div>
  </div>
  <div class="concept-line wrap"><a class="sc-sig" href="https://sianicreates.com" aria-label="Concept by Siani Creates"><span>Concept by</span><img src="assets/siani-creates-logo.png" alt="" width="88" height="33"></a><p>Concept site prepared for Mitchie Cleaning LLC. Not the official website. The logo, words, photos and videos belong to Mitchie Cleaning LLC.</p><a class="prop-link" href="https://sianicreates.com/p/mitchie-bkiv9n/">Read your proposal<span aria-hidden="true"> →</span></a></div>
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
<script src="data/fallback.js?v={VER}"></script>
<script src="app.js?v={VER}"></script>
<script>window.SC_PAGE={json.dumps(SC_PAGE.get(fname, {}), ensure_ascii=False)};</script>
<script src="sc-site.js?v={VER}"></script>
<script src="bts.js?v={VER}"></script>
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
      <text font-family="Barlow Condensed, Arial Narrow, sans-serif" font-weight="700" font-size="12.5" letter-spacing="1.6" fill="#fff"><textPath href="#cp-{uid}" textLength="401" lengthAdjust="spacing"> CLEANED TO STANDARD ✦ MITCHIE CLEANING LLC ✦</textPath></text>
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
    return f"""<article class="sc{' sc-pref' if p['flag'] else ''}" data-pkg="{p['id']}" id="pkg-{p['id']}">
          <div class="sc-in">
            <p class="sc-top">{mark("sc-mark")}{flag}</p>
            <h3 class="sc-name">{p['name']}</h3>
            <p class="sc-price"><small>from</small>{money(p['price'])}</p>
            <p class="sc-line">{e(p['line'])}</p>
            <p class="sc-rooms">{e(p['rooms'])}</p>
            <details class="sc-more"{' data-keep' if p['flag'] else ''} open><summary>What's included</summary><ul class="sc-list">{inc}</ul></details>
            {btn}
          </div>
        </article>"""

def rv_card(r):
    svc = f'<span class="rv-svc">{e(r["svc"])}</span>' if r.get("svc") else ""
    return f'<li class="rv-card"><figure><div class="rv-meta"><span class="rv-stars" role="img" aria-label="5 out of 5 stars">★★★★★</span>{svc}</div><blockquote><p>{e(r["q"])}</p></blockquote><figcaption class="rv-by">{e(r["by"])}<span> · Google review</span></figcaption></figure></li>'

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
    href = R["url"] if h.get("href") == "__MAPS__" else h.get("href", "")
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
        <p class="wo"><span>Family-owned · Paoli, PA · Since 2019</span></p>
        <h1 id="hero-h">Spotless.<br>The very<br><span class="hi">first time.</span></h1>
        <ul class="checks" aria-label="Cleaning services"><li><a href="homes.html#packages"><span class="cb" aria-hidden="true">✓</span>Residential deep cleaning</a></li><li><a href="homes.html#more"><span class="cb" aria-hidden="true">✓</span>Move-in and move-out</a></li><li><a href="business.html#services"><span class="cb" aria-hidden="true">✓</span>Commercial and office</a></li><li><a href="business.html#kitchen"><span class="cb" aria-hidden="true">✓</span>Commercial kitchens</a></li><li><a href="business.html#services"><span class="cb" aria-hidden="true">✓</span>Post construction</a></li><li><a href="business.html#services"><span class="cb" aria-hidden="true">✓</span>Airbnb and unit turnovers</a></li></ul>
        <div class="hero-cta">
          <a class="btn btn-navy" href="estimate.html">Get a free estimate</a>
          <a class="btn btn-line" href="tel:{C['tel']}">{C['phone']}</a>
          <a class="rate" href="{R['url']}" target="_blank" rel="noopener"><b>{R['score']}</b><span><i aria-hidden="true">★★★★★</i><br>{R['count']} Google reviews</span></a>
          {cert("herom", "hero-cert-m")}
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
  <section class="ribbon" aria-label="Our promise">
    <p class="visually-hidden">We Are Honest. We Are Reliable. We Are Open 24/7.</p>
    <div class="rb-track" aria-hidden="true">{RIBBON_GROUP}{RIBBON_GROUP}</div>
  </section>

  <section class="standard" aria-labelledby="std-h">
    <div class="wrap std-grid">
      <div class="std-copy">
        <p class="label dark">The Mitchie Standard</p>
        <h2 id="std-h">Every clean is checked against <span class="hi">one list.</span></h2>
        <p>The goal Nasaa set in 2019 is the same one the crew works to now: spotless the very first time. This is what a Gold deep clean covers, room by room, before anyone calls it done.</p>
        <p>Green cleaning products. A trained crew. And the same care in a senior's apartment as in a commercial kitchen.</p>
        <a class="link-arrow" href="homes.html#compare">Compare the four home packages {ARROW}</a>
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
      {quote(D['reviews'][0], 'qt-lead')}
      <div class="rv" data-rv>
        <div class="rv-head">
          <p class="label">More from {R['count']} Google reviews</p>
          <div class="rv-nav">
            <button class="rv-btn rv-prev" type="button" aria-controls="rv-list" aria-label="Previous reviews">{ARROW_L}</button>
            <p class="rv-count" aria-live="polite"><span>1</span> of {len(D['google_reviews'])}</p>
            <button class="rv-btn rv-next" type="button" aria-controls="rv-list" aria-label="Next reviews">{ARROW}</button>
          </div>
        </div>
        <ul class="rv-list" id="rv-list" tabindex="0" aria-label="Google reviews, scroll sideways for more">
          {"".join(rv_card(r) for r in D['google_reviews'])}
          <li class="rv-card rv-all"><a href="{R['url']}" target="_blank" rel="noopener"><b>{R['score']}</b><span>Read all {R['count']} reviews on Google</span>{ARROW}</a></li>
        </ul>
        <p class="rv-note">Words from each client's public Google review. "…" marks where a longer review was shortened.</p>
      </div>
      <ul class="figures">
        <li><a href="{R['url']}" target="_blank" rel="noopener"><b>{R['score']}</b><span>on Google, from {R['count']} reviews</span></a></li>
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
        <p>New parents, a friend in a new home, someone who does it all. You can gift a Mitchie deep clean, and the crew takes it from there.</p>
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


# Package comparison, taken line by line from the packages on mitchiecleaning.com. Home Reset is quoted after a walk-through.
Y, N = "✓", "—"
CMP_ROWS = [
    ("Starting price", ["$399", "$499", "$999", "$1,999"]),
    ("Best for", ["Upkeep after a deep clean", "A deep clean of the rooms you live in", "Deep detail, top to bottom", "Decluttering, organizing, then a deep clean"]),
    ("Bathrooms", [Y, "Up to 2.5", "Up to 2.5", "Ask"]),
    ("Bedrooms", [Y, "Not included", Y, "Ask"]),
    ("Kitchen", ["Appliances included", "Inside and behind oven, fridge and microwave", "Inside and outside every appliance", "Ask"]),
    ("Dusting", [Y, "High and low", "High and low", "Ask"]),
    ("Floors", ["Vacuumed and mopped", "Vacuumed, mopped and shined", "Vacuumed, mopped and shined", "Ask"]),
    ("Baseboards", [Y, Y, Y, "Ask"]),
    ("Vents", [N, Y, Y, "Ask"]),
    ("Cabinets", [N, "Outside", "Outside and tops", "Ask"]),
    ("Inside trash cans", [N, Y, Y, "Ask"]),
    ("Doors", ["Wiped", "Spot cleaned", "Wiped", "Ask"]),
    ("Interior windows", ["Windows and tracks", N, "Windows and sills", "Ask"]),
    ("Walls wiped", [N, N, Y, "Ask"]),
    ("Light fixtures", [N, N, Y, "Ask"]),
    ("Carpet cleaning", [N, N, Y, "Ask"]),
    ("Decluttering and organization", [N, N, N, Y]),
    ("Pets", ["+$49", "+$49", "Included", "Ask"]),
]
def cmp_cell(v):
    if v == Y: return '<span class="ck" aria-hidden="true">✓</span><span class="visually-hidden">Included</span>'
    if v == N: return '<span class="no" aria-hidden="true">—</span><span class="visually-hidden">Not included</span>'
    return e(v)
PKS = D["packages"]
COMPARE = f"""
  <section class="cmp-sec" id="compare" aria-labelledby="cmp-h">
    <div class="wrap">
      <h2 id="cmp-h" class="sec-h sm">Compare home packages.</h2>
      <div class="cmp-pick" id="cmp-pick">
        <label for="cmp-a">Compare</label>
        <select id="cmp-a" aria-controls="cmp-table">{"".join(f'<option value="{i}"{" selected" if i == 1 else ""}>{p["name"]}</option>' for i, p in enumerate(PKS))}</select>
        <label for="cmp-b">with</label>
        <select id="cmp-b" aria-controls="cmp-table">{"".join(f'<option value="{i}"{" selected" if i == 2 else ""}>{p["name"]}</option>' for i, p in enumerate(PKS))}</select>
      </div>
      <div class="cmp-wrap">
        <table class="cmp" id="cmp-table">
          <caption class="visually-hidden">What each home cleaning package includes</caption>
          <thead><tr><th scope="col"><span class="visually-hidden">What's covered</span></th>{"".join(f'<th scope="col" data-col="{i}"{" class=pref" if p["flag"] else ""}>{p["name"]}{f"<small>{p[chr(102)+chr(108)+chr(97)+chr(103)]}</small>" if p["flag"] else ""}</th>' for i, p in enumerate(PKS))}</tr></thead>
          <tbody>{"".join("<tr><th scope='row'>" + label + "</th>" + "".join(f'<td data-col="{i}"{" class=pref" if PKS[i]["flag"] else ""}>{cmp_cell(v)}</td>' for i, v in enumerate(vals)) + "</tr>" for label, vals in CMP_ROWS)}</tbody>
          <tfoot><tr><th scope="row"><span class="visually-hidden">Request</span></th>{"".join(f'<td data-col="{i}"{" class=pref" if p["flag"] else ""}><a class="btn btn-sm {"btn-gold" if p["flag"] else "btn-line"}" href="estimate.html?package={p["id"]}">Request<span class="visually-hidden"> {p["name"]}</span></a></td>' for i, p in enumerate(PKS))}</tr></tfoot>
        </table>
      </div>
      <p class="fine">From your package list today. Home Reset is quoted after a walk-through, so its details come from that visit.</p>
    </div>
  </section>"""

HOMES = page_hero("Home cleaning", "Your home, priced <span class='hi'>up front.</span>",
    "Four packages with starting prices you can see now. Send a few photos or book a walk-through, and your final number is set before any work begins.",
    ticket=[("Packages", "4"), ("Starting at", money(D["packages"][0]["price"])), ("Pets", "+$49"), ("Final price", "before work starts")],
    extra='<nav class="jump" aria-label="On this page"><a href="#packages">Packages</a><a href="#compare">Compare</a><a href="#addons">Add-ons</a><a href="#how">How it works</a><a href="#results">Before and after</a><a href="#faq">Questions</a></nav>') + f"""
<main id="main">
  <section class="pk" id="packages" aria-labelledby="pk-h">
    <div class="wrap">
      <h2 id="pk-h" class="sec-h">Four packages.</h2>
      <nav class="pk-chips" aria-label="Jump to a package">{"".join(f'<a href="#pkg-{p['id']}"><span>{p['name']}</span><b>{money(p['price'])}</b></a>' for p in D['packages'])}<a class="chip-cmp" href="#compare"><svg aria-hidden="true" viewBox="0 0 24 24" width="20" height="20"><path d="M4 5h7v14H4zM13 5h7v14h-7z" fill="none" stroke="currentColor" stroke-width="2"/><path d="M6.5 9h2M6.5 12h2M15.5 9h2M15.5 12h2" stroke="currentColor" stroke-width="2"/></svg><span>Compare side by side</span><svg class="cmp-arrow" aria-hidden="true" viewBox="0 0 24 24" width="18" height="18"><path d="M12 4v15M6 13l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2.4"/></svg></a></nav>
      <div class="sc-grid" id="pk-grid">{"".join(std_card(p) for p in D['packages'])}</div>
      <p class="fine center">Starting prices for a typical home. Your walk-through or photos set the final number. <a class="cmp-link" href="#compare">Compare packages side by side</a></p>
    </div>
  </section>
{COMPARE}

  <section class="extras" id="addons" aria-labelledby="ex-h">
    <div class="wrap ex-grid">
      <div>
        <h2 id="ex-h" class="sec-h sm">Add-ons</h2>
        <ul class="menu" id="addons-list">{"".join(f'<li><span>{e(a["name"])}{f" <small>({e(a[chr(110)+chr(111)+chr(116)+chr(101)])})</small>" if a.get("note") else ""}</span><i aria-hidden="true"></i><b>{money(a["price"])}</b></li>' for a in D['addons'])}</ul>
        <p class="fine">Home clients get a discount for repeat scheduling.</p>
      </div>
      <div id="more">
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
      <div class="ba-car" data-car>
        <div class="ba-row" id="ba-list" tabindex="-1">{BA_ROW}</div>
        <div class="car-nav">
          <button type="button" class="car-btn car-prev" aria-controls="ba-list" aria-label="Previous before and after" disabled><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
          <p class="car-count" aria-live="polite"><span>1</span> of {len(D["proof"])}</p>
          <button type="button" class="car-btn car-next" aria-controls="ba-list" aria-label="Next before and after"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
        </div>
      </div>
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
        <details><summary>How do I pay?</summary><p>Cash or PayPal. Book on a repeat schedule and you get a discount.</p></details>
        <details><summary>Can I give a cleaning as a gift?</summary><p>Yes. <a href="estimate.html?gift=1">Ask about a gift</a> and tell us who it's for.</p></details>
      </div>
    </div>
  </section>
  {cta_band("Come home to clean.", "Pick a package or just tell us about the space. <span class='nw'>The estimate is free.</span>")}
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
  <section class="spaces" id="services" aria-labelledby="sp-h">
    <div class="wrap">
      <h2 id="sp-h" class="sec-h">The spaces we clean.</h2>
      <div class="sp-grid">{"".join(f'<div class="sp"><h3>{g["group"]}</h3><ul class="spark-list">' + "".join(f"<li>{SPARK}{e(i)}</li>" for i in g["items"]) + "</ul></div>" for g in D['business'])}</div>
    </div>
  </section>

  <section class="kitchen" id="kitchen" aria-labelledby="kt-h">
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
      {steps([("Book a walk-through", "Pick a time that suits your building, during business hours or after close."), ("Get your quote", "Nasaa scopes every room and every need, then prices the work. Commercial clients get a discount for repeat scheduling."), ("Start on your schedule", "Daily, weekly or one time. The same trained crew, day or night.")])}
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
      <div class="ba-car" data-car>
        <div class="ba-row" id="ba-list" tabindex="-1">{BA_ROW}</div>
        <div class="car-nav">
          <button type="button" class="car-btn car-prev" aria-controls="ba-list" aria-label="Previous before and after" disabled><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
          <p class="car-count" aria-live="polite"><span>1</span> of {len(D["proof"])}</p>
          <button type="button" class="car-btn car-next" aria-controls="ba-list" aria-label="Next before and after"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
        </div>
      </div>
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

  <section class="consult" id="consulting" aria-labelledby="cons-h">
    <div class="wrap cons-grid">
      <div class="cons-copy">
        <p class="label dark">1:1 consulting</p>
        <h2 id="cons-h">Starting a cleaning business of <span class="hi">your own?</span></h2>
        <p>Nasaa has run Mitchie since 2019, cleaning homes and buildings across PA, NJ, DE, MD, DC and VA, and she shares what she's learned over Zoom, one on one. Tell her where you are and what you'd like help with, and she'll reply with times and details.</p>
        <ul class="checks cons-list">
          <li><span class="cb" aria-hidden="true">✓</span>Over Zoom, from anywhere</li>
          <li><span class="cb" aria-hidden="true">✓</span>A reply within 24 hours</li>
        </ul>
      </div>
      <form class="est-form cons-form" id="cons-form" novalidate>
        <div class="err-sum" id="c-err-sum" tabindex="-1" hidden></div>
        <div class="row2">
          <div class="f"><label for="c-first">First name <span class="req">required</span></label><input id="c-first" name="first_name" autocomplete="given-name" maxlength="60" required></div>
          <div class="f"><label for="c-last">Last name <span class="req">required</span></label><input id="c-last" name="last_name" autocomplete="family-name" maxlength="60" required></div>
        </div>
        <div class="row2">
          <div class="f"><label for="c-email">Email <span class="req">required</span></label><input id="c-email" name="email" type="email" autocomplete="email" maxlength="120" required></div>
          <div class="f"><label for="c-phone">Phone</label><input id="c-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" maxlength="20"></div>
        </div>
        <div class="f"><label for="c-stage">Where are you with your business? <span class="req">required</span></label>
          <select id="c-stage" name="stage" required><option value="">Choose</option><option>Thinking about starting</option><option>Just started</option><option>Running it under a year</option><option>Running it a year or more</option></select></div>
        <fieldset class="seg cons-help"><legend>What would you like help with? <span class="req">choose at least one</span></legend>
          <label><input type="checkbox" name="help" value="Pricing your services"> Pricing your services</label><label><input type="checkbox" name="help" value="Finding your first clients"> Finding your first clients</label><label><input type="checkbox" name="help" value="Commercial contracts"> Commercial contracts</label><label><input type="checkbox" name="help" value="Hiring and training a crew"> Hiring and training a crew</label><label><input type="checkbox" name="help" value="Licensing and insurance"> Licensing and insurance</label><label><input type="checkbox" name="help" value="Social media and TikTok"> Social media and TikTok</label>
        </fieldset>
        <div class="f"><label for="c-notes">Anything else Nasaa should know?</label><textarea id="c-notes" name="notes" rows="3" maxlength="2000"></textarea></div>
        <div class="hp" aria-hidden="true"><label for="c-website">Leave this empty</label><input id="c-website" name="website" tabindex="-1" autocomplete="off"></div>
        <button class="btn btn-navy btn-wide" type="submit">Ask about consulting</button>
        <p class="form-fine">Your details go only to Mitchie Cleaning, to answer this request. <a href="privacy.html">Privacy</a></p>
        <div class="sent" id="c-sent" tabindex="-1" hidden></div>
      </form>
    </div>
  </section>
  {cta_band("Treated like family.", "Tell us about your home or business. <span class='nw'>The estimate is free.</span>")}
</main>"""

FORM = f"""<form class="est-form" id="est-form" novalidate>
        <div class="err-sum" id="err-sum" tabindex="-1" hidden></div>
        <fieldset class="seg">
          <legend>This estimate is for</legend>
          <label><input type="radio" name="kind" value="home" checked> A home</label>
          <label><input type="radio" name="kind" value="business"> A business</label>
        </fieldset>
        <div class="row2">
          <div class="f"><label for="f-first">First name <span class="req">required</span></label><input id="f-first" name="first_name" autocomplete="given-name" maxlength="60" required></div>
          <div class="f"><label for="f-last">Last name <span class="req">required</span></label><input id="f-last" name="last_name" autocomplete="family-name" maxlength="60" required></div>
        </div>
        <div class="row2">
          <div class="f"><label for="f-email">Email <span class="req">required</span></label><input id="f-email" name="email" type="email" autocomplete="email" maxlength="120" required></div>
          <div class="f"><label for="f-phone">Phone <span class="req">required</span></label><input id="f-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" maxlength="20" placeholder="(610) 555-0123" required></div>
        </div>
        <div class="f"><label for="f-street">Street address to clean <span class="req">required</span></label><input id="f-street" name="street" autocomplete="address-line1" maxlength="120" placeholder="34 Darby Road, Apt 2" required></div>
        <div class="row2 row-city">
          <div class="f"><label for="f-city">City or town <span class="req">required</span></label><input id="f-city" name="city" autocomplete="address-level2" maxlength="60" required></div>
          <div class="f"><label for="f-zip">ZIP code <span class="req">required</span></label><input id="f-zip" name="zip" inputmode="numeric" autocomplete="postal-code" maxlength="10" required></div>
        </div>
        <div class="only-home">
          <div class="row2">
            <div class="f"><label for="f-beds">Bedrooms <span class="req">required</span></label><select id="f-beds" name="bedrooms" required><option value="">Choose</option><option>Studio</option><option>1</option><option>2</option><option>3</option><option>4</option><option>5</option><option>6 or more</option></select></div>
            <div class="f"><label for="f-baths">Bathrooms <span class="req">required</span></label><select id="f-baths" name="bathrooms" required><option value="">Choose</option><option>1</option><option>1.5</option><option>2</option><option>2.5</option><option>3</option><option>3.5</option><option>4 or more</option></select></div>
          </div>
          <div class="f"><label for="f-pkg">Package</label>
            <select id="f-pkg" name="package"><option value="">Not sure yet</option>{"".join(f'<option value="{p["id"]}">{p["name"]}, from {money(p["price"])}</option>' for p in D["packages"])}<option value="gift">A gift deep clean</option><option value="other">Something else</option></select></div>
          <fieldset class="seg"><legend>Any pets? <span class="req">required</span></legend>
            <label><input type="radio" name="pets" value="yes" required> Yes</label>
            <label><input type="radio" name="pets" value="no"> No</label>
          </fieldset>
        </div>
        <div class="only-biz" hidden>
          <div class="row2">
            <div class="f"><label for="f-space">Type of space <span class="req">required</span></label><select id="f-space" name="space" required disabled><option value="">Choose</option><option>Office</option><option>Medical or healthcare</option><option>Apartment building or common areas</option><option>Unit turnover</option><option>Restaurant or commercial kitchen</option><option>Post construction</option><option>Retail store or bank</option><option>School, daycare or campus</option><option>Studio or salon</option><option>Something else</option></select></div>
            <div class="f"><label for="f-often">How often <span class="req">required</span></label>
              <select id="f-often" name="often" required disabled><option value="">Choose</option><option>One time</option><option>Weekly</option><option>Several times a week</option><option>Daily</option><option>Not sure yet</option></select></div>
          </div>
          <div class="f"><label for="f-sqft">About how many square feet</label><input id="f-sqft" name="sqft" inputmode="numeric" maxlength="7" placeholder="For example, 3000" disabled></div>
        </div>
        <div class="f"><label for="f-photos">Photos of the space</label><p class="f-hint" id="f-photos-hint">Kitchen and bathrooms help most. Up to 6 photos.</p><input id="f-photos" name="photos" type="file" accept="image/jpeg,image/png,image/heic,image/heif,image/webp" multiple aria-describedby="f-photos-hint"></div>
        <fieldset class="seg"><legend>Best way to reach you</legend>
          <label><input type="radio" name="reach" value="call" checked> Call</label>
          <label><input type="radio" name="reach" value="text"> Text</label>
          <label><input type="radio" name="reach" value="email"> Email</label>
        </fieldset>
        <div class="f"><label for="f-notes">Anything we should know?</label><textarea id="f-notes" name="notes" rows="4" maxlength="2000"></textarea></div>
        <div class="hp" aria-hidden="true"><label for="f-website">Leave this empty</label><input id="f-website" name="website" tabindex="-1" autocomplete="off"></div>
        <button class="btn btn-gold btn-wide" type="submit">Send my estimate request</button>
        <p class="form-fine">Your details go only to Mitchie Cleaning, to answer this request. <a href="privacy.html">Privacy</a></p>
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
          <p>Book your next cleaning or pay a balance in a couple of taps. <a href="clients.html">How booking and paying works</a></p>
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

CLIENTS = page_hero("Clients", "Welcome <span class='hi'>back.</span>",
    "Book your next cleaning or settle a balance in a couple of taps. Same crew, same standard, same number if you'd rather call.",
    ticket=[("Book", "your next cleaning"), ("Pay", "a balance"), ("Questions", "call 24/7")]) + f"""
<main id="main">
  <section class="acts" aria-labelledby="acts-h">
    <div class="wrap">
      <h2 id="acts-h" class="visually-hidden">Book or pay</h2>
      <div class="act-grid">
        <article class="act">
          <div class="act-in">
            <p class="label dark">Book again</p>
            <h3>Book a cleaning</h3>
            <p>Pick a day and time for your next visit. Tell us if anything has changed since last time: a new pet, a room to skip, a gate code.</p>
            <a class="btn btn-navy" href="#book" data-link="book">Book a cleaning</a>
            <p class="act-alt">Rather book by phone? Call <a href="tel:{C['tel']}">{C['phone']}</a>, any hour.</p>
          </div>
        </article>
        <article class="act act-pay">
          <div class="act-in">
            <p class="label">Pay a balance</p>
            <h3>Pay what's left</h3>
            <p>Pay for a finished cleaning or an invoice. Checkout is run by the payment company, so your card details never touch this site.</p>
            <a class="btn btn-gold" href="#pay" data-link="pay">Pay a balance</a>
            <p class="act-alt">Paying cash? Hand it to your crew on the day.</p>
          </div>
        </article>
      </div>
    </div>
  </section>

  <section class="how" aria-labelledby="chow-h">
    <div class="wrap">
      <h2 id="chow-h" class="sec-h">How it works.</h2>
      {steps([("Tap Book a cleaning", "It opens Mitchie's booking page. Choose your cleaning, a day and a time."), ("Get your confirmation", "A text or email confirms the visit. Your crew arrives on the day you picked, with green products."), ("Pay after the work", "Tap Pay a balance, or pay your crew in cash. Your receipt comes by email.")])}
    </div>
  </section>

  <section class="faq" aria-labelledby="cfaq-h">
    <div class="wrap faq-grid">
      <h2 id="cfaq-h" class="sec-h">Questions.</h2>
      <div class="faq-list">
        <details><summary>How can I pay?</summary><p>Cash or PayPal. Tap Pay a balance for PayPal, or pay your crew in cash on the day.</p></details>
        <details><summary>Is paying online safe?</summary><p>Yes. Pay a balance opens the payment company's own secure checkout. Your card number goes to them, never to this site.</p></details>
        <details><summary>Can I change or move a cleaning?</summary><p>Call or text <a href="tel:{C['tel']}">{C['phone']}</a> and we'll find a new time. We're open 24/7.</p></details>
        <details><summary>Can I set up regular cleanings?</summary><p>Yes. Set a standing schedule, weekly or every other week. Clients get a discount for repeat scheduling.</p></details>
        <details><summary>I'm a business client. Where do invoices go?</summary><p>Pay a balance takes invoice payments too. For a standing commercial schedule, ask about recurring invoices.</p></details>
        <details><summary>Something wasn't right after my cleaning.</summary><p>Call <a href="tel:{C['tel']}">{C['phone']}</a> and tell us what you saw. Spotless the very first time is the standard, and we'll make it right.</p></details>
      </div>
    </div>
  </section>
  {cta_band("New space to clean?", "Moving, a new office, a gift for someone? Start a free estimate.")}
</main>"""

def legal_page(title_html, label, sub, ticket, sections, side_h, side_p, slug_note):
    body = "".join(f'<h2 id="{sid}">{h}</h2>' + "".join(f"<p>{p}</p>" if not p.startswith("<ul>") else p for p in ps) for sid, h, ps in sections)
    toc = "".join(f'<li><a href="#{sid}">{h}</a></li>' for sid, h, _ in sections)
    return page_hero(label, title_html, sub, ticket=ticket) + f"""
<main id="main">
  <section class="acc legal">
    <div class="wrap acc-grid">
      <div class="acc-copy">{body}</div>
      <aside class="side-card acc-side" aria-labelledby="{slug_note}-side-h">
        <h2 id="{slug_note}-side-h">On this page</h2>
        <ol class="legal-toc">{toc}</ol>
        <h2>{side_h}</h2>
        <p>{side_p}</p>
        <p class="acc-contact"><a href="mailto:{C['email']}?subject={label.replace(' ', '%20')}">{C['email']}</a><br><a href="tel:{C['tel']}">{C['phone']}</a><br>{C['address']}</p>
        <p class="fine">Last updated December 2026. Draft for Mitchie Cleaning LLC to confirm before launch.</p>
      </aside>
    </div>
  </section>
</main>"""

PRIVACY = legal_page("Your details, <span class='hi'>kept</span> close.", "Privacy",
    "What this site collects, why, where it goes and how to have it removed. Written plainly, because you're trusting us with your address.",
    [("Sells your data", "Never"), ("Cookies we set", "None"), ("Ask to delete", "Any time")],
    [
      ("p-collect", "What we collect", [
        "Only what you choose to send us. Nothing is collected just for visiting.",
        "<ul><li>The estimate form: your name, email, phone, the address to clean, bedrooms and bathrooms, pets, type of space, how often, how you'd like us to reach you, your notes and any photos you add.</li><li>Join our list: your first name, last name and email.</li><li>If you call, text or email us, what you share in that conversation.</li></ul>"]),
      ("p-use", "How we use it", [
        "To answer your request, give you a price, schedule your cleaning and get your crew to the right door. If you join our list, to send openings, seasonal deals and gift cleaning news by email.",
        "We don't sell your information, rent it or share it for anyone else's advertising."]),
      ("p-where", "Where it goes", [
        "Estimate requests and list sign-ups are saved in a private Google Sheet that only Mitchie Cleaning can open, and estimate requests are also emailed to us. Photos you add are saved to our Google Drive.",
        "The site itself is hosted by Cloudflare, which keeps standard visit records, like the date and the page asked for, to run and protect the site."]),
      ("p-others", "Other companies you may meet here", [
        "Some parts of the site are run by other companies, and their own privacy policies apply when you use them:",
        "<ul><li>TikTok, only when you tap play on a video.</li><li>Instagram, Facebook and Google Maps, when you follow a link to them.</li><li>Our booking and payment pages, when you tap Book a cleaning or Pay a balance. Card details go to the payment company and never touch this site.</li><li>Google Fonts, which supplies the typefaces when a page loads.</li></ul>"]),
      ("p-cookies", "Cookies", [
        "This site doesn't set cookies or track you from page to page. TikTok's player and our booking and payment pages may set their own once you choose to use them."]),
      ("p-email", "Emails and texts", [
        "If you join our list, you can leave any time. Reply to any email and ask, or contact us below. If you ask us to text you about your request, we text about that request only."]),
      ("p-keep", "How long we keep it", [
        "Estimate requests are kept while we're working with you and for our business records after that. List sign-ups are kept until you leave the list. Ask us any time to see, correct or delete what we have, and we'll do it."]),
      ("p-kids", "Children", [
        "This site is meant for adults booking cleaning. We don't knowingly collect information from children under 13."]),
      ("p-change", "Changes", [
        "If this policy changes, the new version goes on this page with a new date."]),
    ],
    "Questions or a request?", "Ask to see, correct or delete your information, or leave our list.", "priv")

TERMS = legal_page("Plain terms, <span class='hi'>up front.</span>", "Terms",
    "The ground rules for using this website. Your cleaning itself is agreed with you directly, before any work starts.",
    [("Prices shown", "Starting prices"), ("Final price", "Before work starts"), ("Governing law", "Pennsylvania")],
    [
      ("t-site", "Using this site", [
        "This site is run by Mitchie Cleaning LLC, 34 Darby Road, Paoli, PA 19301. By using it, you agree to these terms. If you don't agree, please don't use the site."]),
      ("t-prices", "Prices and estimates", [
        "Package prices on this site are starting prices for a typical home. Your final price depends on the size and condition of the space, and we set it with you, by photos or a walk-through, before any work begins. A free estimate doesn't commit you to anything."]),
      ("t-booking", "Booking and payments", [
        "Book a cleaning and Pay a balance open booking and payment pages run by other companies. Their terms and fees apply there. The details of each cleaning, like the date, what's included and how you'll pay, are agreed between you and Mitchie Cleaning."]),
      ("t-requests", "Requests and messages", [
        "Please send true and current details, and only photos you have the right to share. Sending a request or joining our list doesn't create an account or a contract."]),
      ("t-content", "Our words, photos and logo", [
        "The Mitchie Cleaning name and logo, and the words, photos and videos on this site, belong to Mitchie Cleaning LLC or are used with permission. Please don't copy them for your own business. Reviews are quoted from Google and Thumbtack."]),
      ("t-links", "Links to other sites", [
        "We link to TikTok, Instagram, Facebook, Google and our booking and payment pages. We don't control those sites and aren't responsible for them."]),
      ("t-asis", "The site as it is", [
        "We work to keep this site accurate and running, but we can't promise it will always be available or free of mistakes. To the extent the law allows, Mitchie Cleaning isn't liable for losses that come from using the website itself. This doesn't change any rights you have under the law."]),
      ("t-law", "Governing law", [
        "These terms are governed by the laws of Pennsylvania."]),
      ("t-change", "Changes", [
        "We may update these terms. The new version goes on this page with a new date."]),
    ],
    "Questions about these terms?", "Ask us anything here before you book.", "terms")

# ---------- Behind the scenes: per-page settings for bts.js (site-wide ones live in sc-site.js) ----------
SAME_NEW = {
    "index.html": ["The page opens fogged over, and your gold squeegee wipes it clear to show you at work", "Six of your services named right under the headline, from residential deep cleaning to commercial kitchens, each one a link to where it's explained. Those are the words people type into Google", "Four doors cut at the angles of the towers in your logo: My home, My business, A free estimate and I'm already a client. Side by side they line up into your mark", "Your Google 4.9 and ten more of your Google reviews to scroll through, swipe or step with the arrows, ending on a link to all 191", "The Mitchie Standard: your Gold deep clean written up as a work order, checked off and sealed", "Give someone a deep clean, from your own gift video", "Your three most-watched TikToks, playable here"],
    "homes.html": ["Each package as a ticket, with a Request button that fills in the estimate form", "A comparison chart of all four packages, line by line. On a phone, pick any two to compare side by side", "On a phone, a price row up top and shorter cards, with what's included one tap away", "A jump bar to packages, add-ons, how it works, before and after and questions", "How it works in three steps", "Answers to the questions people ask before booking", "Your discount for repeat scheduling, worded the same as on the Businesses page and placed under the packages"],
    "business.html": ["Services grouped by kind of space", "Your commercial kitchen video, 25.8K likes, with two building clients' reviews", "The walk-through process in three steps, and your discount for commercial clients who schedule repeat cleanings", "Book a free walk-through, which opens the form set to business"],
    "work.html": ["A page laid out like your Instagram profile: stats, bio, highlights and a grid of posts and TikToks", "Videos play right on the site", "Three before and after sliders with your gold squeegee blade"],
    "about.html": ["Your story in your own words: when you book with us, we treat you as our family", "Crew photos from your Google listing", "Open 24/7 with your service area", "A consulting request form of its own, with questions made for someone starting a cleaning business"],
    "estimate.html": ["The form changes its questions for homes or businesses", "Arrives already filled in from whichever package or button sent you", "Every field checked on the page and again in your Inbox, with a plain note on what to fix", "Bedrooms, bathrooms, type of space and how often chosen from lists, so every request is complete and comparable", "Photos with the request, up to 6, shrunk on the phone so they send fast", "What happens next, in three steps", "A link for returning clients to book or pay"],
}
SHEET_TABS = "Site Manager sheet"
OLD_HOME = {"t": "MITCHIE CLEANING LLC", "d": "Please allow Mitchie Cleaning company to take care all of your cleaning needs for you. We pride ourselves in customer satisfaction, and we are happy and honored to clean your home or business.", "img": "https://www.mitchiecleaning.com/uploads/1/2/6/5/126545934/published/114fa825-6ab0-4c68-8e52-b4240a27e0b9.jpg", "url": "/"}
OLD_PRODUCT = {"t": "Residential Cleaning Packages CALL OR EMAIL TO BOOK", "d": "Maintenance Package - After Deep Cleaning to maintain your home - Price starting at $399 Common areas and HallwaysBedroomsBathroomsDustingVaccumingMoppingBaseboards", "img": "https://www.mitchiecleaning.com/uploads/1/2/6/5/126545934/s877867082314929802_p3_i1_w450.jpeg", "url": "/store/p3/Residential_Cleaning_Packages"}
OLD_ABOUT = {"t": "About - MITCHIE CLEANING LLC", "d": "Mitchie Cleaning LLC is a proud family-owned company established in honor of Shaheed Henderson (July 10, 1990 – October 6, 2015). Built on integrity, care, and excellence.", "img": "https://www.mitchiecleaning.com/uploads/1/2/6/5/126545934/line_8.png", "url": "/about.html"}
OLD_CONTACT = {"t": "Contact", "d": "SERVICING PHILADELPHIA AND SURROUNDING AREAS, Delaware, New Jersey, Maryland, Virginia, Washington DC. 1-800-613-7738", "img": "https://www.mitchiecleaning.com/uploads/1/2/6/5/126545934/line_9.png", "url": "/contact.html"}
NO_DESC = "There's no search description on this page today, so Google fills that line with text it picks from the page. The Today line shown is what Facebook and iMessage read."

def G(label, today, new):
    return [label, today, new]
H1 = lambda t="0": G("Main headings", {"t": t, "c": "bad", "s": "Headings start at level 2"}, {"t": "{live:h1}", "c": "good"})
TEL = lambda: G("Phone numbers you can tap", {"t": "0", "c": "bad", "s": "Number shown as plain text"}, {"t": "{live:tel}", "c": "good"})
DESC = lambda: G("Search description", {"t": "None", "c": "bad", "s": "Google picks its own text"}, {"t": "{live:desc}", "c": "good"})
IMG = lambda n, s: G("Photos missing a description", {"t": n, "c": "bad", "s": s}, {"t": "{live:noalt}", "s": "{live:imgs} images on this page", "c": "good"})

UPD = lambda tabs, after="The next person who opens the page sees the change. Nothing to publish.": f"At launch: open your Site Manager sheet and change the {tabs}. {after}"

SC_PAGE = {
  "index.html": {
    "name": "Home", "path": "/",
    "glance": [H1(), IMG("116", "110 in the slideshow are blank, 5 read as Picture"), TEL(), DESC(),
      G("First thing a visitor sees", {"t": "Call today headline", "s": "Then your logo and a 110-photo slideshow"}, {"t": "The wipe, then four doors", "s": "Home, business, estimate, client", "c": "good"}),
      G("Google rating on the page", {"t": "Not mentioned", "c": "bad"}, {"t": "4.9 from 191", "c": "good"})],
    "same": ["Your Join Our List sign-up: first name, last name and email, now a short form above the footer on every page instead of a pop-up", "Your logo, its gold and blue, and Perfect Clean Up Solution", "Your words: We are honest. We are reliable. Open 24/7", "Spotless the very first time, from your own posts", "Your phone number, email and Paoli address"],
    "added": SAME_NEW["index.html"],
    "how": "List sign-ups from the footer land in a List tab in your Mitchie Inbox sheet, one row per person with no duplicates, ready to export to Square, Mailchimp or whatever you send offers from. The reviews are copied word for word from your public Google reviews. At launch they live in the Reviews tab of your Site Manager, so you can add a new favorite yourself. The headline and doors are written into the page. Your packages, contact details and posts are read from your Site Manager sheet when the page opens, so a price change shows here and on Homes at once. The photo is yours, graded to match the rest of the site.",
    "update": UPD("Contact tab for your phone, email and hours, or the Posts tab for the videos"),
    "review": ["Which Google reviews you want on the page. The ten here are pulled word for word from Google on December 13, 2026, shortened where marked and named by first name and last initial", "Which phone number is right: 800-613-7738 or 800-963-0225", "Are you happy to lead with Black-owned, woman-owned, family-run", "Is $399 the right starting price to show for a deep clean"],
    "fixed": ["No main heading on the page", "116 photos with no description", "Your number appears 3 times and can't be tapped once", "No search description", "Proudly powered by Weebly in the footer"],
    "share": {"old": OLD_HOME, "note": NO_DESC}
  },
  "homes.html": {
    "name": "Home cleaning", "path": "/homes",
    "glance": [H1(), IMG("1", "Your logo, with no description"), TEL(), DESC(),
      G("Packages a visitor can request", {"t": "0 of 4", "c": "bad", "s": "Add to Cart on an item marked unavailable"}, {"t": "4 of 4", "s": "Each opens the estimate form, package picked", "c": "good"}),
      G("Packages in the menu", {"t": "3 of 4", "c": "warn", "s": "Maintenance is missing"}, {"t": "4 of 4", "c": "good"})],
    "same": ["All four packages, their starting prices and everything each includes", "Both add-ons: a full sink of dishes $40 and pets $49", "Every home service from your site and listings"],
    "added": SAME_NEW["homes.html"],
    "how": "Each package card is read from the Packages tab when the page opens: name, starting price, what's included and which one carries the Preferred flag. Add-ons come from their own tab. If the sheet can't be reached, the page shows the last prices built into it, so it never goes blank.",
    "update": UPD("Packages tab for a price or what's included, or the Add-ons tab"),
    "review": ["Final starting prices for all four packages", "How much the discount for repeat scheduling is, for homes and businesses, or keep the amount off the site", "Does Maintenance still need a deep clean first, as your current page says"],
    "fixed": ["Packages live under a page called Product, at a store address", "Add to Cart for an item marked unavailable", "Maintenance is missing from the package menu", "Each package says it suits a small, medium or large business. Here, homes get packages and businesses get a walk-through", "Vacuuming is spelled Vaccuming"],
    "share": {"old": OLD_PRODUCT, "note": "Today this page shares a run-on list of rooms as its description, with no spaces between the words."}
  },
  "business.html": {
    "name": "Business cleaning", "path": "/business",
    "glance": [H1(), TEL(), DESC(),
      G("Business services", {"t": "24 in one list", "c": "warn", "s": "Homes and businesses mixed, all caps"}, {"t": "5 groups", "s": "By kind of space", "c": "good"}),
      G("A way to ask for a walk-through", {"t": "Call or the contact form", "s": "The form asks about bedrooms"}, {"t": "Form set to business", "s": "Asks type of space and how often", "c": "good"})],
    "same": ["Every business service from your What We Do list", "Who you work with, ending with YOU, the way you write it", "Reviews from office and building clients on Thumbtack"],
    "added": SAME_NEW["business.html"],
    "how": "The service groups are read from the Services tab, so a new kind of space shows up here as one new row. Book a free walk-through opens the estimate form already set to business.",
    "update": UPD("Services tab. Uncheck a row to hide it without deleting it"),
    "review": ["The full wording of the two Thumbtack office reviews", "Any building clients happy to be named"],
    "fixed": ["24 services in one all-caps list, homes and businesses mixed together", "The contact form asks a building manager how many bedrooms they have"],
    "share": {"old": OLD_HOME, "note": "Your business services live on your home page today, so this preview uses the home page's details."}
  },
  "work.html": {
    "name": "The work", "path": "/work",
    "glance": [IMG("110", "The home page slideshow, all blank"),
      G("Way to tell before from after", {"t": "None", "c": "bad", "s": "110 photos in one slideshow"}, {"t": "3 sliders", "s": "Labeled, move with arrow keys", "c": "good"}),
      G("Your TikTok and Instagram", {"t": "One small icon", "s": "TikTok not linked"}, {"t": "Profile, highlights and 6 posts", "s": "Videos play right here", "c": "good"}), DESC()],
    "same": ["Your Instagram handle, posts and follower count", "Your TikToks, played in TikTok's own player", "Before and afters from your gallery"],
    "added": SAME_NEW["work.html"],
    "how": "Posts and highlights are read from the Posts tab. At launch, Instagram's free feed can fill the grid with your newest posts on its own. The before and after pairs are photos I prepare, so both halves line up.",
    "update": UPD("Posts tab: paste an Instagram or TikTok link and a photo to add a post"),
    "review": ["Which posts you'd most like up top", "Any before and after pairs you'd like added"],
    "fixed": ["110 photos in one slideshow with no descriptions", "No way to tell a before from an after", "TikTok, where 75K people follow you, isn't linked anywhere on the site"],
    "share": {"old": OLD_HOME, "note": "Your photos live in the home page slideshow today, so this preview uses the home page's details."}
  },
  "about.html": {
    "name": "About", "path": "/about",
    "glance": [H1(), IMG("1", "Reads as Picture"), TEL(), DESC(),
      G("Phone number on the page", {"t": "800-963-0225", "c": "bad", "s": "Different from every other page"}, {"t": "800-613-7738", "s": "Same everywhere, pending your answer", "c": "good"}),
      G("Picture when the link is shared", {"t": "A divider line", "c": "bad", "s": "line_8.png"}, {"t": "Your share card", "c": "good"})],
    "same": ["Your mission: comfort, safety and confidence for every client", "The memorial to Shaheed Henderson, in your About page's words", "Integrity, care and excellence", "Your 1:1 consulting offer from your Instagram bio"],
    "added": SAME_NEW["about.html"],
    "how": "This page is written into the site, since your story rarely changes. Your service area list underneath is read from the Service area tab. Consulting has a form of its own here, with questions made for someone starting out: where they are, and what they'd like help with. Requests land in a Consulting tab in your Mitchie Inbox and in your email, so they never mix with cleaning estimates.",
    "update": "Your story changes rarely, so send me new wording and I'll update it. Your service area updates from the Service area tab in your Site Manager sheet.",
    "review": ["How you'd like the memorial for Shaheed Henderson worded", "Whether the headline Black-owned, woman-owned, family-run is how you'd say it", "Anything about how Mitchie started that you'd like told", "How long a consulting session runs and what it costs, so the page can say so up front"],
    "fixed": ["Your consulting offer lives only in your Instagram bio, with no way to ask about it on your site", "A second phone number, 800-963-0225, appears only here", "Paoli is spelled Paolo", "The page shares a thin divider line as its picture when the link is texted or posted"],
    "share": {"old": OLD_ABOUT, "note": NO_DESC}
  },
  "estimate.html": {
    "name": "Free estimate", "path": "/estimate",
    "glance": [H1(), TEL(),
      G("Required fields marked in words", {"t": "No", "c": "bad", "s": "An asterisk only"}, {"t": "Yes", "c": "good"}),
      G("Photos with a request", {"t": "No", "c": "warn"}, {"t": "Up to 6", "c": "good"}),
      G("Checks before a request reaches you", {"t": "Filled in or not", "c": "warn", "s": "Bedrooms and pets as free text"}, {"t": "Every field, twice", "s": "On the page and again in your Inbox", "c": "good"}),
      G("Pop-up over the form", {"t": "Join Our List", "c": "bad", "s": "Covers the page first"}, {"t": "None", "s": "The sign-up sits above the footer", "c": "good"}), DESC()],
    "same": ["Your contact form questions: name, email, phone, address, bedrooms and bathrooms, pets", "Your 24 hour response time", "Phone, email and Open 24/7"],
    "added": SAME_NEW["estimate.html"],
    "how": "Nothing incomplete or wrong gets to you. The form checks every field as people go and again when they send: a real email, with typo catches like gmial.com; a 10-digit phone; a street with a house number; a ZIP inside PA, NJ, DE, MD, DC or VA; bedrooms and bathrooms from a list, or type of space and how often for a business; pets answered; photos that are photos. Your Inbox script runs the same checks again, so nothing gets in another way. Bots are stopped by a hidden field and a 4-second minimum, and a double tap files once. Every request that passes lands in the Mitchie Inbox, a private Google Sheet only you can open, and in your email at the same moment. Each request is one row, newest on top, with a Status column you can mark. Photos are saved to a folder in your Google Drive.",
    "update": "Nothing to update here day to day. Requests arrive in your Mitchie Inbox sheet and your email. Mark each row Called, Booked or Not a fit to keep track.",
    "review": ["Who should get the email for each request", "Anything you always ask on a first call that the form should ask too"],
    "fixed": ["A Join Our List pop-up covers the form. The sign-up stays, as a short form above the footer", "Required fields marked with an asterisk only", "Comment is required, so a quick request can't go through without one", "The page shares a thin divider line as its picture"],
    "share": {"old": OLD_CONTACT, "note": NO_DESC}
  },
  "clients.html": {
    "name": "Clients: book or pay", "path": "/clients",
    "glance": [G("A page for returning clients", {"t": "None", "c": "bad", "s": "Call or email to rebook"}, {"t": "This page", "c": "good"}),
      G("Book again", {"t": "Call or email", "s": "Your product page says CALL OR EMAIL TO BOOK"}, {"t": "One button", "s": "Opens your booking page", "c": "good"}),
      G("Pay a balance", {"t": "No way online", "c": "warn"}, {"t": "One button", "s": "Opens your payment page", "c": "good"}), TEL()],
    "sameLabel": "Same as how you work today",
    "same": ["Cash or PayPal, as your Thumbtack profile lists", "Your number for changes, any hour", "Your discount for repeat scheduling"],
    "added": ["A page for your regulars, behind the I'm already a client door on every page", "Book a cleaning and Pay a balance, each one tap", "How it works in three steps, for clients who haven't booked online before", "Answers about paying safely, moving a cleaning, standing schedules and invoices"],
    "how": "Both buttons read their address from the Links tab. Book a cleaning opens your booking page and Pay a balance opens your payment page, on whatever tools you use. Until a link is set, the button shows a short note instead, which only you'll ever see.",
    "update": UPD("Links tab: paste your booking link and your payment link once", "Every Book and Pay button on the site uses them from then on."),
    "review": ["How you'd like clients to book: a booking page, a text, or a call", "Where you take card payments: PayPal, Square or another tool", "Whether you take a deposit, so the page can say so up front", "Your policy for moving or canceling a cleaning, if you have one"],
    "fixed": ["Returning clients have no page of their own today. Booking means calling or emailing, and there's no way to pay online"],
    "share": {"note": "New page, so there's no Today preview."}
  },
  "privacy.html": {
    "name": "Privacy", "path": "/privacy",
    "glance": [G("Privacy policy", {"t": "None", "c": "bad", "s": "Though the site collects addresses and photos"}, {"t": "This page", "c": "good"}), G("Pop-up consent wording", {"t": "Texts from Square and partners", "c": "warn", "s": "On the Join Our List pop-up"}, {"t": "Email from Mitchie only", "c": "good"}), H1(), TEL()],
    "same": ["Your contact details", "Your email list, now with a clear way to leave"],
    "added": ["A plain-language privacy policy, linked from every footer, the estimate form and the list sign-up", "What's collected, where it goes, who else is involved, cookies, emails and texts, how long it's kept, and how to have it removed", "Written only around what this build actually does"],
    "how": "This page is written into the site. It matches how the build handles information: requests and sign-ups go to your private Inbox sheet, the site sets no cookies, and TikTok only loads when someone taps play.",
    "update": "If you add a new tool, like a booking app or analytics, send me a note and I'll update this page so it stays true.",
    "review": ["How long you'd like to keep estimate requests", "Whether you text clients beyond their own request", "Many small businesses launch with a plain-words policy like this and no lawyer. If you start text marketing or collecting more, that's when an hour with one is worth it"],
    "fixed": ["No privacy policy, while the contact form asks for a home address and the pop-up asks people to agree to texts from Square and its partners"],
    "share": {"note": "New page, so there's no Today preview."}
  },
  "terms.html": {
    "name": "Terms", "path": "/terms",
    "glance": [G("Website terms", {"t": "None", "c": "bad"}, {"t": "This page", "c": "good"}), G("Prices explained as starting prices", {"t": "Price range shown as $499.00 - $1,999.00", "c": "warn", "s": "Next to Add to Cart"}, {"t": "Yes, with how the final price is set", "c": "good"}), H1(), TEL()],
    "same": ["Your address and contact details", "Starting prices and a final price set before work, as your packages say today"],
    "added": ["Plain-language website terms, linked from every footer", "Prices and estimates, booking and payment pages, your words and photos, links, and Pennsylvania law"],
    "how": "This page is written into the site. It covers the website only. The terms of each cleaning stay between you and your client, agreed before work starts.",
    "update": "Send me any change and I'll update it. If you'd like service terms on the site too, like cancellations or damage, send yours and I'll add them in the same plain style.",
    "review": ["Do you have service terms you give clients today, like cancellations, deposits or damage", "Clear, agreed-to service terms do the real work in a dispute, more than legal wording"],
    "fixed": ["No terms on the site today"],
    "share": {"note": "New page, so there's no Today preview."}
  },
  "accessibility.html": {
    "name": "Accessibility", "path": "/accessibility",
    "glance": [G("Accessibility statement", {"t": "None", "c": "bad"}, {"t": "This page", "c": "good"}), H1(), TEL()],
    "sameLabel": "Same as the live site",
    "same": ["Your phone, email and address"],
    "added": ["A plain-language accessibility statement, linked from every footer", "A way to report a problem, by email or phone"],
    "how": "This page is written into the site. It names only what's true of this build, and I re-check it whenever the site changes.",
    "update": "Send me any change in your contact details and I'll update this page. The Last reviewed date moves with each check.",
    "review": ["Read the statement and tell me if anything should be worded your way before launch"],
    "fixed": ["No accessibility statement and no way to report a problem"],
    "share": {"note": "New page, so there's no Today preview."}
  },
}

# Writing notes for the pages with the most words (copy measured from each page's own text at build time)
COPY_TIPS = {
  "homes.html": ["Each package card says who it's for in one line. Keep that line under 12 words so the price and the button stay on one phone screen.", "Your add-ons read as a menu with prices. If you add more, keep each to a few words and a price.", "The questions section answers what people ask before booking. Add any question your callers ask every week, in their words."],
  "business.html": ["The service groups use the words a building manager would search: porter services, unit turnovers, stripping and waxing. Keep those terms exactly.", "Each of the three steps is one sentence. If a step needs more, it's two steps."],
  "about.html": ["Your story opens with the goal Nasaa set in 2019. One more line on how Mitchie started, in your own words, would make it yours alone.", "Keep each paragraph to two or three sentences. A phone screen shows about six lines at a time."],
}


PAGES = {
    "index.html": ("Home", "Family-owned home and business cleaning. Spotless the very first time. Open 24/7, rated 4.9 on Google. Serving PA, NJ, DE, MD, DC and VA.", HOME),
    "homes.html": ("Home cleaning", "Four home cleaning packages from $399, with add-ons, how it works and answers to common questions.", HOMES),
    "business.html": ("Business cleaning", "Office, medical, kitchen, turnover and post construction cleaning, quoted after a free walk-through. Day or night.", BUSINESS),
    "work.html": ("The work", "Mitchie Cleaning on Instagram and TikTok, plus before and afters from real jobs.", WORK),
    "about.html": ("About", "Nasaa Henderson's family-run cleaning company, established in 2019 in honor of Shaheed Henderson.", ABOUT),
    "estimate.html": ("Free estimate", "Request a free cleaning estimate for your home or business. An answer within 24 hours.", ESTIMATE),
    "clients.html": ("Clients", "Book your next Mitchie cleaning or pay a balance in a couple of taps. Cash or PayPal. Questions? Call 24/7.", CLIENTS),
    "privacy.html": ("Privacy", "What the Mitchie Cleaning site collects, why, where it goes and how to have it removed. We never sell your information.", PRIVACY),
    "terms.html": ("Terms", "The terms for using the Mitchie Cleaning website: starting prices, booking and payment pages, our photos and logo, and Pennsylvania law.", TERMS),
    "accessibility.html": ("Accessibility", "How the Mitchie Cleaning site is built to work for everyone, and who to contact if something doesn't.", ACCESS),
}

HALO_BACK = '<svg class="halo halo-b" viewBox="0 0 636 350" preserveAspectRatio="none" aria-hidden="true" focusable="false"><path d="M60 214 A258 120 0 0 1 576 214" fill="none" stroke="#F5B800" stroke-width="9" stroke-linecap="round" vector-effect="non-scaling-stroke"/></svg>'
HALO_FRONT = '<svg class="halo halo-f" viewBox="0 0 636 350" preserveAspectRatio="none" aria-hidden="true" focusable="false"><path d="M3 214 A315 128 0 0 0 633 214 L604 214 A286 86 0 0 1 32 214Z" fill="#0A84E0"/></svg>'
def halo(html_text):
    """Ring a headline's key word the way the ring in her logo wraps the towers."""
    return re.sub(r"<span class=[\"']hi[\"']>(.*?)</span>", lambda m: f'<span class="hi">{HALO_BACK}{m.group(1)}{HALO_FRONT}</span>', html_text)

def copy_stats(body_html):
    """Reading numbers measured from the page's own text, for the Make it easier to read notes."""
    t = re.sub(r"<(script|style|svg)[\s\S]*?</\1>", " ", body_html)
    paras = [html.unescape(re.sub(r"<[^>]+>", " ", m)).split() for m in re.findall(r"<(?:p|li|summary|dd)[^>]*>([\s\S]*?)</(?:p|li|summary|dd)>", t)]
    text = html.unescape(re.sub(r"<[^>]+>", " ", t))
    words = re.findall(r"[A-Za-z][A-Za-z'-]*", text)
    blocks = [" ".join(p) for p in paras] + [html.unescape(re.sub(r"<[^>]+>", " ", m)) for m in re.findall(r"<(?:h[1-4]|figcaption|blockquote)[^>]*>([\s\S]*?)</(?:h[1-4]|figcaption|blockquote)>", t)]
    sents = [x for b in blocks for x in re.split(r"(?<=[.!?])\s+", " ".join(b.split())) if re.search(r"[A-Za-z]", x)]
    syl = lambda w: max(1, len(re.findall(r"[aeiouy]+", w.lower().rstrip("e"))))
    n, ns = max(1, len(words)), max(1, len(sents))
    grade = 0.39 * n / ns + 11.8 * sum(syl(w) for w in words) / n - 15.59
    long_s = sum(1 for x in sents if len(x.split()) > 30)
    longest_p = max((len(p) for p in paras), default=0)
    return [["Reading time", f"About {max(1, round(n / 230))} min", "good"],
            ["Reading level", f"Grade {max(1, round(grade))}", "good" if grade <= 8 else "warn"],
            ["Average sentence", f"{round(n / ns)} words", "good" if n / ns <= 20 else "warn"],
            ["Sentences over 30 words", str(long_s), "good" if long_s == 0 else "warn"],
            ["Longest paragraph", f"{longest_p} words", "good" if longest_p <= 60 else "warn"]]

for fname, (title, desc, body) in PAGES.items():
    slug = fname[:-5]
    if fname in COPY_TIPS:
        SC_PAGE[fname]["copy"] = {"rows": copy_stats(body), "tips": COPY_TIPS[fname]}
    out = head(title, desc, slug) + f'\n<body class="page-{slug}">\n' + MARK_DEFS + header(fname) + halo(body) + footer(fname)
    (ROOT / fname).write_text(out)
    print("wrote", fname)

(ROOT / "data/fallback.js").write_text("window.MC_DATA=" + json.dumps(D, separators=(",", ":")) + ";\n")
