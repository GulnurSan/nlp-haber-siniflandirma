"""
Türkçe haber metni sınıflandırma projesi için özgün, ÇEŞİTLİ örnek veri seti üretimi.
4 farklı cümle tipi karıştırılır: klasik cümle, kısa başlık, soru cümlesi, alıntı içeren cümle.
Gerçek haber sitelerinden kopyalama YAPILMAZ - tüm cümleler özgün olarak üretilir.
Gerçek kişi/kurum adı kullanılmaz.
"""
import csv
import random

random.seed(7)

DATA = {
    "Spor": {
        "klasik": [
            "Şampiyon takım deplasmanda rakibini 3-1 mağlup etti. Karşılaşma stadyumda binlerce taraftar önünde oynandı.",
            "Ligin lider ekibi son dakika golüyle beraberliği yakaladı. Teknik direktör maç sonrası açıklamalarda bulundu.",
            "Milli takım play-off yarı finaline yükseldi. Taraftarlar sosyal medyada maç sonucunu değerlendirdi.",
            "Genç yıldız oyuncu sakatlık nedeniyle iki hafta sahalardan uzak kalacak. Kulüp yönetimi tedavi sürecini yakından takip ediyor.",
            "Yerel kulüp transfer döneminde kadrosunu güçlendirdi. Yönetim yeni sezon hedeflerini kamuoyuyla paylaştı.",
            "Basketbol takımı şampiyonluk yarışında liderliğini sürdürdü. Sezonun geri kalanında zorlu rakiplerle karşılaşacak.",
            "Voleybol milli takımı hazırlık kampına yurt dışında devam ediyor. Kadroda yer alan oyuncu sayısı açıklandı.",
            "Tenis sporcusu üst üste ikinci turnuva şampiyonluğunu kazandı. Başarı, kariyerindeki en önemli dönemeçlerden biri sayıldı.",
            "Deplasman ekibi kupa maçında uzatmalarda elendi. Teknik ekip performans değerlendirmesi yapacağını duyurdu.",
            "Atletizm milli takımı uluslararası yarışmaya hazırlanıyor. Sporcular son antrenmanlarını tamamladı.",
        ],
        "baslik": [
            "Derbi öncesi flaş gelişme: Yıldız oyuncu kadro dışı bırakıldı",
            "Son dakika: Teknik direktör görevinden istifa etti",
            "Şampiyonluk yolunda kritik hafta",
            "Transfer bombası: Genç yetenek kulübe imza attı",
            "Play-off heyecanı sürüyor",
            "Sakatlık şoku: Yıldız oyuncu sezonu kapattı",
            "Milli takımda yeni dönem başlıyor",
            "Kupa finaline doğru nefes kesen mücadele",
            "Ligde puan durumu değişti",
            "Genç sporcudan tarihi başarı",
        ],
        "soru": [
            "Şampiyonluk yarışında son sözü kim söyleyecek?",
            "Teknik direktörün istifası takımı nasıl etkiler?",
            "Yeni transferler takıma neler katacak?",
            "Sakatlık kriziyle takım nasıl mücadele edecek?",
            "Bu sezon şampiyon kim olur?",
            "Genç oyuncular milli takımda şans bulabilecek mi?",
            "Deplasman serisi ne zaman sona erecek?",
            "Play-off biletini hangi takımlar kapacak?",
            "Sakatlıklar fikstürü nasıl etkileyecek?",
            "Kupa yarışında sürpriz sonuçlar görecek miyiz?",
        ],
        "alinti": [
            'Teknik direktör, "Bu galibiyet bizim için moral kaynağı oldu" dedi.',
            'Kulüp başkanı, "Transfer çalışmalarımız planlandığı gibi ilerliyor" açıklamasını yaptı.',
            'Milli takım kaptanı, "Hedefimiz finale kadar çıkmak" ifadelerini kullandı.',
            'Sporcu, "Bu başarıyı emeği geçen herkese borçluyum" dedi.',
            'Antrenör, "Sakatlıklar bizi zorlasa da kadromuz hazır" şeklinde konuştu.',
            'Kulüp sözcüsü, "Taraftarımızın desteği bizim için çok değerli" dedi.',
            'Federasyon yetkilisi, "Alt yapıya yatırım devam edecek" açıklamasını yaptı.',
            'Oyuncu, "Yeni sezonda daha iddialı olacağız" dedi.',
            'Yönetici, "Bütçe planlamamız transfer stratejimizi belirliyor" ifadesini kullandı.',
            'Teknik heyet, "Rakibimizi saygıyla ama azimle karşılayacağız" dedi.',
        ],
    },
    "Ekonomi": {
        "klasik": [
            "Merkez Bankası faiz oranlarını sabit tutma kararı aldı. Piyasa katılımcıları açıklanan verileri yakından takip etti.",
            "Borsa endeksi yıllık bazda beklentilerin üzerinde arttı. Analistler bu artışın devam edip etmeyeceğini tartışıyor.",
            "Dolar kuru son çeyrekte gerileme gösterdi. Uzmanlar bu gelişmenin ithalata etkisini değerlendirdi.",
            "Enflasyon oranı geçen aya göre yatay seyretti. Yetkililer konuya ilişkin yazılı bir açıklama yayımladı.",
            "İhracatçılar Birliği ihracat rakamlarında belirgin bir artışa işaret etti. Sektör temsilcileri gelişmeyi olumlu karşıladığını açıkladı.",
            "Sanayi üretimi üretim maliyetlerindeki artıştan etkilendi. Ekonomistler farklı senaryolar üzerinde duruyor.",
            "Bütçe açığı dış ticaret açığının daralmasına katkı sağladı. Veriler resmi kurumun internet sitesinde yayımlandı.",
            "İşsizlik oranı rekor seviyeye ulaştı. Konuya ilişkin toplum genelinde tartışmalar sürüyor.",
            "Tarım ürünleri fiyatları yeni teşvik paketiyle desteklenecek. Üreticiler gelişmeyi memnuniyetle karşıladı.",
            "Perakende sektörü piyasalarda temkinli bir bekleyişe yol açtı. Şirketler yıl sonu satış hedeflerini gözden geçiriyor.",
        ],
        "baslik": [
            "Merkez Bankası'ndan sürpriz faiz kararı",
            "Dolar/TL'de son durum",
            "Enflasyon verisi açıklandı",
            "İhracatta rekor rakamlar",
            "Borsada güne yükselişle başlangıç",
            "Ekonomide yeni dönem",
            "Bütçe açığı rakamları belli oldu",
            "Sanayi üretiminde beklenmedik artış",
            "Piyasalar veriyi böyle karşıladı",
            "Yeni teşvik paketi yolda",
        ],
        "soru": [
            "Faiz kararı döviz kuruna nasıl yansıyacak?",
            "Enflasyon önümüzdeki aylarda nasıl seyredecek?",
            "Yeni teşvik paketinden kimler yararlanacak?",
            "Borsadaki yükseliş kalıcı olacak mı?",
            "İhracat rakamları büyümeye ne kadar katkı sağlayacak?",
            "Bütçe açığı hedefleri ne ölçüde etkileyecek?",
            "Vatandaşın cebine bu kararın etkisi ne olacak?",
            "Yatırımcılar bu veriyi nasıl yorumluyor?",
            "Faiz oranları yıl sonuna kadar değişir mi?",
            "Ekonomideki bu tablo ne kadar sürecek?",
        ],
        "alinti": [
            'Merkez Bankası yetkilisi, "Fiyat istikrarı önceliğimiz olmaya devam edecek" dedi.',
            'Bakan, "Bütçe disiplininden taviz vermeyeceğiz" açıklamasında bulundu.',
            'Ekonomist, "Bu veriler piyasa beklentileriyle büyük ölçüde örtüşüyor" dedi.',
            'Sektör temsilcisi, "İhracatta bu ivmeyi sürdürmeyi hedefliyoruz" ifadesini kullandı.',
            'Uzman, "Enflasyonda düşüş eğilimi önümüzdeki aylarda da sürebilir" dedi.',
            'Yetkili, "Yeni teşvik paketi üretimi doğrudan destekleyecek" açıklamasını yaptı.',
            'Analist, "Yatırımcıların temkinli tutumu sürüyor" dedi.',
            'Oda başkanı, "Sanayicimiz maliyet baskısı altında üretime devam ediyor" dedi.',
            'Yetkili, "Bütçe açığındaki daralma olumlu bir sinyal" dedi.',
            'Uzman, "Döviz kurundaki hareket ithalat maliyetlerini etkileyecek" dedi.',
        ],
    },
    "Teknoloji": {
        "klasik": [
            "Yerli yazılım şirketi yeni yapay zeka destekli uygulamasını tanıttı. Şirket yetkilileri konuya ilişkin basın açıklaması yaptı.",
            "Teknoloji girişimi rekor yatırım turunu tamamladı. Girişim, yatırımcılarla yapılan görüşmelerin ardından bu kararı aldı.",
            "Akıllı telefon üreticisi güncellemeyle birlikte yeni özellikler ekledi. Kullanıcılar güncellemeye karışık tepkiler verdi.",
            "Siber güvenlik uzmanları veri sızıntısı iddialarını araştırıyor. Konuyla ilgili detaylı bilgi önümüzdeki günlerde paylaşılacak.",
            "Oyun geliştirici stüdyo yeni projesinin fragmanını yayımladı. Oyuncular fragmana yoğun ilgi gösterdi.",
            "Bulut bilişim firması bulut altyapısında kapasite artırımına gitti. Uzmanlar gelişmenin sektörü nasıl etkileyeceğini değerlendirdi.",
            "Elektrikli araç üreticisi otonom sürüş testlerine yeni bir şehirde başladı. Testlerin sonuçları kamuoyuyla paylaşılacak.",
            "Sosyal medya platformu kullanıcı sayısında hızlı bir artış kaydetti. Şirket büyüme stratejisini genişletti.",
            "Donanım üreticisi işlemci performansında iyileştirme sağladı. Teknoloji dünyası gelişmeyi yakından takip ediyor.",
            "Yazılım geliştiriciler topluluğu açık kaynak projesine destek verdiğini açıkladı. Katkı sağlayan geliştirici sayısı hızla arttı.",
        ],
        "baslik": [
            "Yapay zekada yeni bir dönem başlıyor",
            "Dev teknoloji şirketinden flaş yatırım kararı",
            "Güncelleme sonrası kullanıcılar ne diyor?",
            "Siber saldırı iddiaları gündemde",
            "Yeni akıllı telefon tanıtıldı",
            "Bulut teknolojilerinde rekabet kızışıyor",
            "Otonom araçlar sokaklarda test ediliyor",
            "Girişimden milyonluk yatırım haberi",
            "Oyun dünyasında merakla beklenen tanıtım",
            "Teknoloji devlerinden ortak açıklama",
        ],
        "soru": [
            "Yapay zeka uygulamaları günlük hayatı nasıl değiştirecek?",
            "Veri sızıntısı kullanıcıları ne ölçüde etkiledi?",
            "Yeni güncelleme performansı nasıl etkiliyor?",
            "Otonom sürüş teknolojisi ne zaman yaygınlaşacak?",
            "Girişimler bu yatırımla neyi hedefliyor?",
            "Siber güvenlik önlemleri yeterli mi?",
            "Bulut teknolojileri şirketlere ne kazandırıyor?",
            "Yeni nesil işlemciler hangi cihazlarda kullanılacak?",
            "Açık kaynak projeleri sektörü nasıl dönüştürüyor?",
            "Kullanıcı verileri ne kadar güvende?",
        ],
        "alinti": [
            'Şirket sözcüsü, "Kullanıcı gizliliği bizim için önceliklidir" dedi.',
            'Girişim kurucusu, "Bu yatırımla büyümemizi hızlandıracağız" açıklamasını yaptı.',
            'Uzman, "Yapay zeka alanındaki rekabet giderek artıyor" dedi.',
            'Yetkili, "Güvenlik açığı tespit edilir edilmez giderildi" dedi.',
            'Geliştirici, "Topluluğun katkısı projeyi bir adım öteye taşıdı" dedi.',
            'Şirket yetkilisi, "Yeni özellikler kullanıcı geri bildirimleriyle şekillendi" dedi.',
            'Analist, "Bulut pazarındaki rekabet fiyatları aşağı çekiyor" dedi.',
            'Mühendis, "Otonom sistemlerde güvenlik testleri titizlikle sürdürülüyor" dedi.',
            'CEO, "Hedefimiz sürdürülebilir teknolojiler geliştirmek" dedi.',
            'Uzman, "Veri güvenliği artık tüm sektörlerin öncelik listesinde" dedi.',
        ],
    },
    "Sağlık": {
        "klasik": [
            "Sağlık Bakanlığı mevsimsel hastalıklara karşı uyarılarda bulundu. Uzmanlar konuyla ilgili vatandaşları bilgilendirdi.",
            "Araştırmacılar aşı çalışmalarında önemli bir aşama kaydetti. Araştırma sonuçları bilimsel bir dergide yayımlandı.",
            "Uzman doktorlar düzenli egzersizin faydalarına dikkat çekti. Sağlık çalışanları konunun önemine vurgu yaptı.",
            "Halk sağlığı uzmanları artan vaka sayısına karşı önlem çağrısı yaptı. Yetkililer alınan önlemlerin sürdürüleceğini belirtti.",
            "Beslenme uzmanları beslenme alışkanlıklarına ilişkin yeni bir rapor yayımladı. Rapor kamuoyuyla geniş çapta paylaşıldı.",
            "Ruh sağlığı derneği stresle başa çıkma yöntemlerini paylaştı. Konuya ilişkin toplum genelinde farkındalık artırılmaya çalışılıyor.",
            "Klinik araştırma ekibi erken teşhisin önemine vurgu yaptı. Bulgular sağlık çalışanlarıyla paylaşıldı.",
            "Acil servis yetkilileri hastane kapasitesini artırma kararı aldı. Sağlık çalışanları sahada yoğun bir tempoda çalışıyor.",
            "Diyetisyenler uyku düzeninin genel sağlığa etkisini araştırdı. Bakanlık verileri düzenli olarak güncelliyor.",
            "Fizyoterapistler salgın döneminde alınan önlemleri değerlendirdi. Uzmanlar yeni dönem için önerilerini paylaştı.",
        ],
        "baslik": [
            "Uzmanlardan mevsimsel hastalık uyarısı",
            "Aşı çalışmalarında yeni aşama",
            "Sağlıklı yaşam için 5 öneri",
            "Vaka sayısında son durum",
            "Beslenme alışkanlıklarına dair çarpıcı rapor",
            "Ruh sağlığına dikkat çağrısı",
            "Erken teşhis hayat kurtarıyor",
            "Hastanelerde kapasite artırımı",
            "Uyku düzeni sağlığı nasıl etkiliyor?",
            "Salgın sonrası yeni normal",
        ],
        "soru": [
            "Mevsimsel hastalıklardan korunmak için neler yapılmalı?",
            "Aşı çalışmaları ne zaman tamamlanacak?",
            "Düzenli egzersiz hangi hastalıkları önlüyor?",
            "Artan vaka sayısı yeni önlemleri gerektirir mi?",
            "Sağlıklı beslenme günlük rutine nasıl entegre edilir?",
            "Stres yönetimi ruh sağlığını nasıl etkiler?",
            "Erken teşhis tedavi sürecini nasıl değiştiriyor?",
            "Hastane kapasitesi talebi karşılayabilecek mi?",
            "Uyku düzensizliği hangi risklere yol açar?",
            "Salgın döneminde alınan önlemler ne kadar etkili oldu?",
        ],
        "alinti": [
            'Uzman doktor, "Erken teşhis tedavi başarısını büyük ölçüde artırıyor" dedi.',
            'Bakanlık yetkilisi, "Aşı çalışmalarımız planlanan takvimde ilerliyor" açıklamasını yaptı.',
            'Diyetisyen, "Dengeli beslenme bağışıklık sistemini güçlendiriyor" dedi.',
            'Uzman, "Düzenli uyku genel sağlık için kritik önem taşıyor" dedi.',
            'Doktor, "Vatandaşların düzenli kontrolden geçmesi önemli" dedi.',
            'Ruh sağlığı uzmanı, "Stresle baş etmek için profesyonel destek almaktan çekinilmemeli" dedi.',
            'Hastane yöneticisi, "Kapasite artırımı hasta bakım kalitesini yükseltecek" dedi.',
            'Araştırmacı, "Bulgularımız klinik uygulamalara yol gösterebilir" dedi.',
            'Fizyoterapist, "Düzenli hareket kas ve eklem sağlığını korur" dedi.',
            'Uzman, "Mevsim geçişlerinde bağışıklık sistemine dikkat edilmeli" dedi.',
        ],
    },
    "Siyaset": {
        "klasik": [
            "Meclis Genel Kurulu yeni kanun tasarısını görüşmeye başladı. Açıklamalar basın mensuplarınca yakından takip edildi.",
            "Hükümet yetkilileri açıklamalarıyla gündeme oturdu. Konuya ilişkin farklı partilerden tepkiler geldi.",
            "Muhalefet partisi bütçe görüşmelerinde eleştirilerini dile getirdi. Tartışmalar genel kurulda devam etti.",
            "Belediye başkanı yerel yönetim projelerini tanıttı. Projeler kamuoyuyla detaylı şekilde paylaşıldı.",
            "Dışişleri temsilcileri uluslararası görüşmeler için resmi ziyaret gerçekleştirdi. Görüşmelerin önümüzdeki hafta devam etmesi bekleniyor.",
            "Yerel yönetimler yerel seçim çalışmalarına hız verdi. Adaylar sahada vatandaşlarla bir araya geldi.",
            "Bakanlık yetkilileri yeni düzenlemenin detaylarını paylaştı. Düzenlemenin kapsamı geniş yankı uyandırdı.",
            "Komisyon üyeleri komisyon raporunu genel kurula sundu. Rapor üzerinde görüşmeler sürüyor.",
            "Parti sözcüsü kamuoyunu bilgilendirmek amacıyla açıklama yaptı. Açıklama sonrası tartışmalar gündeme geldi.",
            "Uluslararası heyet iki taraf arasında yapılan görüşmeyi sonuçlandırdı. Ortak bildiri kamuoyuyla paylaşıldı.",
        ],
        "baslik": [
            "Mecliste flaş görüşme",
            "Bütçe tartışmaları alevlendi",
            "Yerel seçime doğru hareketli günler",
            "Kritik zirve gerçekleşti",
            "Yeni düzenleme mecliste",
            "Muhalefetten sert eleştiri",
            "Diplomatik ziyaret gündemde",
            "Komisyon raporu açıklandı",
            "Ortak bildiri imzalandı",
            "Siyasette hareketli hafta",
        ],
        "soru": [
            "Yeni kanun tasarısı ne zaman yürürlüğe girecek?",
            "Bütçe görüşmeleri hangi başlıklarda yoğunlaşıyor?",
            "Yerel seçim öncesi partiler nasıl hazırlanıyor?",
            "Diplomatik görüşmeler hangi konuları kapsıyor?",
            "Komisyon raporu ne gibi değişiklikler öneriyor?",
            "Muhalefetin eleştirileri nasıl karşılandı?",
            "Yeni düzenleme vatandaşı nasıl etkileyecek?",
            "İki taraf arasındaki görüşmeler ne sonuç verdi?",
            "Yerel yönetim projeleri ne zaman hayata geçecek?",
            "Siyasi gündemde önümüzdeki hafta neler var?",
        ],
        "alinti": [
            'Milletvekili, "Bu düzenleme vatandaşın yararına olacak" dedi.',
            'Bakan, "Sürecin şeffaf bir şekilde yürütüldüğünü belirtmek isterim" dedi.',
            'Muhalefet sözcüsü, "Bütçede önceliklerin gözden geçirilmesi gerekiyor" dedi.',
            'Belediye başkanı, "Yeni projelerle şehrimizi geliştirmeye devam edeceğiz" dedi.',
            'Diplomat, "Görüşmelerde yapıcı bir hava hakimdi" açıklamasını yaptı.',
            'Parti sözcüsü, "Kamuoyunu yakından bilgilendirmeye devam edeceğiz" dedi.',
            'Komisyon başkanı, "Raporumuz geniş bir mutabakatla hazırlandı" dedi.',
            'Yetkili, "Yerel seçim çalışmalarımız planlandığı gibi ilerliyor" dedi.',
            'Vali, "Bölgedeki gelişmeleri yakından takip ediyoruz" dedi.',
            'Sözcü, "Ortak bildiri iş birliğimizin bir göstergesi" dedi.',
        ],
    },
    "Kültür-Sanat": {
        "klasik": [
            "Ünlü yönetmen yeni filmiyle vizyona girdi. Eleştirmenler eseri farklı açılardan değerlendirdi.",
            "Yerel tiyatro topluluğu tiyatro oyununun galasını gerçekleştirdi. Katılımcılar etkinlik sonrası izlenimlerini paylaştı.",
            "Sanat galerisi sergisini sanatseverlerle buluşturdu. Etkinlik sanatseverlerden yoğun ilgi gördü.",
            "Müze yönetimi yeni koleksiyonu ziyaretçilerle buluşturdu. Ziyaretçi sayısında belirgin bir artış gözlendi.",
            "Film festivali komitesi festivalde ödül töreni düzenledi. Ödül alan eserler kamuoyuyla paylaşıldı.",
            "Yazar kitabının imza gününü düzenledi. Okurlar yazarla söyleşi fırsatı buldu.",
            "Orkestra şefi konser turnesine başladı. Dinleyiciler konserlere yoğun ilgi gösterdi.",
            "Ressam eserlerini sanatseverlerle buluşturdu. Eserler, sanat çevrelerinde geniş yankı uyandırdı.",
            "Belgesel yapımcısı belgeselin çekimlerini tamamladı. Belgeselin gösterim tarihi yakında açıklanacak.",
            "Yayınevi romanının yeni baskısını yayımladı. Kitap kısa sürede çok satanlar listesine girdi.",
        ],
        "baslik": [
            "Yeni film vizyona giriyor",
            "Sanat dünyasında merakla beklenen sergi",
            "Festivalde ödüller sahiplerini buldu",
            "Yazardan yeni roman müjdesi",
            "Konser turnesi başlıyor",
            "Müzede yeni koleksiyon dönemi",
            "Tiyatro sahnede yeniden",
            "Belgesel çekimleri tamamlandı",
            "Kültür merkezinde dolu dolu bir hafta",
            "Sanatseverler bu sergiyi kaçırmayacak",
        ],
        "soru": [
            "Yeni filmin gişe performansı nasıl olacak?",
            "Sergi ne kadar süre ziyarete açık kalacak?",
            "Festival ödülleri hangi kriterlere göre belirleniyor?",
            "Yazarın yeni romanı okurlardan nasıl bir tepki alacak?",
            "Konser turnesi hangi şehirleri kapsıyor?",
            "Müzenin yeni koleksiyonunda neler var?",
            "Belgesel hangi platformlarda izlenebilecek?",
            "Tiyatro oyunu ne kadar sürecek?",
            "Kültür merkezindeki etkinliklere nasıl katılınır?",
            "Bu sergi sanat çevrelerinde nasıl karşılandı?",
        ],
        "alinti": [
            'Yönetmen, "Bu filmle farklı bir hikaye anlatmak istedik" dedi.',
            'Küratör, "Sergi, sanatçının otuz yıllık birikimini yansıtıyor" dedi.',
            'Yazar, "Bu roman uzun bir araştırma sürecinin ürünü" dedi.',
            'Orkestra şefi, "Dinleyicilerle buluşmak bizim için heyecan verici" dedi.',
            'Festival direktörü, "Bu yılki başvuru sayısı rekor kırdı" dedi.',
            'Müze müdürü, "Yeni koleksiyon ziyaretçilere zengin bir deneyim sunuyor" dedi.',
            'Ressam, "Her eserim farklı bir duygu durumunu yansıtıyor" dedi.',
            'Belgesel yönetmeni, "Çekim süreci boyunca çok şey öğrendik" dedi.',
            'Tiyatro yönetmeni, "Seyirciyle kurulan bağ bizim için en değerlisi" dedi.',
            'Yayınevi editörü, "Kitabın bu kadar ilgi görmesi bizi çok mutlu etti" dedi.',
        ],
    },
}

rows = []
for category, groups in DATA.items():
    for template_type, sentences in groups.items():
        for s in sentences:
            rows.append({"text": s, "category": category, "sablon_tipi": template_type})

random.shuffle(rows)

with open("dataset.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["text", "category", "sablon_tipi"])
    writer.writeheader()
    writer.writerows(rows)

from collections import Counter
print("Toplam örnek:", len(rows))
print("\nKategori bazında dağılım:")
for cat, c in Counter(r["category"] for r in rows).items():
    print(f"  {cat}: {c}")
print("\nŞablon tipi bazında dağılım:")
for t, c in Counter(r["sablon_tipi"] for r in rows).items():
    print(f"  {t}: {c}")

texts = [r["text"] for r in rows]
print("\nBenzersiz cümle sayısı:", len(set(texts)), "/", len(texts))