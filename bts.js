/* Siani Creates "Behind the scenes" panel, standard across every build. Dressed here in Mitchie's work order look:
   Anton for headings, IBM Plex Mono for labels, Barlow for reading, navy and gold from her logo.
   Four tabs, always in this order: This page · Search & sharing · Accessibility · The build.
   Configure once per site with window.SC_SITE and once per page with window.SC_PAGE, both set before this script runs.
   Live values: any glance cell written as "{live:h1}", "{live:noalt}", "{live:imgs}", "{live:tel}", "{live:desc}" or "{live:out}"
   is measured from the page itself when the panel opens, so "New" is always what the visitor is actually looking at. */
(function () {
  const site = window.SC_SITE || {}, page = window.SC_PAGE || {};
  const PROP = site.proposal || (site.build && site.build.proposal); // a proposal link shown under the panel header on every tab
  const esc = s => String(s == null ? "" : s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const logo = site.logo || "/img/w/siani-creates.png";
  const domain = site.domain || location.host;

  const css = `
.sc-pill{position:fixed;left:16px;bottom:16px;z-index:9000;display:inline-flex;align-items:center;gap:10px;min-height:48px;padding:6px 6px 6px 14px;border:0;border-radius:999px;background:#fff;color:var(--sc-ink);cursor:pointer;box-shadow:0 10px 28px rgba(0,0,0,.28);transition:transform .25s ease}
.sc-pill:hover{transform:translateY(-2px)}
.sc-pill img{height:32px;width:auto;display:block}
.sc-shots{list-style:none;margin:12px 0 0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}.sc-shots figure{margin:0}.sc-shots a{display:block;height:340px;overflow:hidden;border:1px solid rgba(0,0,0,.15);border-radius:8px;background:#F4F1EA}.sc-shots img{display:block;width:100%;height:auto}.sc-shots a:focus-visible{outline:3px solid var(--sc-pill,#0E1B33);outline-offset:3px}.sc-shots figcaption{margin-top:8px;font-size:.88rem;line-height:1.45}.sc-shots figcaption b{display:block}@media (max-width:560px){.sc-shots{grid-template-columns:1fr}.sc-shots a{height:420px}}
.sc-pill .sc-txt{display:inline-flex;align-items:center;min-height:40px;padding:0 1.05em;border-radius:999px;background:var(--sc-pill);color:var(--sc-pill-ink);font:700 .95rem/1 "Barlow",system-ui,sans-serif;white-space:nowrap}
.sc-pill:focus-visible,.sc-panel :focus-visible{outline:3px solid var(--sc-accent);outline-offset:3px}
.sc-panel{position:fixed;left:16px;bottom:76px;z-index:9001;width:min(560px,calc(100vw - 32px));max-height:calc(100vh - 110px);overflow:auto;background:var(--sc-surface);color:var(--sc-ink);border-radius:20px;padding:22px 22px 18px;box-shadow:0 40px 90px -20px rgba(0,0,0,.7);font:16px/1.55 "Barlow",system-ui,sans-serif;opacity:0;transform:translateY(12px) scale(.97);visibility:hidden;transition:opacity .28s ease,transform .32s cubic-bezier(.2,.8,.2,1),visibility 0s linear .32s}
.sc-panel.open{opacity:1;transform:none;visibility:visible;transition:opacity .28s ease,transform .32s cubic-bezier(.2,.8,.2,1),visibility 0s}

.sc-prop{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px 16px;margin:12px 0 4px;padding:12px 12px 12px 16px;border-radius:14px;background:var(--sc-tint);border:2px solid var(--sc-pill);color:var(--sc-ink);text-decoration:none}.sc-prop-t{flex:1 1 220px;font-size:.95rem;line-height:1.4}.sc-prop-t b{display:block;font-size:.78rem;letter-spacing:.12em;text-transform:uppercase;color:var(--sc-accent)}.sc-prop-b{display:inline-flex;align-items:center;min-height:44px;padding:0 18px;border-radius:999px;background:var(--sc-pill);color:var(--sc-pill-ink);font-weight:700;white-space:nowrap}.sc-prop:hover .sc-prop-b{filter:brightness(1.12)}.sc-wide .sc-prop{max-width:1180px;margin-left:auto;margin-right:auto}.sc-cta-btn{display:inline-flex!important;align-items:center;min-height:48px;padding:0 22px;border-radius:999px;background:var(--sc-pill);color:var(--sc-pill-ink)!important;text-decoration:none;letter-spacing:normal}
.sc-head{display:flex;align-items:center;gap:12px;padding-right:44px}.sc-head img{height:30px;width:auto}
.sc-panel h2{margin:0;font:400 2rem/1 "Anton",Impact,sans-serif;text-transform:uppercase;color:var(--sc-dark)}
.sc-panel h3{margin:20px 0 8px;font:600 .74rem "IBM Plex Mono",ui-monospace,monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--sc-dark)}
.sc-panel h4{margin:0 0 4px;font-size:1rem}
.sc-x{position:absolute;top:14px;right:14px;width:40px;height:40px;border:0;border-radius:50%;background:var(--sc-dark);color:#fff;font-size:1.2rem;cursor:pointer}
.sc-tabs{display:flex;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;gap:0 16px;margin:14px 0 6px;border-bottom:1px solid rgba(28,10,32,.13)}
.sc-tabs::-webkit-scrollbar{display:none}.sc-tab{flex:none;white-space:nowrap;position:relative;min-height:44px;padding:8px 0;border:0;background:none;color:var(--sc-muted);font:600 .74rem "IBM Plex Mono",ui-monospace,monospace;letter-spacing:.06em;text-transform:uppercase;cursor:pointer}
.sc-tab::after{content:"";position:absolute;left:0;right:0;bottom:-1px;height:3px;background:var(--sc-accent);transform:scaleX(0);transition:transform .25s ease}
.sc-tab[aria-selected="true"]{color:var(--sc-dark)}.sc-tab[aria-selected="true"]::after{transform:none}
.sc-tp[hidden]{display:none}
.sc-path{margin:10px 0 0;font:700 .85rem ui-monospace,Menlo,monospace;color:var(--sc-accent);word-break:break-all}
.sc-sub{margin:0 0 8px;font-size:.9rem;color:var(--sc-muted)}
.sc-snap{width:100%;border-collapse:collapse;font-size:.88rem}
.sc-snap th,.sc-snap td{text-align:left;vertical-align:top;padding:8px 6px;border-bottom:1px solid rgba(28,10,32,.1)}
.sc-snap thead th{font-size:.7rem;letter-spacing:.12em;text-transform:uppercase;color:var(--sc-muted)}
.sc-snap small{display:block;color:var(--sc-muted);font-size:.78rem}
.sc-bad{color:#9b1c14;font-weight:700}.sc-warn{color:#7a4a00;font-weight:700}.sc-good{color:#146810;font-weight:700}
.sc-th{display:block;width:72px;height:40px;border-radius:6px;background:#eee center/cover no-repeat;border:1px solid rgba(0,0,0,.1)}
.sc-l{list-style:none;margin:0;padding:0;font-size:.9rem}.sc-l li{position:relative;padding:4px 0 4px 26px}
.sc-l li::before{position:absolute;left:0;top:4px;width:18px;height:18px;border-radius:50%;font:700 .7rem/18px sans-serif;text-align:center}
.sc-same li::before{content:"=";background:var(--sc-tint);color:var(--sc-muted)}.sc-new li::before{content:"✓";background:#dff3dd;color:#146810}
.sc-iss li::before{content:"!";background:#fde3df;color:#9b1c14}.sc-tip li::before{content:"→";background:var(--sc-tint);color:var(--sc-accent)}.sc-tip li{padding-bottom:8px}.sc-rev li::before{content:"?";background:#fff1c9;color:#5c4300}
.sc-lbl{display:inline-block;margin:10px 0 6px;padding:3px 8px;border-radius:4px;font:700 .62rem sans-serif;letter-spacing:.14em;text-transform:uppercase}
.sc-lbl.old{background:var(--sc-tint);color:var(--sc-muted)}.sc-lbl.new{background:#dff3dd;color:#146810}
.sc-serp{padding:12px 14px;border-radius:12px;background:#fff;border:1px solid rgba(0,0,0,.1);font-family:Arial,sans-serif}
.sc-serp .u{font-size:.78rem;color:#202124}.sc-serp .t{font-size:1.1rem;color:#1a0dab;margin:2px 0}.sc-serp .d{font-size:.85rem;color:#4d5156}
.sc-msg{display:flex;justify-content:flex-end}.sc-msg div{width:240px;border-radius:18px;overflow:hidden;background:#e9e9eb;font-family:-apple-system,system-ui,sans-serif}
.sc-msg img,.sc-og img{display:block;width:100%;aspect-ratio:1.91/1;object-fit:cover;background:#ddd}
.sc-msg p{margin:0;padding:8px 12px;font-size:.82rem}.sc-msg b{display:block}.sc-msg span{color:#555;font-size:.75rem}
.sc-og{border:1px solid rgba(0,0,0,.15);border-radius:8px;overflow:hidden;background:#fff;font-family:Helvetica,Arial,sans-serif}
.sc-og p{margin:0;padding:8px 12px;font-size:.82rem}.sc-og .dm{color:#606770;font-size:.72rem;text-transform:uppercase}.sc-og b{display:block;color:#1d2129}
.sc-noimg{display:flex;align-items:center;justify-content:center;aspect-ratio:1.91/1;background:#f0f0f0;color:#4a4a4a;font-size:.8rem}
.sc-note{margin:14px 0 0;padding:10px 12px;border-radius:10px;background:var(--sc-tint);font-size:.8rem;color:var(--sc-muted)}
.sc-pairs{list-style:none;margin:0;padding:0;display:grid;gap:10px}.sc-pairs li{padding:10px 12px;border-radius:12px;background:#fff;border:1px solid rgba(0,0,0,.08)}.sc-pairs p{margin:2px 0 4px;font-size:.88rem}
.sc-togg{min-height:44px;padding:0 16px;border-radius:999px;border:2px solid var(--sc-accent);background:#fff;color:var(--sc-accent);font:700 .78rem sans-serif;cursor:pointer}
.sc-togg[aria-pressed="true"]{background:var(--sc-accent);color:#fff}
.sc-rd{list-style:none;margin:0;padding:0;font-size:.85rem}.sc-rd li{padding:5px 0;border-bottom:1px solid rgba(0,0,0,.06)}.sc-rd b{display:inline-block;min-width:84px;font-size:.7rem;letter-spacing:.08em;text-transform:uppercase;color:var(--sc-accent)}
.sc-start{margin:12px 0 0;padding:12px 14px;border-radius:12px;background:var(--sc-dark);color:#fff;font-size:.9rem}
.sc-run{list-style:none;margin:0;padding:0;display:grid;gap:10px;counter-reset:r}.sc-run li{counter-increment:r;padding:10px 12px 10px 44px;position:relative;border-radius:12px;background:#fff;border:1px solid rgba(0,0,0,.08)}
.sc-run li::before{content:counter(r);position:absolute;left:12px;top:10px;width:22px;height:22px;border-radius:50%;background:var(--sc-accent);color:#fff;font:700 .75rem/22px sans-serif;text-align:center}.sc-run p{margin:0;font-size:.88rem}
.sc-plain li{padding-left:12px}.sc-plain li::before{display:none}

.sc-h3x{margin-top:28px!important;padding-top:14px;border-top:2px solid rgba(28,10,32,.12);font-size:.8rem!important;color:var(--sc-accent)!important}
.sc-panel h4{font-size:.95rem}
.sc-wins{list-style:none;margin:14px 0 0;padding:0;display:grid;gap:10px}.sc-wins li{padding:12px 14px;border-radius:14px;background:#fff;border:1px solid rgba(0,0,0,.08)}.sc-wins b{display:block;font:400 1.4rem/1.1 "Anton",Impact,sans-serif;color:var(--sc-accent)}.sc-wins span{display:block;font-weight:700}.sc-wins small{display:block;margin-top:2px;color:var(--sc-muted);font-size:.85rem}
.sc-guide{list-style:none;margin:0;padding:0}.sc-guide li{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px;padding:6px 0;border-bottom:1px solid rgba(0,0,0,.06)}.sc-goto{min-height:44px;padding:0;border:0;background:none;color:var(--sc-accent);font:700 1rem "Barlow",sans-serif;text-decoration:underline;text-underline-offset:3px;cursor:pointer}.sc-guide span{font-size:.9rem;color:var(--sc-muted)}
.sc-beat{margin:12px 0 0;font:400 1.5rem/1.1 "Anton",Impact,sans-serif;color:var(--sc-accent)}
.sc-who{display:grid;grid-template-columns:1fr 1fr;gap:10px}.sc-who>div{padding:10px 12px;border-radius:12px;background:#fff;border:1px solid rgba(0,0,0,.08)}
.sc-costs{width:100%;border-collapse:collapse;font-size:.88rem}.sc-costs th,.sc-costs td{text-align:left;padding:8px 6px;border-bottom:1px solid rgba(0,0,0,.08);vertical-align:top}.sc-costs td{white-space:nowrap;font-weight:700}.sc-costs th span{display:block;font-weight:400;font-size:.78rem;color:var(--sc-muted)}
.sc-total{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:baseline;gap:6px;margin:10px 0 0;padding:12px 14px;border-radius:12px;background:#dff3dd}.sc-total b{font-size:1.3rem;color:#146810}.sc-total small{flex-basis:100%;font-size:.78rem;color:var(--sc-muted)}
.sc-own{margin-top:18px;padding:14px;border-radius:14px;background:var(--sc-dark);color:#fff}.sc-own h3{color:var(--sc-on-dark-accent);margin-top:0;font:400 1.6rem/1.1 "Anton",Impact,sans-serif;letter-spacing:0;text-transform:none}.sc-own p{font-size:.88rem}.sc-own .fine{font-size:.75rem;color:var(--sc-on-dark-muted)}
.sc-own table{width:100%;border-collapse:collapse;font-size:.85rem;margin:8px 0}.sc-own caption{text-align:left;font-weight:700;margin-bottom:6px}.sc-own th,.sc-own td{padding:6px;border-bottom:1px solid rgba(255,255,255,.15);text-align:left}.sc-own .you{color:var(--sc-on-dark-accent);font-weight:700}.sc-own small{display:block;font-weight:400;color:var(--sc-on-dark-muted)}
.sc-links{list-style:none;margin:0;padding:0;font-size:.9rem}.sc-links li{padding:5px 0;border-bottom:1px solid rgba(0,0,0,.06)}.sc-links a{color:var(--sc-accent);font-weight:700}
.sc-cta{margin:16px 0 4px;font-weight:700}.sc-cta a{display:inline-flex;align-items:center;min-height:44px;color:var(--sc-accent);text-underline-offset:3px}.sc-by{display:inline-flex;align-items:center;min-height:44px;color:var(--sc-accent);font-weight:700}
.sc-lab{outline:2px dashed var(--sc-accent)!important;outline-offset:2px;position:relative}
.sc-lab-t{position:absolute;z-index:8999;max-width:260px;padding:2px 6px;border-radius:4px;background:var(--sc-accent);color:#fff;font:700 11px/1.3 sans-serif;pointer-events:none}
@media (min-width:900px){.sc-panel{top:16px;bottom:84px;max-height:none;width:min(680px,48vw);transition:opacity .28s ease,transform .32s cubic-bezier(.2,.8,.2,1),width .3s ease,visibility 0s linear .32s}
.sc-panel.open{transition:opacity .28s ease,transform .32s cubic-bezier(.2,.8,.2,1),width .3s ease,visibility 0s}
.sc-panel.sc-wide{width:calc(100vw - 32px);bottom:16px;padding:26px clamp(22px,4vw,56px) 22px}
.sc-wide .sc-tp,.sc-wide .sc-tabs,.sc-wide .sc-head,.sc-wide>.sc-sub{max-width:1180px;margin-left:auto;margin-right:auto}
.sc-wide .sc-run{grid-template-columns:repeat(2,1fr)}.sc-wide .sc-wins{grid-template-columns:repeat(3,1fr)}.sc-wide .sc-who{grid-template-columns:repeat(4,1fr)!important}.sc-wide .sc-pairs{grid-template-columns:1fr 1fr}
.sc-wide .sc-l,.sc-wide .sc-rd,.sc-wide .sc-links{columns:2;column-gap:36px}.sc-wide .sc-l li,.sc-wide .sc-rd li,.sc-wide .sc-links li{break-inside:avoid}
.sc-wide .sc-msg,.sc-wide .sc-og,.sc-wide .sc-serp{max-width:560px}
.sc-panel .sc-wbtn{display:inline-flex}}
.sc-viewing{margin-top:8px;margin-bottom:0}.sc-wbtn{display:none;position:absolute;top:14px;right:62px;min-height:40px;align-items:center;gap:6px;padding:0 14px;border:2px solid var(--sc-accent);border-radius:999px;background:transparent;color:var(--sc-accent);font:700 .72rem "Barlow",sans-serif;letter-spacing:.1em;text-transform:uppercase;cursor:pointer}
.sc-wbtn[aria-pressed="true"]{background:var(--sc-accent);color:#fff}
.sc-cmp{width:100%;border-collapse:collapse;font-size:.9rem;margin:6px 0 4px}.sc-cmp th,.sc-cmp td{text-align:left;vertical-align:top;padding:10px 8px;border-bottom:1px solid rgba(28,10,32,.1)}
.sc-cmp thead th{font-size:.7rem;letter-spacing:.12em;text-transform:uppercase;color:var(--sc-muted);border-bottom:2px solid rgba(28,10,32,.18)}.sc-cmp thead th.you{color:var(--sc-accent)}
.sc-cmp td.you{background:var(--sc-tint)}.sc-cmp small{display:block;color:var(--sc-muted);font-size:.78rem;margin-top:2px}
.sc-cmp .ic{display:inline-block;width:18px;height:18px;margin-right:6px;border-radius:50%;font:700 .7rem/18px sans-serif;text-align:center;vertical-align:1px}.sc-cmp .ic.y{background:#dff3dd;color:#146810}.sc-cmp .ic.n{background:#fde3df;color:#9b1c14}.sc-cmp .ic.m{background:#fff1c9;color:#5c4300}
.sc-cmp tfoot td,.sc-cmp tfoot th{font-weight:700;border-top:2px solid rgba(28,10,32,.18);border-bottom:0}
@media (max-width:640px){.sc-cmp thead{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}.sc-cmp tr{display:grid;grid-template-columns:1fr 1fr;gap:4px 10px;padding:10px 0;border-bottom:1px solid rgba(28,10,32,.1)}.sc-cmp th[scope=row]{grid-column:1/-1;padding:0;border:0}.sc-cmp td{padding:6px 8px;border:0;border-radius:8px;background:#fff}.sc-cmp td::before{content:attr(data-col);display:block;font-size:.66rem;letter-spacing:.1em;text-transform:uppercase;color:var(--sc-muted);margin-bottom:2px}.sc-cmp td.you{background:var(--sc-tint)}}
@media (max-width:640px){.sc-tabs{-webkit-mask-image:linear-gradient(90deg,#000 82%,transparent);mask-image:linear-gradient(90deg,#000 82%,transparent);padding-right:28px}.sc-pill{left:12px;bottom:12px;gap:8px;min-height:46px;padding:4px 4px 4px 10px}.sc-pill img{height:22px}.sc-pill .sc-txt{min-height:38px;padding:0 13px;font-size:.85rem}.sc-panel{left:8px;right:8px;width:auto;bottom:70px;max-height:calc(100vh - 90px)}.sc-who{grid-template-columns:1fr}}
.sc-pill.sc-away{transform:translateY(160%);opacity:0;pointer-events:none}
.sc-pill{transition:transform .3s ease,opacity .3s ease}
@media (prefers-reduced-motion:reduce){.sc-pill,.sc-panel,.sc-tab::after{transition:none}}`;
  // brand colors: set SC_SITE.theme to the client's palette; check every pair for AA contrast
  const T = Object.assign({ accent: "#68136d", dark: "#2a1030", ink: "#1c0a20", surface: "#fff9fc", muted: "#4a3a4e", tint: "#efe3f1",
    pill: "#a8e2a3", pillInk: "#1c0a20", dot: "#146810", onDarkAccent: "#a8e2a3", onDarkMuted: "#cdb8d0" }, site.theme || {});
  const vars = `:root{--sc-accent:${T.accent};--sc-dark:${T.dark};--sc-ink:${T.ink};--sc-surface:${T.surface};--sc-muted:${T.muted};--sc-tint:${T.tint};--sc-pill:${T.pill};--sc-pill-ink:${T.pillInk};--sc-dot:${T.dot};--sc-on-dark-accent:${T.onDarkAccent};--sc-on-dark-muted:${T.onDarkMuted}}`;
  const st = document.createElement("style"); st.textContent = vars + css; document.head.appendChild(st);

  /* ---------- live measurements ---------- */
  const main = () => document.querySelector("main") || document.body;
  const meta = n => (document.querySelector(`meta[name="${n}"],meta[property="${n}"]`) || {}).content || "";
  const live = {
    h1: () => main().querySelectorAll("h1").length,
    imgs: () => main().querySelectorAll("img").length,
    noalt: () => [...main().querySelectorAll("img")].filter(i => !i.hasAttribute("alt")).length,
    tel: () => document.querySelectorAll('a[href^="tel:"]').length,
    desc: () => meta("description").length + " characters",
    out: () => [...document.querySelectorAll("a[href]")].filter(a => site.oldHost && a.hostname.replace(/^www\./, "") === site.oldHost).length
  };
  const fill = v => String(v).replace(/\{live:(\w+)\}/g, (_, k) => live[k] ? live[k]() : "");
  const cell = v => {
    if (v == null || v === "") return "";
    if (typeof v === "object") return (v.img ? `<span class="sc-th" style="background-image:url('${esc(v.img)}')"></span>` : "") + (v.t != null ? `<span class="${v.c ? "sc-" + v.c : ""}">${esc(fill(v.t))}</span>` : "") + (v.s ? `<small>${esc(fill(v.s))}</small>` : "");
    return esc(fill(v));
  };
  const ul = (cls, a) => a && a.length ? `<ul class="sc-l ${cls}">${a.map(x => `<li>${esc(x)}</li>`).join("")}</ul>` : "";

  /* ---------- This page ---------- */
  function tabPage() {
    const g = page.glance || [];
    return `<p class="sc-path">${esc(domain)}${esc(page.path != null ? page.path : location.pathname)}</p>
      ${g.length ? `<h3>At a glance</h3><table class="sc-snap"><thead><tr><th scope="col"><span style="position:absolute;left:-9999px">Check</span></th><th scope="col">Today</th><th scope="col">New</th></tr></thead><tbody>${g.map(r => `<tr><th scope="row">${esc(r[0])}</th><td>${cell(r[1])}</td><td>${cell(r[2])}</td></tr>`).join("")}</tbody></table>` : ""}
      ${page.same && page.same.length ? `<h3>${esc(page.sameLabel || "Same as the live site")}</h3>${ul("sc-same", page.same)}` : ""}
      ${page.added && page.added.length ? `<h3>New in this ${esc(site.kind || "concept")}</h3>${ul("sc-new", page.added)}` : ""}
      ${page.how ? `<h3>How this page works</h3><p class="sc-sub">${esc(page.how)}</p>` : ""}
      ${page.update ? `<h3>Update this page</h3><p class="sc-sub">${esc(page.update)}</p>${page.updateShot ? `<figure style="margin:0"><img src="${esc(page.updateShot.src)}" alt="${esc(page.updateShot.alt)}" style="width:100%;border-radius:10px"><figcaption class="sc-sub">${esc(page.updateShot.cap || "")}</figcaption></figure>` : ""}` : ""}
      ${page.review && page.review.length ? `<h3>For you to review</h3>${ul("sc-rev", page.review)}` : ""}
      ${page.fixed && page.fixed.length ? `<h3>On the live site today, fixed here</h3>${ul("sc-iss", page.fixed)}` : ""}
      ${page.copy ? `<h3>Make it easier to read</h3><p class="sc-sub">The words stay yours. These notes only show where a reader on a phone may get stuck.</p>
        <table class="sc-snap"><tbody>${page.copy.rows.map(r => `<tr><th scope="row">${esc(r[0])}</th><td><span class="sc-${r[2]}">${esc(r[1])}</span></td></tr>`).join("")}</tbody></table>
        ${page.copy.tips.length ? `<ul class="sc-l sc-tip">${page.copy.tips.map(t => `<li>${esc(t)}</li>`).join("")}</ul>` : `<p class="sc-sub">This page already reads well on a phone.</p>`}` : ""}
`;
  }
  const checked = () => site.checked ? `<div class="sc-note">${esc(site.checked)}</div>` : "";

  /* ---------- Search & sharing ---------- */
  function tabShare(h = "h3") {
    const sh = page.share || {}, old = sh.old;
    const now = { t: meta("og:title") || document.title, d: meta("description"), img: meta("og:image").replace(/^https?:\/\/[^/]+/, ""), url: page.path || location.pathname };
    const crumbs = u => esc(domain) + esc((u || "").replace(/\/$/, "").split("/").filter(Boolean).map(x => " › " + x).join(""));
    // Trim at a word, the way Google and Facebook do, never mid-word
    const cut = (t, n) => t.length <= n ? t : t.slice(0, n).replace(/\s+\S*$/, "").replace(/[,;:.\s]+$/, "") + "…";
    const serp = o => `<div class="sc-serp"><p class="u" style="margin:0">${crumbs(o.url != null ? o.url : now.url)}</p><p class="t">${esc(o.t)}</p><p class="d" style="margin:0">${o.d ? esc(cut(o.d, 160)) : '<i>No description. Google picks text from the page.</i>'}</p></div>`;
    const img = o => o.img ? `<img src="${esc(o.img)}" alt="">` : '<div class="sc-noimg">No image</div>';
    const msg = o => `<div class="sc-msg"><div>${img(o)}<p><b>${esc(o.t)}</b><span>${esc(domain)}</span></p></div></div>`;
    const og = o => `<div class="sc-og">${img(o)}<p><span class="dm">${esc(domain)}</span><b>${esc(o.t)}</b>${o.d ? esc(cut(o.d, 110)) : ""}</p></div>`;
    return `<p class="sc-sub" style="margin-top:12px">How this page looks in a Google result and when someone texts or posts the link.</p>
      <${h}>Google result</${h}>${old ? `<span class="sc-lbl old">Today</span>${serp(old)}` : ""}<span class="sc-lbl new">New</span>${serp(now)}
      <${h}>Texted in iMessage</${h}>${old ? `<span class="sc-lbl old">Today</span>${msg(old)}` : ""}<span class="sc-lbl new">New</span>${msg(now)}
      <${h}>Posted on Facebook</${h}>${old ? `<span class="sc-lbl old">Today</span>${og(old)}` : ""}<span class="sc-lbl new">New</span>${og(now)}
      ${sh.note ? `<div class="sc-note">${esc(sh.note)}</div>` : ""}
      ${site.shareNote ? `<div class="sc-note">${esc(site.shareNote)}</div>` : ""}`;
  }

  /* ---------- Accessibility ---------- */
  let labelsOn = false;
  const name = el => (el.getAttribute("aria-label") || el.textContent || el.getAttribute("title") || "").replace(/\s+/g, " ").trim();
  const vis = el => !!(el.offsetParent || el.getClientRects().length) && !el.closest(".sc-panel");
  function a11yPage(h = "h3") {
    const m = main();
    const hs = [...m.querySelectorAll("h1,h2,h3")].filter(vis).slice(0, 16).map(h => `<li><b>${h.tagName === "H1" ? "Main" : "Heading " + h.tagName[1]}</b>${esc(name(h).slice(0, 80))}</li>`).join("");
    const ls = [...m.querySelectorAll("a[href],button")].filter(vis).slice(0, 14).map(a => `<li><b>${a.tagName === "A" ? "Link" : "Button"}</b>${esc(name(a).slice(0, 70) || "(no name)")}</li>`).join("");
    const im = [...m.querySelectorAll("img")].filter(i => !i.closest('[aria-hidden="true"]')).slice(0, 10).map(i => `<li><b>${i.alt ? "Image" : "Skipped"}</b>${esc(i.alt ? i.alt.slice(0, 80) : "Decorative")}</li>`).join("");
    return `<p style="margin:14px 0 6px"><button type="button" class="sc-togg" id="scLabels" aria-pressed="${labelsOn}">${labelsOn ? "Hide" : "Show"} labels on the page</button></p>
      <p class="sc-sub">Outlines every heading and image on this page with what a screen reader says.</p>
      <${h}>Headings a screen reader lists</${h}><ul class="sc-rd">${hs}</ul>
      <${h}>Links and buttons, as they're read</${h}><ul class="sc-rd">${ls}</ul>
      ${im ? `<${h}>Images</${h}><ul class="sc-rd">${im}</ul>` : ""}`;
  }
  function a11ySite(h = "h3") {
    const a = site.a11y || {};
    return `${a.pairs && a.pairs.length ? `<${h}>What changes, on every page</${h}><ol class="sc-pairs">${a.pairs.map(p => `<li><span class="sc-lbl old">Today</span><p>${esc(p[0])}</p><span class="sc-lbl new">New</span><p>${esc(p[1])}</p></li>`).join("")}</ol>` : ""}
      ${a.scan ? `<div class="sc-note">${esc(a.scan)}</div>` : ""}
      ${a.href ? `<p><a class="sc-by" href="${esc(a.href)}">Read the accessibility statement</a></p>` : ""}`;
  }
  const tabA11y = () => a11yPage() + a11ySite();
  function labels(on) {
    document.querySelectorAll(".sc-lab-t").forEach(x => x.remove()); document.querySelectorAll(".sc-lab").forEach(x => x.classList.remove("sc-lab"));
    if (!on) return;
    [...main().querySelectorAll("h1,h2,h3,img")].filter(vis).forEach(el => {
      el.classList.add("sc-lab"); const r = el.getBoundingClientRect(), t = document.createElement("span"); t.className = "sc-lab-t";
      t.textContent = el.tagName === "IMG" ? (el.alt ? "Image: " + el.alt.slice(0, 60) : "Decorative, skipped") : (el.tagName === "H1" ? "Main heading" : "Heading " + el.tagName[1]);
      t.style.left = (r.left + scrollX) + "px"; t.style.top = Math.max(0, r.top + scrollY - 18) + "px"; document.body.appendChild(t);
    });
  }

  /* ---------- The build, as named parts any tab can use ---------- */
  const B = site.build || {};
  const part = {
    start: () => B.start ? `<p class="sc-start">${esc(B.start)}</p>` : "",
    flow: () => secs(B.flow),
    run: () => B.run ? `<h3>Yours to run, yours to keep</h3><ol class="sc-run">${B.run.map(x => `<li><h4>${esc(x[0])}</h4><p>${esc(x[1])}</p></li>`).join("")}</ol>` : "",
    updates: () => B.updates ? `<h3>How the updates work</h3><p class="sc-sub">${esc(B.updates.sub)}</p>${(B.updates.shots || []).map(s => `<figure style="margin:8px 0"><img src="${esc(s.src)}" alt="${esc(s.alt)}" style="width:100%;border-radius:10px"><figcaption class="sc-sub">${esc(s.cap || "")}</figcaption></figure>`).join("")}${B.updates.tabs ? `<table class="sc-snap sc-sheet"><caption class="sc-sub" style="text-align:left;caption-side:top;margin-bottom:6px">${esc(B.updates.tabsCap || "")}</caption><thead><tr><th scope="col">Tab</th><th scope="col">Change</th><th scope="col">Add</th></tr></thead><tbody>${B.updates.tabs.map(r => `<tr><th scope="row">${esc(r[0])}</th><td>${esc(r[1])}</td><td>${esc(r[2])}</td></tr>`).join("")}</tbody></table>` : ""}${B.updates.note ? `<p class="sc-sub">${esc(B.updates.note)}</p>` : ""}${B.updates.list ? ul("sc-new", B.updates.list) : ""}${B.updates.beat ? `<p class="sc-beat">${esc(B.updates.beat)}</p>` : ""}` : "",
    who: () => B.who ? `<h3>Who handles what</h3>${B.who.sub ? `<p class="sc-sub">${esc(B.who.sub)}</p>` : ""}<div class="sc-who">${(B.who.cols || [{ label: B.who.teamLabel || "Your team", items: B.who.team }, { label: B.who.meLabel || "Me, when you need it", items: B.who.me }]).map(c => `<div><h4>${esc(c.label)}</h4>${ul("sc-new", c.items)}</div>`).join("")}</div>` : "",
    mid: () => secs(B.mid),
    costs: () => B.costs ? `<h3>What it costs to run</h3><table class="sc-costs"><thead><tr><th scope="col">What</th><th scope="col">Cost</th></tr></thead><tbody>${B.costs.rows.map(r => `<tr><th scope="row">${esc(r[0])}<span>${esc(r[1])}</span></th><td>${esc(r[2])}</td></tr>`).join("")}</tbody></table>${B.costs.total ? `<p class="sc-total"><span>${esc(B.costs.total[0])}</span><b>${esc(B.costs.total[1])}</b>${B.costs.total[2] ? `<small>${esc(B.costs.total[2])}</small>` : ""}</p>` : ""}` : "",
    own: () => { const own = B.own; return own ? `<section class="sc-own"><h3>${esc(own.beat)}</h3><p>${esc(own.p)}</p>${own.table ? `<table><caption>${esc(own.table.caption)}</caption><thead><tr>${own.table.head.map(h => `<th scope="col">${esc(h)}</th>`).join("")}</tr></thead><tbody>${own.table.rows.map(r => `<tr${r.you ? ' class="you"' : ""}>${r.cells.map((c, j) => j ? `<td>${esc(c)}</td>` : `<th scope="row">${esc(c)}${r.small ? `<small>${esc(r.small)}</small>` : ""}</th>`).join("")}</tr>`).join("")}</tbody></table>` : ""}${own.p2 ? `<p>${esc(own.p2)}</p>` : ""}${own.fine ? `<p class="fine">${esc(own.fine)}</p>` : ""}</section>` : ""; },
    sections: () => secs(B.sections),
    compare: () => {
      const c = B.compare; if (!c) return "";
      const cell = (v, you, col) => { const o = typeof v === "object" ? v : { t: v }; const ic = o.ok === true ? '<span class="ic y" aria-hidden="true">✓</span>' : o.ok === false ? '<span class="ic n" aria-hidden="true">✕</span>' : o.ok === "some" ? '<span class="ic m" aria-hidden="true">~</span>' : "";
        return `<td class="${you ? "you" : ""}" data-col="${esc(col)}">${ic}${esc(o.t)}${o.s ? `<small>${esc(o.s)}</small>` : ""}</td>`; };
      return `<h3>${esc(c.h)}</h3>${c.sub ? `<p class="sc-sub">${esc(c.sub)}</p>` : ""}
        <table class="sc-cmp"><thead><tr><th scope="col"><span style="position:absolute;left:-9999px">What</span></th>${c.cols.map((h, i) => `<th scope="col" class="${i === c.cols.length - 1 ? "you" : ""}">${esc(h)}</th>`).join("")}</tr></thead>
        <tbody>${c.rows.map(r => `<tr><th scope="row">${esc(r[0])}</th>${r.slice(1).map((v, i) => cell(v, i === c.cols.length - 1, c.cols[i])).join("")}</tr>`).join("")}</tbody>
        ${c.total ? `<tfoot><tr><th scope="row">${esc(c.total[0])}</th>${c.total.slice(1).map((v, i) => cell(v, i === c.cols.length - 1, c.cols[i])).join("")}</tr></tfoot>` : ""}</table>
        ${c.note ? `<div class="sc-note">${esc(c.note)}</div>` : ""}`;
    },
    end: () => tabBuildEnd(B),
    page: () => tabPage(), checked,
    share: () => tabShare(), a11y: () => tabA11y(),
    shareSec: () => `<h3 class="sc-h3x">Search and sharing</h3>` + tabShare("h4"),
    a11yPage: () => `<h3 class="sc-h3x">Accessibility on this page</h3>` + a11yPage("h4"),
    a11ySite: () => `<h3 class="sc-h3x">Accessibility, site-wide</h3>` + a11ySite("h4"),
    overview: () => {
      const o = site.overview || {};
      return `${o.lead ? `<p class="sc-start">${esc(o.lead)}</p>` : ""}
        ${o.wins ? `<ul class="sc-wins">${o.wins.map(w => `<li><b>${esc(w[0])}</b><span>${esc(w[1])}</span>${w[2] ? `<small>${esc(w[2])}</small>` : ""}</li>`).join("")}</ul>` : ""}
        ${o.guide ? `<h3>Where to look</h3><ul class="sc-guide">${o.guide.map(g => `<li><button type="button" class="sc-goto" data-goto="${esc(g[0])}">${esc(g[1])}</button><span>${esc(g[2])}</span></li>`).join("")}</ul>` : ""}
        ${o.note ? `<div class="sc-note">${esc(o.note)}</div>` : ""}`;
    }
  };
  const runPart = k => k.startsWith("sec:") ? secs([...(B.sections || []), ...(B.extra || [])].filter(s => s && s.h && s.h.startsWith(k.slice(4)))) : (part[k] ? part[k]() : "");
  const tabBuild = () => ["start", "flow", "run", "updates", "who", "mid", "costs", "own", "sections", "end"].map(runPart).join("");
  function secs(list) {
    return `${(list || []).filter(s => s && s.h).map(s => `<h3>${esc(s.h)}</h3>${s.sub ? `<p class="sc-sub">${esc(s.sub)}</p>` : ""}${s.cards ? `<ol class="sc-run${s.plain ? " sc-plain" : ""}">${s.cards.map(x => `<li><h4>${esc(x[0])}</h4><p>${esc(x[1])}</p></li>`).join("")}</ol>` : ""}${s.links ? `<ul class="sc-links">${s.links.map(l => `<li><a href="${esc(l[1])}">${esc(l[0])}</a>${l[2] ? ` ${esc(l[2])}` : ""}</li>`).join("")}</ul>` : ""}${s.items ? ul(s.cls || "sc-new", s.items) : ""}${s.shots ? `<ul class="sc-shots">${s.shots.map(x => `<li><figure><a href="${esc(x.src)}" target="_blank" rel="noopener"><img src="${esc(x.src)}" alt="${esc(x.alt)}" loading="lazy" width="780" height="1500"></a><figcaption><b>${esc(x.t)}</b> ${esc(x.c)}</figcaption></figure></li>`).join("")}</ul>` : ""}${s.note ? `<div class="sc-note">${esc(s.note)}</div>` : ""}`).join("")}`;
  }
  function tabBuildEnd(b) {
    return `${b.note ? `<div class="sc-note">${esc(b.note)}</div>` : ""}
      ${b.cta ? `<p class="sc-cta">${b.ctaHref ? `<a class="sc-cta-btn" href="${esc(b.ctaHref)}">${esc(b.cta)}</a>` : esc(b.cta)}</p>` : ""}
      <a class="sc-by" href="${esc(site.byHref || "https://sianicreates.com")}" target="_blank" rel="noopener">Built by Siani Creates <span aria-hidden="true">↗</span></a>`;
  }

  // the default menu; a site can set SC_SITE.tabs to [{id, label, parts: [...]}] when another set serves that build better
  const TABS = site.tabs ? site.tabs.map(t => [t.id, t.label, () => t.parts.map(runPart).join("")])
    : [["page", "This page", () => tabPage() + checked()], ["share", "Search & sharing", tabShare], ["a11y", "Accessibility", tabA11y], ["build", "The build", tabBuild]];
  const pill = document.createElement("button");
  pill.type = "button"; pill.className = "sc-pill"; pill.id = "scPill";
  pill.setAttribute("aria-expanded", "false"); pill.setAttribute("aria-controls", "scPanel"); pill.setAttribute("aria-label", "Behind the scenes, by Siani Creates");
  pill.innerHTML = `<img src="${esc(logo)}" alt=""><span class="sc-txt">Behind the scenes</span>`;
  const panel = document.createElement("aside");
  panel.className = "sc-panel"; panel.id = "scPanel"; panel.setAttribute("aria-labelledby", "scH");
  panel.innerHTML = `<button class="sc-wbtn" type="button" id="scWide" aria-pressed="false"><svg width="14" height="14" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5" fill="none" stroke="currentColor" stroke-width="2.4"/></svg><span>Expand</span></button><button class="sc-x" type="button" aria-label="Close behind the scenes">×</button>
    <div class="sc-head"><img src="${esc(logo)}" alt="Siani Creates"><h2 id="scH">Behind the scenes</h2></div>
    ${PROP ? `<a class="sc-prop" href="${esc(PROP.href)}"><span class="sc-prop-t"><b>${esc(PROP.label)}</b> ${esc(PROP.text)}</span><span class="sc-prop-b">${esc(PROP.btn)}<span aria-hidden="true"> →</span></span></a>` : ""}
    ${page.name ? `<p class="sc-sub sc-viewing"><strong>You're viewing:</strong> ${esc(page.name)}</p>` : ""}
    <div class="sc-tabs" role="tablist" aria-label="Behind the scenes">${TABS.map((t, i) => `<button class="sc-tab" role="tab" id="sct-${t[0]}" aria-controls="scp-${t[0]}" aria-selected="${i === 0}" tabindex="${i ? -1 : 0}">${t[1]}</button>`).join("")}</div>
    ${TABS.map((t, i) => `<div class="sc-tp" role="tabpanel" tabindex="0" id="scp-${t[0]}" aria-labelledby="sct-${t[0]}"${i ? " hidden" : ""}></div>`).join("")}`;
  document.body.append(pill, panel);
  const render = id => { const t = TABS.find(x => x[0] === id); panel.querySelector("#scp-" + id).innerHTML = t[2](); };
  const open = o => {
    panel.classList.toggle("open", o); pill.setAttribute("aria-expanded", o);
    if (o) { const cur = panel.querySelector('.sc-tab[aria-selected="true"]').id.slice(4); render(cur); setTimeout(() => panel.querySelector(".sc-x").focus(), 60); }
    else { labelsOn = false; labels(false); pill.focus(); }
  };
  pill.addEventListener("click", () => open(!panel.classList.contains("open")));
  // wide view on desktop and tablet, remembered for this visitor
  const wb = panel.querySelector("#scWide");
  const setWide = on => { panel.classList.toggle("sc-wide", on); wb.setAttribute("aria-pressed", on); wb.querySelector("span").textContent = on ? "Shrink" : "Expand"; try { localStorage.setItem("sc-wide", on ? "1" : ""); } catch (e) {} };
  try { if (localStorage.getItem("sc-wide")) setWide(true); } catch (e) {}
  wb.addEventListener("click", () => setWide(!panel.classList.contains("sc-wide")));
  panel.querySelector(".sc-x").addEventListener("click", () => open(false));
  document.addEventListener("keydown", e => { if (e.key === "Escape" && panel.classList.contains("open")) open(false); });
  document.addEventListener("click", e => { if (panel.classList.contains("open") && !panel.contains(e.target) && !pill.contains(e.target) && !labelsOn) open(false); });
  panel.addEventListener("click", e => { const g = e.target.closest("[data-goto]"); if (g) { const t = panel.querySelector("#sct-" + g.dataset.goto); if (t) { t.click(); t.focus(); panel.scrollTop = 0; } } });
  panel.addEventListener("click", e => { const b = e.target.closest("#scLabels"); if (b) { labelsOn = !labelsOn; labels(labelsOn); b.setAttribute("aria-pressed", labelsOn); b.textContent = (labelsOn ? "Hide" : "Show") + " labels on the page"; } });
  const tbs = [...panel.querySelectorAll(".sc-tab")];
  const pick = (t, f) => { tbs.forEach(x => { const on = x === t; x.setAttribute("aria-selected", on); x.tabIndex = on ? 0 : -1; panel.querySelector("#" + x.getAttribute("aria-controls")).hidden = !on; }); render(t.id.slice(4)); t.scrollIntoView({ block: "nearest", inline: "nearest" }); if (f) t.focus(); };
  tbs.forEach((t, i) => {
    t.addEventListener("click", () => pick(t));
    t.addEventListener("keydown", e => { let j = null; if (e.key === "ArrowRight") j = (i + 1) % tbs.length; else if (e.key === "ArrowLeft") j = (i - 1 + tbs.length) % tbs.length; else if (e.key === "Home") j = 0; else if (e.key === "End") j = tbs.length - 1; if (j !== null) { e.preventDefault(); pick(tbs[j], true); } });
  });
  if (location.hash === "#behind-the-scenes") open(true);
  // phones: the pill steps aside while reading down the page and comes back on the way up
  let lastY = scrollY;
  addEventListener("scroll", () => {
    if (innerWidth > 640 || panel.classList.contains("open")) return;
    const y = scrollY; pill.classList.toggle("sc-away", y > lastY + 4 && y > 200); if (y < lastY - 4 || y < 200) pill.classList.remove("sc-away"); lastY = y;
  }, { passive: true });
})();
