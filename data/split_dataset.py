"""
dataset.csv dosyasını %70 eğitim / %30 test olarak ayırır.
- stratify=category: her iki sette de kategori oranlarının korunmasını sağlar.
- sablon_tipi sütunu model girdisi (feature) olarak KULLANILMAZ, sadece ileride
  (Aşama 6 - Değerlendirme) test setindeki tahminleri şablon tipine göre
  kırılımlı incelemek için saklanır.
"""
import pandas as pd
from sklearn.model_selection import train_test_split

df = pd.read_csv("dataset.csv")

print("Toplam örnek sayısı:", len(df))
print("\nKategori dağılımı (tüm veri seti):")
print(df["category"].value_counts())

train_df, test_df = train_test_split(
    df,
    test_size=0.30,
    random_state=42,
    stratify=df["category"],  # kategori oranlarının train/test'te korunmasını sağlar
)

train_df.to_csv("train.csv", index=False)
test_df.to_csv("test.csv", index=False)

print("\n--- Bölme sonrası ---")
print(f"Eğitim (train) seti: {len(train_df)} örnek (%{len(train_df)/len(df)*100:.0f})")
print(f"Test seti:           {len(test_df)} örnek (%{len(test_df)/len(df)*100:.0f})")

print("\nEğitim setinde kategori dağılımı:")
print(train_df["category"].value_counts())

print("\nTest setinde kategori dağılımı:")
print(test_df["category"].value_counts())

print("\nTest setinde şablon_tipi dağılımı (ileride kırılım analizi için):")
print(test_df["sablon_tipi"].value_counts())