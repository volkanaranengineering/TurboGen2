# Cilt II · Yapısal tasarım ve rotor dinamiği

[36 sayfalık Türkçe tez](TurboGen2_Structural_Thesis_TR.pdf) · [Ölçülendirilmiş A3 paftalar](TurboGen2_Structural_Drawings_TR.pdf) · [İki cilt için Türkçe kılavuz](../README.md) · [English](README.en.md)

Türkçe D sürümünde özgün tezin sayfa sırası, denklem yapısı, sayısal verileri ve B yerleşim paftaları korunur. Türkçe metinde ondalık virgül, hesap dosyalarında ondalık nokta kullanılır. PMA, sürekli mıknatıslı senkron generatörü ifade eder.

## Hesapların tekrarlanması

Windows üzerinde bu klasörde Python 3.12, NumPy, ReportLab, pypdf, Calibri, Georgia ve Consolas yazı tipleri kullanılır. Yalnızca PDF üretmek için kayıtlı geçici rejim tabloları yeterlidir. İlk komut temel hesap tablolarını da yeniden yazar.

```powershell
python make.py --tr
python derleme.py
```

İlk komut Türkçe tezi ve A3 paftaları oluşturur. İngilizce baskı için `python make.py` kullanılır. İkinci komut, Türkçe girişin arkasına İngilizce birinci cildi, Türkçe ikinci cildi ve paftaları ekler. [Derleme](../TurboGen2_Cilt_I_II.pdf) depo ana dizinine yazılır.

Geçici rejim taramasını da yeniden yapmak için önce aşağıdaki komutları çalıştırın. C99 karmaşık sayı desteği olan 64 bit GCC gerekir. Üretilen kitaplık yereldir. Komutlar sonuç tablolarını değiştirir.

```powershell
python dynamics.py
gcc -O3 -std=c99 -shared -static-libgcc sweep.c -o __pycache__/sweep.dll
python transient.py
python validate_sweep.py
```

## Dosya kılavuzu

| Dosya | İçerik |
|---|---|
| [model.py](model.py), [review.py](review.py) | Parça kütleleri, atalet momentleri, radyal sonlu elemanlar, mil modeli, referans motorlar ve boşluklar |
| [mass.csv](mass.csv), [materials.csv](materials.csv), [stations.csv](stations.csv) | Parça ölçüleri, malzeme dağılımı ve ön yüzden ölçülen eksenel konumlar |
| [wheels.csv](wheels.csv), [blades.csv](blades.csv), [clearance.csv](clearance.csv) | Disk gerilmeleri, kanat kesitleri ve statik boşluk hesabı |
| [dynamics.py](dynamics.py), [crossings.csv](crossings.csv), [torsion.csv](torsion.csv) | Jiroskopik etkiler, kritik devirler ve iki ataletli burulma modeli |
| [sweep.c](sweep.c), [transient.py](transient.py) | Dönen koordinatlarda örtük orta nokta yöntemi ve mesnet taraması |
| [bearing_grid.csv](bearing_grid.csv), [bearing_selection.csv](bearing_selection.csv) | 280 aday ve seçilen dört mesnet çifti. K_MNm ile C_Nsm tek mesnet içindir |
| [transient_results.csv](transient_results.csv), [sweep_history.csv](sweep_history.csv) | İlk hareket ve durdurma sonuçları, 50 ms aralıklı örnekler ve uç değer anları |
| [sensitivity.csv](sensitivity.csv), [clearance_bounds.csv](clearance_bounds.csv) | Dengesizliğin iki katına çıkarıldığı durumlar ve ilave ısıl daralma hesabı |
| [validate_sweep.py](validate_sweep.py), [dwell_check.csv](dwell_check.csv) | Sayısal denetimler ve sabit devirde harmonik çözümle karşılaştırma |
| [locale_tr.py](locale_tr.py), [metin_tr.txt](metin_tr.txt), [derleme.py](derleme.py) | Türkçe baskı, çeviri metni ve iki cildin birleştirilmesi |

Kaynak betikteki metin sırası değişirse çeviri dizisini de denetleyin. Ana hesapların veri tabanı [5b96126](https://github.com/volkanaranengineering/TurboGen2/tree/5b96126177b4b9cfc6c18bf1d6b04e7a3852e2da), D sürümünün İngilizce kaynağı [2568996](https://github.com/volkanaranengineering/TurboGen2/tree/2568996b802c687469449eedfad09bdc3c42a778) sürümüdür. Projede kullanılan T-MATS sonuçları arşivden okunur.

Devir geçmişi varsayımdır. Gerçek yatak katsayıları, artık dengesizlik, gövde hareketi ve sıcaklıklar ölçülmeden hesaplanan pozitif boşluklar donanım güvencesi sağlamaz.
