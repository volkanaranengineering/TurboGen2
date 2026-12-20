"""Assemble the two design studies with a Turkish guide. Run in structural/."""
from pathlib import Path
from io import BytesIO
from pypdf import PdfWriter,PdfReader
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
buf=BytesIO()
c=Canvas(buf,pagesize=(595,842),invariant=1)
for name,font in zip('BGS',['calibrib','georgia','calibri']):
 pdfmetrics.registerFont(TTFont(name,'C:/Windows/Fonts/'+font+'.ttf'))
ink='#102C40';teal='#00746E';mint='#7AE0CA';white='#FFFFFF'
def box(y,h,col):
 c.setFillColor(HexColor(col));c.rect(0,842-y-h,595,h,fill=1,stroke=0)
def t(y,s,z=12,font='S',col=ink,x=46):
 assert pdfmetrics.stringWidth(s,font,z)<552-x,s
 c.setFillColor(HexColor(col));c.setFont(font,z);c.drawString(x,842-y,s)
def para(y,s):
 for line in simpleSplit(s,'G',11,502):
  t(y,line,11,'G');y+=17
 return y
box(0,238,ink)
t(49,'TURBOGEN2     /     TASARIM ÇALIŞMALARI                                         CİLT I + II',12,'B',mint)
t(116,'Gaz türbinli elektrik üretimi',34,'G',white)
t(158,'Çevrim hesabından rotor dinamiğine',23,'G',white)
t(207,'TG200    200 kW / 400 V DA                         TG400    400 kW / 800 V DA',13,'B',mint)
para(279,'Bu derlemede aynı iki türbogeneratörün aerodinamik ve mekanik tasarımı birlikte ele alınmaktadır. Birinci ciltte bulunan güç dengesi, ikinci ciltte mil, disk ve yatak yüklerinin hesabına temel oluşturur. Her cildin kendi sayfa numaraları korunmuştur.')
for y,num,title,desc in [(378,'03','Cilt I   /   Çevrim ve aerodinamik tasarım','İngilizce özgün metin • 28 sayfa • Güç dengesi, haritalar ve yakıt tüketimi'),(478,'31','Cilt II   /   Yapısal tasarım ve rotor dinamiği','Türkçe D sürümü • 36 sayfa • Boyutlandırma, gerilmeler ve geçici rejim'),(578,'67','Ek   /   Ölçülendirilmiş genel yerleşim','Türkçe B paftaları • 2 sayfa • TG200 ve TG400 boyuna kesitleri')]:
 t(y,num,21,'G',teal);t(y,title,16,'B',ink,97);t(y+25,desc,11.5,'S',ink,97)
box(670,172,'#EAF3F2');t(706,'Okuma önerisi',15,'B',teal)
para(734,'Önce birinci ciltteki mil güç dengesini (s. 8), ardından ikinci ciltteki moment hesabını (s. 15) inceleyin. Rezonansta bekleme ile geçiş arasındaki fark için ikinci cildin 28 ve 31–36. sayfalarını karşılaştırın.')
c.showPage();t(48,'TURBOGEN2    /    TÜRKÇE OKUMA KILAVUZU',11,'B',teal)
t(103,'İki cildi birbirine bağlayan hesaplar',24,'G')
y=para(146,'TG200, 20 000 ft irtifada ve ISA +20 °C koşulunda 200 kW elektrik gücü sağlarken türbin yaklaşık 444 kW üretir. Kompresörün çektiği güç yaklaşık 225 kW’tır. Mil momenti hesaplanırken türbinin o çalışma noktasındaki brüt gücü ve açısal hızı birlikte kullanılmalıdır.')
y=para(y+15,'Kompresör çarkı ve difüzör için seçilen geometri, deniz seviyesinde standart atmosfer koşullarında yakıt debisini önceki kompresör hesabına göre %1,13 azaltır. Eski difüzör kayıp katsayısı kullanıldığında her güç sınıfında 105 noktanın 18’inde kazanç tersine döner. Bu nedenle basınç geri kazanımı deneyle sınanmalıdır.')
y=para(y+15,'İkinci ciltteki geçici rejim hesabında ilk hareket ve durdurma süreleri 12 ve 24 saniye alınmıştır. Olumsuz koşullarda kompresör çarkı belirleyicidir. Sabit gövde sıcaklığı 100 K daha düşük kabul edildiğinde en küçük boşluk son türbin kademesinde oluşur. Sonuçlar ön tasarım içindir.')
t(426,'Terim karşılıkları',15,'B',teal)
for i,(a,b) in enumerate([('shaft work / shaft torque','mil işi / mil momenti'),('pressure recovery / surge','basınç geri kazanımı / pompaj'),('permanent-magnet alternator','sürekli mıknatıslı senkron generatör (PMA)'),('forward whirl / critical speed','ileri presesyon / kritik devir'),('bearing stiffness / damping coefficient','yatak rijitliği / sönüm katsayısı'),('tip clearance / rub','kanat ucu boşluğu / sürtme teması')]):
 t(455+22*i,a,11,'S');t(455+22*i,b,11,'B',ink,272)
t(614,'Terim seçiminde başvurulan yayınlar',15,'B',teal)
for i,(label,url) in enumerate([
('İTÜ Polen • Helikopter güç iletim sisteminde burulma titreşimleri ve kritik hız','https://polen.itu.edu.tr/items/6b75c0ac-2386-41ae-9caa-696e9fb7a134'),
('İTÜ Polen • Yağ filmi sönümleyicisinin modellenmesi ve benzetimi','https://polen.itu.edu.tr/items/17deea39-3c6c-429e-b025-ec4e639e46b7'),
('ÖHÜ Mühendislik Bilimleri Dergisi • Küçük gaz türbinli motorun performans ölçümü','https://dergipark.org.tr/tr/pub/ngumuh/article/341995'),
('Düzce Üniversitesi Bilim ve Teknoloji Dergisi • Sürekli mıknatıslı senkron generatör','https://dergipark.org.tr/en/pub/dubited/article/282192')]):
 y=644+i*22;t(y,label,11,'B',teal);c.linkURL(url,(46,837-y,549,856-y))
t(777,'Yayınlar terim seçimine kaynaklık etmiştir. Çalışmanın kurumsal onayı veya bağımsız jüri raporu yoktur.',10,'S')
c.showPage();c.save()
w=PdfWriter()
for src,label,n in [(buf,'Türkçe okuma kılavuzu',2),('../thesis/TurboGen2_Thesis.pdf','I • Çevrim ve aerodinamik tasarım (İngilizce)',28),('TurboGen2_Structural_Thesis_TR.pdf','II • Yapısal tasarım ve rotor dinamiği (Türkçe)',36),('TurboGen2_Structural_Drawings_TR.pdf','Ölçülendirilmiş paftalar (Türkçe)',2)]:
 doc=PdfReader(src);assert len(doc.pages)==n;w.append(doc,outline_item=label)
w.add_metadata({'/Title':'TurboGen2 • Gaz türbinli elektrik üretimi • Cilt I ve II'})
w.write('../TurboGen2_Cilt_I_II.pdf')
