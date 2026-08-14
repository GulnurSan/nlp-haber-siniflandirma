"""
degerlendirme.py
Gün 6 - Detaylı Değerlendirme:
1) Her yöntem+model kombinasyonu için classification_report (precision/recall/F1)
2) En iyi kombinasyon için confusion matrix görselleştirmesi
3) sablon_tipi (başlık/soru/alıntı/klasik) bazında kırılım analizi
   - Model, cümle tipi olarak hangi bilgiyle eğitilmedi (Gün 3'te karar verdiğimiz gibi),
     bu yüzden bu analiz "modelin doğal, görmediği bir boyutta nasıl davrandığını"
     gösteriyor - dürüst bir genelleme testi.
"""
import pickle
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import classification_report, confusion_matrix

METHODS = ["yok", "stem", "zeyrek"]
MODEL_NAMES = ["naive_bayes", "logistic_regression"]

CATEGORIES = ["Spor", "Ekonomi", "Teknoloji", "Sağlık", "Siyaset", "Kültür-Sanat"]

# ---------------------------------------------------------------------------
# 1) TÜM KOMBİNASYONLAR İÇİN classification_report ÖZETİ
# ---------------------------------------------------------------------------
print("=" * 80)
print("BÖLÜM 1: Tüm yöntem+model kombinasyonları için classification_report")
print("=" * 80)

all_predictions = {}  # ileride sablon_tipi analizi için saklıyoruz

for method in METHODS:
    with open(f"../data/tfidf_{method}.pkl", "rb") as f:
        tfidf_data = pickle.load(f)
    with open(f"../data/models_{method}.pkl", "rb") as f:
        model_data = pickle.load(f)

    X_test = tfidf_data["X_test"]
    y_test = tfidf_data["y_test"]
    sablon_test = tfidf_data["sablon_tipi_test"]

    for model_name in MODEL_NAMES:
        model = model_data[model_name]
        y_pred = model.predict(X_test)
        all_predictions[(method, model_name)] = (y_test, y_pred, sablon_test)

        print(f"\n--- {method} + {model_name} ---")
        print(classification_report(y_test, y_pred, zero_division=0))

# ---------------------------------------------------------------------------
# 2) EN İYİ KOMBİNASYON İÇİN CONFUSION MATRIX (zeyrek + logistic_regression)
# ---------------------------------------------------------------------------
print("\n" + "=" * 80)
print("BÖLÜM 2: En iyi kombinasyon (zeyrek + logistic_regression) - Confusion Matrix")
print("=" * 80)

best_method, best_model_name = "zeyrek", "logistic_regression"
y_test, y_pred, sablon_test = all_predictions[(best_method, best_model_name)]

cm = confusion_matrix(y_test, y_pred, labels=CATEGORIES)
print("\nConfusion Matrix (satır=gerçek kategori, sütun=tahmin edilen kategori):")
cm_df = pd.DataFrame(cm, index=CATEGORIES, columns=CATEGORIES)
print(cm_df)

plt.figure(figsize=(8, 6))
sns.heatmap(cm_df, annot=True, fmt="d", cmap="Blues", cbar=True)
plt.title(f"Confusion Matrix - {best_method} + {best_model_name}")
plt.ylabel("Gerçek Kategori")
plt.xlabel("Tahmin Edilen Kategori")
plt.tight_layout()
plt.savefig("../data/confusion_matrix.png", dpi=150)
print("\nGörselleştirme kaydedildi: data/confusion_matrix.png")

# ---------------------------------------------------------------------------
# 3) sablon_tipi (BAŞLIK/SORU/ALINTI/KLASİK) BAZINDA KIRILIM ANALİZİ
# ---------------------------------------------------------------------------
print("\n" + "=" * 80)
print("BÖLÜM 3: sablon_tipi bazında doğruluk kırılımı (tüm kombinasyonlar)")
print("=" * 80)

kirilim_sonuclari = []
for (method, model_name), (y_test, y_pred, sablon_test) in all_predictions.items():
    df = pd.DataFrame({"gercek": y_test, "tahmin": y_pred, "sablon_tipi": sablon_test})
    df["dogru_mu"] = df["gercek"] == df["tahmin"]
    for sablon in df["sablon_tipi"].unique():
        alt_df = df[df["sablon_tipi"] == sablon]
        dogruluk = alt_df["dogru_mu"].mean()
        kirilim_sonuclari.append({
            "yontem": method,
            "model": model_name,
            "sablon_tipi": sablon,
            "ornek_sayisi": len(alt_df),
            "dogruluk": round(dogruluk, 4),
        })

kirilim_df = pd.DataFrame(kirilim_sonuclari)

# En iyi kombinasyon için özel olarak göster (en önemli bulgu)
print(f"\n--- {best_method} + {best_model_name} için şablon tipi kırılımı ---")
best_kirilim = kirilim_df[
    (kirilim_df["yontem"] == best_method) & (kirilim_df["model"] == best_model_name)
].sort_values("dogruluk")
print(best_kirilim.to_string(index=False))

print("\n--- Tüm kombinasyonlar için şablon tipi kırılımı (özet pivot tablo) ---")
pivot = kirilim_df.pivot_table(
    index=["yontem", "model"], columns="sablon_tipi", values="dogruluk"
)
print(pivot.round(3))

kirilim_df.to_csv("../data/sablon_tipi_kirilim.csv", index=False)
print("\nKaydedildi: data/sablon_tipi_kirilim.csv")