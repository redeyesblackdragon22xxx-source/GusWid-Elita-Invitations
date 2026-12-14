"""Buat daftar link per tamu.
Pakai: python tools/buat-link-tamu.py https://domainkamu.com tamu.txt
tamu.txt berisi satu nama per baris. Hasil: tools/daftar-link.csv (buka di Excel / Sheets)."""
import csv, re, sys
base = sys.argv[1].rstrip("/"); src = sys.argv[2]
rows, seen = [], set()
for nama in open(src, encoding="utf-8").read().splitlines():
    nama = nama.strip()
    if not nama: continue
    slug = re.sub(r"[^a-z0-9]+", "-", nama.lower()).strip("-"); n = slug; i = 2
    while n in seen: n = f"{slug}-{i}"; i += 1
    seen.add(n); rows.append([nama, f"{base}/{n}", "belum dikirim"])
with open("tools/daftar-link.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["Nama", "Link", "Status kirim"]); w.writerows(rows)
print(len(rows), "link dibuat -> tools/daftar-link.csv")
