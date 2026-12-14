// Tempel di Google Sheets: Extensions > Apps Script. Baris 1 sheet: Waktu | Nama | Status | Jumlah | Ucapan
function doPost(e) {
  var d = JSON.parse(e.postData.contents);
  SpreadsheetApp.getActiveSheet().appendRow([new Date(), d.n, d.s, d.j, d.w]);
  return ContentService.createTextOutput("ok");
}
// Menampilkan buku ucapan ke semua tamu (hanya nama, status, ucapan)
function doGet() {
  var rows = SpreadsheetApp.getActiveSheet().getDataRange().getValues().slice(1)
    .filter(function (r) { return r[4]; })
    .map(function (r) { return { n: r[1], s: r[2], w: r[4] }; })
    .reverse();
  return ContentService.createTextOutput(JSON.stringify(rows)).setMimeType(ContentService.MimeType.JSON);
}
