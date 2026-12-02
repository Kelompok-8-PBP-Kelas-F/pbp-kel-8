# Thrift.io

## Anggota Kelompok

| No | Nama | NPM |
| :-: | :--- | :--- |
| 1 | Luthfi Ahmad Fadhlan | 2506617203 |
| 2 | Maulana Farrel Arvindra | 2506552802 |
| 3 | Muhammad Nabil Hariri | 2506602302 |
| 4 | Marclay Ardell Taufiqurrachman Harahap | 2506621024 |
| 5 | Razan Alif Azhima | 2506632942 |

---

## Deskripsi Aplikasi

**Thrift.io** adalah aplikasi web berbasis Django yang mengusung konsep *slow fashion* dan *conscious shopping*. Aplikasi ini lahir dari keresahan terhadap tingginya limbah tekstil akibat budaya *fast fashion* serta belum terintegrasinya ruang bagi para pegiat *thrifting* (pasar barang *preloved* layak pakai) dalam satu ekosistem yang nyaman.

Selain berfungsi sebagai *marketplace* jual-beli barang *preloved*, Thrift.io juga menjadi pusat komunitas bagi para pecinta mode melalui fitur pemetaan acara *thrifting* terdekat, kurasi berita mode terkini, forum diskusi komunitas, hingga kanvas *outfit builder* interaktif untuk memadupadankan pakaian.

### Manfaat bagi Masyarakat

- **Mengurangi Limbah Tekstil & Mendorong Gaya Hidup Berkelanjutan:** Memperpanjang siklus pakai pakaian layak pakai agar tidak berakhir menjadi limbah, sekaligus mengedukasi masyarakat mengenai pentingnya *slow fashion*.
- **Akses Mode Berkualitas yang Lebih Terjangkau:** Membantu masyarakat menemukan pakaian unik dan layak pakai dengan harga ramah di kantong, serta membuka peluang ekonomi bagi individu atau pegiat *thrift shop* untuk menjual koleksi *preloved* mereka.
- **Membangun Ekosistem Komunitas *Thrifting*:** Memudahkan pengguna menemukan bazar atau *swap meet* lokal di sekitar mereka, bertukar tips *styling* dan perawatan pakaian di forum, serta bereksperimen memadupadankan gaya melalui *outfit builder* sebelum berbelanja.

---

## Tautan Deployment & Desain

- **Deployment PWS (Pacil Web Service):** [https://luthfi-ahmad51-thriftio.pws.cs.ui.ac.id/](https://luthfi-ahmad51-thriftio.pws.cs.ui.ac.id/)
- **Desain UI/UX (Figma):** [Thrift.io — Figma Design](https://www.figma.com/design/H6BsfK1mgTE7RZRbtNPSYi/Thrift.io?node-id=0-1&t=b8UrwCFTw3Zfaf9H-1)

---

## Daftar Modul & Pembagian Kerja

| No | Modul | Penanggung Jawab (PIC) | Deskripsi Singkat |
| :-: | :--- | :--- | :--- |
| 1 | **Autentikasi & Profil Pengguna** | Marclay Ardell Taufiqurrachman Harahap | Registrasi, login, logout, serta manajemen profil pengguna berbasis sistem autentikasi Django. |
| 2 | **Preloved Items Marketplace** | Muhammad Nabil Hariri *(Seller)* & Luthfi Ahmad Fadhlan *(Buyer)* | CRUD daftar barang *preloved*, pencarian, filter kategori, wishlist, pengelolaan toko penjual, serta alur transaksi/keranjang belanja. |
| 3 | **Fashion/Thrifting Event Near You** | Razan Alif Azhima | Pemetaan interaktif dan daftar acara *fashion* (bazar, pameran, *swap meet*) di sekitar pengguna lengkap dengan pencarian koordinat otomatis. |
| 4 | **Fashion News** | Marclay Ardell Taufiqurrachman Harahap | Agregasi dan kurasi artikel atau berita terbaru seputar *slow fashion*, *thrifting*, dan tren mode. |
| 5 | **Fashion Forum** | Maulana Farrel Arvindra | Wadah diskusi komunitas untuk membuat *thread*, membalas komentar, berbagi tips *styling*, perawatan pakaian, dan diskusi *sustainable fashion*. |
| 6 | **Outfit Builder from Photos** | Razan Alif Azhima | Kanvas virtual interaktif bagi pengguna untuk mengunggah foto pakaian dan memadupadankan (*mix and match*) kombinasi *topi*, *atasan*, *bawahan*, dan *sepatu*. |

---

## Sumber & Dokumentasi Public API

Untuk mendukung fungsionalitas lintas modul, Thrift.io memanfaatkan beberapa Public API berikut:

| No | Public API | Dokumentasi | Kegunaan di Aplikasi |
| :-: | :--- | :--- | :--- |
| 1 | **OpenStreetMap Tile & Nominatim API** | [OpenStreetMap Wiki](https://wiki.openstreetmap.org/wiki/API) · [Nominatim API Docs](https://nominatim.org/release-docs/latest/api/Search/) | Digunakan pada modul **Fashion/Thrifting Event Near You** (`tile.openstreetmap.org` dan `nominatim.openstreetmap.org/search`) untuk menampilkan peta interaktif serta melakukan *geocoding* alamat acara menjadi koordinat latitude dan longitude secara otomatis. |
| 2 | **NewsAPI** | [NewsAPI Documentation](https://newsapi.org/docs/endpoints/everything) | Digunakan pada modul **Fashion News** (`newsapi.org/v2/everything`) untuk menarik dan menyajikan daftar artikel serta berita terbaru seputar *slow fashion* dan dunia mode secara otomatis. |
| 3 | **Poof.bg API** *(Background Removal)* | [Poof.bg](https://www.poof.bg/) | Mendukung pengolahan foto pakaian pada modul **Outfit Builder** untuk menghapus latar belakang gambar agar pakaian dapat disusun lebih rapi di atas kanvas virtual. |

---

## Peran / Jenis Pengguna Aplikasi

1. **Guest (Pengunjung Belum Login)**
   - Dapat mengakses halaman beranda, membaca artikel berita *fashion*, menelusuri daftar dan peta acara *thrifting*, melihat katalog barang *preloved* di *marketplace*, serta membaca diskusi publik di forum.
   - Tidak dapat melakukan aksi yang mengubah data (seperti menjual/membeli barang, membuat *thread* atau komentar, menambahkan acara, atau menyimpan data pribadi) sebelum masuk ke akun.
2. **Registered User (Pembeli & Penjual)**
   - Memiliki seluruh akses *Guest*, ditambah akses penuh untuk mengelola profil, membuat dan mengelola *listing* barang *preloved* di toko sendiri, melakukan pembelian atau menyimpan *wishlist*, membuat *thread* dan balasan di forum, menambahkan/menyimpan acara *thrifting*, serta menggunakan fitur *Outfit Builder*.
3. **Admin / Moderator**
   - Memiliki hak akses ke *dashboard* Django Admin untuk mengelola akun pengguna, meninjau atau menghapus *listing* barang yang melanggar aturan, mengelola kurasi konten berita dan acara, serta memoderasi diskusi pada forum komunitas.

---

## Arsitektur & Teknologi

- **Backend:** Django (Python)
- **Frontend:** Tailwind CSS & Vanilla JavaScript
- **Database:** SQLite *(development)* & PostgreSQL *(production pada PWS)*
- **Deployment:** Pacil Web Service (PWS) dengan `WhiteNoise` untuk penyajian *static files*
