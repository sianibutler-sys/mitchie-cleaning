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
        const io = new IntersectionObserver((es) => es.forEach((en) => { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } }), { threshold: .15, rootMargin: "0px 0px -8% 0px" });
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

  /* ---------- Estimate form ---------- */
  if (form) {
    const sum = $("#err-sum"), sent = $("#sent");
    const nameOf = (el) => { const l = el.closest("fieldset") ? $("legend", el.closest("fieldset")) : $(`label[for="${el.id}"]`); return l ? l.childNodes[0].textContent.trim() : el.name; };
    const clearErr = (el) => { el.removeAttribute("aria-invalid"); el.removeAttribute("aria-describedby"); const m = el.parentNode.querySelector(".f-err"); if (m) m.remove(); };
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      $$(".f-err", form).forEach((m) => m.remove());
      $$("[aria-invalid]", form).forEach((el) => el.removeAttribute("aria-invalid"));
      const bad = [], seenRadio = new Set();
      $$("input, select, textarea", form).forEach((el) => {
        if (el.disabled || !el.required) return;
        if (el.type === "radio") {
          if (seenRadio.has(el.name)) return; seenRadio.add(el.name);
          if (!$(`input[name="${el.name}"]:checked`, form)) bad.push({ el, msg: `Choose an answer for ${nameOf(el).toLowerCase()}` });
          return;
        }
        const v = el.value.trim();
        if (!v) bad.push({ el, msg: `Add your ${nameOf(el).toLowerCase()}` });
        else if (el.type === "email" && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v)) bad.push({ el, msg: "Check your email address. It should look like name@example.com" });
        else if (el.type === "tel" && v.replace(/\D/g, "").length < 10) bad.push({ el, msg: "Add a phone number with area code" });
      });
      const ph = $("#f-photos");
      if (ph && ph.files.length > 6) bad.push({ el: ph, msg: "Choose up to 6 photos" });
      if (bad.length) {
        bad.forEach(({ el, msg }, i) => {
          if (el.type === "radio") { const fs = el.closest("fieldset"); const p = document.createElement("p"); p.className = "f-err"; p.id = "err-" + el.name; p.textContent = msg; fs.appendChild(p); $$(`input[name="${el.name}"]`, form).forEach((r) => r.setAttribute("aria-describedby", p.id)); }
          else { const p = document.createElement("p"); p.className = "f-err"; p.id = "err-" + el.id; p.textContent = msg; el.after(p); el.setAttribute("aria-invalid", "true"); el.setAttribute("aria-describedby", p.id); }
        });
        sum.innerHTML = `<h3>${bad.length === 1 ? "One thing is missing" : bad.length + " things are missing"}</h3><ul>${bad.map(({ el, msg }) => `<li><a href="#${el.id || ""}" data-go="${el.id || el.name}">${msg}</a></li>`).join("")}</ul>`;
        sum.hidden = false; sum.focus();
        return;
      }
      sum.hidden = true;
      const fd = new FormData(form); fd.delete("photos");
      const fields = Object.fromEntries(fd);
      const nPhotos = ph ? ph.files.length : 0;
      const endpoint = DATA.forms && /^https:\/\/script\.google\.com\//.test(DATA.forms.endpoint || "") ? DATA.forms.endpoint : "";
      let ok = !endpoint;
      if (endpoint) { try { await fetch(endpoint, { method: "POST", body: JSON.stringify({ form: "estimate", fields }) }); ok = true; } catch (err) { ok = false; } }
      sent.innerHTML = endpoint
        ? (ok ? `<h3>Got it, ${fields.first_name}.</h3><p>Mitchie Cleaning will be in touch within 24 hours by ${fields.reach || "phone"}.</p>` : `<h3>That didn't send.</h3><p>Call ${DATA.contact.phone} and we'll take it from there.</p>`)
        : `<h3>Got it, ${fields.first_name}.</h3><p>On the live site, this request lands in the Mitchie Inbox and your email at the same moment, and you hear back within 24 hours.</p>${nPhotos ? `<p>Your ${nPhotos} photo${nPhotos > 1 ? "s" : ""} would go with it.</p>` : ""}<p>This is a demo, so nothing was sent.</p>`;
      sent.hidden = false; sent.focus();
    });
    sum.addEventListener("click", (e) => { const a = e.target.closest("[data-go]"); if (!a) return; e.preventDefault(); const el = document.getElementById(a.dataset.go) || $(`[name="${a.dataset.go}"]`, form); if (el) el.focus(); });
    form.addEventListener("input", (e) => { if (e.target.getAttribute("aria-invalid")) clearErr(e.target); });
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
          return `<article class="sc${r[5] ? " sc-pref" : ""}" data-pkg="${id}"><div class="sc-in"><p class="sc-top">${mk}${r[5] ? `<span class="sc-flag">${esc(r[5])}</span>` : ""}</p><h3 class="sc-name">${esc(r[0])}</h3><p class="sc-price"><small>from</small>$${(+r[1].replace(/[^\d.]/g, "")).toLocaleString()}</p><p class="sc-line">${esc(r[2])}</p><p class="sc-rooms">${esc(r[3])}</p><ul class="sc-list">${r[4].split(/\n/).filter(Boolean).map((x) => `<li>${sp}${esc(x)}</li>`).join("")}</ul><a class="btn ${r[5] ? "btn-gold" : "btn-line"} sc-cta" href="estimate.html?package=${id}">Request ${esc(r[0])}</a></div></article>`;
        }).join("");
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

  /* ---------- Returning clients land on their card ---------- */
  if (location.hash === "#client" && $("#client")) setTimeout(() => $("#client").focus({ preventScroll: false }), 60);

})();
