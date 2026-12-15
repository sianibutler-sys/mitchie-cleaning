"""Confirmation emails for Resend.

Writes emails/<name>.html: send-ready HTML with {{placeholders}} the Inbox script fills in before it calls Resend.
Writes assets/emails/<name>.jpg: a phone-inbox screenshot of each email with sample details, for Behind the scenes.
Run after build.py:  python3 scripts/emails.py
"""
import asyncio, html, os, re
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://mitchie-cleaning.pages.dev"   # becomes https://mitchiecleaning.com at launch
LOGO = SITE + "/assets/emails/logo.png"
NAVY, GOLD, GOLD3, INK, MUTE, PAPER, LINE = "#0E1B33", "#F5B800", "#9A6A00", "#1A2233", "#4B5568", "#F4F1EA", "#E4DED2"
SANS = "Arial, Helvetica, sans-serif"
MONO = "'Courier New', Courier, monospace"
PHONE = "1-800-613-7738"
EMAIL = "service@mitchiecleaning.com"

def ticket(title, rows):
    """The work-order box: a dashed ticket with a mono header, the same look as the site."""
    trs = "".join(
        f'<tr><td style="padding:9px 0;border-bottom:1px dotted #C9C2B4;font:13px/1.4 {MONO};color:{MUTE};width:30%;vertical-align:top">{k}</td>'
        f'<td style="padding:9px 0;border-bottom:1px dotted #C9C2B4;font:bold 14px/1.4 {SANS};color:{INK};text-align:right">{v}</td></tr>'
        for k, v in rows)
    return f'''<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#fff;border:1px solid {LINE};border-top:4px solid {GOLD}">
<tr><td style="padding:16px 20px 6px;font:bold 12px/1 {MONO};letter-spacing:2px;text-transform:uppercase;color:{NAVY};border-bottom:2px dashed {NAVY}">{title}</td></tr>
<tr><td style="padding:6px 20px 14px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0">{trs}</table></td></tr></table>'''

def steps(items):
    lis = "".join(
        f'<tr><td style="width:34px;vertical-align:top;padding:0 0 12px"><div style="width:24px;height:24px;background:{GOLD};color:{NAVY};font:bold 13px/24px {SANS};text-align:center">{i}</div></td>'
        f'<td style="padding:2px 0 12px;font:15px/1.5 {SANS};color:{INK}">{t}</td></tr>'
        for i, t in enumerate(items, 1))
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{lis}</table>'

def button(label, href):
    return f'''<table role="presentation" cellpadding="0" cellspacing="0"><tr><td style="background:{NAVY}"><a href="{href}" style="display:inline-block;padding:14px 22px;font:bold 13px/1 {SANS};letter-spacing:2px;text-transform:uppercase;color:#fff;text-decoration:none">{label}</a></td></tr></table>'''

def shell(preheader, body, why, help=True):
    help_line = f'Questions? Call or text <a href="tel:+18006137738" style="color:{NAVY};font-weight:bold">{PHONE}</a>, any hour, or reply to this email.<br>' if help else ''
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><title>Mitchie Cleaning</title></head>
<body style="margin:0;padding:0;background:{PAPER}">
<div style="display:none;max-height:0;overflow:hidden;color:{PAPER}">{preheader}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{PAPER}"><tr><td align="center" style="padding:24px 12px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:560px">
<tr><td style="background:{NAVY};padding:18px 24px;border-bottom:4px solid {GOLD}">
<table role="presentation" cellpadding="0" cellspacing="0"><tr><td style="padding-right:12px"><img src="{LOGO}" width="48" height="35" alt="Mitchie Cleaning" style="display:block;border:0"></td>
<td style="font:bold 18px/1.1 {SANS};color:#fff">Mitchie Cleaning<br><span style="font:bold 10px/1.6 {SANS};letter-spacing:2px;color:{GOLD}">OPEN 24/7 · PAOLI, PA</span></td></tr></table></td></tr>
<tr><td style="background:{PAPER};padding:28px 24px 8px">{body}</td></tr>
<tr><td style="padding:22px 24px 10px;border-top:1px solid {LINE};font:13px/1.6 {SANS};color:{MUTE}">
{help_line}Mitchie Cleaning LLC · 34 Darby Rd, 1st floor, Paoli, PA 19301<br>{why}</td></tr>
</table></td></tr></table></body></html>'''

def h1(t): return f'<h1 style="margin:0 0 12px;font:bold 26px/1.15 {SANS};color:{NAVY}">{t}</h1>'
def p(t, mb=18): return f'<p style="margin:0 0 {mb}px;font:16px/1.55 {SANS};color:{INK}">{t}</p>'
def label(t): return f'<p style="margin:26px 0 12px;font:bold 12px/1 {MONO};letter-spacing:2px;text-transform:uppercase;color:{GOLD3}">{t}</p>'

EMAILS = {
  "estimate": dict(
    subject="We got your estimate request",
    preheader="Nasaa reads every request herself. You hear back within 24 hours.",
    body=h1("Got it, {{first_name}}.")
      + p("Thank you for asking us about your {{space_word}}. Nasaa reads every request herself, and you'll hear back within 24 hours by {{reach}}.")
      + ticket("Your request · {{ref}}", [("For", "{{kind_line}}"), ("Where", "{{city}}, {{state}} {{zip}}"), ("Size", "{{size_line}}"), ("Pets", "{{pets}}"), ("Photos", "{{photos}}")])
      + label("What happens next")
      + steps(["Nasaa reviews your request and photos.", "You get your price, or a time for a free walk-through.", "You pick a date. Your price is set before any work begins, and nothing is booked until you say yes."])
      + p("Something to add, like a few more photos? Reply to this email and Nasaa will see it.", 4),
    why="You're getting this because you asked for an estimate at mitchiecleaning.com. It's a one-time reply, not a mailing list.",
    sample={"first_name": "Jordan", "space_word": "home", "reach": "text", "ref": "Dec 14", "kind_line": "Home · Gold deep clean", "city": "Paoli", "state": "PA", "zip": "19301", "size_line": "3 bedrooms, 2 bathrooms", "pets": "One dog", "photos": "4 attached"},
    to="jordan@example.com"),
  "consult": dict(
    subject="Your consulting request is in",
    preheader="Nasaa will reply within 24 hours with times and details.",
    body=h1("Thank you, {{first_name}}.")
      + p("Your request for 1:1 consulting is with Nasaa. She'll reply within 24 hours with times that work and the details, so you can decide before anything is booked.")
      + ticket("Consulting request", [("Where you are", "{{stage}}"), ("Help with", "{{topic}}"), ("Meeting", "Over Zoom")])
      + label("Before you meet")
      + steps(["Write down the one question you most want answered.", "Have your prices or a sample quote handy, if you have them.", "Pick a quiet spot for Zoom. A phone works fine."])
      + p("Want to add anything? Reply here and Nasaa will see it.", 4),
    why="You're getting this because you asked about consulting at mitchiecleaning.com. It's a one-time reply, not a mailing list.",
    sample={"first_name": "Tasha", "stage": "Starting out", "topic": "Pricing and first clients"},
    to="tasha@example.com"),
  "list": dict(
    subject="You're on the Mitchie list",
    preheader="Openings, seasonal deals and gift cleanings, now and then.",
    body=h1("Welcome, {{first_name}}.")
      + p("You're on the list. We'll write now and then, when there's something worth knowing: open dates, seasonal deals and gift cleanings.")
      + ticket("What you'll get", [("Openings", "When the calendar frees up"), ("Deals", "Seasonal, a few a year"), ("Gifts", "Cleanings to give as gifts")])
      + label("Book in the meantime")
      + p("Ready for a cleaning now? See the packages and prices, or ask for a free estimate.", 16)
      + button("See packages", SITE + "/homes.html"),
    why='You joined at mitchiecleaning.com. <a href="{{unsubscribe}}" style="color:#4B5568">Leave the list</a> any time, in one tap.',
    sample={"first_name": "Renee", "unsubscribe": "#"},
    to="renee@example.com"),
  "alert": dict(
    subject="New estimate: {{first_name}} {{last_name}}, {{city}} {{state}}",
    preheader="{{kind_line}} · {{size_line}} · wants a {{reach}}",
    body=h1("New request from {{first_name}}.")
      + p("It's in your Mitchie Inbox too, at the top, marked New. Reply to this email to answer {{first_name}} directly.")
      + ticket("Estimate · {{ref}}", [("Name", "{{first_name}} {{last_name}}"), ("Reach by", "{{reach}} · {{phone}}"), ("For", "{{kind_line}}"), ("Address", "{{street}}, {{city}}, {{state}} {{zip}}"), ("Size", "{{size_line}}"), ("Pets", "{{pets}}"), ("Photos", "{{photos}}"), ("Notes", "{{notes}}")])
      + label("Next")
      + p("Mark the Status column once you've answered, so you always know who's still waiting.", 16)
      + button("Open the Inbox", "{{inbox_url}}"),
    why="Sent to you by your website when someone asks for an estimate.",
    sample={"first_name": "Jordan", "last_name": "Ellis", "city": "Paoli", "state": "PA", "zip": "19301", "kind_line": "Home · Gold deep clean", "size_line": "3 bed, 2 bath", "reach": "text", "ref": "Dec 14, 7:42 pm", "phone": "(610) 555-0142", "street": "18 Sample Ln", "pets": "One dog", "photos": "4, in your Drive folder", "notes": "Moving in Jan 3. Oven needs the most help.", "inbox_url": "#"},
    to="you (service@mitchiecleaning.com)"),
}

def fill(t, d): return re.sub(r"\{\{(\w+)\}\}", lambda m: html.escape(str(d.get(m.group(1), m.group(0)))), t)

def frame(name, em, inner):
    """A phone inbox around the email, so the screenshot reads as what lands."""
    subj = html.escape(fill(em["subject"], em["sample"])); pre = html.escape(fill(em["preheader"], em["sample"]))
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
body{{margin:0;background:#D9DEE7;font-family:-apple-system,Helvetica,Arial,sans-serif}}
.ph{{width:390px;margin:0 auto;background:#fff}}
.top{{padding:14px 16px 12px;border-bottom:1px solid #E3E6EB}}
.from{{display:flex;align-items:center;gap:10px}}
.av{{width:38px;height:38px;border-radius:50%;background:{NAVY};display:flex;align-items:center;justify-content:center}}
.av img{{width:28px}}
.who b{{font-size:15px;color:#111}} .who span{{display:block;font-size:12.5px;color:#666}}
.sub{{margin:10px 0 2px;font-size:17px;font-weight:700;color:#111}} .pre{{font-size:13px;color:#666}}
iframe{{display:block;width:390px;border:0}}
</style></head><body><div class="ph">
<div class="top"><div class="from"><div class="av"><img src="logo.png" alt=""></div><div class="who"><b>Mitchie Cleaning</b><span>to {html.escape(em["to"])}</span></div></div>
<div class="sub">{subj}</div><div class="pre">{pre}</div></div>
<div id="mail">{inner}</div></div></body></html>'''

async def main():
    out = os.path.join(ROOT, "emails"); shots = os.path.join(ROOT, "assets", "emails")
    os.makedirs(out, exist_ok=True); os.makedirs(shots, exist_ok=True)
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--allow-file-access-from-files"])
        # logo for the email header, rendered from the site's own mark
        src = open(os.path.join(ROOT, "scripts", "build.py")).read()
        i = src.index('MARK_DEFS = """'); j = src.index('"""', i + 15) + 3; ns = {}; exec(src[i:j], ns)
        pg = await b.new_page(viewport={"width": 192, "height": 140}, device_scale_factor=1)
        await pg.set_content(f'<html><body style="margin:0;background:transparent">{ns["MARK_DEFS"]}<svg width="192" height="138" viewBox="0 0 640 460"><use href="#mark"/></svg></body></html>')
        await pg.screenshot(path=os.path.join(shots, "logo.png"), omit_background=True, clip={"x": 0, "y": 0, "width": 192, "height": 138})
        await pg.close()
        for name, em in EMAILS.items():
            send = shell(em["preheader"], em["body"], em["why"], help=(name != "alert")).replace("<title>Mitchie Cleaning</title>", f"<title>{em['subject']}</title>")
            open(os.path.join(out, name + ".html"), "w").write(send)
            sample = fill(send, em["sample"]).replace(LOGO, "logo.png")
            body = re.search(r"<body[^>]*>(.*)</body>", sample, re.S).group(1)
            path = os.path.join(shots, "_" + name + ".html")
            open(path, "w").write(frame(name, em, body))
            pg = await b.new_page(viewport={"width": 390, "height": 800}, device_scale_factor=2)
            await pg.goto("file://" + path); await pg.wait_for_timeout(200)
            await pg.locator(".ph").screenshot(path=os.path.join(shots, name + ".png"))
            await pg.close(); os.remove(path)
        await b.close()
    # compress to jpg for the panel
    from PIL import Image
    for name in EMAILS:
        pth = os.path.join(shots, name + ".png"); im = Image.open(pth).convert("RGB")
        im.save(os.path.join(shots, name + ".jpg"), quality=82, optimize=True); os.remove(pth)
    print("wrote", ", ".join(EMAILS))

asyncio.run(main())
