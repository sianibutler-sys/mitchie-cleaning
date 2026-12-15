// Mitchie Inbox: receives estimate requests from the site, checks every one, files it newest on top and emails it.
// List sign-ups go to their own tab, with no email. Consulting requests get their own tab and an email. ready to export to whatever you send offers from.
// Apps Script project "Mitchie Inbox", bound to a Google Sheet with tabs named "Estimates" and "List", a named range
// "NotifyEmail" holding the address to email, and a Drive folder for photos. Deploy as a web app: runs as the sheet owner,
// anyone can submit. The page runs the same checks first; these repeat them so nothing incomplete gets in another way.
const INBOX_ID = "";        // the Inbox sheet's id
const PHOTO_FOLDER_ID = ""; // the Drive folder for request photos
const KEYS = ["kind", "first_name", "last_name", "email", "phone", "street", "city", "state", "zip", "bedrooms", "bathrooms", "package", "pets", "space", "often", "sqft", "reach", "notes"];
const BEDS = ["Studio", "1", "2", "3", "4", "5", "6 or more"], BATHS = ["1", "1.5", "2", "2.5", "3", "3.5", "4 or more"];
const OFTEN = ["One time", "Weekly", "Several times a week", "Daily", "Not sure yet"];

function doGet() { return ContentService.createTextOutput("Mitchie Inbox is running."); }

function doPost(e) {
  let body;
  try { body = JSON.parse(e.postData.contents); } catch (err) { return reply(false, ["Something went wrong sending the form"]); }
  const f = (body && body.fields) || {};
  if (body && body.form === "list") return addToList(f);
  if (body && body.form === "consult") return addConsult(f, body);
  if (!body || body.form !== "estimate") return reply(false, ["Something went wrong sending the form"]);
  // bots: a filled hidden field, or a form sent in under 4 seconds, are dropped without a trace
  if (body.website || Number(body.ms || 0) < 4000) return reply(true);

  const errors = check(f);
  if (errors.length) return reply(false, errors);

  const ss = SpreadsheetApp.openById(INBOX_ID);
  const sh = ss.getSheetByName("Estimates");
  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    // the same person and address within 10 minutes is a double tap, not a new request
    const recent = sh.getLastRow() > 1 ? sh.getRange(2, 1, Math.min(25, sh.getLastRow() - 1), 9).getValues() : [];
    const email = String(f.email).trim().toLowerCase(), street = String(f.street).trim().toLowerCase();
    if (recent.some((r) => new Date() - new Date(r[0]) < 600000 && String(r[5]).toLowerCase() === email && String(r[7]).toLowerCase() === street)) return reply(true);
    const links = savePhotos(body.photos, `${f.first_name} ${f.last_name}`);
    const row = [new Date(), "New"].concat(KEYS.map((k) => safe(f[k]))).concat([links.join("\n")]);
    sh.insertRowBefore(2);
    sh.getRange(2, 1, 1, row.length).setValues([row]);
    notify(ss, sh, row, f, links);
    confirmEstimate(ss, f, links);
  } finally { lock.releaseLock(); }
  return reply(true);
}

function check(f) {
  const v = (k) => String(f[k] == null ? "" : f[k]).trim();
  const e = [];
  const biz = v("kind") === "business";
  if (["home", "business"].indexOf(v("kind")) === -1) e.push("Choose a home or a business");
  ["first_name", "last_name"].forEach((k) => { if (!v(k) || /\d|https?:|www\.|[<>@]/i.test(v(k)) || v(k).length > 60) e.push(`Check the ${k.replace("_", " ")}`); });
  if (!/^[A-Za-z0-9._%+'-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$/.test(v("email"))) e.push("Check the email address");
  let d = v("phone").replace(/\D/g, ""); if (d.length === 11 && d[0] === "1") d = d.slice(1);
  if (d.length !== 10 || /^[01]/.test(d) || /^(\d)\1{9}$/.test(d)) e.push("Check the phone number");
  if (!/\d/.test(v("street")) || !/[a-z]{2,}/i.test(v("street"))) e.push("Add the street address");
  if (!/^[a-z .'-]{2,}$/i.test(v("city"))) e.push("Add the city or town");
  if (!/^\d{5}$/.test(v("zip")) || !stateOf(v("zip"))) e.push("The ZIP code is missing or outside the area we serve");
  if (biz) {
    if (!v("space")) e.push("Choose the type of space");
    if (OFTEN.indexOf(v("often")) === -1) e.push("Choose how often");
    if (v("sqft") && !/^\d{2,6}$/.test(v("sqft").replace(/\D/g, ""))) e.push("Check the square feet");
  } else {
    if (BEDS.indexOf(v("bedrooms")) === -1) e.push("Choose the bedrooms");
    if (BATHS.indexOf(v("bathrooms")) === -1) e.push("Choose the bathrooms");
    if (["yes", "no"].indexOf(v("pets")) === -1) e.push("Answer whether there are pets");
  }
  if (v("notes").length > 2000) e.push("Shorten the notes");
  return e;
}

function stateOf(z) {
  const p = +String(z).slice(0, 3);
  return p >= 70 && p <= 89 ? "NJ" : p >= 150 && p <= 196 ? "PA" : p >= 197 && p <= 199 ? "DE" : p === 200 || (p >= 202 && p <= 205) ? "DC" : p >= 206 && p <= 219 ? "MD" : p === 201 || (p >= 220 && p <= 246) ? "VA" : "";
}

function savePhotos(photos, who) {
  if (!PHOTO_FOLDER_ID || !Array.isArray(photos)) return [];
  const folder = DriveApp.getFolderById(PHOTO_FOLDER_ID);
  return photos.slice(0, 6).filter((p) => p && p.data && p.data.length < 4000000).map((p, i) => {
    const blob = Utilities.newBlob(Utilities.base64Decode(p.data), "image/jpeg", `${who} ${new Date().toISOString().slice(0, 10)} ${i + 1}.jpg`);
    return folder.createFile(blob).getUrl();
  });
}

function notify(ss, sh, row, f, links) {
  const to = String(ss.getRangeByName("NotifyEmail").getValue() || "").trim();
  if (!to || PropertiesService.getScriptProperties().getProperty("RESEND_KEY")) return; // with Resend on, the designed alert goes out instead
  const heads = sh.getRange(1, 1, 1, row.length).getValues()[0];
  const lines = heads.map((h, i) => (i < 2 || row[i] === "" ? null : `${h}: ${row[i]}`)).filter(Boolean);
  const who = `${f.first_name} ${f.last_name}`.trim();
  MailApp.sendEmail({ to, replyTo: String(f.email), subject: `New estimate request (${f.kind}, ${f.city} ${f.state}): ${who}`,
    body: `${lines.join("\n")}\n\nReply to this email to answer ${who} directly.\nEverything is also saved in the Inbox: ${ss.getUrl()}` });
}

// Consulting requests: their own tab, and an email so Nasaa can reply with times
function addConsult(f, body) {
  if (body.website || Number(body.ms || 0) < 4000) return reply(true);
  const v = (k) => String(f[k] == null ? "" : f[k]).trim(), e = [];
  ["first_name", "last_name"].forEach((k) => { if (!v(k) || /\d|https?:|www\.|[<>@]/i.test(v(k))) e.push(`Check the ${k.replace("_", " ")}`); });
  if (!/^[A-Za-z0-9._%+'-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$/.test(v("email"))) e.push("Check the email address");
  if (!v("stage")) e.push("Choose where you are with your business");
  if (!v("help")) e.push("Choose at least one thing you'd like help with");
  if (e.length) return reply(false, e);
  const ss = SpreadsheetApp.openById(INBOX_ID), sh = ss.getSheetByName("Consulting");
  sh.insertRowBefore(2);
  sh.getRange(2, 1, 1, 8).setValues([[new Date(), "New", safe(f.first_name), safe(f.last_name), safe(f.email), safe(f.phone), safe(f.stage), safe(f.help) + (v("notes") ? "\n" + safe(f.notes) : "")]]);
  const to = String(ss.getRangeByName("NotifyEmail").getValue() || "").trim();
  if (to) MailApp.sendEmail({ to, replyTo: v("email"), subject: `Consulting request: ${v("first_name")} ${v("last_name")}`,
    body: `${v("first_name")} ${v("last_name")}\n${v("email")}${v("phone") ? "\n" + v("phone") : ""}\nWhere they are: ${v("stage")}\nHelp with: ${v("help")}\n${v("notes")}\n\nReply to this email to answer them directly.` });
  resend("consult", v("email"), "Your consulting request is in", { first_name: v("first_name"), stage: v("stage"), topic: v("help") }, to);
  return reply(true);
}

function addToList(f) {
  const email = String(f.email || "").trim().toLowerCase();
  if (!/^[A-Za-z0-9._%+'-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$/.test(email)) return reply(false, ["Check the email address"]);
  const sh = SpreadsheetApp.openById(INBOX_ID).getSheetByName("List");
  const known = sh.getLastRow() > 1 ? sh.getRange(2, 4, sh.getLastRow() - 1, 1).getValues().flat().map(String) : [];
  if (known.indexOf(email) === -1) {
    sh.appendRow([new Date(), safe(f.first_name), safe(f.last_name), safe(email)]);
    resend("list", email, `You're on the Mitchie list`, { first_name: f.first_name || "there", unsubscribe: "mailto:service@mitchiecleaning.com?subject=Leave%20the%20list" });
  }
  return reply(true);
}

function safe(v) { const s = v == null ? "" : String(v).trim().slice(0, 2000); return /^[=+\-@]/.test(s) ? "'" + s : s; }
function reply(ok, errors) { return ContentService.createTextOutput(JSON.stringify({ ok, errors: errors || [] })).setMimeType(ContentService.MimeType.JSON); }

// ---------- Confirmation emails through Resend ----------
// Script properties: RESEND_KEY (from resend.com, Free plan: 3,000 emails a month, 100 a day) and RESEND_FROM,
// for example "Mitchie Cleaning <hello@mitchiecleaning.com>" once the domain is verified in Resend.
// The templates live on the site at /emails/<name>.html; {{placeholders}} are filled here. With no key set, nothing sends.
const SITE = "https://mitchie-cleaning.pages.dev"; // becomes https://mitchiecleaning.com at launch
function resend(name, to, subject, vars, replyTo) {
  const props = PropertiesService.getScriptProperties(), key = props.getProperty("RESEND_KEY"), from = props.getProperty("RESEND_FROM");
  if (!key || !from || !to) return;
  try {
    const esc = (x) => String(x == null ? "" : x).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
    const tpl = UrlFetchApp.fetch(`${SITE}/emails/${name}.html`).getContentText();
    const fill = (t) => t.replace(/\{\{(\w+)\}\}/g, (m, k) => (k in vars ? esc(vars[k]) : ""));
    UrlFetchApp.fetch("https://api.resend.com/emails", { method: "post", contentType: "application/json", muteHttpExceptions: true,
      headers: { Authorization: "Bearer " + key },
      payload: JSON.stringify({ from, to: [to], subject: fill(subject), html: fill(tpl), reply_to: replyTo || undefined }) });
  } catch (err) { console.error("Resend " + name + ": " + err); } // a failed confirmation never blocks the request itself
}

function confirmEstimate(ss, f, links) {
  const v = (k) => String(f[k] == null ? "" : f[k]).trim(), biz = v("kind") === "business";
  const reach = { call: "a call", text: "text", email: "email" }[v("reach")] || "phone";
  const size = biz ? [v("space"), v("often"), v("sqft") ? v("sqft") + " sq ft" : ""].filter(Boolean).join(", ")
    : `${v("bedrooms")} bedroom${v("bedrooms") === "1" ? "" : "s"}, ${v("bathrooms")} bathroom${v("bathrooms") === "1" ? "" : "s"}`;
  const vars = { first_name: v("first_name"), last_name: v("last_name"), space_word: biz ? "space" : "home", reach, phone: v("phone"),
    ref: Utilities.formatDate(new Date(), "America/New_York", "MMM d, h:mm a"), kind_line: (biz ? "Business" : "Home") + (v("package") ? " · " + v("package") : ""),
    street: v("street"), city: v("city"), state: v("state"), zip: v("zip"), size_line: size, pets: v("pets") === "yes" ? "Yes" : "No",
    photos: links.length ? links.length + " attached" : "None", notes: v("notes") || "None", inbox_url: ss.getUrl() };
  const owner = String(ss.getRangeByName("NotifyEmail").getValue() || "").trim();
  resend("estimate", v("email"), "We got your estimate request", vars, owner);
  resend("alert", owner, `New estimate: ${vars.first_name} ${vars.last_name}, ${vars.city} ${vars.state}`, vars, v("email"));
}
