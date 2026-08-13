"""
test_preprocessing.py
preprocessing.py'deki fonksiyonları görsel olarak incelemek ve
birkaç temel varsayımı doğrulamak için kullanılır.
Çalıştırmak için: python test_preprocessing.py
"""
from preprocessing import (
    turkce_kucult,
    noktalama_temizle,
    tokenize,
    stopword_temizle,
    basit_stem,
    zeyrek_lemmatize,
    preprocess,
)

# ---------------------------------------------------------------------------
# BÖLÜM 1: Kendi cümlelerini buraya ekleyip deneyebilirsin
# NOT: preprocessing.py fonksiyonları konudan bağımsızdır (herhangi bir
# Türkçe metinde çalışır) - ama biz burada projemizin GERÇEK konusuyla
# (haber sınıflandırma) tutarlı örnekler kullanıyoruz, veri setimizden
# (train.csv) alınan gerçek cümleler bunlar.
# ---------------------------------------------------------------------------
KENDI_CUMLELERIM = [
    # Spor
    "Ligin lider ekibi son dakika golüyle beraberliği yakaladı.",
    # Ekonomi - soru tipi
    "Faiz kararı döviz kuruna nasıl yansıyacak?",
    # Teknoloji - alıntı tipi
    'Şirket sözcüsü, "Kullanıcı gizliliği bizim için önceliktir" dedi.',
    # Sağlık - başlık tipi
    "Uzmanlardan mevsimsel hastalık uyarısı",
    # Kendi cümlelerini buraya ekle (train.csv'den kopyalayabilirsin):
    # "...",
]

print("=" * 70)
print("BÖLÜM 1: Cümle bazında üç yöntemin karşılaştırması")
print("(Not: Zeyrek ilk çalıştırmada biraz yavaş başlayabilir, normaldir)")
print("=" * 70)
for cumle in KENDI_CUMLELERIM:
    print(f"\nOrijinal:            {cumle}")
    print(f"preprocess (yok)   : {preprocess(cumle, method='yok')}")
    print(f"preprocess (stem)  : {preprocess(cumle, method='stem')}")
    print(f"preprocess (zeyrek): {preprocess(cumle, method='zeyrek')}")

# ---------------------------------------------------------------------------
# BÖLÜM 2: Basit doğrulamalar (assert) - bir şey bozulursa hata verir
# ---------------------------------------------------------------------------
print("\n" + "=" * 70)
print("BÖLÜM 2: Otomatik doğrulamalar")
print("=" * 70)

# Türkçe İ/I dönüşümü doğru mu?
assert turkce_kucult("İSTANBUL") == "istanbul", "İ dönüşümü hatalı!"
assert turkce_kucult("IĞDIR") == "ığdır", "I dönüşümü hatalı!"
print("✓ Türkçe büyük/küçük harf dönüşümü doğru çalışıyor.")

# Noktalama temizliği kelimeleri birbirine yapıştırmıyor mu?
sonuc = noktalama_temizle("klima,buzdolabı")
assert "klimabuzdolabı" not in sonuc, "Kelimeler birbirine yapışmış!"
print("✓ Noktalama temizliği kelimeleri birbirine yapıştırmıyor.")

# Stop word temizliği çalışıyor mu?
tokenler = tokenize("klima ve buzdolabı için bir çözüm")
stopsuz = stopword_temizle(tokenler)
assert "ve" not in stopsuz, "Stop word temizliği 've' kelimesini kaçırdı!"
assert "için" not in stopsuz, "Stop word temizliği 'için' kelimesini kaçırdı!"
assert "klima" in stopsuz, "Stop word temizliği anlamlı bir kelimeyi silmiş!"
print("✓ Stop word temizliği doğru çalışıyor.")

print("\nTüm doğrulamalar başarılı! ✅")