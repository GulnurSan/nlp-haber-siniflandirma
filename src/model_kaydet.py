"""
model_kaydet.py
Gün 7 - Model Kaydetme:
Gün 5-6'da eğittiğimiz ve değerlendirdiğimiz modeller arasından EN İYİ
performansı veren kombinasyonu (zeyrek + logistic_regression, ayrıca
karşılaştırma için zeyrek + naive_bayes da) API'nin doğrudan kullanacağı
tek, temiz bir dosyada (final_model.pkl) birleştirir.

Bu dosya, hangi ön işleme yönteminin kullanıldığı bilgisini de (metadata
olarak) saklar - API, gelen bir metni işlerken preprocessing.py'deki
preprocess() fonksiyonunu AYNI method ile çağırmak zorunda, aksi halde
eğitimde görülen kelime dağarcığıyla API'ye gelen kelime dağarcığı
uyuşmaz (tutarsız sonuçlar üretir).
"""
import pickle

SECILEN_YONTEM = "zeyrek"  # Gün 6'da en iyi performansı veren yöntem

with open(f"../data/models_{SECILEN_YONTEM}.pkl", "rb") as f:
    model_data = pickle.load(f)

final_model = {
    "vectorizer": model_data["vectorizer"],
    "naive_bayes": model_data["naive_bayes"],
    "logistic_regression": model_data["logistic_regression"],
    "preprocessing_method": SECILEN_YONTEM,
    "categories": sorted(model_data["logistic_regression"].classes_.tolist()),
    "default_model": "logistic_regression",  # API varsayılan olarak bunu kullanacak
}

with open("../data/final_model.pkl", "wb") as f:
    pickle.dump(final_model, f)

print("final_model.pkl kaydedildi.")
print(f"  Seçilen ön işleme yöntemi: {final_model['preprocessing_method']}")
print(f"  Varsayılan model: {final_model['default_model']}")
print(f"  Kategoriler: {final_model['categories']}")
print(f"  Saklanan modeller: naive_bayes, logistic_regression (ikisi de - "
      f"API'de karşılaştırma endpoint'i için)")