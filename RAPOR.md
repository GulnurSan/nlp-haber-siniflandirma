# Türkçe Haber Metni Sınıflandırma Projesi - Teknik Rapor

## 1. Projenin Amacı ve Kapsamı

Staj programı kapsamında, Türkçe metinleri belirlenen kategorilere göre otomatik olarak sınıflandıran bir NLP (Doğal Dil İşleme) modeli geliştirmem istendi. Verilen örnekte teknik servis şikayeti (ör. klima arızası) senaryosu üzerinden bir sınıflandırma sistemi tarif edilmişti; ben bunun yerine haber metni sınıflandırmasını tercih ettim.

Bu tercihin sebepleri:
- Haber metinleri, teknik servis şikayetlerine kıyasla çok daha zengin bir kelime dağarcığına ve cümle çeşitliliğine sahip; bu da NLP tekniklerinin (özellikle TF-IDF'in) gücünü göstermek için daha öğretici bir zemin sağlıyor.
- Haber sınıflandırma, gerçek dünyada daha genel-geçer ve yaygın bir NLP problemi.
- Projenin portfolyo değeri açısından da daha genel ilgi çekebilecek bir konu.

Proje kapsamında 6 kategori belirlendi: Spor, Ekonomi, Teknoloji, Sağlık, Siyaset, Kültür-Sanat. Bu kategoriler, her birinin kendine özgü ve birbirinden ayırt edilebilir bir kelime dağarcığına sahip olması gözetilerek seçildi.

Projenin kapsamı; özgün bir Türkçe veri setinin oluşturulmasından, metin ön işleme, TF-IDF ile özellik çıkarımı, makine öğrenmesi modellerinin (Naive Bayes ve Logistic Regression) eğitilip karşılaştırılmasına, ve son olarak eğitilen modelin bir REST API üzerinden kullanılabilir hale getirilmesine kadar uzanan uçtan uca bir NLP iş akışını kapsamaktadır.

Projeyi yalnızca "çalışan bir model" üretmek amacıyla değil, doğal dil işleme sürecinin veri hazırlamadan model değerlendirmeye kadar olan tüm temel aşamalarını gerçekten anlamak ve içselleştirmek amacıyla ele aldım - bu yaklaşım, mailde de projenin temel amacı olarak vurgulanan noktayla örtüşmektedir.

## 2. Kullanılan Teknolojiler ve Kütüphaneler

NLP, makine öğrenmesinin bir alt alanı olarak değerlendirildiğinde, Python dilinin bu alandaki geniş kütüphane ekosistemi ve yaygın kullanımı nedeniyle proje için en mantıklı tercih oldu.

Projede kullanılan kütüphaneler ve kullanım amaçları:

- **pandas**: Veri setinin (CSV dosyalarının) okunması, tablo (DataFrame) formatında işlenmesi ve bölme işleminden sonra sonuçların tekrar CSV olarak kaydedilmesi için kullanıldı. Pandas'ın kendisi bir bölme algoritması içermez; sadece veri taşıma/depolama katmanı olarak görev yaptı.
- **scikit-learn**: Projenin makine öğrenmesi omurgasını oluşturdu - train/test bölme işleminin kendisi (`train_test_split`, kategori dengesini koruyan `stratify` parametresiyle), TF-IDF vektörleştirme (`TfidfVectorizer`), sınıflandırma modelleri (`MultinomialNB`, `LogisticRegression`), cross-validation (`StratifiedKFold`) ve hiperparametre optimizasyonu (`GridSearchCV`) bu kütüphane ile gerçekleştirildi.
- **zeyrek**: Türkçe kelimelerin köklerini bulmak (lemmatization) için kullanıldı. Öncesinde kendi yazdığım basit, kural tabanlı bir stemming fonksiyonu denedim; ancak bu fonksiyon kelimelerin eklerini yanlış kesip hatalı köklere ulaşıyordu (örn. "klima" kelimesini "klim" olarak kırpması). Zeyrek, gerçek Türkçe morfolojik analiz kurallarını kullandığı için çok daha isabetli sonuçlar verdi; yine de tamamen hatasız değildi, kendine özgü bazı kısıtları oldu (detaylar "Karşılaşılan Problemler" bölümünde ele alınmıştır).
- **matplotlib / seaborn**: Model değerlendirme sonuçlarının (özellikle confusion matrix) görselleştirilmesi için kullanıldı.
- **FastAPI**: Eğitilen modelin bir REST API üzerinden dışarıya açılması için kullanıldı; otomatik istek doğrulama (Pydantic tabanlı) ve otomatik interaktif dokümantasyon (Swagger UI) sağlaması tercih sebebiydi.
- **uvicorn**: FastAPI uygulamasını çalıştıran ASGI sunucusu olarak kullanıldı.

Tüm bağımlılıklar, projeyi klonlayan başka bir kişinin birebir aynı kütüphane versiyonlarıyla çalışabilmesini sağlamak amacıyla `pip freeze` komutuyla `requirements.txt` dosyasına sabitlenmiştir.

## 3. Veri Setinin Oluşturulma Yöntemi

Proje için gerçek haber sitelerinden veri çekilmemiştir. Bunun iki nedeni vardır: birincisi telif hakkı - gerçek haber metinlerini izinsiz kullanmak/dağıtmak uygun olmaz; ikincisi ise projenin ruhu - amaç, veri setinin nasıl tasarlandığını, hangi kriterlere göre çeşitlendirildiğini ve modelin bu tasarımdan nasıl etkilendiğini bizzat deneyimlemekti. Bu yüzden tüm örnek metinler tarafımdan, kurgu olarak, şablon birleştirme yöntemiyle özgün şekilde üretilmiştir.

**İlk versiyon ve karşılaşılan sorun:** Veri setinin ilk versiyonu, her kategori için "özne + eylem + bağlam cümlesi" şeklinde tek bir şablon kalıbı kullanılarak üretildi (örn. "Şampiyon takım deplasmanda rakibini 3-1 mağlup etti. Karşılaşma stadyumda binlerce taraftar önünde oynandı."). Bu yaklaşım hızlı bir başlangıç sağlasa da, tüm cümlelerin aynı yapısal kalıpta olması nedeniyle yeterli çeşitlilik sağlamadığı görüldü - bu durumun, modelin gerçek kategori bilgisini değil, yüzeysel şablon kalıbını öğrenmesi riskini taşıdığı değerlendirildi.

**İkinci versiyon (nihai):** Bu sorunu gidermek için veri seti, dört farklı cümle tipini karıştıracak şekilde yeniden üretildi:
- **Klasik**: Tam, çok cümlelik haber metni tarzı.
- **Başlık**: Kısa, fiilsiz/eksiltili haber başlığı tarzı (örn. "Ligde puan durumu değişti").
- **Soru**: Haber sitelerinde sık görülen soru cümlesi formatı (örn. "Muhalefetin eleştirileri nasıl karşılandı?").
- **Alıntı**: Doğrudan konuşma/açıklama içeren cümle (örn. "Vali, 'Bölgedeki gelişmeleri yakından takip ediyoruz' dedi.").

Sonuç olarak toplam **240 benzersiz cümle** üretildi: 6 kategori × 40 örnek, ve her kategoride bu dört şablon tipinden eşit sayıda (10'ar) örnek bulunacak şekilde dengelendi. Veri seti `text` (metin), `category` (kategori) ve `sablon_tipi` (klasik/başlık/soru/alıntı) sütunlarından oluşan bir CSV dosyası (`dataset.csv`) olarak kaydedildi.

**Train/test bölünmesi:** Veri seti, modelin gerçekten genelleme yapıp yapmadığını güvenilir şekilde ölçebilmek amacıyla %70 eğitim / %30 test oranında bölündü. Bölme işleminde `stratify` parametresi kullanılarak her iki sette de kategori oranlarının korunması sağlandı; bu sayede eğitim setinde 168 (kategori başına 28), test setinde 72 (kategori başına 12) örnek elde edildi.

**`sablon_tipi` sütununün kullanım kararı:** Bu sütun, bilinçli olarak modelin girdisi (feature) olarak kullanılmadı; yalnızca değerlendirme aşamasında bir kırılım/analiz boyutu olarak saklandı. Bunun nedeni, gerçek bir API kullanıcısının gönderdiği metnin "hangi şablon tipinde" olduğu bilgisinin önceden bilinemeyecek olmasıdır - modeli bu bilgiyle eğitmek, gerçek dünyada mevcut olmayan bir veriye dayanmak anlamına gelir ve modelin gerçekçi olmayan bir performans sergilemesine yol açabilirdi.

## 4. Veri Ön İşleme Aşamaları

Ön işleme, sırasıyla şu adımlardan oluşan bir işlem hattı (`preprocess()` fonksiyonu) olarak tasarlandı; bu fonksiyon hem model eğitiminde hem de API'de birebir aynı şekilde kullanılarak tutarlılık garanti edildi.

**1) Türkçe'ye özgü küçük harf dönüşümü:** Python'ın standart `.lower()` metodunun Türkçe büyük İ/I harflerini hatalı çevirdiği tespit edildi (örn. `"İSTANBUL".lower()` çıktısı görsel olarak doğru görünse de, "İ" harfinin küçük hali olarak beklenmeyen bir Unicode karakter kombinasyonu üretiyor; ayrıca büyük "I" harfi de yanlışlıkla noktalı "i"ye çevriliyor, oysa Türkçe'de noktasız "ı"ya çevrilmesi gerekir). Bu sorunu gidermek için, büyük İ/I/Ç/Ğ/Ö/Ş/Ü harflerini önce doğru küçük harf karşılıklarına çeviren özel bir fonksiyon (`turkce_kucult`) yazıldı.

**2) Noktalama temizliği:** Noktalama işaretleri, kelimelerin birbirine yapışmasını önlemek amacıyla silinmek yerine boşlukla değiştirildi (örn. "klima,buzdolabı" ifadesinin yanlışlıkla "klimabuzdolabı" tek kelimesine dönüşmesi engellendi).

**3) Tokenization:** Boşluk tabanlı basit bir bölme işlemiyle metin kelimelere ayrıldı.

**4) Stop words (etkisiz kelime) temizliği:** Hazır bir Türkçe stop word listesi bulunamadığı için, "ve", "bir", "bu", "için" gibi sınıflandırma açısından ayırt edici bilgi taşımayan yaygın kelimelerden oluşan bir liste elle derlendi ve uygulandı.

**5) Stemming/Lemmatization (kök bulma) - iki yöntem karşılaştırması:** Bu aşama, mailde de araştırılması istenen bir konu olduğu için özel bir öneme sahipti ve iki farklı yaklaşım denenip karşılaştırıldı:

- **Kural tabanlı stemming (kendi yazdığım basit fonksiyon):** Kelimenin sonundaki bilinen çekim eklerini (-ler, -den, -ıyor vb.) sondan kırparak bir kök tahmini yapan basit bir fonksiyon yazıldı. Test edildiğinde bu yöntemin **over-stemming** (aşırı kırpma) sorunu yaşadığı görüldü - örneğin "klima" kelimesi yanlışlıkla "klim" olarak kırpıldı, çünkü fonksiyon gerçek bir dilbilgisi analizi yapmadan, sondaki "a" harfini bir ek sanarak kırpıyordu.

- **Zeyrek ile gerçek morfolojik analiz:** Over-stemming sorununu çözmek amacıyla, Türkçe için gerçek dilbilgisi kurallarını modelleyen açık kaynak bir kütüphane olan Zeyrek entegre edildi. Zeyrek, kural tabanlı yönteme kıyasla çok daha isabetli sonuçlar verdi (örn. "klima" kelimesini doğru şekilde hiç kırpmadan bıraktı; "beraberliği" kelimesini doğru şekilde "beraber" köküne indirdi). Ancak Zeyrek'in kurulumu ve kullanımı sürecinde çeşitli teknik sorunlarla karşılaşıldı (bkz. "Karşılaşılan Problemler" bölümü) ve Zeyrek'in de kendi sınırları olduğu (belirsizlik durumlarında zaman zaman hatalı kök seçimi yapabildiği) gözlemlendi.

Üç ön işleme varyantı (kök bulma uygulanmamış "yok", kural tabanlı "stem", Zeyrek tabanlı "zeyrek") ayrı ayrı üretilip TF-IDF vektörleştirme ve model eğitimi aşamalarında karşılaştırmalı olarak kullanıldı; bu karşılaştırmanın sonuçları "Model Değerlendirme Sonuçları" bölümünde detaylı olarak sunulmuştur.

## 5. TF-IDF Yönteminin Çalışma Mantığı

TF-IDF (Term Frequency - Inverse Document Frequency), metinleri makine öğrenmesi modellerinin işleyebileceği sayısal vektörlere dönüştürmek için kullanılan istatistiksel bir yöntemdir. İki bileşenin çarpımından oluşur:

**TF (Term Frequency - Terim Sıklığı):** Bir kelimenin, içinde bulunduğu metinde ne sıklıkla geçtiğini ölçer:

```
TF(kelime, metin) = (kelimenin metindeki geçiş sayısı) / (metindeki toplam kelime sayısı)
```

**IDF (Inverse Document Frequency - Ters Belge Sıklığı):** Bir kelimenin, tüm veri setinde ne kadar nadir veya yaygın olduğunu ölçer:

```
IDF(kelime) = log(toplam belge sayısı / kelimenin geçtiği belge sayısı)
```

Bir kelime az sayıda belgede geçiyorsa (nadir ise), o kelimenin IDF değeri yüksek olur - bu, kelimenin ayırt edicilik gücünün yüksek olduğu anlamına gelir. Buna karşılık, "ve", "bir" gibi hemen her belgede geçen kelimelerin IDF değeri sıfıra yaklaşır, yani ayırt edicilik güçleri düşüktür.

**TF-IDF = TF × IDF:** Bu çarpım, "bu kelime bu metinde sık geçiyor VE genel olarak nadir bir kelime, o halde bu metin için önemli/ayırt edici bir kelime" mantığını sayısallaştırır. Yöntemin mantığını somutlaştırmak amacıyla, üç küçük örnek belge ("klima soğutmuyor", "klima ses yapıyor", "buzdolabı soğutmuyor") üzerinde TF, IDF ve TF-IDF değerleri elle hesaplanarak doğrulanmış, ardından aynı mantığın `scikit-learn`'ün `TfidfVectorizer` sınıfı tarafından otomatik olarak nasıl uygulandığı incelenmiştir.

**Veri sızıntısının (data leakage) önlenmesi:** `TfidfVectorizer`, sözlüğünü (vocabulary) ve IDF değerlerini **yalnızca eğitim (train) verisiyle** öğrenecek şekilde (`fit`) kullanılmış; test verisi ise bu sözlükle sadece dönüştürülmüştür (`transform`). Test verisiyle de fit edilmesi durumunda, model gerçekte "görmemesi gereken" istatistiksel bilgiye dolaylı olarak erişmiş olur ve bu da gerçek dünya performansını olduğundan iyi gösteren yanıltıcı bir hataya yol açar.

**Ön işleme yönteminin sözlük boyutuna etkisi:** Üç farklı ön işleme yönteminin (yok/stem/zeyrek) TF-IDF sözlük boyutu üzerindeki etkisi karşılaştırıldığında şu sonuçlar elde edilmiştir:

| Yöntem | Sözlük Boyutu | Eğitim Matrisinde Doluluk Oranı |
|---|---|---|
| yok | 794 kelime | %0.88 |
| stem | 718 kelime | %0.97 |
| zeyrek | 505 kelime | %1.36 |

Kök bulma işleminin (özellikle Zeyrek'in), farklı çekimleri aynı köke indirerek sözlük boyutunu belirgin şekilde küçülttüğü ve buna bağlı olarak matrisin seyrekliğini (sparsity) azalttığı görülmüştür. Bu küçülmenin model performansına etkisi "Model Değerlendirme Sonuçları" bölümünde ele alınmıştır.

## 6. Kullanılan Makine Öğrenmesi Algoritması

Proje kapsamında iki farklı sınıflandırma algoritması eğitilip karşılaştırılmıştır: **Naive Bayes** ve **Logistic Regression**. İki algoritmanın da kullanılmasının nedeni, farklı felsefelere (biri olasılıksal, diğeri sınır-çizme tabanlı) dayanmaları nedeniyle aynı problemi farklı açılardan ele almaları ve bu sayede daha zengin bir karşılaştırma imkanı sunmalarıdır.

**Naive Bayes (MultinomialNB):** Bayes teoremine dayanan bu algoritma, bir metnin belirli bir kategoriye ait olma olasılığını, metindeki her kelimenin o kategoride görülme olasılıklarının çarpımı üzerinden hesaplar. "Naive" (saf) ismini, her kelimenin diğer kelimelerden bağımsız olduğu varsayımından alır - bu varsayım gerçekte tam doğru olmasa da (kelimeler arasında dilbilgisel ilişkiler vardır), pratikte metin sınıflandırmada oldukça başarılı sonuçlar verdiği bilinmektedir. Metin verisiyle çalışmaya uygun olması nedeniyle scikit-learn'ün `MultinomialNB` sınıfı tercih edilmiştir. Bir kelime eğitim verisinde hiç görülmemişse olasılığın sıfıra düşüp tüm tahmini bozmasını önlemek amacıyla **Laplace Smoothing** (kütüphanede `alpha` parametresiyle kontrol edilir) kullanılmıştır.

**Logistic Regression:** Bu algoritma, her kelimeye (TF-IDF özelliğine) bir ağırlık atayarak, bu ağırlıkların doğrusal bir kombinasyonunu sigmoid (çok sınıflı durumda softmax) fonksiyonundan geçirip 0-1 arası bir olasılık üretir. Naive Bayes'in aksine kelimeler arası bağımsızlık varsayımı yapmaz, ağırlıkları eğitim verisi üzerinden optimize ederek (gradient descent mantığıyla) öğrenir. Projede 6 kategori bulunduğu için çok sınıflı (multi-class) sınıflandırma söz konusudur; scikit-learn'ün `LogisticRegression` sınıfı bunu otomatik olarak uygun stratejiyle (One-vs-Rest veya multinomial/softmax) yönetmektedir. Modelin regularizasyon gücünü kontrol eden `C` parametresi hiperparametre araması ile optimize edilmiştir.

## 7. Modelin Eğitim Süreci

**Cross-validation (çapraz doğrulama):** Tek bir train/test bölünmesine güvenmenin, özellikle küçük bir veri setinde (168 eğitim örneği), "şansa bağlı" bir sonuç verme riski taşıdığı değerlendirilerek, model performansı **5-fold StratifiedKFold cross-validation** ile ölçülmüştür. Bu yöntemde eğitim verisi 5 eşit parçaya bölünür, her turda 4 parça ile eğitim yapılıp 1 parça ile doğrulama yapılır ve bu işlem her parça bir kez doğrulama seti olacak şekilde 5 kez tekrarlanır; sonuçta 5 farklı skorun ortalaması alınır. `StratifiedKFold` kullanılmasının nedeni, her bir parçada kategori oranlarının korunmasını sağlamaktır - küçük veri setlerinde bu, güvenilir bir değerlendirme için önemlidir.

**Hiperparametre optimizasyonu (GridSearchCV):** Naive Bayes'in `alpha` (Laplace smoothing gücü) ve Logistic Regression'ın `C` (regularizasyon gücü) parametreleri, önceden belirlenen bir değer aralığında (`alpha` için [0.01, 0.1, 0.5, 1.0, 2.0], `C` için [0.01, 0.1, 1.0, 10.0, 100.0]) `GridSearchCV` ile sistematik olarak taranmış; her bir değer için cross-validation skoru hesaplanarak en iyi performansı veren parametre seçilmiştir.

**Eğitim kapsamı:** Üç ön işleme yöntemi (yok/stem/zeyrek) ve iki algoritma (Naive Bayes, Logistic Regression) olmak üzere toplam **6 farklı model kombinasyonu** ayrı ayrı eğitilip değerlendirilmiştir. Tüm rastgelelik gerektiren işlemlerde (`train_test_split`, `StratifiedKFold`) sabit bir `random_state` (42) kullanılarak sonuçların tekrarlanabilir olması sağlanmıştır.

## 8. Model Değerlendirme Sonuçları

Altı model kombinasyonunun test seti üzerindeki doğruluk (accuracy) sonuçları aşağıdaki gibidir:

| Ön İşleme Yöntemi | Naive Bayes (Test) | Logistic Regression (Test) |
|---|---|---|
| yok | %62.50 | %69.44 |
| stem | %72.22 | %73.61 |
| zeyrek | **%81.94** | **%83.33** |

En iyi performansı **Zeyrek ön işleme + Logistic Regression** kombinasyonu vermiştir (%83.33 test doğruluğu).

**Kategori bazında değerlendirme (classification_report):** En iyi kombinasyon için kategori bazında precision, recall ve F1-score değerleri incelenmiş; genel olarak tüm kategorilerde tutarlı ve yüksek skorlar elde edilmiştir.

**Confusion Matrix bulguları:** En iyi kombinasyonun (zeyrek + Logistic Regression) confusion matrix'i incelendiğinde, modelin çoğunlukla doğru tahminler yaptığı (köşegen üzerinde yoğunlaşma), ancak **Teknoloji kategorisinin 2 örnekte yanlışlıkla Kültür-Sanat olarak tahmin edildiği** görülmüştür. Bu durumun, iki kategoride de ortak geçebilen genel terimlerden (örn. "yeni", "tanıttı" gibi) kaynaklanabileceği değerlendirilmiştir.

**`sablon_tipi` (şablon tipi) bazında kırılım analizi:** Test setindeki tahminler, veri setinde saklanan (ama modele girdi olarak verilmeyen) şablon tipi bilgisine göre kırılımlı olarak da incelenmiştir:

| Yöntem | Model | alıntı | başlık | klasik | soru |
|---|---|---|---|---|---|
| yok | Naive Bayes | %58.8 | %63.6 | %66.7 | %60.0 |
| yok | Logistic Regression | %70.6 | %63.6 | %83.3 | %60.0 |
| stem | Naive Bayes | %70.6 | %68.2 | %77.8 | %73.3 |
| stem | Logistic Regression | %76.5 | %68.2 | %88.9 | %60.0 |
| zeyrek | Naive Bayes | %70.6 | %77.3 | %83.3 | **%100.0** |
| zeyrek | Logistic Regression | %70.6 | %77.3 | %88.9 | **%100.0** |

Bu tablodan iki belirgin örüntü öne çıkmaktadır: (1) **"soru" tipi cümlelerde Zeyrek yöntemi her iki modelde de mükemmel (%100) performans göstermiştir**, ancak aynı kategori "yok" ve "stem" yöntemlerinde en düşük performansı vermiştir; (2) **"klasik" (tam cümle) tipi, neredeyse tüm kombinasyonlarda en yüksek performansı sağlamıştır** - daha uzun ve bağlamsal olarak zengin cümlelerin modele daha fazla sinyal sağladığı değerlendirilmektedir. Buna karşın **"başlık" (kısa, eksiltili) tipi genel olarak en zayıf performanslardan birini vermiştir**, muhtemelen düşük kelime sayısının modele daha az bilgi sunmasından kaynaklanmaktadır.

## 9. Elde Edilen Metrikler ve Sonuçların Yorumlanması

**Ön işleme yönteminin performansa etkisi:** En çarpıcı bulgu, ön işleme yöntemi seçiminin model performansını yaklaşık **%20 puan** etkilemiş olmasıdır (Naive Bayes'te %62.5'ten %81.9'a, Logistic Regression'da %69.4'ten %83.3'e). Bu, "hangi ön işleme yöntemi daha iyi" sorusunun teorik bir tahmine değil, somut bir ölçüme dayalı olarak cevaplanabildiğini göstermektedir.

**Cross-validation ve test skorlarının tutarlılığı:** Zeyrek yönteminde cross-validation skoru (%82.75) ile test skoru (%83.33) birbirine çok yakın çıkarken, "yok" yönteminde bu fark daha belirgindir (CV %66.74, test %69.44). Bu, Zeyrek ile elde edilen küçültülmüş ve temizlenmiş sözlüğün modele daha istikrarlı bir genelleme kapasitesi kazandırdığına işaret etmektedir; "yok" yönteminde ise büyük sözlük boyutunun (794 kelime), sınırlı sayıdaki eğitim örneğiyle (168) birleşince modelin daha kararsız bir öğrenme sergilemesine yol açtığı düşünülmektedir.

**Ön işleme kalitesi, algoritma seçiminden daha belirleyici:** Her üç ön işleme yönteminde de Logistic Regression, Naive Bayes'i geçmiştir; ancak aradaki fark ön işleme kalitesi arttıkça daralmaktadır ("yok" yönteminde ~7 puan fark, "zeyrek" yönteminde ~1.4 puan fark). Bu gözlem, veri/özellik kalitesinin, hangi algoritmanın kullanıldığından daha belirleyici bir faktör olabileceğine dair genel bir makine öğrenmesi prensibinin bu proje özelinde somut bir kanıtıdır.

**API üzerinden canlı test gözlemleri:** Eğitilen model, geliştirilen REST API üzerinden gerçek zamanlı olarak da test edilmiştir:

- Alan-içi (in-domain), net bir haber cümlesi olan *"Virüs için yeni aşılar keşfedildi."* girdisine model **%93.74** (Logistic Regression) / **%94.4** (Naive Bayes) olasılıkla doğru şekilde **Sağlık** kategorisini üretmiştir.
- Mailde verilen orijinal örnek olan *"Klima soğutmuyor ve çalışırken ses çıkarıyor."* cümlesi denendiğinde (bu cümle, projenin haber sınıflandırma konusuna geçilmesi nedeniyle eğitim verisinin tamamen dışında kalmaktadır), model bir kategori üretmek zorunda kalmış ancak yalnızca **%20.49** gibi düşük bir olasılıkla - bu, modelin bu konuda belirsizliğini açıkça yansıtmaktadır ve olasılık skorunun (sadece tahminin kendisi değil) ne kadar değerli bir bilgi taşıdığını göstermektedir.
- Alandan tamamen bağımsız, günlük konuşma diline ait *"Yarın bize gelir misin?"* cümlesi denendiğinde, model beklenmedik şekilde **Spor** kategorisini üretmiştir. Kod üzerinden yapılan araştırmada, bu cümlenin ön işleme sonrasında ("yar gelir mi") kelimelerinin ikisinin (`yar`, `gelir`) model sözlüğünde hiç bulunmadığı, sınıflandırmanın pratikte yalnızca tek bir kelimeye (`mi`) dayandığı ve bu kelimenin eğitim verisinde yalnızca bir kez, o da şans eseri Spor kategorisindeki bir örnekte geçtiği tespit edilmiştir. Bu vakada ayrıca Naive Bayes'in (%89.65) Logistic Regression'a (%54.19) kıyasla belirgin şekilde daha "aşırı özgüvenli" bir olasılık ürettiği gözlemlenmiştir - bu, Naive Bayes'in bağımsızlık varsayımının, belirsiz durumlarda dahi yapay olarak yüksek olasılıklar üretebilmesiyle açıklanabilecek, literatürde de bilinen bir eğilimdir.

## 10. Karşılaşılan Problemler ve Çözüm Yöntemleri

**1) Türkçe büyük/küçük harf dönüşüm hatası:** Python'ın standart `.lower()` fonksiyonunun Türkçe İ/I harflerini hatalı çevirdiğini fark ettim. Çözüm olarak, ilgili harfleri önce doğru karşılıklarına çeviren özel bir fonksiyon (`turkce_kucult`) yazdım.

**2) Kural tabanlı stemming'in aşırı kırpma (over-stemming) sorunu:** Kendi yazdığım basit stemming fonksiyonunun, gerçek bir dilbilgisi analizi yapmadığı için "klima" gibi kelimeleri yanlışlıkla "klim" şeklinde kırptığını gördüm. Bu sorunu, Zeyrek kütüphanesiyle gerçek morfolojik analiz kullanarak çözdüm.

**3) Zeyrek kurulum sorunları:** Zeyrek'i çalıştırırken sırasıyla üç ayrı teknik sorunla karşılaştım: (a) kütüphanenin ihtiyaç duyduğu bir NLTK veri paketinin (`punkt_tab`) sistemimde bulunmaması - `nltk.download('punkt_tab')` ile çözdüm; (b) kütüphanenin kendi iç işleyişini gereksiz şekilde ekrana basan (`APPENDING RESULT: ...`) gürültülü debug logları - Python'ın `logging` modülü aracılığıyla susturdum; (c) Zeyrek'in bazı kelimeleri özel isim sanıp büyük harfle döndürmesi, önceden sağladığım büyük/küçük harf tutarlılığını bozması - çıktıyı tekrar küçük harfe çevirerek giderdim.

**4) Tekrarlanabilirlik (reproducibility) sorunu:** Zeyrek'in birden fazla olası kök bulduğu belirsizlik durumlarında hangi adayı "ilk sırada" döndürdüğünün, Python'ın `PYTHONHASHSEED` değerine bağlı olarak her çalıştırmada değişebildiğini fark ettim (bunu, farklı çalıştırmalarda TF-IDF sözlük boyutunun birkaç kelime farkla değiştiğini görünce keşfettim). Bunun bir makine öğrenmesi deneyinin tekrarlanabilir olmaması anlamına geldiğini düşünerek ciddiye aldım; adaylar arasında sabit bir kural (en kısa kelime, eşitlik durumunda alfabetik sıra) uygulayarak, Zeyrek'in dahili sıralamasından bağımsız, her çalıştırmada aynı sonucu veren bir seçim mekanizması oluşturdum.

**5) Belirlenen tekrarlanabilirlik kuralının kendi sınırı:** "En kısa kelime" kuralımın da mükemmel olmadığını fark ettim - örneğin "kullanıcı" kelimesi için olası adaylar arasından ("kul", "kullanmak") en kısa olan ama anlamca alakasız olan "kul" (köle/hizmetkâr) seçiliyor, oysa daha uzun olan "kullanmak" anlamsal olarak çok daha doğru bir kök. Bu durumun kökeninde, Zeyrek'in kelimeleri cümle bağlamından bağımsız, tek başına analiz etmesi yatıyor; gerçek bir çözümün bağlam-duyarlı bir morfolojik belirsizlik giderme sistemi gerektirdiğini ve bunun projemin kapsamının ötesinde olduğunu değerlendirdim.

**6) API hata yönetiminde iki katmanlı doğrulama farkı:** API'yi test ederken, tamamen boş bir metin (`""`) gönderdiğimde beklenmedik şekilde 400 değil **422** hata kodu aldım. İnceleyince, bu davranışın Pydantic'in şema doğrulama katmanının (isteğin endpoint koduna hiç ulaşmadan reddedilmesi) FastAPI'nin standart davranışı olduğunu anladım; yalnızca boşluk karakterlerinden oluşan (`"   "`) bir metin gönderdiğimde ise bu, şema doğrulamasını geçtiği için istek endpoint koduna ulaşıyor ve orada yazdığım özel `.strip()` kontrolü tarafından **400** ile yakalanıyor. Bu, iki farklı doğrulama katmanının (şema doğrulama ve iş mantığı doğrulaması) nasıl farklı çalıştığını somut şekilde görmemi sağladı.

## 11. Projenin Mevcut Kısıtları

- **Veri setinin küçük ve sentetik olması:** Veri setim 240 örnekten oluşuyor ve şablon birleştirme yöntemiyle üretildi. Bunun, gerçek haber metinlerinin taşıdığı doğal dilsel çeşitliliği tam olarak yansıtmayabileceğini ve modelin öğrendiği örüntülerin bir kısmının gerçek dünya genellemesinden çok, veri setimin kendi üretim şablonlarına özgü olma riski taşıdığını düşünüyorum.
- **Zeyrek'in bağlamdan bağımsız çalışması:** Zeyrek kelimeleri tek başına analiz ettiği için, birden fazla olası köke sahip kelimelerde (örn. "kullanıcı") her zaman anlamsal olarak en doğru kökü seçemiyor. Bunun için cümle bağlamını dikkate alan bir morfolojik belirsizlik giderme sistemi gerekiyor, bunu proje kapsamımda ele almadım.
- **Alan dışı (out-of-domain) girdilerde güvenilirlik sınırı:** Modelim, eğitim verisinin konusu dışındaki metinlerde (örn. günlük konuşma cümleleri) düşük güvenilirlikte veya yanıltıcı tahminler üretebiliyor; ayrıca API'm şu an bu tür girdileri tespit edip ayrıca işaretleyen bir mekanizma içermiyor.
- **Naive Bayes'in olasılık kalibrasyonu:** Naive Bayes'in bağımsızlık varsayımı nedeniyle ürettiği olasılık skorlarının, özellikle belirsiz durumlarda, gerçekte olduğundan daha "emin" görünebildiğini gözlemledim.
- **Teknoloji-Kültür-Sanat kategorileri arası karışıklık:** Confusion matrix analizimde bu iki kategori arasında bir miktar karışıklık gözlemledim ve bunu tam olarak gideremedim.

## 12. Öğrenilen Konular

Bu proje kapsamında, bir NLP sınıflandırma sisteminin veri hazırlamadan canlı bir API'ye kadar uzanan uçtan uca sürecinin tüm aşamalarını uygulamalı olarak deneyimledim. Özellikle şu konularda somut öğrenim sağladım:

- Türkçe'nin NLP açısından taşıdığı özgün zorlukları: büyük/küçük harf dönüşümü, eklemeli (agglutinative) dil yapısının stemming/lemmatization'ı zorlaştırması, morfolojik belirsizlik.
- Cross-validation ve hiperparametre optimizasyonunun (GridSearchCV) neden gerekli olduğunu ve nasıl çalıştığını; tek bir train/test bölünmesine güvenmenin risklerinin farkına vardım.
- Makine öğrenmesi deneylerinde tekrarlanabilirliğin (reproducibility) önemini; bu kavramın benim için soyut bir prensip olmaktan çıkıp, `PYTHONHASHSEED` kaynaklı gerçek bir tutarsızlığı tespit edip düzeltme deneyimiyle somutlaştığını fark ettim.
- Veri sızıntısını (data leakage) önlemenin pratik uygulamasını (TF-IDF'in yalnızca eğitim verisiyle fit edilmesi).
- REST API tasarımında farklı doğrulama katmanlarının (şema doğrulama vs iş mantığı doğrulaması) nasıl farklı çalıştığını.
- Model performansının yalnızca kullanılan algoritmaya değil, büyük ölçüde ön işleme kalitesine bağlı olduğunu; bu iki unsurun etkisini ayırt edebilmek için sistematik karşılaştırmanın (bu projede üç ön işleme yöntemi × iki algoritma matrisi şeklinde) ne kadar değerli olduğunu gördüm.

## 13. Sonuç ve Değerlendirme

Bu proje kapsamında, Türkçe haber metinlerini altı kategoriye (Spor, Ekonomi, Teknoloji, Sağlık, Siyaset, Kültür-Sanat) otomatik olarak sınıflandıran bir NLP sistemi geliştirdim. Sistemi, özgün olarak ürettiğim 240 örneklik bir veri seti üzerinde, üç farklı ön işleme yöntemi ve iki farklı makine öğrenmesi algoritmasını sistematik olarak karşılaştırarak eğittim; en iyi kombinasyon olan Zeyrek tabanlı ön işleme + Logistic Regression ile test setinde **%83.3 doğruluk** elde ettim. Eğittiğim modeli, FastAPI ile geliştirdiğim bir REST API üzerinden, hem tahmin edilen kategoriyi hem de bu tahmine ait güven (olasılık) skorunu döndürecek şekilde kullanılabilir hale getirdim.

Mailde belirtilen temel amacın - yalnızca çalışan bir model üretmek değil, doğal dil işleme sürecinin veri hazırlamadan model değerlendirmeye kadar olan tüm temel aşamalarının anlaşılması - büyük ölçüde karşılandığını düşünüyorum. Süreç boyunca karşılaştığım ve çözdüğüm gerçek teknik sorunlar (Türkçe'ye özgü karakter sorunları, over-stemming, kütüphane tekrarlanabilirlik hataları, API doğrulama katmanları), bana yalnızca teorik değil, uygulamalı bir öğrenim derinliği kazandırdı.

İleride geliştirebileceğimi düşündüğüm yönler arasında şunlar var: veri setimi gerçek/daha büyük bir haber derlemiyle genişletmek, Zeyrek'in bağlamdan bağımsız çalışmasının getirdiği belirsizlik sorununu gidermek için bağlam-duyarlı bir morfolojik analiz veya modern kelime gömme (word embedding) tabanlı yaklaşımları (örn. BERT tabanlı Türkçe dil modelleri) denemek, ve modelimi alan dışı (out-of-domain) girdileri otomatik olarak tespit edip işaretleyebilen bir mekanizma ile güçlendirmek.