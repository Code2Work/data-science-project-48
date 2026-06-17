import pytest
import sys
import os
import json

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from tasks.task_manager import (
    load_data, satir_sayisi, sutun_ortalamasi, kategoriye_gore_say,
    tool_tanimlari, arac_calistir, cevapla, pipeline,
)


# ──────────────────────────────────────────────────────
# MOCK LLM — testler için deterministik sahte LLM
# Gerçek projede burası senin OpenAI/Anthropic tool-calling çağrın olur.
# Mock, soru içindeki anahtar kelimelere bakıp bir TOOL-ÇAĞIRMA NİYETİ
# (JSON: {"tool": ..., "args": {...}}) döndürür.
# ──────────────────────────────────────────────────────
def fake_llm(soru):
    s = soru.lower()
    if "ortalama" in s and "fiyat" in s:
        niyet = {"tool": "sutun_ortalamasi", "args": {"sutun": "fiyat"}}
    elif "ortalama" in s and "stok" in s:
        niyet = {"tool": "sutun_ortalamasi", "args": {"sutun": "stok"}}
    elif "elektronik" in s:
        niyet = {"tool": "kategoriye_gore_say", "args": {"kategori": "elektronik"}}
    elif "giyim" in s:
        niyet = {"tool": "kategoriye_gore_say", "args": {"kategori": "giyim"}}
    elif "gıda" in s or "gida" in s:
        niyet = {"tool": "kategoriye_gore_say", "args": {"kategori": "gıda"}}
    elif any(w in s for w in ["kaç", "kac", "satır", "satir", "ürün sayısı", "urun sayisi"]):
        niyet = {"tool": "satir_sayisi", "args": {}}
    else:
        niyet = {"tool": "satir_sayisi", "args": {}}
    return json.dumps(niyet)


@pytest.fixture(scope="module")
def df():
    return load_data()


# 0. Veri yapısı
def test_load_data_structure(df):
    import pandas as pd
    assert isinstance(df, pd.DataFrame)
    assert set(df.columns) == {"ad", "kategori", "fiyat", "stok"}
    assert 10 <= len(df) <= 14
    assert set(df["kategori"].unique()) <= {"elektronik", "giyim", "gıda"}


# 1. TOOL'lar — doğrudan test (mock'suz)
def test_satir_sayisi(df):
    assert satir_sayisi(df) == len(df)


def test_sutun_ortalamasi(df):
    assert abs(sutun_ortalamasi(df, "fiyat") - df["fiyat"].mean()) < 1e-6
    assert abs(sutun_ortalamasi(df, "stok") - df["stok"].mean()) < 1e-6


def test_kategoriye_gore_say(df):
    beklenen = int((df["kategori"] == "elektronik").sum())
    assert kategoriye_gore_say(df, "elektronik") == beklenen


# 2. Tool tanımları — 3 tanım, doğru name'ler, type=function
def test_tool_tanimlari():
    tanimlar = tool_tanimlari()
    assert isinstance(tanimlar, list) and len(tanimlar) == 3
    assert all(t.get("type") == "function" for t in tanimlar)
    isimler = {t["function"]["name"] for t in tanimlar}
    assert isimler == {"satir_sayisi", "sutun_ortalamasi", "kategoriye_gore_say"}


# 3. arac_calistir — dispatch doğru tool'u çağırır
def test_arac_calistir(df):
    assert arac_calistir("satir_sayisi", {}, df) == len(df)
    assert abs(arac_calistir("sutun_ortalamasi", {"sutun": "fiyat"}, df) - df["fiyat"].mean()) < 1e-6
    assert arac_calistir("kategoriye_gore_say", {"kategori": "elektronik"}, df) == \
        int((df["kategori"] == "elektronik").sum())


# 4. cevapla — tool-call döngüsü (mock llm ile)
def test_cevapla_satir(df):
    assert cevapla("Kaç ürün var?", df, fake_llm) == len(df)


def test_cevapla_ortalama_fiyat(df):
    assert abs(cevapla("Ortalama fiyat nedir?", df, fake_llm) - df["fiyat"].mean()) < 1e-6


def test_cevapla_kategori(df):
    beklenen = int((df["kategori"] == "elektronik").sum())
    assert cevapla("Kaç elektronik ürün var?", df, fake_llm) == beklenen


# 5. pipeline — çoklu soru
def test_pipeline(df):
    sorular = ["Kaç ürün var?", "Ortalama fiyat nedir?", "Kaç elektronik ürün var?"]
    sonuclar = pipeline(sorular, df, fake_llm)
    assert isinstance(sonuclar, list)
    assert len(sonuclar) == len(sorular)
    assert sonuclar[0] == len(df)
    assert abs(sonuclar[1] - df["fiyat"].mean()) < 1e-6
    assert sonuclar[2] == int((df["kategori"] == "elektronik").sum())


# ──────────────────────────────────────────────────────
# Kaizu skor gönderimi — bu kısma DOKUNMA
# ──────────────────────────────────────────────────────
import requests


def _send_score(user_score):
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
    try:
        from kaizu_config import USER_ID, PROJECT_ID
    except ImportError:
        print("⚠️  kaizu_config.py bulunamadı — skor gönderilmeyecek.")
        return
    if USER_ID == 0:
        print("⚠️  kaizu_config.py'de USER_ID=0 — kendi ID'ni yazmadın, skor gönderilmeyecek.")
        return
    url = "https://kaizu-api-8cd10af40cb3.herokuapp.com/projectLog"
    payload = {"user_id": USER_ID, "project_id": PROJECT_ID, "user_score": user_score, "is_auto": True}
    try:
        r = requests.post(url, json=payload, headers={"Content-Type": "application/json"}, timeout=10)
        if r.status_code in (200, 201):
            print(f"✅ Skor gönderildi: {user_score}")
        else:
            print(f"⚠️  Skor gönderilemedi (HTTP {r.status_code})")
    except Exception as e:
        print(f"⚠️  Skor gönderilirken hata: {e}")


class _ResultCollector:
    def __init__(self):
        self.passed = 0
        self.failed = 0

    def pytest_runtest_logreport(self, report):
        if report.when == "call":
            if report.passed:
                self.passed += 1
            elif report.failed:
                self.failed += 1


def run_tests():
    collector = _ResultCollector()
    pytest.main([os.path.dirname(__file__), "-q"], plugins=[collector])
    total = collector.passed + collector.failed
    if total == 0:
        print("Hiç test çalışmadı.")
        return
    user_score = round((collector.passed / total) * 100, 2)
    print(f"\n📊 Toplam başarılı : {collector.passed}/{total}")
    print(f"📊 Skor            : {user_score}")
    _send_score(user_score)


if __name__ == "__main__":
    run_tests()
