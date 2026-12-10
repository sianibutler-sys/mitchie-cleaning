// Mitchie Inbox: receives estimate requests from the site, files each one newest on top, and emails it.
// List sign-ups go to their own tab, with no email, ready to export to whatever you send offers from.
// Apps Script project "Mitchie Inbox", bound to a Google Sheet with tabs named "Estimates" and "List" and a named
// range "NotifyEmail" holding the address to email. Deploy as a web app: runs as the sheet owner, anyone can submit.
const INBOX_ID = ""; // the Inbox sheet's id
const KEYS = ["kind", "first_name", "last_name", "email", "phone", "address", "rooms", "package", "pets", "space", "often", "reach", "notes"];

function doGet() { return ContentService.createTextOutput("Mitchie Inbox is running."); }

function doPost(e) {
  let body;
  try { body = JSON.parse(e.postData.contents); } catch (err) { return reply(false); }
  const f = (body && body.fields) || {};
  if (body && body.form === "list") return addToList(f);
  if (!body || body.form !== "estimate" || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(String(f.email || ""))) return reply(false);
  const ss = SpreadsheetApp.openById(INBOX_ID);
  const sh = ss.getSheetByName("Estimates");
  const row = [new Date(), "New"].concat(KEYS.map((k) => safe(f[k])));
  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    sh.insertRowBefore(2);
    sh.getRange(2, 1, 1, row.length).setValues([row]);
  } finally { lock.releaseLock(); }
  const to = String(ss.getRangeByName("NotifyEmail").getValue() || "").trim();
  if (to) {
    const heads = sh.getRange(1, 1, 1, row.length).getValues()[0];
    const lines = heads.map((h, i) => (i < 2 || row[i] === "" ? null : `${h}: ${row[i]}`)).filter(Boolean);
    const who = `${f.first_name || ""} ${f.last_name || ""}`.trim() || f.email;
    MailApp.sendEmail({ to, replyTo: String(f.email), subject: `New estimate request (${f.kind || "home"}): ${who}`,
      body: `${lines.join("\n")}\n\nReply to this email to answer ${who} directly.\nEverything is also saved in the Inbox: ${ss.getUrl()}` });
  }
  return reply(true);
}

function addToList(f) {
  const email = String(f.email || "").trim().toLowerCase();
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) return reply(false);
  const sh = SpreadsheetApp.openById(INBOX_ID).getSheetByName("List");
  const known = sh.getLastRow() > 1 ? sh.getRange(2, 4, sh.getLastRow() - 1, 1).getValues().flat().map(String) : [];
  if (known.indexOf(email) === -1) sh.appendRow([new Date(), safe(f.first_name), safe(f.last_name), safe(email)]);
  return reply(true);
}

function safe(v) { const s = v == null ? "" : String(v).trim().slice(0, 2000); return /^[=+\-@]/.test(s) ? "'" + s : s; }
function reply(ok) { return ContentService.createTextOutput(JSON.stringify({ ok })).setMimeType(ContentService.MimeType.JSON); }
