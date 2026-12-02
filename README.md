# search_lyrics

Aplikasi pencarian dan ekstraksi lirik lagu dari AZLyrics menggunakan Python.

## Fitur
- Pencarian berdasarkan judul dan artis.
- Navigasi beberapa halaman hasil pencarian.
- Pemilihan lagu berdasarkan nomor.
- Ekstraksi lirik otomatis.
- Penyimpanan hasil dalam format TXT.

## Teknologi
- Python 3.11+
- Playwright
- BeautifulSoup4
- Microsoft Edge

## Instalasi

Pasang dependensi:
python -m pip install -r requirements.txt

Pasang browser Playwright jika diperlukan:
python -m playwright install msedge

## Menjalankan aplikasi

python search_lyrics.py

## Hasil
Lirik yang berhasil diekstrak disimpan dalam folder output/.

## Catatan
Aplikasi membutuhkan koneksi internet dan Microsoft Edge.
Perhatikan hak cipta ketika menggunakan hasil ekstraksi.

