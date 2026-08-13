"""
preprocessing.py
Türkçe metinler için ön işleme fonksiyonları.
Bu dosyadaki preprocess() fonksiyonu, hem model eğitiminde hem de
API'de (Aşama 8) BİREBİR AYNI ŞEKİLDE kullanılacak - tutarlılık kritik.
"""
import re
import string
import logging

# Zeyrek kütüphanesi, her kelime analizinde iç işleyişini "APPENDING RESULT: ..."
# şeklinde WARNING seviyesinde loglar - bu bir hata değil, kütüphanenin kendi
# debug çıktısı. Python varsayılan olarak WARNING+ seviyesindeki logları ekrana
# basar, bu yüzden burada özellikle zeyrek'in logger'ını susturuyoruz.
logging.getLogger("zeyrek").setLevel(logging.ERROR)

# ---------------------------------------------------------------------------
# 1. TÜRKÇE'YE ÖZGÜ KÜÇÜK HARF DÖNÜŞÜMÜ
# ---------------------------------------------------------------------------
_TR_LOWER_MAP = str.maketrans({
    'İ': 'i', 'I': 'ı', 'Ç': 'ç', 'Ğ': 'ğ', 'Ö': 'ö', 'Ş': 'ş', 'Ü': 'ü'
})


def turkce_kucult(text: str) -> str:
    """Python'un standart .lower() metodu Türkçe İ/I harflerini yanlış çevirir.
    Bu fonksiyon önce Türkçe'ye özgü büyük harfleri doğru karşılıklarına çevirir,
    sonra geri kalanı için standart .lower() uygular."""
    return text.translate(_TR_LOWER_MAP).lower()


# ---------------------------------------------------------------------------
# 2. NOKTALAMA / ÖZEL KARAKTER TEMİZLİĞİ
# ---------------------------------------------------------------------------
_PUNCTUATION_PATTERN = re.compile(f"[{re.escape(string.punctuation)}]")


def noktalama_temizle(text: str) -> str:
    """Noktalama işaretlerini boşlukla değiştirir (kelimelerin birbirine
    yapışmasını önlemek için direkt silmek yerine boşlukla değiştiriyoruz,
    örn. 'klima,buzdolabı' -> 'klima buzdolabı' değil 'klimabuzdolabı' olmasın)."""
    return _PUNCTUATION_PATTERN.sub(" ", text)


# ---------------------------------------------------------------------------
# 3. TOKENIZATION
# ---------------------------------------------------------------------------
def tokenize(text: str) -> list[str]:
    """Basit boşluk-tabanlı tokenization. Fazladan boşlukları da temizler."""
    return text.split()


# ---------------------------------------------------------------------------
# 4. STOP WORDS (ETKİSİZ KELİMELER)
# ---------------------------------------------------------------------------
# NLTK'nın hazır Türkçe stop word listesi her ortamda bulunmayabildiği için
# (ayrıca internet erişimi/indirme gerektirdiği için) burada elle derlenmiş,
# yaygın kullanılan bir Türkçe stop word listesi tanımlıyoruz.
TURKCE_STOP_WORDS = set("""
acaba altı altmış ama ancak arada aslında ayrıca bana bazen bazı bazıları belki
ben benden beni benim beri beş bile bin bir biri birkaç birkez birçok birşey
birşeyi biz bizden bize bizi bizim bu buna bunda bundan bunu bunun burada
böyle böylece çok çünkü da daha dahi de defa değil diğer diye doksan dokuz
dolayı dolayısıyla dört edecek eden ederek edilecek ediliyor edilmesi ediyor
eğer elli en etmesi etti ettiği ettiğini gibi göre halen hangi hatta hem
henüz hep hepsi her herhangi herkes herkese herkesi hiç hiçbir iki ile ilgili
ise işte itibaren itibariyle için kadar karşın kendi kendilerine kendini
kendisi kendisine kendisini kez ki kim kimden kime kimi kimse kırk madem
mi mı milyar milyon mu mü nasıl ne neden nedenle nerde nerede nereye niye
niçin o olan olarak oldu olduğu olduğunu olduklarını olmadı olmadığı olmak
olması olmayan olmaz olsa olsun olup olur olursa oluyor on ona ondan onlar
onlardan onları onların onu onun otuz oysa öyle pek rağmen sadece sanki
sekiz seksen sen senden seni senin siz sizden sizi sizin şey şeyden şeyi
şeyler şu şuna şunda şundan şunları şunu tarafından trilyon tüm üç üzere
var vardı ve veya ya yani yapacak yapılan yapılması yapıyor yapmak yaptı
yaptığı yaptığını yaptıkları yedi yerine yetmiş yine yirmi yoksa yüz zaten
""".split())


def stopword_temizle(tokens: list[str]) -> list[str]:
    """Verilen token listesinden Türkçe stop word'leri çıkarır."""
    return [t for t in tokens if t not in TURKCE_STOP_WORDS]


# ---------------------------------------------------------------------------
# 5. STEMMING / LEMMATIZATION - İKİ YÖNTEM KARŞILAŞTIRMASI (Gün 4 gündem maddesi)
# ---------------------------------------------------------------------------
# YÖNTEM A: Basit kural tabanlı stemming (deneysel, kaba)
# ---------------------------------------------------------------------------
# Bu, gerçek bir morfolojik analiz DEĞİLDİR - sadece en yaygın çekim eklerini
# sondan kırparak bir "tahmin" yapar. Test ettiğimizde "klima" -> "klim" gibi
# YANLIŞ kırpmalar (over-stemming) yaptığını gördük - bilinen bir zaafı.
_SUFFIXES = sorted([
    "lardan", "lerden", "larını", "lerini", "larına", "lerine",
    "ıyoruz", "iyoruz", "uyoruz", "üyoruz",
    "ıyor", "iyor", "uyor", "üyor",
    "ecek", "acak", "miş", "mış", "muş", "müş",
    "ler", "lar", "den", "dan", "nin", "nın", "nun", "nün",
    "de", "da", "ki", "im", "ım", "um", "üm",
    "in", "ın", "un", "ün", "si", "sı", "su", "sü",
    "ya", "ye", "e", "a", "i", "ı", "u", "ü",
], key=len, reverse=True)  # önce en uzun ek denenir


def basit_stem(word: str, min_length: int = 4) -> str:
    """Kelimeyi, sonundaki bilinen bir eki kırparak kökleştirmeye çalışır.
    BİLİNEN ZAAF: gerçek dilbilgisi kurallarını bilmediği için "klima" gibi
    kelimeleri yanlışlıkla "klim" şeklinde kırpabilir (over-stemming)."""
    for suffix in _SUFFIXES:
        if word.endswith(suffix) and len(word) - len(suffix) >= min_length:
            return word[: -len(suffix)]
    return word


def stem_uygula(tokens: list[str]) -> list[str]:
    return [basit_stem(t) for t in tokens]


# ---------------------------------------------------------------------------
# YÖNTEM B: Zeyrek ile gerçek morfolojik analiz (lemmatization)
# ---------------------------------------------------------------------------
# Zeyrek, Türkçe için gerçek dilbilgisi kurallarını modelleyen açık kaynak
# bir kütüphanedir (pip install zeyrek). Kural tabanlı tahmin yerine kelimenin
# gerçek kökünü ve olası ek yapısını analiz eder - bu yüzden basit_stem'e göre
# çok daha isabetli sonuç verir (örn. "klima" -> "klima", kırpmaz).
# Analyzer'ı her kelimede yeniden oluşturmak YAVAŞ olur, bu yüzden modülde
# BİR KEZ oluşturup tekrar tekrar kullanıyoruz (lazy loading).
_zeyrek_analyzer = None


def _get_zeyrek_analyzer():
    global _zeyrek_analyzer
    if _zeyrek_analyzer is None:
        import zeyrek
        _zeyrek_analyzer = zeyrek.MorphAnalyzer()
    return _zeyrek_analyzer


def zeyrek_lemmatize(word: str) -> str:
    """Zeyrek ile kelimenin lemma (sözlük kökü) formunu bulur.

    ÖNEMLİ - TEKRARLANABİLİRLİK (REPRODUCIBILITY) SORUNU VE ÇÖZÜMÜ:
    Zeyrek birden fazla olası kök bulduğunda (morfolojik belirsizlik,
    örn. 'kuruna' -> 'kur' veya 'kurumak' olabilir), iç algoritmasının
    hangi adayı "ilk sıraya" koyduğu Python'ın PYTHONHASHSEED değerine
    bağlı olarak HER ÇALIŞTIRMADA DEĞİŞEBİLİYOR (test ederek doğrulandı).
    Bu, deneylerin tekrarlanabilir olmaması anlamına gelir - kabul edilemez.
    Bu yüzden Zeyrek'in kendi sıralamasına güvenmek yerine, adaylar arasında
    KENDİMİZ sabit bir kural uyguluyoruz: en kısa kelimeyi seç, eşitlik
    durumunda alfabetik olarak ilkini seç. Bu kural performans açısından
    "en doğru" olanı garanti etmez, ama HER ÇALIŞTIRMADA AYNI SONUCU
    vermeyi garanti eder - ki bir ML deneyinde bu çok daha önemlidir.

    Analiz başarısız olursa (bilinmeyen kelime, yazım hatası vb.) kelimeyi
    olduğu gibi döndürürüz."""
    analyzer = _get_zeyrek_analyzer()
    try:
        sonuc = analyzer.lemmatize(word)
        if sonuc and sonuc[0][1]:
            adaylar = sonuc[0][1]
            secilen = sorted(adaylar, key=lambda w: (len(w), w))[0]
            return turkce_kucult(secilen)
    except Exception:
        pass
    return word


def zeyrek_uygula(tokens: list[str]) -> list[str]:
    return [zeyrek_lemmatize(t) for t in tokens]


# ---------------------------------------------------------------------------
# TÜM PIPELINE'I BİRLEŞTİREN ANA FONKSİYON
# ---------------------------------------------------------------------------
def preprocess(text: str, method: str = "yok") -> str:
    """Ham metni alır, tüm ön işleme adımlarından geçirir, temizlenmiş
    metni (boşlukla ayrılmış tokenler halinde) string olarak döndürür.
    TfidfVectorizer bir string bekler, bu yüzden liste değil string döndürüyoruz.

    method: kök bulma yöntemi seçimi.
        "yok"    -> stemming/lemmatization uygulanmaz, kelimeler olduğu gibi kalır
        "stem"   -> basit_stem (kural tabanlı, hızlı ama over-stemming riski var)
        "zeyrek" -> zeyrek_lemmatize (gerçek morfolojik analiz, daha yavaş ama
                    daha isabetli)
    Model eğitiminde (Gün 6) üç versiyon de ayrı ayrı denenip karşılaştırılacak."""
    text = turkce_kucult(text)
    text = noktalama_temizle(text)
    tokens = tokenize(text)
    tokens = stopword_temizle(tokens)

    if method == "stem":
        tokens = stem_uygula(tokens)
    elif method == "zeyrek":
        tokens = zeyrek_uygula(tokens)
    elif method != "yok":
        raise ValueError(f"Bilinmeyen method: {method!r}. 'yok', 'stem' veya 'zeyrek' olmalı.")

    return " ".join(tokens)


if __name__ == "__main__":
    # Hızlı manuel test
    ornek = "Şirket sözcüsü, \"Kullanıcı gizliliği bizim için önceliktir\" dedi."
    print("Orijinal:              ", ornek)
    print("preprocess (yok)   :   ", preprocess(ornek, method="yok"))
    print("preprocess (stem)  :   ", preprocess(ornek, method="stem"))
    print("preprocess (zeyrek):   ", preprocess(ornek, method="zeyrek"))