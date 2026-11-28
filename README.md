<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/img/logo-white.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/img/logo.png">
  <img src="assets/img/logo.png" alt="ASJ Autoparts" width="320">
</picture>

### Spare part tepat, kendaraan kembali melaju.

Website katalog resmi **ASJ Autoparts**, toko spare part mobil & truk dengan 1.200+ produk.

[![Kunjungi Website](https://img.shields.io/badge/Kunjungi_Website-ff5b1a?style=for-the-badge&logo=googlechrome&logoColor=white)](https://nelsonrenalt.github.io/asj-autoparts/)
[![Shopee](https://img.shields.io/badge/Shopee-ee4d2d?style=for-the-badge&logo=shopee&logoColor=white)](https://shopee.co.id/molycuteguy)
[![Tokopedia](https://img.shields.io/badge/Tokopedia-03ac0e?style=for-the-badge&logoColor=white)](https://www.tokopedia.com/asj-autoparts)
[![TikTok Shop](https://img.shields.io/badge/TikTok_Shop-111111?style=for-the-badge&logo=tiktok&logoColor=white)](https://vt.tiktok.com/ZSsh4mmS2/)

<br>

<img src="docs/preview.jpg" alt="Tampilan website ASJ Autoparts" width="900">

</div>

---

## Fitur

| Fitur | Keterangan |
|---|---|
| **Pencarian pintar** | Paham istilah bengkel, misalnya *laher = bearing*, *kampas = brake pad*, *fan belt = tali kipas* |
| **Filter lengkap** | Kategori, merk kendaraan (Mitsubishi, Toyota, Daihatsu, Isuzu, Suzuki, Hino), merk part, dan ketersediaan stok |
| **Beli langsung** | Setiap produk terhubung ke Shopee, Tokopedia, dan TikTok Shop |
| **Status toko real-time** | Menampilkan *buka / tutup* sesuai jam operasional (WIB) |
| **Mobile-first** | Nyaman dipakai di HP: tombol besar, filter geser, galeri bisa di-swipe |
| **Ramah pengguna (HCI)** | Navigasi keyboard, kontras warna jelas, tombol *Back* berfungsi, link produk bisa dibagikan |
| **SEO Google** | 1.248 halaman produk + 270-an halaman kata kunci (mis. *Kampas Rem Daimaru*, *Filter Oli Isuzu Panther*, *Spare Part Colt Diesel*) + `sitemap.xml` + data terstruktur (Product, ItemList, Breadcrumb) agar mudah ditemukan di Google |
| **Ringan & gratis** | Website statis tanpa server, di-hosting gratis di GitHub Pages |

## Teknologi

HTML · CSS · JavaScript (tanpa framework) · Python (pengolah data produk) · GitHub Pages

Tipografi: **Archivo** (judul) & **Manrope** (teks)

## Struktur

```
asj-autoparts/
├── index.html               Halaman utama
├── assets/
│   ├── css/style.css        Tampilan
│   ├── js/config.js         Pengaturan toko (jam buka, link marketplace)
│   ├── js/app.js            Logika katalog
│   └── img/                 Logo & ikon
├── data/products.json       Data produk (otomatis dari export Shopee)
├── produk/                  Halaman per produk untuk Google (otomatis)
├── cari/                    Halaman kata kunci: jenis part, merek, kendaraan (otomatis)
├── sitemap.xml              Daftar halaman untuk Google (otomatis)
└── tools/
    ├── build_products.py    Export Shopee → products.json
    ├── build_pages.py       products.json → halaman produk + sitemap
    └── seo_pages.py         Daftar jenis part & kendaraan untuk halaman kata kunci
```

Halaman `cari/` dibuat otomatis untuk setiap kata kunci yang punya minimal 3 produk. Untuk menambah jenis part atau kendaraan baru, tambahkan nama dan polanya di `PART_TYPES` atau `VEHICLES` pada `tools/seo_pages.py`, lalu jalankan `python tools/build_pages.py`.

## Memperbarui produk

1. **Shopee Seller Centre → Produk Saya → Update Massal**, lalu download *Info Dasar*, *Info Penjualan*, dan *Info Media*.
2. Simpan semua file `.xlsx` dalam satu folder, lalu jalankan:
   ```bash
   pip install python-calamine
   python tools/build_products.py "C:\path\ke\folder\export"
   ```
3. Unggah perubahan:
   ```bash
   git add .
   git commit -m "Update produk"
   git push
   ```
   Website otomatis ter-update dalam 1–2 menit.

> Jika mengubah `style.css` atau `app.js`, naikkan juga angka `?v=` di `index.html` agar pengunjung langsung mendapat versi terbaru.

## Mengubah info toko

Edit `assets/js/config.js` untuk mengganti jam operasional atau link marketplace.

## Menjalankan di komputer

```bash
python -m http.server 8000
```
Buka <http://localhost:8000>

---

<div align="center">

**ASJ Autoparts** · Jember, Jawa Timur · Senin – Sabtu, 08.00 – 17.00 WIB

</div>
