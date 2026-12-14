function sheet() {
  const ss = SpreadsheetApp.getActive();
  return ss.getSheetByName("RSVP") || ss.insertSheet("RSVP");
}
function json(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
function doPost(e) {
  const d = JSON.parse(e.postData.contents);
  const aman = v => String(v || "").slice(0, 300).replace(/^[=+\-@]/, "'$&");
  sheet().appendRow([new Date(), aman(d.nama), aman(d.status), aman(d.jumlah), aman(d.ucapan)]);
  return json({ ok: true });
}
function doGet() {
  return json(sheet().getDataRange().getValues()
    .filter(r => r[0] instanceof Date && r[4])
    .slice(-50).reverse()
    .map(r => ({ nama: r[1], ucapan: r[4] })));
}
