"""
DS-48 — Veriyle Konuşan Asistan (Tool Use / Function Calling)

Senaryo: "Spreadsheet'inle sohbet et." Kullanıcı doğal dille bir DataFrame
hakkında soru sorar ("kaç ürün var?", "ortalama fiyat ne?"). LLM, senin
yazdığın TOOL'ları (fonksiyonları) çağırmaya karar verir; sen de
TOOL-CALL DÖNGÜSÜNÜ yazarsın: niyet (hangi tool, hangi argüman) → çalıştır →
sonuç. Bu, modern LLM uygulamalarının (agent / function calling) çekirdeğidir.

⚠️ LLM'i dışarıdan PARAMETRE olarak alıyoruz (`llm`). Böylece:
  - Gerçek kullanımda kendi OpenAI/Anthropic çağrını verirsin (README'ye bak).
  - Testlerde deterministik bir sahte LLM verilir (API key gerekmez).
`llm` bir fonksiyondur: soru (str) alır, JSON string döndürür. Bu JSON,
modelin "hangi tool'u hangi argümanla çağıracağı" NİYETİNİ temsil eder:
  {"tool": "satir_sayisi", "args": {}}

Her fonksiyonun `pass` kısmını doldur. Test: `python watch.py` veya
`pytest tests/test_question.py -v`
"""
import json

import pandas as pd


# 0. Veri seti
def load_data():
    """
    Koda gömülü küçük bir ürün tablosu döndür (~12 satır).
    Kolonlar:
      - ad: str (ürün adı)
      - kategori: str ('elektronik' / 'giyim' / 'gıda')
      - fiyat: float
      - stok: int
    Kategoriler çeşitli olsun.

    Returns:
        pandas.DataFrame
    """
    pass


# ──────────────────────────────────────────────────────
# 1. TOOL'lar — DataFrame üzerinde saf, deterministik fonksiyonlar.
#    LLM bunları "çağırır"; gerçek işi bunlar yapar.
# ──────────────────────────────────────────────────────
def satir_sayisi(df):
    """
    DataFrame'deki satır (kayıt) sayısını döndür.

    Args:
        df: pandas.DataFrame
    Returns:
        int
    """
    pass


def sutun_ortalamasi(df, sutun):
    """
    Verilen sayısal sütunun ortalamasını döndür.

    Args:
        df: pandas.DataFrame
        sutun: str — sütun adı (örn. "fiyat", "stok")
    Returns:
        float
    """
    pass


def kategoriye_gore_say(df, kategori):
    """
    'kategori' sütunu verilen değere eşit olan satır sayısını döndür.

    Args:
        df: pandas.DataFrame
        kategori: str (örn. "elektronik")
    Returns:
        int
    """
    pass


# 2. Tool tanımları (OpenAI function-calling JSON şeması)
def tool_tanimlari():
    """
    Yukarıdaki 3 tool'un OpenAI function-calling formatında tanımını döndür.
    Her tanım şu yapıda olmalı:
        {
          "type": "function",
          "function": {
            "name": "...",            # satir_sayisi / sutun_ortalamasi / kategoriye_gore_say
            "description": "...",
            "parameters": { ... }     # JSON-schema (args yoksa boş properties)
          }
        }

    Returns:
        list[dict] — 3 tool tanımı
    """
    pass


# 3. Dispatch — tool'u ada göre çalıştır
def arac_calistir(ad, argumanlar, df):
    """
    Verilen tool adına göre doğru tool fonksiyonunu çağır ve sonucunu döndür.
      - ad == "satir_sayisi"       → satir_sayisi(df)
      - ad == "sutun_ortalamasi"   → sutun_ortalamasi(df, argumanlar["sutun"])
      - ad == "kategoriye_gore_say"→ kategoriye_gore_say(df, argumanlar["kategori"])

    Args:
        ad: str — tool adı
        argumanlar: dict — tool argümanları
        df: pandas.DataFrame
    Returns:
        tool'un sonucu (int veya float)
    """
    pass


# 4. Tool-call döngüsü — soruyu cevapla
def cevapla(soru, df, llm):
    """
    Tek bir soruyu, LLM'in tool-çağırma niyetini kullanarak cevapla:
      1. niyet = json.loads(llm(soru))  → {"tool": "...", "args": {...}}
      2. sonuc = arac_calistir(niyet["tool"], niyet.get("args", {}), df)
      3. sonucu döndür.

    Args:
        soru: str — doğal dilde kullanıcı sorusu
        df: pandas.DataFrame
        llm: callable — soru(str) alır, niyet JSON string'i döndürür
    Returns:
        tool sonucu (int veya float)
    """
    pass


# 5. Çoklu soru — pipeline
def pipeline(sorular, df, llm):
    """
    Her soru için `cevapla` çağır, sonuçları liste olarak döndür.

    Args:
        sorular: list[str]
        df: pandas.DataFrame
        llm: callable
    Returns:
        list — her soruya karşılık gelen sonuç
    """
    pass
