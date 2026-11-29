/**
 * Divyesh Eye Hospital website forms → Google Sheet + Gmail.
 *
 * Setup (10 minutes, from the hospital Google account divyesheyehospital98@gmail.com):
 * 1. Open sheets.new. Name the sheet "DEH Website Requests".
 * 2. Extensions → Apps Script. Delete what is there and paste this whole file. Save.
 * 3. Deploy → New deployment → type "Web app".
 *      Execute as: Me.  Who has access: Anyone.  Deploy. Allow the permissions it asks for.
 * 4. Copy the Web app URL (ends in /exec).
 * 5. Paste it into src/clinic.json as "form_endpoint", run  python3 src/build.py,  and redeploy the site.
 * Test once from the live Contact page. A row should appear in the "Appointments" tab and an email should arrive.
 *
 * The sheet holds patient names and phone numbers. Keep it private to the hospital account. Do not share it by link.
 */
const NOTIFY_EMAIL = 'divyesheyehospital98@gmail.com';

function doPost(e) {
  const p = (e && e.parameter) || {};
  if (p.website) return reply_({ ok: true }); // spam trap filled in: ignore silently

  const isFeedback = p.kind === 'feedback';
  const tab = isFeedback ? 'Feedback' : 'Appointments';
  const cols = isFeedback
    ? ['Received', 'Name', 'Mobile', 'Message', 'Language', 'Page', 'Action taken']
    : ['Received', 'Name', 'Mobile', 'Age', 'Problem', 'Preferred day', 'Preferred time', 'Message', 'Language', 'Page', 'Status'];
  const vals = isFeedback
    ? [p.name, p.mobile, p.message, p.lang, p.page, '']
    : [p.name, p.mobile, p.age, p.problem, p.day, p.time, p.message, p.lang, p.page, 'New'];

  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sh = ss.getSheetByName(tab) || ss.insertSheet(tab);
  if (sh.getLastRow() === 0) { sh.appendRow(cols); sh.setFrozenRows(1); }
  const clean = vals.map(function (v) { return String(v || '').slice(0, 2000); });
  // keep phone numbers as text so leading digits are not lost
  sh.appendRow([new Date()].concat(clean.map(function (v, i) { return i === 1 && v ? "'" + v : v; })));

  const subject = isFeedback
    ? 'Website feedback for Dr Divyesh Shah'
    : 'Appointment request: ' + (p.name || 'no name') + ' (' + (p.problem || '') + ')';
  const body = cols.slice(1).map(function (c, i) { return c + ': ' + (clean[i] || '-'); }).join('\n');
  MailApp.sendEmail(NOTIFY_EMAIL, subject, body);
  return reply_({ ok: true });
}

function reply_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
