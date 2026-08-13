"""
tfidf_vektorlestir.py
train.csv ve test.csv'deki metinleri, preprocessing.py'deki üç yöntemle
(yok / stem / zeyrek) ayrı ayrı ön işler, sonra TfidfVectorizer ile
sayısal vektörlere dönüştürür.

ÖNEMLİ - VERİ SIZINTISINI (DATA LEAKAGE) ÖNLEME:
TfidfVectorizer SADECE train verisiyle fit edilir (yani sözlük/vocabulary
ve IDF değerleri sadece train'den öğrenilir). Test verisi sadece transform
edilir - fit edilmez. Eğer test verisiyle de fit edersek, model gerçekte
"görmemesi gereken" istatistiksel bilgiye (test setindeki kelime dağılımına)
dolaylı olarak erişmiş olur - bu, gerçek dünya performansını olduğundan
iyi gösteren, yanıltıcı bir hatadır.
"""
import pandas as pd
import pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from preprocessing import preprocess

train_df = pd.read_csv("../data/train.csv")
test_df = pd.read_csv("../data/test.csv")

METHODS = ["yok", "stem", "zeyrek"]

for method in METHODS:
    print(f"\n{'='*60}")
    print(f"Yöntem: {method}")
    print(f"{'='*60}")

    # 1) Ön işleme uygula (her iki sete de AYNI preprocess fonksiyonuyla)
    train_texts = train_df["text"].apply(lambda t: preprocess(t, method=method))
    test_texts = test_df["text"].apply(lambda t: preprocess(t, method=method))

    # 2) TF-IDF vectorizer'ı SADECE train ile fit et
    vectorizer = TfidfVectorizer()
    X_train = vectorizer.fit_transform(train_texts)
    # 3) Test verisini SADECE transform et (fit etme!)
    X_test = vectorizer.transform(test_texts)

    print(f"Sözlük (vocabulary) boyutu: {len(vectorizer.vocabulary_)}")
    print(f"Eğitim matrisi boyutu:      {X_train.shape}  (satır=belge, sütun=kelime)")
    print(f"Test matrisi boyutu:        {X_test.shape}")

    # Seyreklik oranını gösterelim (Aşama 4'te bahsettiğimiz kavram)
    doluluk_orani = X_train.nnz / (X_train.shape[0] * X_train.shape[1])
    print(f"Eğitim matrisinde doluluk oranı: %{doluluk_orani*100:.2f} "
          f"(geri kalanı sıfır - seyreklik/sparsity)")

    # İleride model eğitiminde (Gün 6) kullanmak üzere kaydediyoruz
    with open(f"../data/tfidf_{method}.pkl", "wb") as f:
        pickle.dump({
            "vectorizer": vectorizer,
            "X_train": X_train,
            "X_test": X_test,
            "y_train": train_df["category"].values,
            "y_test": test_df["category"].values,
            "sablon_tipi_test": test_df["sablon_tipi"].values,
        }, f)
    print(f"Kaydedildi: data/tfidf_{method}.pkl")

print("\n\nÜç yöntem için de TF-IDF vektörleştirme tamamlandı.")
print("Gün 6'da bu üç .pkl dosyasını yükleyip model performanslarını karşılaştıracağız.")