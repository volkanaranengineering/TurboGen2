# TurboGen2 · Gaz türbinli elektrik üretimi

**Güncel tasarım: TG200 Tasarım Revizyonu 4.2 · 27 Aralık 2026** · [Detay tasarım dosyaları](detail-design/README.md) · [English](README.en.md)

![TG200 Revizyon 4.2, kesit görünüş](detail-design/turbogen2-cad/pictures-r4.2/report-stills/03-cutaway.jpg)

TG200, 200 kW elektrik gücü üreten tek milli bir türbogeneratördür. Santrifüj kompresör, üç kademeli eksenel türbin ve doğrudan tahrikli sürekli mıknatıslı generatör aynı eksendedir. Detay tasarımda çekirdek makineye yakıt, yağ, soğutma, kontrol, yangın koruma ve hava giriş sistemleri eklendi, dış donanımın yerleşimi yenilendi.

> Bu çalışma ilk geçiş düzeyinde bir kavramdır. **Yetkili bir mühendis tarafından denetlenmemiştir ve imalat için kullanılamaz.** Göbek parçalanması muhafaza içinde tutulmaz. Bu yüzden rotor parçaları kritik parça sayılır.

## TG200 Revizyon 4.2

| Tasarım verisi | Değer |
|---|---:|
| DA çıkış gücü ve gerilimi | 200 kW · 400 V |
| Anma devri | 45 000 dev/dak |
| Yakıt debisi, deniz seviyesi ISA | 102,7 kg/h |
| Yakıt debisi, 20 000 ft ISA +20 °C | 77,0 kg/h |
| Kuru kütle, parça listesinden | 178,1 kg |
| Kuru kütle, tasarım bütçesi | 170,8 kg |
| Uçağa bağlı radyatör ve fanlar | 12,3 kg |
| Sensör sayısı | 77 |

Yakıt debileri yeni motor içindir ve buzlanma önleme kapalıyken hesaplanmıştır. Türbin verimi 6 puan düşük olursa deniz seviyesindeki değer 114,4 kg/h olur. Parça listesindeki kütle bütçeden 7,3 kg fazladır. Listedeki 222 satırın 12’sinde henüz kütle yoktur.

**Revizyon 4.2 ile değişenler**

- Aşırı hız koruması 55 çalışma noktasının hepsinde hesaplandı. Hızlı korumalardan biri çalışırsa mil koptuğunda hız en çok %112’ye çıkar.
- Türbin kanatları yönlü katılaştırılmış MAR-M 247 LC. Kanat muhafaza halkası kalınlaştırıldı (7 / 8 / 9 mm).
- 16 pilot meme ve iki yanma odası gömleğinde sıra başına 16 hava deliği. Böylece tam güç aralığında bir kanat titreşim moduyla çakışan uyarı kaldırıldı.
- Yanma odası dış gömleğine film soğutma eklendi. Metal sıcaklığı 850–910 °C olarak tahmin ediliyor.
- Generatör yataklarının esnek kafesleri ve yağ filmli sönümleyicileri tasarlandı. Fazla rijit çıkan çekirdek yatak kafeslerinin çubukları inceltildi.
- Kompresör çarkı gömleğine aşınabilir kaplama eklendi. 28 V batarya 250 Wh oldu.

### Dosyalar

| Konu | Dosyalar |
|---|---|
| **Tasarım raporu** | [PDF, 39 sayfa](detail-design/turbogen2-report-tr/TG200-tasarim-raporu-r4.2.pdf) · [Word](detail-design/turbogen2-report-tr/TG200-tasarim-raporu-r4.2.docx): Revizyon 4.2’nin ayrıntılı Türkçe raporu, tüm sonuçlar hesaptır |
| Çekirdek makine | [Geometri ve malzeme verisi](detail-design/turbogen2-design-r4.2/TG200-core-r4.2.json) · [Değişiklikler](detail-design/turbogen2-design-r4.2/changes-r4.2.json) · [Açıklama](detail-design/turbogen2-design-r4.2/README.md) |
| Sistemler ve dış yerleşim | [Sistem verisi](detail-design/turbogen2-design-r4.2/TG200-systems-r4.2.json) · [Revizyon 4 yerleşim açıklaması](detail-design/turbogen2-design-r4-externals/README.md) |
| Malzeme listesi (BOM) | [Excel çalışma kitabı](detail-design/turbogen2-bom-r4.2/TG200-BOM-R4.2.xlsx): 222 satır, malzemeler, aday tedarikçiler, açık noktalar |
| 3B model | [Model kaynağı ve betikler](detail-design/turbogen2-cad/README.md) · [Resimler](detail-design/turbogen2-cad/pictures-r4.2/) |
| Videolar (Türkçe anlatımlı) | [Tanıtım turu, 215 s](detail-design/turbogen2-cad/video/TG200-tanitim-r4.2-tr.mp4) · [İmalat ve montaj, 224 s](detail-design/turbogen2-cad/video/TG200-imalat-montaj-r4.2-tr.mp4) · [5 dakikalık çalışma benzetimi, 340 s](detail-design/turbogen2-operation-r4.2/TG200-calistirma-r4.2-tr.mp4). Seslendirme bilgisayarla üretilmiştir, altyazılar videoların yanındadır. Çalışma videosunda yüklü değerler çevrim modelinden gelir, çalıştırma ve rölanti değerleri tahmindir ([açıklama](detail-design/turbogen2-operation-r4.2/README.md)) |
| Tasarım incelemesi | [Bulgular ve açık noktalar](detail-design/turbogen2-review-r3/findings.md) · [Revizyon 4.1’de bulunan hatalar](detail-design/turbogen2-report-review/findings.md) |
| Çevrim çözücüsü | [Python paketi](detail-design/turbogen2-solver/README.md), arşivdeki MATLAB sonuçlarıyla karşılaştırılmıştır |

![TG200 Revizyon 4.2, dört görünüş](detail-design/turbogen2-cad/pictures-r4.2/TG200-R4.2-complete-four-views.png)

### Başlıca açık noktalar

- Mil kopar, yalnızca hız sınırı koruması çalışır ve iki yakıt valfi de yavaş kapanırsa hız %122,3’e çıkar. Bu, %120’lik disk tasarım hızının üzerindedir.
- Gömlek soğutması ve yanma odası sıcaklıkları el hesabıdır. Yanma analizi ve deney gerekir.
- Difüzör kanatlarının surge payına etkisi, akış analizi ve kompresör deneyi yapılana kadar bilinmiyor.
- 13 bar basınç veren uygun kütlede yakıt pompası ile 28 V soğutma sıvısı pompası için hazır ürün bulunamadı.
- Dış taşıyıcı yapı, borular ve güverte için yalnızca el hesabı vardır. Sonlu eleman ve titreşim analizi yapılmadı.
- Lüle dökümlerinin ısıl gerilmesi ve türbin kanat ucu boşlukları hesaplanmadı.
- Tedarikçiler açık kaynaklardan bulunmuş adaylardır, hiçbiriyle görüşülmedi.

İncelemeyi, tasarımı yapandan bağımsız çalışan ayrı bir yapay zekâ incelemecisi yaptı. 70 bulgunun tümü kapatıldı, ancak bu yalnızca bu kavram aşaması için geçerlidir.

### TG400’ün durumu

TG400 (400 kW · 800 V) [Revizyon 3](detail-design/turbogen2-design-r3-core/README.md) düzeyindedir. Yeni dış yerleşim ve malzeme değişiklikleri ona uygulanmadı. Tasarım kuru kütlesi 390,2 kg, deniz seviyesi ISA yakıt debisi 204,6 kg/h’tir. [Sistem verisi](detail-design/turbogen2-design-r3-systems/TG400-systems-r3.json)

---

# Ön tasarım çalışmaları

Bu bölümden sonrası detay tasarımın dayandığı önceki tezleri ve modelleri anlatır. Buradaki kütle, ölçü ve malzeme değerlerinin TG200 için güncel karşılığı yukarıdadır.

**[İki tasarım tezini tek PDF’de açın · 68 sayfa](TurboGen2_Cilt_I_II.pdf)** · [Türkçe yapısal tasarım tezi](structural/TurboGen2_Structural_Thesis_TR.pdf) · [Türkçe A3 çizimler](structural/TurboGen2_Structural_Drawings_TR.pdf)

Bir türbogeneratör 200 kW elektrik üretirken türbini neden yaklaşık 444 kW üretir? TG200 için 20 000 ft irtifada ve ISA +20 °C koşulunda kompresör tek başına yaklaşık 225 kW çeker. Bu güç dengesi hem yakıt tüketimini hem de milin iletmesi gereken momenti belirler.

Ön tasarım, aynı yaklaşımı iki güç sınıfında inceler. Her iki ünitede titanyum alaşımlı santrifüj kompresör çarkı, soğutmalı üç kademeli eksenel Inconel türbin ve doğrudan tahrikli sürekli mıknatıslı senkron generatör (PMA) bulunur. Aktif doğrultucu, generatör çıkışını doğru akım (DA) barasına bağlar.

| Ön tasarım verisi | TG200 | TG400 |
|---|---:|---:|
| DA çıkış gücü ve gerilimi | 200 kW · 400 V | 400 kW · 800 V |
| Anma devri | 45 000 dev/dak | 31 820 dev/dak |
| Milin boyutlandırılmasında kullanılan moment | 196,8 N m | 557,6 N m |
| Kuru kütle kestirimi | 120,4 kg | 293,5 kg |
| Uzunluk × genişlik × yükseklik | 1 095 × 474 × 694 mm | 1 549 × 670 × 981 mm |
| Birim kuru kütle başına elektrik gücü | 1,66 kW/kg | 1,36 kW/kg |

## İki cilt için okuma kılavuzu

Derlemenin ilk iki sayfasında Türkçe giriş ve terim karşılıkları bulunur. Her ciltte özgün sayfa numaraları korunmuştur. PDF yer imlerinden bölümlere geçebilirsiniz.

| Derlemedeki sayfalar | Belge ve dil | İçerik |
|---|---|---|
| 3–30 | [Cilt I · İngilizce özgün tez](thesis/TurboGen2_Thesis.pdf) | Çevrim eşleştirmesi, ortalama akım çizgisi hesabı, bileşen haritaları, geometrinin iyileştirilmesi ve yük değişimleri |
| 31–66 | [Cilt II · Türkçe D sürümü](structural/TurboGen2_Structural_Thesis_TR.pdf) · [İngilizce özgün tez](structural/TurboGen2_Structural_Thesis.pdf) | Malzeme seçimi, ön boyutlandırma, gerilme hesabı, kritik devirler, yatak seçimi ve sürtme riski |
| 67–68 | [Türkçe genel yerleşim paftaları](structural/TurboGen2_Structural_Drawings_TR.pdf) · [İngilizce paftalar](structural/TurboGen2_Structural_Drawings.pdf) | İki makinenin ölçülendirilmiş boyuna kesitleri, ön görünüşleri ve eksenel konumları |

## Cilt I · Çevrim, türbomakine ve elektrik sistemi

İlk ciltte deniz seviyesinden 20 000 ft’e, ISA −20 ile +20 °C arasında 21 irtifa ve beş sıcaklık sapması incelenir. Her iki makine için de 105 statik giriş koşulunda anma gücünü sağlayan sayısal çözümler elde edilmiştir. Beş tasarım sürümü boyunca kompresör işi, türbin soğutması, difüzör kayıpları ve elektriksel kayıpların etkileri karşılaştırılır.

- **Yakıt debisi** ilk kompresör çalışmasına göre deniz seviyesinde ISA koşulunda %1,13, sıcak gün tavan koşulunda %0,91 azalmıştır. Önceki difüzör kayıp katsayısı geri konulduğunda her güç sınıfında 105 noktanın 18’inde kazanç tersine döner. [Nokta bazında karşılaştırma](thesis/paired.csv)
- **Çalışma sınırları** için haritalardaki basınç tepeleri incelenmiştir. Gerçek pompaj sınırını belirlemek için bağımsız ölçüm gerekir. İki güç sınıfı aynı geometri taramasından türetildiğinden aralarındaki uyum bir ölçekleme denetimidir.
- **Geçici rejim** incelemesinde Simulink ile elektrik yükünün azaltılması ve geri alınması ele alınır. İkinci cildin Ek F bölümünde ise ilk hareket ve durdurma sırasında milin yanal titreşimi çözülür.

[İterasyonlar](thesis/history.csv) · [Mil güç dengeleri](thesis/balance.csv) · [Yük değişimi sonuçları](thesis/runs.csv) · [Hesap denetimi](thesis/README.md)

## Cilt II · Yapısal tasarım ve rotor dinamiği

Parça bazında kütle hesabı, ilk çevrim çalışmasında hava debisinden kestirilen kütlelerin yerini alır. TG400’ün karşılaştırmaya alınan motor grubu, benzer iki turboşaft motordan ara değerlemeyle elde edilen referanstan yaklaşık 52 kg ağırdır. Bu farkın nedeni belirlenmeden parça listesindeki kütleler azaltılmamıştır.

- **s. 4–10** Malzemeler, karşılaştırma motorları, yerleşim, [parça listesi](structural/mass.csv) ve [malzeme dökümü](structural/materials.csv).
- **s. 11–20** Deliksiz göbek seçimi, kanat kökü gerilmeleri, mil ve yatak yükleri, basınç gövdesi ve mıknatıs tutucu kovan.
- **s. 21–30** Örnek jüri değerlendirmesi, sayısal doğrulama, serbest delik yüzeyinde gerilme düzeltmesi, [Campbell diyagramı verileri](structural/campbell.csv), zorlanmış titreşim ve burulma analizi.
- **s. 31–36** İlk hareket ve durdurma benzetimleri, 280 mesnet seçeneğinin karşılaştırılması ve 144 olumsuz geçişte [boşluk denetimi](structural/clearance_bounds.csv).

| D sürümünün geliştirme hedefleri | TG200 | TG400 |
|---|---:|---:|
| Motor yatağı başına rijitlik | 40,00 MN/m | 56,57 MN/m |
| Generatör yatağı başına rijitlik | 80,00 MN/m | 113,14 MN/m |
| Her bir mesnet için sönüm katsayısı | 10,00 kN s/m | 14,14 kN s/m |
| Olumsuz geçişlerde en küçük boşluk | 161,4 µm | 223,1 µm |
| Sabit gövde 100 K daha soğuk varsayıldığında kalan en küçük boşluk | 25,7 µm | 31,8 µm |

Hesapta ilk hareket 12 s, durdurma 24 s sürer. Ölçülmüş devir geçmişi bulunmadığından yarım kosinüs biçiminde devir değişimi öngörülmüştür. Sönüm katsayısı tarama aralığının üst sınırında seçilmiştir. İlave soğutma varsayımında en küçük boşluk kompresör çarkından son türbin kademesine kayar. **Sürtmesiz çalışma henüz deneyle doğrulanmamıştır.**

[Seçilen mesnetler](structural/bearing_selection.csv) · [Zaman serileri](structural/sweep_history.csv) · [Yapısal hesapları tekrarlama](structural/README.md)

## Hesap dosyaları ve önceki tasarım adımları

| Adım | Rapor, model ve veriler |
|---|---|
| İlk çevrim ve optimizasyon | [Karşılaştırma raporu](TurboGen2_Comparison.pdf) · [İlk tasarım](baseline/) · [TG200 modeli](final/TG200/TG200_Altitude.mdl) · [TG400 modeli](final/TG400/TG400_Altitude.mdl) |
| Mekanik seçenekler | [Mekanik tasarım](mechanical/TurboGen2_Mechanical.pdf) · [Kesitler](mechanical/Cutaways.pdf) · [Bileşenler](mechanical/components.csv) |
| Soğutmalı türbin | [Aerodinamik tasarım](aero/TurboGen2_Aerodynamics.pdf) · [TG200 haritası](aero/TG200/map.csv) · [TG400 haritası](aero/TG400/map.csv) |
| Kompresör ve difüzör | [İlk eşleştirme](compressor/TurboGen2_Compressors.pdf) · [İyileştirme](refined/TurboGen2_Refinement.pdf) · [TG200 haritası](refined/TG200/compressor.csv) · [TG400 haritası](refined/TG400/compressor.csv) |
| Benzetim ve kararlar | [Tasarım kararları](refined/TurboGen2_Decisions.pdf) · [Uygulama kılavuzu](refined/TurboGen2_Tutorial.pdf) · [Güncel veri ve betikler](refined/) |

İlk çevrim modelleri Windows x64, MATLAB R2018b, Simulink ve NASA T-MATS v1.3.3 ile çalıştırılmıştır. T-MATS ayrıca kurulur. Her model için temiz bir MATLAB oturumu açın. TG400 için aşağıdaki iki satırdaki TG200 adını TG400 olarak değiştirin.

```matlab
setenv('TMATS_ROOT','C:/path/to/T-MATS-master/Trunk')
cd final/TG200
open_system('TG200_Altitude')
```

İlk çevrim dosyaları ile sonraki harita sürümlerini ayrı değerlendirin. İlk modelde sıcak tavan ve soğuk deniz seviyesi koşullarında sıkı giriş denetimi sağlanmamıştır. Sonuç dosyalarını yeniden oluşturan betikler mevcut çıktıları değiştirir. Ayrıntılı çalıştırma adımları ve ilk sürümün sınırları [İngilizce README’de](README.en.md) korunmuştur.

## Türkçe terim tercihleri ve kapsam

Rotor dinamiği terimlerinde İTÜ Polen’deki [burulma titreşimleri çalışması](https://polen.itu.edu.tr/items/6b75c0ac-2386-41ae-9caa-696e9fb7a134) ve [yağ filmi sönümleyicisi çalışması](https://polen.itu.edu.tr/items/17deea39-3c6c-429e-b025-ec4e639e46b7) incelendi. Gaz türbini ve elektrik makinesi terimlerinde [küçük gaz türbinli motor performansı](https://dergipark.org.tr/tr/pub/ngumuh/article/341995) ile [sürekli mıknatıslı senkron generatörün kontrolü](https://dergipark.org.tr/en/pub/dubited/article/282192) üzerine Türkçe yayınlardan yararlanıldı.

Bunlar terim kaynaklarıdır. Çalışma bağımsız bir jüri veya İTÜ tarafından onaylanmamıştır. Raporlar kavramsal tasarım ve ön boyutlandırma düzeyindedir. Kanat ömrü, rotor bütünlüğü, kopan parçaların muhafaza içinde tutulması ve sıcak çalışma boşlukları için ek inceleme ve deney gerekir.
