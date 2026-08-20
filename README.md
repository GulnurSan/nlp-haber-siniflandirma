# Türkçe Haber Metni Sınıflandırma

Türkçe haber metinlerini otomatik olarak 6 kategoriden birine (**Spor, Ekonomi, Teknoloji, Sağlık, Siyaset, Kültür-Sanat**) sınıflandıran bir NLP projesi. TF-IDF ile özellik çıkarımı, Naive Bayes ve Logistic Regression ile sınıflandırma, ve FastAPI ile REST API üzerinden sunum içerir.

Projenin detaylı teknik raporu için: [RAPOR.md](RAPOR.md)

## Özellikler

- Özgün, şablon tabanlı üretilmiş 240 örneklik Türkçe veri seti
- Türkçe'ye özgü metin ön işleme (büyük/küçük harf, stop words, stemming/lemmatization)
- Üç ön işleme yönteminin (ham/kural tabanlı stem/Zeyrek morfolojik analiz) karşılaştırmalı değerlendirmesi
- Naive Bayes ve Logistic Regression modelleri, cross-validation ve GridSearchCV ile optimize edilmiş
- FastAPI tabanlı REST API: kategori tahmini + olasılık skoru + iki model karşılaştırma endpoint'i

En iyi model kombinasyonu (Zeyrek ön işleme + Logistic Regression) ile test setinde **%83.3 doğruluk** elde edilmiştir.

## Proje Yapısı

```
├── data/                   # Veri seti, üretim/bölme scriptleri, değerlendirme çıktıları
├── src/                    # Ön işleme, TF-IDF, model eğitimi ve değerlendirme kodları
├── app/                    # FastAPI uygulaması
├── requirements.txt
├── RAPOR.md                 # Detaylı teknik rapor
└── README.md
```

## Kurulum

1. Depoyu klonlayın ve klasöre girin:
   ```
   git clone https://github.com/GulnurSan/nlp-haber-siniflandirma.git
   cd nlp-haber-siniflandirma
   ```

2. Sanal ortam oluşturup aktif edin:
   ```
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Mac/Linux:
   source venv/bin/activate
   ```

3. Bağımlılıkları kurun:
   ```
   pip install -r requirements.txt
   ```

4. Zeyrek kütüphanesinin ihtiyaç duyduğu NLTK veri paketini indirin (**tek seferlik, zorunlu bir adım**):
   ```
   python -c "import nltk; nltk.download('punkt_tab')"
   ```

## Pipeline'ı Çalıştırma (API'den Önce Zorunlu)

`data/final_model.pkl` dosyası, boyutu ve yeniden üretilebilir olması nedeniyle bu depoya dahil edilmemiştir. API'yi çalıştırmadan önce, aşağıdaki scriptleri **sırasıyla** `src/` klasöründe çalıştırmanız gerekir:

```
cd src
python generate_dataset.py
python split_dataset.py
python tfidf_vektorlestir.py
python model_egitimi.py
python model_kaydet.py
```

Bu adımların tamamı birkaç dakika içinde tamamlanır ve `data/final_model.pkl` dosyasını oluşturur.

(Opsiyonel) Detaylı değerlendirme çıktılarını (confusion matrix, şablon tipi kırılımı) yeniden üretmek isterseniz:
```
python degerlendirme.py
```

## API'yi Çalıştırma

```
cd app
uvicorn main:app --reload
```

Sunucu ayağa kalktıktan sonra, tarayıcıda **http://127.0.0.1:8000/docs** adresine giderek Swagger UI üzerinden API'yi interaktif olarak test edebilirsiniz.

### Örnek İstek

```
curl -X POST http://127.0.0.1:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "Milli takım play-off yarı finaline yükseldi."}'
```

Örnek cevap:
```json
{"kategori": "Spor", "olasilik": 0.9929, "kullanilan_model": "logistic_regression"}
```

İki modeli aynı anda karşılaştırmak için `/predict/compare` endpoint'i de kullanılabilir.

## Kullanılan Teknolojiler

Python, pandas, scikit-learn, Zeyrek (Türkçe morfolojik analiz), matplotlib, seaborn, FastAPI, uvicorn.

## Lisans / Not

Bu proje bir staj programı kapsamında eğitim amaçlı geliştirilmiştir. Veri seti tamamen özgün olarak üretilmiş olup, herhangi bir gerçek haber kaynağından alınmamıştır.