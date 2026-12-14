const C = window.CONFIG;
const $ = s => document.querySelector(s);
const $$ = s => document.querySelectorAll(s);
history.scrollRestoration = "manual";
scrollTo(0, 0);

$$("[data-t]").forEach(e => e.textContent = C[e.dataset.t]);
$$("[data-img]").forEach(e => e.src = C.images[e.dataset.img]);
$$(".daun").forEach(e => e.style.backgroundImage = `url("${C.images.door}")`);

// Nama tamu dari /nadine atau ?to=Nadine
let slug = new URLSearchParams(location.search).get("to");
if (!slug && location.protocol !== "file:") {
  slug = location.pathname.split("/").filter(Boolean).pop();
  if (slug === "index.html") slug = "";
  try { slug = decodeURIComponent(slug || ""); } catch { slug = ""; }
}
if (slug) {
  const nama = slug.replace(/[-_]+/g, " ").replace(/\b\w/g, h => h.toUpperCase());
  $("#tamu").textContent = nama;
  $("#rsvp").nama.value = nama;
}

const musik = C.musik ? new Audio(C.musik) : null;
if (musik) musik.loop = true;

$("#buka").onclick = () => {
  const cover = $("#cover");
  cover.classList.add("buka");
  if (musik) { musik.play().catch(() => {}); $("#suara").hidden = false; }
  setTimeout(() => cover.classList.add("masuk"), 1200);
  setTimeout(() => $("#hero").classList.add("masuk"), 1900);
  setTimeout(() => { cover.hidden = true; document.body.classList.remove("terkunci"); }, 3100);
};
$("#suara").onclick = () => musik.paused ? musik.play() : musik.pause();
$("#ulang").onclick = () => location.reload();

// Paralaks dan muncul dari bawah
if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
  addEventListener("scroll", () => requestAnimationFrame(() => {
    if (scrollY < innerHeight * 1.2)
      $$("[data-speed]").forEach(e => e.style.transform = `translate3d(0,${scrollY * e.dataset.speed}px,0)`);
  }), { passive: true });
}
const lihat = new IntersectionObserver(list => list.forEach(x => {
  if (x.isIntersecting) x.target.classList.add("tampil");
}), { threshold: 0.1 });
$$(".rise").forEach(e => lihat.observe(e));

// Hitung mundur
function hitung() {
  const s = Math.max(0, Math.floor((new Date(C.mulai) - Date.now()) / 1000));
  const d = { Hari: s / 86400, Jam: s / 3600 % 24, Menit: s / 60 % 60, Detik: s % 60 };
  $("#hitung").innerHTML = Object.entries(d).map(([k, v]) => `<div><b>${Math.floor(v)}</b>${k}</div>`).join("");
}
hitung();
setInterval(hitung, 1000);

$("#maps").href = C.maps;
$("#kalender").href = "https://calendar.google.com/calendar/render?" + new URLSearchParams({
  action: "TEMPLATE", text: "Pawiwahan " + C.judul, dates: C.kalender, location: C.alamat
});

// Amplop digital
$("#amplop").hidden = !C.rekening.length;
C.rekening.forEach(r => {
  const box = document.createElement("div");
  box.textContent = `${r.bank} ${r.nomor} a.n. ${r.nama} `;
  const b = document.createElement("button");
  b.textContent = "Salin";
  b.onclick = () => navigator.clipboard.writeText(r.nomor).then(() => b.textContent = "Tersalin");
  box.append(b);
  $("#rekening").append(box);
});

// RSVP dan ucapan
async function muatUcapan() {
  if (!C.rsvpUrl) return;
  try {
    const data = await (await fetch(C.rsvpUrl)).json();
    $("#ucapan").replaceChildren(...data.map(u => {
      const box = document.createElement("div");
      const b = document.createElement("strong");
      b.textContent = u.nama;
      box.append(b, document.createElement("br"), String(u.ucapan));
      return box;
    }));
  } catch {}
}
muatUcapan();

$("#rsvp").onsubmit = async e => {
  e.preventDefault();
  const form = e.target, info = $("#info");
  if (!C.rsvpUrl) { info.textContent = "RSVP belum aktif."; return; }
  const tombol = form.querySelector("button");
  tombol.disabled = true;
  info.textContent = "Mengirim...";
  try {
    const res = await fetch(C.rsvpUrl, { method: "POST", body: JSON.stringify(Object.fromEntries(new FormData(form))) });
    if (!(await res.json()).ok) throw 0;
    info.textContent = "Terima kasih, konfirmasi sudah terkirim.";
    form.ucapan.value = "";
    muatUcapan();
  } catch {
    info.textContent = "Gagal mengirim, silakan coba lagi.";
  }
  tombol.disabled = false;
};
