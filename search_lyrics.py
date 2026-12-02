from pathlib import Path
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

SEARCH_URL = "https://www.azlyrics.com/search/"
OUTPUT_DIR = Path("output")


def ambil_hasil(soup):
    hasil = []

    for link in soup.select("td.visitedlyr a[href*='/lyrics/']"):
        judul = link.select_one("span b")
        daftar_bold = link.find_all("b")

        if not judul or not daftar_bold:
            continue

        nama_judul = judul.get_text(" ", strip=True).strip('"')

        hasil.append({
            "judul": nama_judul,
            "artis": daftar_bold[-1].get_text(" ", strip=True),
            "url": link.get("href")
        })

    return hasil


def cari_lagu(page, judul, artis):
    query = f"{judul} {artis}".strip()
    semua_hasil = []
    url_terkumpul = set()

    print("\nMencari lagu...")

    page.goto(
        SEARCH_URL,
        wait_until="domcontentloaded",
        timeout=60000
    )

    kolom = page.locator("form").first.locator('input[name="q"]')
    kolom.fill(query)

    with page.expect_navigation(wait_until="domcontentloaded"):
        kolom.press("Enter")

    page.wait_for_timeout(1500)

    tautan_lagu = page.get_by_role(
        "link",
        name="More Song Results"
    )

    if tautan_lagu.count() > 0:
        print("Membuka hasil lagu lainnya...")

        with page.expect_navigation(wait_until="domcontentloaded"):
            tautan_lagu.first.click()

        page.wait_for_timeout(1500)

    while True:
        soup = BeautifulSoup(page.content(), "html.parser")
        hasil_halaman = ambil_hasil(soup)

        for lagu in hasil_halaman:
            if lagu["url"] not in url_terkumpul:
                url_terkumpul.add(lagu["url"])
                semua_hasil.append(lagu)

        print(
            f"Halaman diproses | "
            f"Lagu baru: {len(hasil_halaman)} | "
            f"Total unik: {len(semua_hasil)}"
        )

        tombol_next = page.locator(
            "a.btn-nav:has(span.glyphicon-chevron-right)"
        ).first

        if tombol_next.count() == 0:
            break

        with page.expect_navigation(wait_until="domcontentloaded"):
            tombol_next.click()

        page.wait_for_timeout(1500)

    return semua_hasil


def pilih_lagu(hasil):
    if not hasil:
        print("Tidak ada lagu yang ditemukan.")
        return None

    print("\n===== HASIL PENCARIAN =====")

    for nomor, lagu in enumerate(hasil, start=1):
        print(f"[{nomor}] {lagu['judul']} — {lagu['artis']}")

    pilihan = input("\nPilih nomor lagu: ").strip()

    if not pilihan.isdigit():
        print("Masukkan nomor yang valid.")
        return None

    nomor = int(pilihan)

    if not 1 <= nomor <= len(hasil):
        print("Nomor lagu tidak tersedia.")
        return None

    return hasil[nomor - 1]


def ambil_lirik(page, lagu):
    print("\nMembuka halaman lagu...")

    response = page.goto(
        lagu["url"],
        wait_until="domcontentloaded",
        timeout=60000
    )

    if response is None or not response.ok:
        print("Gagal membuka halaman lagu.")
        return None

    page.wait_for_timeout(2000)

    soup = BeautifulSoup(page.content(), "html.parser")

    artikel = soup.select_one(
        "body > div.container.main-page > div.row > "
        "div.col-xs-12.col-lg-8.text-center > div:nth-child(8)"
    )

    if artikel is None:
        print("Konten lagu tidak ditemukan.")
        return None

    for elemen in artikel.select(
        "script, style, sup, .navbox, .reflist"
    ):
        elemen.decompose()

    teks = artikel.get_text(separator="\n", strip=True)

    if not teks:
        print("Tidak ada teks yang berhasil diambil.")
        return None

    return teks


def simpan_lirik(teks, lagu):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    nama_file = f"{lagu['artis']} - {lagu['judul']}.txt"

    for karakter in '<>:"/\\|?*':
        nama_file = nama_file.replace(karakter, "_")

    output = OUTPUT_DIR / nama_file

    output.write_text(teks, encoding="utf-8")

    print("\n===== EKSTRAKSI BERHASIL =====")
    print("Judul:", lagu["judul"])
    print("Artis:", lagu["artis"])
    print("Karakter:", len(teks))
    print("Baris:", len(teks.splitlines()))
    print("Ukuran:", output.stat().st_size, "bytes")
    print("File:", output.resolve())


def main():
    judul = input("Judul lagu: ").strip()
    artis = input("Nama artis (opsional): ").strip()

    if not judul:
        print("Judul lagu wajib diisi.")
        return

    with sync_playwright() as p:
        browser = p.chromium.launch(
            channel="msedge",
            headless=False
        )

        page = browser.new_page()

        try:
            hasil = cari_lagu(page, judul, artis)
            lagu = pilih_lagu(hasil)

            if lagu is None:
                return

            print("\n===== LAGU DIPILIH =====")
            print("Judul:", lagu["judul"])
            print("Artis:", lagu["artis"])
            print("URL:", lagu["url"])

            teks = ambil_lirik(page, lagu)

            if teks is not None:
                simpan_lirik(teks, lagu)

        finally:
            browser.close()


if __name__ == "__main__":
    main()
