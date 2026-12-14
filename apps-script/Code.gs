// Kolom sheet "RSVP": Waktu | Nama | Status | Jumlah | Ucapan | ID | Token
function sheet() {
  const ss = SpreadsheetApp.getActive();
  return ss.getSheetByName("RSVP") || ss.insertSheet("RSVP");
}
function json(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
const aman = v => String(v || "").slice(0, 500).replace(/^[=+\-@]/, "'$&");

function doPost(e) {
  const d = JSON.parse(e.postData.contents);
  const kunci = LockService.getScriptLock();
  kunci.waitLock(10000);
  try {
    const s = sheet();
    if (d.aksi === "tambah") {
      const id = Utilities.getUuid();
      s.appendRow([new Date(), aman(d.nama), aman(d.hadir), aman(d.jumlah), aman(d.ucapan), id, String(d.token)]);
      return json({ ok: 1, id: id });
    }
    // ubah/hapus: ID dan token harus cocok (hanya pengirimnya)
    const rows = s.getDataRange().getValues();
    for (let i = 0; i < rows.length; i++) {
      if (d.id && d.token && rows[i][5] === d.id && String(rows[i][6]) === String(d.token)) {
        if (d.aksi === "ubah") s.getRange(i + 1, 5).setValue(aman(d.ucapan));
        else if (d.aksi === "hapus") s.deleteRow(i + 1);
        return json({ ok: 1 });
      }
    }
    return json({ ok: 0 });
  } finally {
    kunci.releaseLock();
  }
}

function doGet() {
  return json(sheet().getDataRange().getValues()
    .filter(r => r[0] instanceof Date && r[5])
    .slice(-100).reverse()
    .map(r => ({ id: r[5], waktu: r[0], nama: r[1], hadir: r[2], ucapan: r[4] })));
}
