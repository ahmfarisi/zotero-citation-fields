# Zotero Citation Fields

[English](README.md) | **Bahasa Indonesia**

[![Release](https://img.shields.io/github/v/release/ahmfarisi/zotero-citation-fields)](https://github.com/ahmfarisi/zotero-citation-fields/releases/latest)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Claude skill](https://img.shields.io/badge/Claude-skill-D97757)](https://support.claude.com/en/articles/12512180-use-skills-in-claude)
[![Zotero 7](https://img.shields.io/badge/Zotero-7-CC2936)](https://www.zotero.org)

Skill Claude untuk menyambungkan sitasi yang Anda ketik manual di file Word ke library Zotero Anda.

Misalnya naskah Anda berisi sitasi [1] dan [2] yang diketik sendiri. Setelah skill ini berjalan, setiap sitasi berfungsi seperti sitasi yang Anda sisipkan lewat tombol Add/Edit Citation di Zotero. Anda cukup klik Refresh di Word, lalu Zotero yang mengatur sitasi dan daftar pustaka Anda.

![Sebelum: sitasi [1] berupa teks biasa. Sesudah: [1] menjadi field Zotero yang tersambung ke library Anda.](docs/images/before-after.id.png)

## Kapan berguna

- Rekan penulis mengetik sitasinya secara manual.
- Anda ingin mengganti gaya sitasi tanpa mengetik ulang.
- Jurnal meminta Anda memakai aplikasi pengelola referensi.

## Cara kerjanya

Anda memberikan file Word ke Claude dan meminta sitasinya diubah. Claude lalu:

1. membuat salinan, supaya file asli Anda tetap aman;
2. mencari DOI setiap referensi;
3. menambahkan referensi yang belum ada ke library Zotero Anda;
4. memperbaiki data yang keliru di Zotero, seperti nama penulis, nama jurnal, dan tanggal, karena Zotero menyusun daftar pustaka dari data itu;
5. mengubah setiap sitasi di salinan menjadi sitasi Zotero;
6. memastikan teks salinan masih sama dengan aslinya.

Anda tinggal membuka salinan itu di Word dan klik **Zotero > Refresh**.

## Yang didukung

- Sitasi bernomor dalam kurung siku, seperti [1] (IEEE), atau kurung biasa, seperti (1) (Vancouver). Skrip juga membaca gabungan dan rentang seperti [1]–[3] dan (1,3).
- Daftar pustaka dengan judul seperti REFERENCES, BIBLIOGRAPHY, atau DAFTAR PUSTAKA. Anda bisa menentukan judul lain.
- Template Word yang terkunci, seperti formulir proposal hibah.

Skill ini belum bisa menangani sitasi penulis-tahun seperti (Smith, 2020), nomor superskrip, dan sitasi di dalam catatan kaki.

## Yang Anda perlukan

- Claude dengan eksekusi kode menyala: aplikasi Claude atau Claude Code.
- Zotero 7 di komputer Anda, beserta plugin Zotero untuk Word.
- [zotero-mcp](https://github.com/54yyyu/zotero-mcp), konektor gratis yang membuat Claude bisa membaca dan mengubah library Zotero Anda. Pasang dengan API key yang punya izin tulis, supaya Claude bisa menambah dan memperbaiki referensi. API key hanya-baca juga bisa, tetapi Anda harus memperbaiki data referensi sendiri di Zotero.

## Memasang skill

**Aplikasi Claude**

1. Unduh `zotero-citation-fields.zip` dari [rilis terbaru](https://github.com/ahmfarisi/zotero-citation-fields/releases/latest).
2. Di Claude, buka **Customize > Skills**. Klik **+**, lalu **+ Create skill > Upload a skill**, dan pilih file ZIP tadi.
3. Nyalakan eksekusi kode kalau belum menyala. Caranya ada di panduan Anthropic, [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

**Claude Code**

```bash
git clone https://github.com/ahmfarisi/zotero-citation-fields.git
cp -r zotero-citation-fields/skill/zotero-citation-fields ~/.claude/skills/
```

## Menyambungkan Zotero ke Claude

1. Pasang zotero-mcp dan sambungkan ke Claude Desktop atau Claude Code. Ikuti [panduan zotero-mcp](https://github.com/54yyyu/zotero-mcp).
2. Buat API key di [zotero.org/settings/keys](https://www.zotero.org/settings/keys). Centang **Allow library access** dan **Allow write access**. Halaman yang sama menampilkan user ID Anda.
3. Biarkan Zotero terbuka selama Claude bekerja.

Untuk panduan langkah demi langkah, pakai installer [zotero-mcp-setup](https://github.com/ehawkin/zotero-mcp-setup) dan panduan Lorenzo Fiorio, [Connect and integrate your local Zotero library with Claude Cowork](https://effortlessacademic.com/connect-and-integrate-your-local-zotero-library-with-claude-cowork/). Panduan itu memakai API key hanya-baca. Pilih izin tulis kalau Anda ingin Claude memperbaiki data referensi Anda.

Jangan bagikan API key Anda. Setiap orang membuat key sendiri.

## Cara memakai

Berikan file Anda ke Claude, lalu minta, misalnya:

> Ubah sitasi di proposal.docx jadi sitasi Zotero, gaya Vancouver. Masukkan referensinya ke collection Zotero "Proposal Hibah".

Setelah Claude mengirim salinannya, buka di Word, pilih tab **Zotero**, klik **Refresh**, lalu simpan.

Untuk mengecek satu sitasi, klik di dalam sitasi itu lalu pilih **Zotero > Add/Edit Citation**. Kalau Zotero membuka referensinya, berarti konversi berhasil.

## Menjalankan skrip sendiri

Anda bisa menjalankan skrip konversi tanpa Claude kalau sudah tahu item key Zotero untuk setiap referensi.

```bash
pip install lxml
S=skill/zotero-citation-fields/scripts/zotero_fieldify.py

# Sitasi seperti [1]
python3 $S examples/sample-ieee.docx examples/refs.example.json out-ieee.docx

# Sitasi seperti (1)
python3 $S examples/sample-vancouver.docx examples/refs.example.json out-vancouver.docx \
  --cite paren --style http://www.zotero.org/styles/nlm-citation-sequence
```

File `refs.json` memberi tahu skrip item Zotero mana yang dimaksud setiap nomor referensi. Lihat contohnya di [`examples/refs.example.json`](examples/refs.example.json). Item key di file contoh hanya karangan, jadi ganti dengan key dari library Anda sebelum klik Refresh.

| Opsi | Fungsi |
|---|---|
| `--style` | Menentukan gaya sitasi. Bawaannya IEEE. Untuk Vancouver, pakai `http://www.zotero.org/styles/nlm-citation-sequence`. |
| `--cite paren` | Membaca sitasi dalam kurung biasa, seperti (1). Bawaannya membaca kurung siku, seperti [1]. |
| `--heading` | Menentukan judul daftar pustaka kalau skrip tidak menemukannya. |

Jalankan skrip dengan `-h` untuk melihat semua opsi.

## Masalah yang sering muncul

**Sitasi tidak berwarna abu-abu saat diklik.** Warna abu-abu itu tergantung pengaturan Word. Cek sitasinya lewat Add/Edit Citation saja.

**Singkatan nama jurnal berbeda dari yang saya isi.** Opsi "Use MEDLINE journal abbreviations" di Zotero mengganti singkatan buatan Anda. Skrip mematikan opsi ini. Kalau Anda mengubah opsi ini di file Word saat Zotero terbuka, tutup Zotero lalu buka lagi.

**Huruf tebal atau miring di daftar pustaka hilang.** Zotero menyusun ulang daftar pustaka setiap kali Refresh. Beri format manual paling akhir, setelah **Zotero > Unlink Citations**.

## Kredit

- [zotero-mcp](https://github.com/54yyyu/zotero-mcp) karya 54yyyu (Lisensi MIT). Skill ini membutuhkannya untuk membaca dan mengubah library Zotero. Repositori ini tidak memuat kodenya.
- [zotero-mcp-setup](https://github.com/ehawkin/zotero-mcp-setup) karya ehawkin, installer dan panduan zotero-mcp.
- Lorenzo Fiorio, [Connect and integrate your local Zotero library with Claude Cowork](https://effortlessacademic.com/connect-and-integrate-your-local-zotero-library-with-claude-cowork/), Effortless Academic.
- [Zotero](https://www.zotero.org) dan plugin Word-nya. Skill ini menulis sitasi dengan format yang dipakai plugin tersebut.
- [citeproc-js](https://github.com/Juris-M/citeproc-js) dan gaya [Citation Style Language](https://citationstyles.org) (CC BY-SA 3.0), untuk pratinjau daftar pustaka. Keduanya tidak disertakan di repositori ini.
- [lxml](https://lxml.de).

Proyek ini tidak terafiliasi dengan Zotero, Corporation for Digital Scholarship, maupun Anthropic.

## Lisensi

[MIT](LICENSE) © 2026 Ahmad Farisi

## Penulis

Ahmad Farisi, Universitas Multi Data Palembang. Saya membuat skill ini saat menyiapkan proposal hibah dan artikel jurnal. Silakan sampaikan pertanyaan, laporan bug, dan usulan perbaikan lewat issue atau pull request di GitHub. Untuk menyitasi repositori ini, pakai [CITATION.cff](CITATION.cff).
