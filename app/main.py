"""
main.py
Gün 8-9 - FastAPI ile REST API.

Çalıştırmak için (app/ klasöründeyken):
    uvicorn main:app --reload

Sonra tarayıcıda http://127.0.0.1:8000/docs adresine gidip
Swagger UI üzerinden API'yi interaktif olarak deneyebilirsin.
"""
import os
import sys
import pickle

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

# src/ klasöründeki preprocessing.py'yi import edebilmek için path'e ekliyoruz.
# Böylece preprocessing mantığını İKİ YERDE (model eğitimi ve API) AYRI AYRI
# yazmak zorunda kalmıyoruz - tek doğru kaynak (single source of truth) src/preprocessing.py.
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))
from preprocessing import preprocess  # noqa: E402

# ---------------------------------------------------------------------------
# UYGULAMA BAŞLARKEN: modeli BİR KEZ yükle (her istekte yeniden yüklemek
# ciddi performans kaybı yaratır)
# ---------------------------------------------------------------------------
MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "final_model.pkl")

with open(MODEL_PATH, "rb") as f:
    final_model = pickle.load(f)

vectorizer = final_model["vectorizer"]
models = {
    "naive_bayes": final_model["naive_bayes"],
    "logistic_regression": final_model["logistic_regression"],
}
PREPROCESSING_METHOD = final_model["preprocessing_method"]
DEFAULT_MODEL = final_model["default_model"]
CATEGORIES = final_model["categories"]

app = FastAPI(
    title="Türkçe Haber Sınıflandırma API",
    description="Türkçe haber metinlerini otomatik olarak kategorilere "
                "(Spor, Ekonomi, Teknoloji, Sağlık, Siyaset, Kültür-Sanat) "
                "ayıran bir NLP servisi.",
    version="1.0.0",
)


# ---------------------------------------------------------------------------
# PYDANTIC ŞEMALARI (istek/cevap gövdelerinin yapısı)
# ---------------------------------------------------------------------------
class MetinInput(BaseModel):
    text: str = Field(..., min_length=1, description="Sınıflandırılacak Türkçe metin")

    class Config:
        json_schema_extra = {
            "example": {"text": "Milli takım play-off yarı finaline yükseldi."}
        }


class TahminSonucu(BaseModel):
    kategori: str
    olasilik: float
    kullanilan_model: str


class KarsilastirmaSonucu(BaseModel):
    naive_bayes: TahminSonucu
    logistic_regression: TahminSonucu
    hemfikir_mi: bool


# ---------------------------------------------------------------------------
# ORTAK YARDIMCI FONKSİYON
# ---------------------------------------------------------------------------
def _tahmin_yap(text: str, model_name: str) -> TahminSonucu:
    """Metni ön işler, vektörleştirir, verilen modelle tahmin yapar.
    predict_proba ile sadece kategoriyi değil, modelin bu tahmine ne kadar
    'emin' olduğunu da (olasılık) döndürür - bu bir bonus özellik, mailde
    zorunlu tutulmayan ama projeye değer katan bir ek."""
    islenmis_metin = preprocess(text, method=PREPROCESSING_METHOD)
    vektor = vectorizer.transform([islenmis_metin])

    model = models[model_name]
    tahmin = model.predict(vektor)[0]
    olasiliklar = model.predict_proba(vektor)[0]
    # En yüksek olasılığı (tahmin edilen kategoriye ait olanı) bul
    max_olasilik = olasiliklar.max()

    return TahminSonucu(
        kategori=tahmin,
        olasilik=round(float(max_olasilik), 4),
        kullanilan_model=model_name,
    )


# ---------------------------------------------------------------------------
# ENDPOINT'LER
# ---------------------------------------------------------------------------
@app.get("/")
def ana_sayfa():
    return {
        "mesaj": "Türkçe Haber Sınıflandırma API'sine hoş geldiniz.",
        "kategoriler": CATEGORIES,
        "dokumantasyon": "/docs",
    }


@app.post("/predict", response_model=TahminSonucu)
def predict(girdi: MetinInput):
    """Verilen Türkçe metni, varsayılan model (Logistic Regression) ile
    sınıflandırır ve tahmin edilen kategoriyi + olasılık skorunu döndürür."""
    metin = girdi.text.strip()
    if not metin:
        raise HTTPException(status_code=400, detail="Metin boş olamaz.")
    return _tahmin_yap(metin, DEFAULT_MODEL)


@app.post("/predict/compare", response_model=KarsilastirmaSonucu)
def predict_compare(girdi: MetinInput):
    """BONUS ENDPOINT: Aynı metni HEM Naive Bayes HEM Logistic Regression
    ile sınıflandırır, ikisinin sonucunu yan yana döndürür. Bu, iki farklı
    algoritmanın aynı girdide ne kadar 'hemfikir' olduğunu görmeyi sağlar -
    raporun için ilginç bir karşılaştırma imkanı sunar."""
    metin = girdi.text.strip()
    if not metin:
        raise HTTPException(status_code=400, detail="Metin boş olamaz.")

    nb_sonuc = _tahmin_yap(metin, "naive_bayes")
    lr_sonuc = _tahmin_yap(metin, "logistic_regression")

    return KarsilastirmaSonucu(
        naive_bayes=nb_sonuc,
        logistic_regression=lr_sonuc,
        hemfikir_mi=(nb_sonuc.kategori == lr_sonuc.kategori),
    )