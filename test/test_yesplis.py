"""
Automation test YesPlis (8 test case otomatis dari Jira).
Tool: Playwright + pytest.

CATATAN: Selector untuk yesplis.com (TC-07, TC-08, TC-10) bersifat perkiraan.
Cek dengan Chrome DevTools (klik kanan elemen -> Inspect), lalu sesuaikan
bagian bertanda "SESUAIKAN".
"""
import os
import re

from playwright.sync_api import Page, expect

HOME_URL = "https://home.yesplis.com/"
TIKET_URL = "https://www.yesplis.com/"

# Kata yang ada di nama event yang sedang tayang (bisa diganti lewat EVENT_KEYWORD)
KEYWORD_ADA = os.getenv("EVENT_KEYWORD", "Fest")
KEYWORD_TIDAK_ADA = "zzqxjkw123"


def buka_tautan(page: Page, nama_menu: str) -> Page:
    """Klik menu di halaman utama dan kembalikan halaman tujuan (tab baru atau tab sama)."""
    link = page.get_by_role("link", name=re.compile(nama_menu, re.I)).first
    expect(link).to_be_visible()
    if link.get_attribute("target") == "_blank":
        with page.context.expect_page() as info:
            link.click()
        halaman = info.value
    else:
        link.click()
        halaman = page
    halaman.wait_for_load_state("domcontentloaded")
    return halaman


def kolom_pencarian(page: Page):
    # Dari struktur halaman asli: searchbox dengan nama "Cari event"
    return page.get_by_role("searchbox", name=re.compile("Cari event", re.I)).first


# ---------- Fitur: Navigasi Halaman Utama ----------

def test_tc01_halaman_utama_termuat(page: Page):
    page.goto(HOME_URL)
    expect(page).to_have_title(re.compile("Yesplis", re.I))
    expect(page.get_by_role("heading", name=re.compile("Selamat Datang", re.I)).first).to_be_visible()
    expect(page.get_by_role("link", name=re.compile("Beli Tiket", re.I)).first).to_be_visible()


def test_tc02_menu_beli_tiket(page: Page):
    page.goto(HOME_URL)
    tujuan = buka_tautan(page, "Beli Tiket")
    print("URL tujuan:", tujuan.url)
    os.makedirs("hasil_uji", exist_ok=True)
    tujuan.screenshot(path="hasil_uji/tc02_beli_tiket.png")
    expect(tujuan).to_have_url(re.compile(r"^https://(www\.)?yesplis\.com"))

def test_tc03_menu_customer_services(page: Page):
    page.goto(HOME_URL)
    tujuan = buka_tautan(page, "Customer Services")
    expect(tujuan).to_have_url(re.compile(r"^https://cs\.yesplis\.com"))


def test_tc04_menu_profil_yesplis(page: Page):
    page.goto(HOME_URL)
    tujuan = buka_tautan(page, "Profil Yesplis")
    expect(tujuan).to_have_url(re.compile(r"^https://about\.yesplis\.com"))


def test_tc05_alamat_tidak_ada(page: Page):
    respons = page.goto(HOME_URL + "halaman-tidak-ada")
    isi = page.locator("body").inner_text()
    # Lolos jika server membalas 404, atau halaman menampilkan pesan error yang jelas
    assert respons.status == 404 or re.search(r"404|tidak ditemukan|not found", isi, re.I), (
        f"Status {respons.status} dan tidak ada pesan error yang jelas"
    )


# ---------- Fitur: Pencarian Event ----------

def test_tc07_cari_keyword_ada(page: Page):
    page.goto(TIKET_URL)
    kolom = kolom_pencarian(page)
    expect(kolom).to_be_visible()
    kolom.fill(KEYWORD_ADA)
    kolom.press("Enter")
    page.wait_for_load_state("networkidle")
    os.makedirs("hasil_uji", exist_ok=True)
    page.screenshot(path="hasil_uji/tc07_hasil_pencarian.png", full_page=True)
    # Hasil harus memuat kartu event yang namanya mengandung keyword
    kartu = page.locator("a[href^='/event/']").filter(has_text=re.compile(KEYWORD_ADA, re.I)).first
    expect(kartu).to_be_visible()


def test_tc08_cari_keyword_tidak_ada(page: Page):
    page.goto(TIKET_URL)
    kolom = kolom_pencarian(page)
    expect(kolom).to_be_visible()
    kolom.fill(KEYWORD_TIDAK_ADA)
    kolom.press("Enter")
    page.wait_for_load_state("networkidle")
    os.makedirs("hasil_uji", exist_ok=True)
    page.screenshot(path="hasil_uji/tc08_pencarian_kosong.png", full_page=True)
    # SESUAIKAN: ganti pola dengan pesan "tidak ditemukan" yang asli di YesPlis
    expect(page.get_by_text(re.compile("tidak ditemukan|tidak ada|belum ada|not found", re.I)).first).to_be_visible()


def test_tc10_buka_detail_event(page: Page):
    page.goto(TIKET_URL)
    page.wait_for_load_state("networkidle")
    # Kartu event pada halaman asli berupa tautan /event/<nama-event>
    kartu = page.locator("a[href^='/event/']").first
    expect(kartu).to_be_visible()
    href = kartu.get_attribute("href")

    # Kartu bisa terbuka di tab baru (target=_blank) atau di tab yang sama
    if kartu.get_attribute("target") == "_blank":
        with page.context.expect_page() as info:
            kartu.click()
        halaman = info.value
    else:
        kartu.click()
        halaman = page
    halaman.wait_for_load_state("domcontentloaded")

    # Halaman detail event terbuka. Berhenti di sini, JANGAN lanjut ke pembayaran.
    expect(halaman).to_have_url(re.compile(re.escape(href)), timeout=15000)
    os.makedirs("hasil_uji", exist_ok=True)
    halaman.screenshot(path="hasil_uji/tc10_detail_event.png")