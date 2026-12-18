/* Mitchie Cleaning concept: intro, sliders, estimate form, videos, booking links, */
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const DATA = window.MC_DATA || {};

  /* ---------- Menu ---------- */
  const tog = $(".nav-toggle"), nav = $("#nav");
  if (tog) {
    tog.addEventListener("click", () => { const o = tog.getAttribute("aria-expanded") !== "true"; tog.setAttribute("aria-expanded", o); nav.classList.toggle("open", o); });
    $$("a", nav).forEach((a) => a.addEventListener("click", () => { tog.setAttribute("aria-expanded", "false"); nav.classList.remove("open"); }));
  }

  /* ---------- Header slims down after the first scroll ---------- */
  const hdr = $(".site-header");
  if (hdr) { const onS = () => hdr.classList.toggle("scrolled", scrollY > 40); addEventListener("scroll", onS, { passive: true }); onS(); }

  /* ---------- Before / after ---------- */
  const setP = (fig, v) => { fig.style.setProperty("--p", v + "%"); fig.style.setProperty("--pn", v / 100); const r = $(".ba-range", fig); r.value = v; r.setAttribute("aria-valuetext", Math.round(v) + "% wiped clean"); };
  $$("[data-ba]").forEach((fig) => {
    const r = $(".ba-range", fig);
    setP(fig, +r.value);
    r.addEventListener("input", () => { fig.dataset.touched = "1"; setP(fig, +r.value); });
  });
  const sweep = (fig, to, ms = 1400) => {
    if (!fig || fig.dataset.touched) return;
    if (calm) return setP(fig, to);
    const from = +$(".ba-range", fig).value, t0 = performance.now();
    const step = (t) => { if (fig.dataset.touched) return; const k = Math.min(1, (t - t0) / ms), e = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2; setP(fig, from + (to - from) * e); if (k < 1) requestAnimationFrame(step); };
    requestAnimationFrame(step);
  };
  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver((es) => es.forEach((en) => { if (en.isIntersecting) { setTimeout(() => sweep(en.target, 62), 250); io.unobserve(en.target); } }), { threshold: .5 });
    $$("[data-ba]").forEach((f) => { setP(f, 12); io.observe(f); });
  }

  /* ---------- Intro ---------- */
  const intro = $("#intro");
  const heroGo = () => {};
  if (intro && !document.documentElement.classList.contains("intro-seen")) {
    document.body.style.overflow = "hidden";
    let done = false;
    const end = () => {
      if (done) return; done = true;
      intro.classList.add("out");
      try { sessionStorage.setItem("mc-intro", "1"); } catch (e) {}
      setTimeout(() => { intro.remove(); document.body.style.overflow = ""; heroGo(); }, 760);
    };
    const t = setTimeout(end, 2300);
    $(".intro-skip", intro).addEventListener("click", () => { clearTimeout(t); end(); });
    intro.addEventListener("click", () => { clearTimeout(t); end(); });
  } else { if (intro) intro.remove(); heroGo(); }

  /* ---------- Estimate form: home or business, prefilled from whichever button sent you ---------- */
  const form = $("#est-form");
  const setKind = (k) => {
    if (!form) return;
    const radio = $(`input[name="kind"][value="${k}"]`, form); if (radio) radio.checked = true;
    $(".only-home", form).hidden = k === "business"; $(".only-biz", form).hidden = k !== "business";
    // Hidden questions are switched off so they're neither required nor sent
    $$(".only-home input, .only-home select", form).forEach((i) => (i.disabled = k === "business"));
    $$(".only-biz input, .only-biz select", form).forEach((i) => (i.disabled = k !== "business"));
    $$(".only-home .f-err, .only-biz .f-err", form).forEach((m) => m.remove());
  };
  if (form) {
    $$('input[name="kind"]', form).forEach((r) => r.addEventListener("change", () => setKind(r.value)));
    const q = new URLSearchParams(location.search);
    setKind(q.get("for") === "business" ? "business" : "home");
    const pkg = q.get("package") || (q.get("gift") ? "gift" : "");
    const sel = $("#f-pkg");
    if (pkg && sel && [...sel.options].some((o) => o.value === pkg)) sel.value = pkg;
    if (q.get("consult")) $("#f-notes").value = "I'd like to ask about 1:1 consulting.";
    if (q.get("gift") && !$("#f-notes").value) $("#f-notes").value = "This is a gift. It's for: ";
  }

  /* ---------- Reveals ---------- */
  if (!calm && "IntersectionObserver" in window) {
    $$(".sec-h, .std-copy, .qt-lead, .proof-side, .figures, .path, .gift-copy, .watch-head, .meet-copy, .sc, .steps li, .sp, .kt-copy, .story-copy, .night-copy, .cons-in, .ex-grid, .faq-list, .cta-in").forEach((el) => el.classList.add("rv-up"));
        const io = new IntersectionObserver((es) => es.forEach((en) => { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } }), { threshold: .01, rootMargin: "0px 0px 12% 0px" });
    $$(".rv-up").forEach((el) => io.observe(el));
  }

  /* ---------- Phone call bar: steps aside at the form and the footer ---------- */
  const bar = $("#callbar");
  if (bar && "IntersectionObserver" in window) {
    const seen = new Set();
    const io = new IntersectionObserver((es) => { es.forEach((en) => en.isIntersecting ? seen.add(en.target) : seen.delete(en.target)); bar.classList.toggle("away", seen.size > 0); document.body.classList.toggle("bar-away", seen.size > 0); });
    [$("#est-form"), $(".site-footer"), $(".cta-band")].filter(Boolean).forEach((el) => io.observe(el));
  }

  /* ---------- Phones: while the four doors are on screen, nothing floats over them ---------- */
  const arches = $(".towers");
  if (arches && "IntersectionObserver" in window) {
    new IntersectionObserver(([en]) => document.body.classList.toggle("in-hero", en.isIntersecting), { threshold: .05 }).observe(arches);
  }

  /* ---------- Estimate form: nothing incomplete or wrong gets through ----------
     Every check here runs again in the Mitchie Inbox script, so a request that skips the page is held to the same rules. */
  if (form) {
    const sum = $("#err-sum"), sent = $("#sent"), btn = $('button[type="submit"]', form), started = Date.now();
    const nameOf = (el) => { const l = el.closest("fieldset") ? $("legend", el.closest("fieldset")) : $(`label[for="${el.id}"]`); return l ? l.childNodes[0].textContent.trim() : el.name; };
    const digits = (v) => v.replace(/\D/g, "");
    const TYPO = { "gmial.com": "gmail.com", "gmai.com": "gmail.com", "gmail.co": "gmail.com", "gmail.con": "gmail.com", "gamil.com": "gmail.com", "yaho.com": "yahoo.com", "yahoo.co": "yahoo.com", "yahoo.con": "yahoo.com", "hotmial.com": "hotmail.com", "hotmail.co": "hotmail.com", "outlok.com": "outlook.com", "outlook.co": "outlook.com", "icloud.co": "icloud.com", "iclod.com": "icloud.com", "aol.co": "aol.com", "comcast.ner": "comcast.net", "verizon.ner": "verizon.net" };
    // three-digit ZIP prefixes for PA, NJ, DE, MD, DC and VA, the area Mitchie serves
    const stateOf = (z) => { const p = +z.slice(0, 3); return p >= 70 && p <= 89 ? "NJ" : p >= 150 && p <= 196 ? "PA" : p >= 197 && p <= 199 ? "DE" : p === 200 || (p >= 202 && p <= 205) ? "DC" : p >= 206 && p <= 219 ? "MD" : p === 201 || (p >= 220 && p <= 246) ? "VA" : ""; };
    const check = (el) => {
      const v = el.value.trim(), n = el.name;
      const EMPTY = { pets: "Tell us if you have pets", kind: "Choose a home or a business", zip: "Add your ZIP code", street: "Add the street address to clean", often: "Choose how often you'd like cleaning", space: "Choose the type of space", bedrooms: "Choose the number of bedrooms", bathrooms: "Choose the number of bathrooms", city: "Add your city or town" };
      if (el.type === "radio") return $(`input[name="${n}"]:checked`, form) ? "" : (EMPTY[n] || `Choose an answer for ${nameOf(el).toLowerCase()}`);
      if (el.required && !v) return EMPTY[n] || `Add your ${nameOf(el).toLowerCase()}`;
      if (!v) return "";
      if (n === "first_name" || n === "last_name") {
        if (/\d|https?:|www\.|[<>@]/i.test(v)) return `Check your ${nameOf(el).toLowerCase()}. Letters only`;
        if (v.replace(/[^a-z]/gi, "").length < 1) return `Add your ${nameOf(el).toLowerCase()}`;
      }
      if (n === "email") {
        if (!/^[A-Za-z0-9._%+'-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$/.test(v)) return "Check your email address. It should look like name@example.com";
        const dom = v.split("@")[1].toLowerCase();
        if (TYPO[dom]) return `Check your email. Did you mean ${v.split("@")[0]}@${TYPO[dom]}?`;
      }
      if (n === "phone") {
        let d = digits(v); if (d.length === 11 && d[0] === "1") d = d.slice(1);
        if (d.length !== 10) return "Add a 10-digit phone number with area code";
        if (/^[01]/.test(d) || /^(\d)\1{9}$/.test(d) || d === "1234567890") return "Check your phone number. That one isn't a working US number";
      }
      if (n === "street") {
        if (!/\d/.test(v) || !/[a-z]{2,}/i.test(v)) return "Add the house or building number and street, like 34 Darby Road";
      }
      if (n === "city" && !/^[a-z .'-]{2,}$/i.test(v)) return "Check your city or town";
      if (n === "zip") {
        const z = digits(v);
        if (!/^\d{5}(-?\d{4})?$/.test(v.replace(/\s/g, ""))) return "Add a 5-digit ZIP code";
        if (!stateOf(z)) return "That ZIP is outside the area we serve: PA, NJ, DE, MD, DC and VA. Call us and we'll see what we can do";
      }
      if (n === "sqft" && !/^\d{2,6}$/.test(digits(v))) return "Add the square feet as a number, like 3000";
      return "";
    };
    const clearErr = (el) => {
      const key = el.type === "radio" ? el.name : el.id;
      const m = document.getElementById("err-" + key); if (m) m.remove();
      if (el.type === "radio") $$(`input[name="${el.name}"]`, form).forEach((r) => r.removeAttribute("aria-describedby"));
      else { el.removeAttribute("aria-invalid"); el.setAttribute("aria-describedby", el.id === "f-photos" ? "f-photos-hint" : ""); if (!el.getAttribute("aria-describedby")) el.removeAttribute("aria-describedby"); }
    };
    const showErr = (el, msg) => {
      clearErr(el);
      const p = document.createElement("p"); p.className = "f-err";
      if (el.type === "radio") { const fs = el.closest("fieldset"); p.id = "err-" + el.name; p.textContent = msg; fs.appendChild(p); $$(`input[name="${el.name}"]`, form).forEach((r) => r.setAttribute("aria-describedby", p.id)); }
      else { p.id = "err-" + el.id; p.textContent = msg; el.after(p); el.setAttribute("aria-invalid", "true"); el.setAttribute("aria-describedby", (el.id === "f-photos" ? "f-photos-hint " : "") + p.id); }
    };
    const photoErr = () => {
      const ph = $("#f-photos"); if (!ph || !ph.files.length) return "";
      if (ph.files.length > 6) return "Choose up to 6 photos";
      for (const f of ph.files) {
        if (!/^image\//.test(f.type) && !/\.(heic|heif)$/i.test(f.name)) return `${f.name} isn't a photo. Choose JPG, PNG or HEIC files`;
        if (f.size > 15 * 1024 * 1024) return `${f.name} is over 15 MB. Choose a smaller photo`;
      }
      return "";
    };
    // shrink photos in the browser so a phone picture sends fast and fits the inbox
    const shrink = (file) => new Promise((res) => {
      const img = new Image(), url = URL.createObjectURL(file);
      img.onload = () => { const s = Math.min(1, 1600 / Math.max(img.width, img.height)); const c = document.createElement("canvas"); c.width = Math.round(img.width * s); c.height = Math.round(img.height * s); c.getContext("2d").drawImage(img, 0, 0, c.width, c.height); URL.revokeObjectURL(url); res({ name: file.name.replace(/\.\w+$/, "") + ".jpg", data: c.toDataURL("image/jpeg", 0.82).split(",")[1] }); };
      img.onerror = () => { URL.revokeObjectURL(url); res(null); };
      img.src = url;
    });
    // tidy as people go: format the phone, check a field once they leave it
    const phone = $("#f-phone");
    phone.addEventListener("blur", () => { let d = digits(phone.value); if (d.length === 11 && d[0] === "1") d = d.slice(1); if (d.length === 10) phone.value = `(${d.slice(0, 3)}) ${d.slice(3, 6)}-${d.slice(6)}`; });
    form.addEventListener("focusout", (e) => { const el = e.target; if (!el.name || el.type === "radio" || el.disabled || el.name === "website") return; if (!el.value.trim() && !el.getAttribute("aria-invalid")) return; const m = el.id === "f-photos" ? photoErr() : check(el); m ? showErr(el, m) : clearErr(el); });
    form.addEventListener("input", (e) => { if (e.target.getAttribute("aria-invalid") || e.target.type === "radio") { const m = e.target.type === "radio" ? check(e.target) : (e.target.id === "f-photos" ? photoErr() : check(e.target)); if (!m) clearErr(e.target); } });
    form.addEventListener("change", (e) => { if (e.target.id === "f-photos") { const m = photoErr(); m ? showErr(e.target, m) : clearErr(e.target); } });

    let sending = false;
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      if (sending) return;
      const bad = [], seenRadio = new Set();
      $$("input, select, textarea", form).forEach((el) => {
        if (el.disabled || el.name === "website" || el.type === "file" || el.type === "hidden") return;
        if (el.type === "radio") { if (!el.required || seenRadio.has(el.name)) return; seenRadio.add(el.name); }
        const m = check(el); if (m) bad.push({ el, msg: m }); else clearErr(el);
      });
      const pm = photoErr(); if (pm) bad.push({ el: $("#f-photos"), msg: pm });
      if (bad.length) {
        bad.forEach(({ el, msg }) => showErr(el, msg));
        sum.innerHTML = `<h3>${bad.length === 1 ? "One thing to fix" : bad.length + " things to fix"}</h3><ul>${bad.map(({ el, msg }) => `<li><a href="#${el.id || ""}" data-go="${el.id || el.name}">${msg}</a></li>`).join("")}</ul>`;
        sum.hidden = false; sum.focus();
        return;
      }
      sum.hidden = true;
      // a bot fills the hidden field or sends in under 4 seconds; both are dropped quietly
      if ($("#f-website").value || Date.now() - started < 4000) { form.hidden = true; return; }
      sending = true; btn.disabled = true; btn.textContent = "Sending…";
      const fd = new FormData(form); fd.delete("photos"); fd.delete("website");
      const fields = Object.fromEntries(fd);
      fields.zip = digits(fields.zip).slice(0, 5); fields.state = stateOf(fields.zip); fields.phone = phone.value;
      const ph = $("#f-photos"), nPhotos = ph ? ph.files.length : 0;
      const endpoint = DATA.forms && /^https:\/\/script\.google\.com\//.test(DATA.forms.endpoint || "") ? DATA.forms.endpoint : "";
      let ok = !endpoint, why = "";
      if (endpoint) {
        try {
          const photos = (await Promise.all([...ph.files].map(shrink))).filter(Boolean);
          const r = await fetch(endpoint, { method: "POST", body: JSON.stringify({ form: "estimate", fields, photos, ms: Date.now() - started, website: "" }) });
          const j = await r.json(); ok = !!j.ok; why = (j.errors || []).join(". ");
        } catch (err) { ok = false; }
      }
      const who = fields.first_name.replace(/[<>&"]/g, "");
      sent.innerHTML = endpoint
        ? (ok ? `<h3>Got it, ${who}.</h3><p>Mitchie Cleaning will be in touch within 24 hours by ${fields.reach || "phone"}.</p>` : `<h3>That didn't send.</h3><p>${why ? why.replace(/[<>&"]/g, "") + ". " : ""}Call ${DATA.contact.phone} and we'll take it from there.</p>`)
        : `<h3>Got it, ${who}.</h3><p>On the live site, this request lands in the Mitchie Inbox and your email at the same moment, and you hear back within 24 hours.</p>${nPhotos ? `<p>Your ${nPhotos} photo${nPhotos > 1 ? "s" : ""} would go with it.</p>` : ""}<p>This is a demo, so nothing was sent.</p>`;
      sent.hidden = false; sent.focus();
      if (ok) { btn.textContent = "Sent"; } else { sending = false; btn.disabled = false; btn.textContent = "Send my estimate request"; }
    });
    sum.addEventListener("click", (e) => { const a = e.target.closest("[data-go]"); if (!a) return; e.preventDefault(); const el = document.getElementById(a.dataset.go) || $(`[name="${a.dataset.go}"]`, form); if (el) el.focus(); });
  }

  /* ---------- Site Manager sheet (once it exists) ----------
     Mitchie edits a Google Sheet; the site reads its Packages tab on each visit and falls back to the
     built-in packages if the sheet is missing, slow or malformed. Columns: Name, Price, Line, Rooms, Includes (one per line), Flag, Show */
  const sid = DATA.sheet && DATA.sheet.id;
  if (sid && !/[?&]nosheet\b/.test(location.search) && $("#pk-grid")) {
    const csv = (t) => t.trim().split(/\r?\n(?=(?:[^"]*"[^"]*")*[^"]*$)/).map((l) => (l.match(/("([^"]|"")*"|[^,]*)(,|$)/g) || []).map((c) => c.replace(/,$/, "").replace(/^"|"$/g, "").replace(/""/g, '"').trim()));
    Promise.race([fetch(`https://docs.google.com/spreadsheets/d/${sid}/gviz/tq?tqx=out:csv&sheet=Packages`).then((r) => r.text()), new Promise((_, no) => setTimeout(no, 2500))])
      .then((t) => {
        const rows = csv(t).slice(1).filter((r) => r[0] && !/^false$/i.test(r[6] || ""));
        if (!rows.length) return;
        const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
        const mk = $(".sc-mark") ? $(".sc-mark").outerHTML : "", sp = $(".sc-list .spark") ? $(".sc-list .spark").outerHTML : "";
        $("#pk-grid").innerHTML = rows.map((r) => {
          const id = r[0].toLowerCase().replace(/[^a-z]+/g, "-");
          return `<article class="sc${r[5] ? " sc-pref" : ""}" data-pkg="${id}" id="pkg-${id}"><div class="sc-in"><p class="sc-top">${mk}${r[5] ? `<span class="sc-flag">${esc(r[5])}</span>` : ""}</p><h3 class="sc-name">${esc(r[0])}</h3><p class="sc-price"><small>from</small>$${(+r[1].replace(/[^\d.]/g, "")).toLocaleString()}</p><p class="sc-line">${esc(r[2])}</p><p class="sc-rooms">${esc(r[3])}</p><details class="sc-more"${r[5] ? " data-keep" : ""} open><summary>What's included</summary><ul class="sc-list">${r[4].split(/\n/).filter(Boolean).map((x) => `<li>${sp}${esc(x)}</li>`).join("")}</ul></details><a class="btn ${r[5] ? "btn-gold" : "btn-line"} sc-cta" href="estimate.html?package=${id}">Request ${esc(r[0])}</a></div></article>`;
        }).join("");
        syncMore();
      }).catch(() => {});
  }

  /* ---------- TikTok videos: tap a tile and it plays here, in TikTok's own player ---------- */
  const ttDlg = $("#tt-dlg");
  if (ttDlg) {
    document.addEventListener("click", (e) => {
      const t = e.target.closest("[data-tt]");
      if (!t || e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      const id = t.dataset.tt.replace(/\D/g, "");
      $("#tt-body").innerHTML = `<iframe src="https://www.tiktok.com/embed/v2/${id}" title="${(t.querySelector("b") || {}).textContent || "TikTok video"}" allow="autoplay; encrypted-media; fullscreen" allowfullscreen></iframe>`;
      $("#tt-open").href = t.href;
      ttDlg.showModal();
    });
    $(".tt-x", ttDlg).addEventListener("click", () => ttDlg.close());
    ttDlg.addEventListener("click", (e) => { if (e.target === ttDlg) ttDlg.close(); });
    ttDlg.addEventListener("close", () => { $("#tt-body").innerHTML = ""; });
  }

  /* ---------- Booking and payment links ----------
     Each button goes straight to Mitchie's own booking or payment page once its link is set
     (site.json, or the Links tab in the Site Manager). Until then it opens a preview note. */
  const LINKS = Object.assign({ book: "", pay: "" }, DATA.links || {});
  const okUrl = (u) => /^https:\/\//.test(u || "");
  const wireLinks = () => $$("[data-link]").forEach((a) => {
    const u = LINKS[a.dataset.link];
    if (okUrl(u)) { a.href = u; a.target = "_blank"; a.rel = "noopener"; a.removeAttribute("aria-haspopup"); }
    else { a.setAttribute("aria-haspopup", "dialog"); }
  });
  wireLinks();
  const dlg = $("#link-dlg");
  document.addEventListener("click", (e) => {
    const a = e.target.closest("[data-link]");
    if (!a || okUrl(LINKS[a.dataset.link]) || !dlg) return;
    e.preventDefault();
    $$("[data-dlg]", dlg).forEach((x) => (x.hidden = x.dataset.dlg !== a.dataset.link));
    dlg.showModal();
  });
  if (dlg) {
    $("[data-close-dlg]", dlg).addEventListener("click", () => dlg.close());
    dlg.addEventListener("click", (e) => { if (e.target === dlg) dlg.close(); });
  }
  // Links tab in the Site Manager: column A says Booking or Payment, column B holds the link
  if (sid && !/[?&]nosheet\b/.test(location.search)) {
    fetch(`https://docs.google.com/spreadsheets/d/${sid}/gviz/tq?tqx=out:csv&sheet=Links`).then((r) => r.text()).then((t) => {
      t.split(/\r?\n/).forEach((l) => { const [k, v] = l.split(",").map((c) => c.replace(/^"|"$/g, "").trim()); if (/^book/i.test(k) && okUrl(v)) LINKS.book = v; if (/^pay/i.test(k) && okUrl(v)) LINKS.pay = v; });
      wireLinks();
    }).catch(() => {});
  }

  /* ---------- Packages: what's included stays open on desktop; on phones only the Preferred package starts open ---------- */
  const mqWide = matchMedia("(min-width: 861px)");
  const syncMore = () => $$(".sc-more").forEach((d) => { d.open = mqWide.matches || d.hasAttribute("data-keep"); });
  syncMore(); (mqWide.addEventListener ? mqWide.addEventListener("change", syncMore) : mqWide.addListener(syncMore));

  /* ---------- Compare packages: all four on desktop, any two on a phone ---------- */
  const cmpA = $("#cmp-a"), cmpB = $("#cmp-b"), cmpT = $("#cmp-table");
  if (cmpA && cmpB && cmpT) {
    let lastA = cmpA.value, lastB = cmpB.value;
    const showCols = (e) => {
      // picking the same package twice swaps the other picker, so there are always two to compare
      if (cmpA.value === cmpB.value) { if (e && e.target === cmpA) cmpB.value = lastA; else cmpA.value = lastB; }
      lastA = cmpA.value; lastB = cmpB.value;
      $$("[data-col]", cmpT).forEach((c) => c.classList.toggle("off", c.dataset.col !== cmpA.value && c.dataset.col !== cmpB.value));
    };
    cmpA.addEventListener("change", showCols); cmpB.addEventListener("change", showCols); showCols();
  }

  /* ---------- Before and after slide on narrow screens: arrows, swipe on the caption, a count ---------- */
  $$("[data-car]").forEach((car) => {
    const row = $(".ba-row", car), slides = $$(".ba", car), prev = $(".car-prev", car), next = $(".car-next", car), num = $(".car-count span", car);
    const at = () => Math.round(row.scrollLeft / (slides[0].offsetWidth + 16));
    const sync = () => { const i = Math.min(slides.length - 1, Math.max(0, at())); num.textContent = i + 1; prev.disabled = i === 0; next.disabled = i === slides.length - 1; };
    const go = (d) => { const i = Math.min(slides.length - 1, Math.max(0, at() + d)); slides[i].scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "nearest", inline: "center" }); };
    prev.addEventListener("click", () => go(-1)); next.addEventListener("click", () => go(1));
    row.addEventListener("scroll", () => requestAnimationFrame(sync), { passive: true });
    // the photo itself is the wipe slider, so a sideways swipe on the caption moves to the next pair
    let x0 = null;
    slides.forEach((s) => { const cap = $("figcaption", s); if (!cap) return;
      cap.addEventListener("touchstart", (e) => { x0 = e.touches[0].clientX; }, { passive: true });
      cap.addEventListener("touchend", (e) => { if (x0 == null) return; const dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 40) go(dx < 0 ? 1 : -1); x0 = null; }, { passive: true }); });
    sync();
  });

  /* ---------- Reviews: scroll, swipe, or use the arrows ---------- */
  $$("[data-rv]").forEach((rv) => {
    const list = $(".rv-list", rv), cards = $$(".rv-card:not(.rv-all)", rv), prev = $(".rv-prev", rv), next = $(".rv-next", rv), num = $(".rv-count span", rv);
    const step = () => cards[0].offsetWidth + parseFloat(getComputedStyle(list).columnGap || 20);
    const sync = () => {
      const i = Math.min(cards.length - 1, Math.max(0, Math.round(list.scrollLeft / step())));
      num.textContent = i + 1;
      prev.disabled = list.scrollLeft < 4;
      next.disabled = list.scrollLeft + list.clientWidth >= list.scrollWidth - 4;
    };
    const smooth = () => matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth";
    prev.addEventListener("click", () => list.scrollBy({ left: -step(), behavior: smooth() }));
    next.addEventListener("click", () => list.scrollBy({ left: step(), behavior: smooth() }));
    list.addEventListener("scroll", () => requestAnimationFrame(sync), { passive: true });
    addEventListener("resize", sync);
    sync();
  });

  /* ---------- Consulting request (About page) ---------- */
  const cf = $("#cons-form");
  if (cf) {
    const cStart = Date.now(), cSum = $("#c-err-sum"), cSent = $("#c-sent"), cBtn = $('button[type="submit"]', cf);
    const err = (el, msg, key) => { const p = document.createElement("p"); p.className = "f-err"; p.id = "cerr-" + key; p.textContent = msg; if (el.tagName === "FIELDSET") { el.appendChild(p); $$("input", el).forEach((i) => i.setAttribute("aria-describedby", p.id)); } else { el.after(p); el.setAttribute("aria-invalid", "true"); el.setAttribute("aria-describedby", p.id); } };
    cf.addEventListener("submit", async (e) => {
      e.preventDefault();
      $$(".f-err", cf).forEach((m) => m.remove()); $$("[aria-invalid], .cons-help input", cf).forEach((el) => { el.removeAttribute("aria-invalid"); el.removeAttribute("aria-describedby"); });
      const bad = [], v = (id) => $("#" + id).value.trim();
      ["c-first", "c-last"].forEach((id) => { const n = id === "c-first" ? "first name" : "last name"; if (!v(id)) bad.push([id, `Add your ${n}`]); else if (/\d|https?:|www\.|[<>@]/i.test(v(id))) bad.push([id, `Check your ${n}. Letters only`]); });
      if (!v("c-email")) bad.push(["c-email", "Add your email"]);
      else if (!/^[A-Za-z0-9._%+'-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$/.test(v("c-email"))) bad.push(["c-email", "Check your email address. It should look like name@example.com"]);
      if (v("c-phone")) { let d = v("c-phone").replace(/\D/g, ""); if (d.length === 11 && d[0] === "1") d = d.slice(1); if (d.length !== 10 || /^[01]/.test(d)) bad.push(["c-phone", "Check your phone number, or leave it blank"]); }
      if (!v("c-stage")) bad.push(["c-stage", "Choose where you are with your business"]);
      if (!$$('input[name="help"]:checked', cf).length) bad.push(["c-help", "Choose at least one thing you'd like help with"]);
      if (bad.length) {
        bad.forEach(([id, msg]) => id === "c-help" ? err($(".cons-help", cf), msg, id) : err($("#" + id), msg, id));
        cSum.innerHTML = `<h3>${bad.length === 1 ? "One thing to fix" : bad.length + " things to fix"}</h3><ul>${bad.map(([id, msg]) => `<li><a href="#${id}" data-go="${id}">${msg}</a></li>`).join("")}</ul>`;
        cSum.hidden = false; cSum.focus(); return;
      }
      cSum.hidden = true;
      if ($("#c-website").value || Date.now() - cStart < 4000) { cf.hidden = true; return; }
      cBtn.disabled = true; cBtn.textContent = "Sending…";
      const fields = Object.fromEntries(new FormData(cf)); delete fields.website;
      fields.help = $$('input[name="help"]:checked', cf).map((x) => x.value).join(", ");
      const endpoint = DATA.forms && /^https:\/\/script\.google\.com\//.test(DATA.forms.endpoint || "") ? DATA.forms.endpoint : "";
      let ok = !endpoint;
      if (endpoint) { try { const r = await fetch(endpoint, { method: "POST", body: JSON.stringify({ form: "consult", fields, ms: Date.now() - cStart }) }); ok = !!(await r.json()).ok; } catch (x) { ok = false; } }
      const who = fields.first_name.replace(/[<>&"]/g, "");
      cSent.innerHTML = ok ? `<h3>Thank you, ${who}.</h3><p>${endpoint ? "Nasaa will reply within 24 hours with times and details." : "On the live site, this lands in the Mitchie Inbox and your email, and Nasaa replies within 24 hours. This is a demo, so nothing was sent."}</p>` : `<h3>That didn't send.</h3><p>Email ${DATA.contact.email} and we'll take it from there.</p>`;
      cSent.hidden = false; cSent.focus();
      cBtn.textContent = ok ? "Sent" : "Ask about consulting"; cBtn.disabled = ok;
    });
    cSum.addEventListener("click", (e) => { const a = e.target.closest("[data-go]"); if (!a) return; e.preventDefault(); const el = a.dataset.go === "c-help" ? $('input[name="help"]', cf) : $("#" + a.dataset.go); if (el) el.focus(); });
  }

  /* ---------- Join our list ---------- */
  const lf = $("#list-form");
  if (lf) lf.addEventListener("submit", async (e) => {
    e.preventDefault();
    const em = $("#l-email"), msg = $("#l-msg");
    if (!em.value.trim() || !em.checkValidity()) { em.setAttribute("aria-invalid", "true"); msg.className = "l-msg err"; msg.textContent = "Add your email address, like name@example.com."; em.focus(); return; }
    em.removeAttribute("aria-invalid");
    const fields = Object.fromEntries(new FormData(lf));
    const endpoint = DATA.forms && /^https:\/\/script\.google\.com\//.test(DATA.forms.endpoint || "") ? DATA.forms.endpoint : "";
    if (endpoint) { try { await fetch(endpoint, { method: "POST", body: JSON.stringify({ form: "list", fields }) }); } catch (err) {} }
    msg.className = "l-msg"; msg.textContent = endpoint ? "You're on the list. Thank you." : "Demo: you'd be on the list now. Nothing was sent.";
    lf.reset();
  });

  /* ---------- No one-word last lines, in every browser ----------
     Binds the last two words of a short-ending block so they wrap together.
     Screen readers read the same words; the pair stays short so the page still reflows at 320px. */
  {
    const SEL = "p, li, td, th, summary, figcaption, dd, label, blockquote, h1, h2, h3, h4, small, .gc-t, .gc-k, .gt-cap b, .sc-note, .who-list, .sc-good, .sc-warn, .sc-bad, .figures span, .btn, .tw-t, .tw-long";
    const bind = (root) => {
      root.querySelectorAll(SEL).forEach((el) => {
        if (el.dataset.nw || el.closest(".hp, .visually-hidden, .rb-track, .sc-serp, .sc-msg, .sc-og")) return;
        el.dataset.nw = "1";
        let t = el.lastChild;
        while (t && t.nodeType === 3 && !t.textContent.trim()) t = t.previousSibling;
        if (!t || t.nodeType !== 3) return;
        // In a flex or grid box, loose text and the pair would become separate items with a gap, so the text gets one wrapper first
        if (/flex|grid/.test(getComputedStyle(el).display)) { const w = document.createElement("span"); t.replaceWith(w); w.appendChild(t); }
        const m = t.textContent.match(/(\S+)(\s+)(\S+)(\s*)$/);
        if (!m || (m[1] + m[3]).length > 22 || el.textContent.trim().split(/\s+/).length < 3) return;
        const tail = t.splitText(m.index);
        const span = document.createElement("span");
        span.className = "nw";
        span.textContent = m[1] + " " + m[3];
        tail.replaceWith(span, m[4] || "");
      });
    };
    /* If a pair is wider than its box (a narrow table cell, say), let it wrap so nothing spills past the edge */
    const fit = () => document.querySelectorAll(".nw").forEach((s) => {
      s.classList.remove("nw-off");
      const box = s.parentElement, cs = getComputedStyle(box);
      const room = box.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
      const edge = box.getBoundingClientRect().right - parseFloat(cs.paddingRight) - parseFloat(cs.borderRightWidth);
      if ((room > 0 && s.offsetWidth > room) || (s.offsetWidth && s.getBoundingClientRect().right > edge + 1)) s.classList.add("nw-off");
    });
    const run = () => { bind(document); fit(); };
    run();
    let q, rq;
    new MutationObserver(() => { clearTimeout(q); q = setTimeout(run, 120); }).observe(document.body, { childList: true, subtree: true });
    addEventListener("resize", () => { clearTimeout(rq); rq = setTimeout(fit, 150); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
  }

  /* ---------- Returning clients land on their card ---------- */
  if (location.hash === "#client" && $("#client")) setTimeout(() => $("#client").focus({ preventScroll: false }), 60);

})();
