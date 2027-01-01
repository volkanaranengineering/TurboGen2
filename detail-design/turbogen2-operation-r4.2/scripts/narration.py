# (key, start in video seconds, spoken text). Engine clock = video time - V0. Numbers are written out for the voice; SUB turns them back into digits for the subtitles.
V0=16.;END=V0+300+24
N=[
('01',.7,"Te Ge iki yüz turbojeneratörünün, beş dakikalık örnek çalışmasını izliyoruz. Göstergelerde yakıt debisi, türbin giriş sıcaklığı, mil devri ve elektrik gücü var. Zaman, gerçek hızında akıyor."),
('02',V0+.3,"Çalıştırma komutu verildi. Kontrol ünitesi, yakıt kesme valflerini deniyor."),
('03',V0+6.3,"Alternatör, marş motoru olarak mili döndürüyor."),
('04',V0+10.2,"Yakıt açıldı ve karışım tutuştu. Türbin giriş sıcaklığı hızla yükseliyor."),
('05',V0+17.2,"Türbin artık mili hızlandırıyor. Yüzde elli beş devirde marş kesiliyor."),
('06',V0+24.,"Motor, bundan sonra kendi gücüyle hızlanıyor."),
('07',V0+31.5,"Motor rölantide. Mil, dakikada otuz üç bin devirle dönüyor. Bu devri, kritik hızlardan uzak olduğu için, bu örnekte biz seçtik. Kontrol ünitesi yağ basıncını, sıcaklıkları ve titreşimi denetliyor."),
('08',V0+56.3,"Şimdi çalışma devrine çıkıyoruz. Bazı devirlerde kanatlar titreşebilir; bu yüzden mil, bu devirlerde beklemeden hızlanır. Çalışma devri, dakikada yaklaşık kırk iki bin dokuz yüzdür."),
('09',V0+72.3,"Ana kontaktörler kapandı. Motor, dört yüz voltluk doğru akım barasını besliyor. İlk yük, elli kilovat. Devir sabit tutulur; güç, yakıt debisiyle ayarlanır."),
('10',V0+92.3,"Yük, yüz yirmi kilovata çıkıyor. Yakıt debisi saatte seksen bir kilograma, türbin giriş sıcaklığı altı yüz on iki dereceye yükseliyor. Bu, seyirdeki gibi kararlı bir çalışmadır."),
('11',V0+109.5,"Kompresör havayı dört katından fazla sıkıştırıyor. Türbinin ürettiği gücün yaklaşık dörtte üçü, kompresörü çevirmeye gidiyor."),
('12',V0+124.,"Şimdi geçici rejime geçiyoruz. Kalkıştaki gibi, bir saniye içinde tam güç istenecek."),
('13',V0+133.,"Yük aniden artınca mil bir an yavaşladı. Kontrol ünitesi yakıtı artırdı ve devri geri getirdi. Devirdeki düşüş, yüzde birin altında kaldı. Türbin giriş sıcaklığı, kısa bir süre yedi yüz kırk yedi dereceye çıktı."),
('14',V0+150.,"Şimdi iki yüz kilovat tam güçteyiz. Yakıt debisi saatte yüz üç kilogram, türbin giriş sıcaklığı yedi yüz otuz üç derece."),
('15',V0+166.6,"Birazdan yük birden azalacak."),
('16',V0+171.,"Yük doksan kilovata indi. Mil biraz hızlandı. Kontrol ünitesi yakıtı kıstı; fren direnci de fazla gücü ısıya çevirdi."),
('17',V0+185.8,"Manevralarda güç isteği sık sık değişir. Yük artınca yakıt ve sıcaklık yükselir, devir kısa süre düşer. Yük azalınca bunun tersi olur. Kontrol ünitesi, hızlanma sırasında yakıt debisine sınır koyar. Amaç, kompresörün pompaja girmesini ve türbinin aşırı ısınmasını önlemektir."),
('18',V0+222.,"Yüz kırk kilovatta, yeniden kararlı çalışmadayız. Yakıttaki enerjinin yaklaşık yüzde on dördü elektriğe dönüşüyor. Kalanın çoğu, sıcak egzoz gazıyla dışarı atılıyor."),
('19',V0+252.5,"Görevin sonunda, yük yavaş yavaş kaldırılıyor."),
('20',V0+265.,"Kontaktörler açıldı ve motor rölantiye dönüyor. Sıcak parçalar yavaş soğusun diye, motor durdurulmadan önce bir süre rölantide çalıştırılır."),
('21',V0+284.,"Motor, beş dakikada beş kilogramdan biraz fazla yakıt yaktı. Buna karşılık, yedi kilovatsaate yakın elektrik üretti."),
('22',V0+301.,"Yük altındaki değerler, tasarımın çevrim modeliyle hesaplandı. Çalıştırma ve rölanti değerleri ise varsayımlara dayanır; yalnızca yol göstericidir. Bu bir benzetimdir, ölçüm değildir. Tasarımı yetkili bir mühendis incelemelidir. Bu anlatımın sesi bilgisayarla üretildi."),
]
SUB=[('Te Ge iki yüz','TG200'),('Yüzde elli beş','%55'),('otuz üç bin','33.000'),('kırk iki bin dokuz yüzdür','42.900’dür'),('dört yüz voltluk','400 voltluk'),('elli kilovat','50 kilovat'),('yüz yirmi kilovata','120 kilovata'),('seksen bir kilograma','81 kilograma'),('altı yüz on iki dereceye','612 dereceye'),('yüzde birin','%1’in'),('yedi yüz kırk yedi dereceye','747 dereceye'),('iki yüz kilovat','200 kilovat'),('yüz üç kilogram','103 kilogram'),('yedi yüz otuz üç derece','733 derece'),('doksan kilovata','90 kilovata'),('Yüz kırk kilovatta','140 kilovatta'),('yüzde on dördü','%14’ü'),('beş dakikada beş kilogramdan','5 dakikada 5 kilogramdan'),('yedi kilovatsaate','7 kilovatsaate'),('dakikada otuz','dakikada otuz')]
