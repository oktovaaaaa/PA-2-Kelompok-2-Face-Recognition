# VIDENTI — Video Promosi (±32 detik, 1920×1080)

Hasil akhir: `out/VIDENTI_Promo_30s.mp4`

## Storyboard
| Waktu | Scene | Isi |
|---|---|---|
| 0.0–3.8 | Hook | Karakter 3D bingung: "Titip absen? Pakai foto teman? Wajah dari layar HP?" → dicoret → "Tidak di VIDENTI." |
| 3.8–10.2 | Face Anti-Spoofing | Layar *Verifikasi Wajah* mencoba foto cetak, wajah di layar HP, dan video rekaman → semuanya **ABSENSI DITOLAK** |
| 10.2–16.8 | Liveness Detection | Wajah asli mengikuti instruksi acak (menoleh kiri/kanan/atas/depan) → **Memindai Wajah Berhasil!** + lokasi valid |
| 16.8–22.6 | Aplikasi Mobile | Carousel 3D screenshot asli aplikasi + fitur (absen wajah, geolokasi, slip gaji, izin/sanksi/bonus) |
| 22.6–27.2 | Dashboard Web | Mockup laptop dashboard admin + payroll, laporan, monitoring, sanksi & bonus |
| 27.2–32.5 | End card | Logo, "Wajah Asli. Absensi Pasti.", tombol download, www.videnti.web.id |

## Render ulang
```bash
cd promo
npm install                      # three.js untuk karakter 3D
python audio.py                  # musik + SFX -> out/soundtrack.wav
python render.py stills 5 12 31  # cek frame tertentu -> stills/
python render.py video           # -> out/videnti_silent.mp4
ffmpeg -i out/videnti_silent.mp4 -i out/soundtrack.wav -c:v copy -c:a aac -shortest out/VIDENTI_Promo_30s.mp4
```
Butuh: Python (`playwright`, `numpy`, `imageio-ffmpeg`) dan Google Chrome / Edge terpasang.
Teks & timing diubah di `index.html` (konstanta `T2..T6`, `ATT`, `STEP`, `OK`); kalau timing diubah, samakan juga di `audio.py`.
Buka `index.html` lewat server lokal (`python -m http.server`) untuk preview animasi langsung di browser.
