# Turkish text and Design Revision 4.2 changes for both videos. Input: the Revision 4.1 data files.
import json
s=open('/home/user/video5/data.js').read();D=json.loads(s[s.index('return ')+7:s.rindex('}')])
J=json.load(open('/home/user/gen/s200r4.json'));G={'oil':'oil','fuel':'fuel','cooling':'cool','air':'air'}
D['pipes']=[[G[l['system']],l['od'],l['points']] for l in J['lines'] if l['system'] in G and l['od']>4]
REV='Tasarım Revizyonu 4.2'
CAP={"TurboGen2 TG200":["TurboGen2 TG200","İnsansız hava aracı için elektrik üreten küçük gaz türbini.\n"+REV+", ilk geçiş konsepti"],
"Outer casing":["Dış gövde","Kabartma isim, sıcak bölüm gömleğinin iki yanında ve üstündedir"],
"New layout of the external parts":["Dış donanımın yerleşimi","Güç elektroniği üst tablada, akışkan birimleri alt çerçevededir.\nYükleri ince sac değil, motorun sağlam halkaları taşır"],
"Fuel system":["Yakıt sistemi","Pompa, filtre, debimetre ve valfler on altı enjektörü besler.\nKayan contalar, ısınan borulara hareket payı bırakmak içindir"],
"Fire protection":["Yangın koruması","İki bölgede algılama hatları, yangın perdeleri ve\nher bölgeye çıkışı olan tek bir söndürme tüpü"],
"Oil system":["Yağ sistemi","Tek pompa paketi dört yatağa yağ gönderir ve geri toplar.\nYalıtım kılıfları, egzoz yakınındaki boruları korumak içindir"],
"Cooling":["Soğutma","Tek sıvı devresi elektroniği, alternatörü ve yağı soğutur"],
"Control and sensors":["Kontrol ve sensörler","İki kanallı kontrol ünitesi ve ayrı aşırı hız ünitesi;\nhız, sıcaklık, basınç ve titreşimi izler"],
"New control sensors":["Kontrol sensörleri","Milin iki ucunda üçer hız sensörü, her kanala ayrı\nkompresör basıncı ölçümü ve buz algılama"],
"Air inlet":["Hava girişi","Alternatörün çevresinde düz bir halka kanal. Beş içi boş plaka,\nboruları ve güç baralarını taşır. Hava izleri gösterim içindir"],
"Opening the casing":["Gövde açılıyor","Kırmızı yüzeyler kesilmiş metaldir"],
"Alternator":["Alternatör","Mıknatıslar bakır sargıların içinde döner ve elektrik üretir.\nDönüş, 45.000 dev/dak yerine çok yavaş gösterilmiştir"],
"Front bearing and air inlet":["Ön yatak ve hava girişi","Esnek kaplin, alternatörü motor miline bağlar.\nÖn yatağı beş kol taşır"],
"Compressor":["Kompresör","Çark havayı sıkıştırır ve dışa doğru fırlatır.\nGömleğin iç yüzünde aşınabilir kaplama vardır"],
"Inside the combustion chamber":["Yanma odasının içi","On altı enjektör, sıkışmış sıcak havaya yakıt püskürtür.\nAlev gösterim için çizilmiştir"],
"Turbine":["Türbin","Sıcak gaz üç kanat sırasını döndürür;\ntürbin de kompresörü ve alternatörü çalıştırır"],
"Exhaust":["Egzoz","Gaz, arkadaki kanaldan çıkar"],
"TurboGen2 TG200, Design Revision 4.1":["TurboGen2 TG200, "+REV,"İlk geçiş konsepti, imalat için değildir.\nAkış, gaz ve alev çizimdir, hesap sonucu değildir"]}
D['caps']=[[a,b,*CAP.pop(h)] for a,b,h,_ in D['caps']];assert not CAP,CAP
LAB=dict(zip("Fuel filter|Metering pump|Shut-off and staging valves|Sliding seals|Fire bottle|Detection loop|Forward outlet|Oil tank|Oil cooler|Insulated sleeves|Air and oil separator|Rectifier|Radiator and fans|Coolant pump|Controller|Overspeed unit|Exhaust temperature probes|Magnet rotor in carbon sleeve|Copper winding|Coupling|Front bearing|Impeller|Split nozzle rings|Turbine drum|Pressure taps|Rear speed probes|Inlet pressure tubes|Heated nose|Service plate|Outer duct|Ice sensor|Upper deck|Lower frame|Side rails|Front ring".split('|'),
"Yakıt filtresi|Yakıt pompası|Kesme ve kademe valfleri|Kayan contalar|Yangın tüpü|Algılama hattı|Ön çıkış|Yağ deposu|Yağ soğutucusu|Yalıtım kılıfları|Hava-yağ ayırıcı|Doğrultucu|Radyatör ve fanlar|Soğutma pompası|Kontrol ünitesi|Aşırı hız ünitesi|Egzoz sıcaklık sensörleri|Karbon kılıflı mıknatıslı rotor|Bakır sargı|Esnek kaplin|Ön yatak|Çark|İki parçalı nozul halkaları|Türbin tamburu|Basınç ölçüm noktaları|Arka hız sensörleri|Giriş basınç boruları|Isıtılan burun|Servis plakası|Dış kanal|Buz sensörü|Üst tabla|Alt çerçeve|Yan kirişler|Ön halka".split('|')))
D['labels']=[[a,b,LAB[t],*r] for a,b,t,*r in D['labels']]
for l in D['labels']:
    if l[2]=='Çark':l[1]=77.2
    if l[2]=='Yağ deposu':l[4]=60
D['labels']+=[[75.7,78.6,'Aşınabilir kaplama',[424,-3,77],-190,-150],[63.8,66.9,'Esnek yatak kafesi',[25,-1,42],-60,-190]]
D['stats']['t'][1]=107.3;D['caps']=[[a,107.3 if b==106.6 else b,h,x] for a,b,h,x in D['caps']]
D['stats']['v']=[['200 kW','elektrik gücü (hedef)'],['45.000','mil hızı, dev/dak'],['178 kg','kuru kütle (tahmin)'],['105 kg/sa','en yüksek yakıt akışı']]
for f in D['focus']:f[2]=f[2].replace('pilot_rail','pilot_').replace('pilot_|','pilot_|',1)
print([f[2][:150] for f in D['focus']])
open('/home/user/video6/data.js','w').write('function DATA(){return '+json.dumps(D,ensure_ascii=False)+'}')

m=open('/home/user/mfg5/data.js').read()
def R(a,b,n=1):
    global m
    assert m.count(a)==n,(a,m.count(a));m=m.replace(a,b)
R("'Part 1: Making the parts'","'1. Bölüm: Parçaların yapımı'");R("'Ready for assembly'","'Montaja hazır'");R("'Part 2: Assembly'","'2. Bölüm: Montaj'",11)
i=m.index('caps:[');k=m.index('labels:[');head,tail=m[:i],m[k:]
C=[(.7,4.8,'TurboGen2 TG200 nasıl yapılır?','İmalat ve montaj için önerilen bir yol.\n'+REV+', ilk geçiş konsepti'),
(5.4,12.8,'Kompresör çarkı','Titanyumdan dövülür, sonra kanatları\ntek tek frezelenir'),
(13.4,20.3,'Türbin kanatları','Nikel alaşımı, seramik kalıpta yönlü katılaştırılır;\nsonra kök taşlanarak ölçüsüne getirilir'),
(20.9,30.8,'Türbin tamburu','Üç dövme disk, sürtünme kaynağıyla birleştirilir.\nArdından 93 kanat yuvalarına takılır'),
(31.4,38.3,'Yanma odası dış gömleği','Nikel alaşımlı sac döndürülerek biçimlendirilir;\nsoğutma yarıkları eklenir, hava delikleri delinir'),
(38.9,46.8,'Alternatör statoru','İnce çelik saclar üst üste yapıştırılır.\nBakır bobinler sarılır ve verniğe daldırılır'),
(47.4,53.8,'Mıknatıslı rotor','Mıknatıslar mile yapıştırılır. Üzerlerine sarılan karbon elyaf,\nonları yüksek hızda yerinde tutmak içindir'),
(54.4,59.8,'Motorun ve alternatörün ana parçaları','Gövde parçaları döküm ya da dövmedir, sonra işlenir.\nParçalar montajdan önce muayene edilir'),
(60.4,67.8,'Rotorun dengelenmesi','Döndür, ölç, düzelt. Flanş işaretlenir,\nsonra iki yarı ayrılır'),
(68.4,75.7,'Yanma bölümünün kurulması','Difüzör, iç gövde, gömlekler ve dış gövde.\nGövdeler kesik gösterilmiştir'),
(76,82.2,'Rotorun takılması','Çark ve mil önden, türbin tamburu\nuç halkalarıyla birlikte arkadan girer'),
(82.5,85.9,'Rotorun birleştirilmesi','On iki cıvataya, birinci nozul halkası için\nbırakılan boşluktan ulaşılır'),
(86.2,94.1,'Türbinin kapatılması','Nozul ve gövde yarıları tamburun çevresine kapanır.\nKanat muhafaza halkası arkadan sürülür'),
(94.4,100.5,'Arka yatak ve egzoz','Yatak mile geçirilir; sonra arka gövde\nve egzoz kanalı bağlanır'),
(100.8,108.5,'Kompresör gövdesi ve ön yatak','Kaplamalı çark gömleği, kompresör gövdesi, ön yatak ve\nbeş kollu ön gövde önden takılır'),
(108.8,119.4,'Alternatör','Stator, rotor ve esnek kafesli yataklar yerleşir.\nTamamlanan birim, bir koniyle motora bağlanır'),
(119.7,124.8,'Sıcak bölüm gömleği ve arka bağlantı','Gömlek ve yangın perdeleri, yangın bölgesini kapatır'),
(125.1,132.5,'Hava girişi','İç kaplama, güç baraları ve iki dış gömlek yarısı.\nServis plakaları dışarıdan sürülür'),
(132.9,137.7,'Taşıyıcı yapı','Alt çerçeve, yan kirişler ve üst tabla,\nmotorun sağlam halkalarına cıvatalanır'),
(138,149.8,'Sistemler','Elektronik, yağ, yakıt, yangın koruması, soğutma\nve kontrol birimleri takılır ve bağlanır'),
(151.2,154.6,'Son denetimler','Denge ve sızdırmazlık denetimi, deney tezgâhında ilk çalıştırma'),
(155,159.7,'TurboGen2 TG200, '+REV,'Öneri niteliğinde, ilk geçiş konsepti, imalat için değildir.\nTakımlar ve işlemler gösterim için çizilmiştir')]
m=head+'caps:'+json.dumps(C,ensure_ascii=False)+',\n'+tail
for a,b in {'Forged blank':'Dövme taslak','Finished impeller':'Bitmiş çark','Ceramic mould':'Seramik kalıp','Blade root':'Kanat kökü','Friction weld':'Sürtünme kaynağı','Blade slides in':'Kanat yuvasına girer','Turbine drum':'Türbin tamburu','Impeller':'Çark','Flange mark':'Flanş işareti','Impeller and shaft':'Çark ve mil','Tip shrouds':'Uç halkaları','Flange bolts':'Flanş cıvataları','Blade ring':'Kanat muhafaza halkası','Shell halves':'Dış gömlek yarıları','Service plate':'Servis plakası','Magnet rotor':'Mıknatıslı rotor'}.items():R("'"+a+"'","'"+b+"'")
R("[114,116.6,'Mıknatıslı rotor',[-290,-35,28],-140,-190]","[114,116,'Mıknatıslı rotor',[-290,-35,28],-140,-190],[117.4,119.4,'Esnek yatak kafesi',[25,-1,42],-150,-170],[102.6,104.4,'Aşınabilir kaplama',[424,-3,77],170,-190]")
open('/home/user/mfg6/data.js','w').write(m)

p='/home/user/mfg6/mfg.js';m=open('/home/user/mfg5/mfg.js').read()
R("'Unbalance signal, drawn for illustration'","'Dengesizlik sinyali, gösterim için çizildi'")
R("const METAL={","const METAL={'MAR-M 247 LC directionally solidified':[.8,.36],")
R("add(33,1.4,'shroud',","add(33,1.4,'shroud shroud_lining',")
R("'c:coupling',[-240","'c:coupling c:angle_magnets c:angle_ring_rim',[-240")
F="pma_cage_f pma_wave_spring:x<130 pma_cage_bolts:x<130 pma_damper_sleeves:x<130 pma_ring_nuts:x<130 "
A="pma_cage_a c:pma_spacer pma_wave_spring:x>130 pma_cage_bolts:x>130 pma_damper_sleeves:x>130 pma_ring_nuts:x>130 "
R("'pma_end_bells:x<130","'"+F+"pma_end_bells:x<130");R("'pma_end_bells:x>130","'"+A+"pma_end_bells:x>130")
R("fuel_inlet_valve fuel_lines","fuel_inlet_valve pilot_screen fuel_lines")
R("|shroud|cold_case|","|shroud|shroud_lining|cold_case|");R("|pma_end_bells|","|pma_end_bells|pma_cage_[fa]|pma_cage_bolts|pma_damper_sleeves|pma_ring_nuts|pma_wave_spring|")
open(p,'w').write(m)
v='/home/user/video6/vid.js';m=open('/home/user/stills/vid.js').read()
R("X.drawImage(R.domElement,0,0);mark()","X.drawImage(R.domElement,0,0);if(!O)overlay(t);mark()")
R("load('500 21px Inter')","load('600 30px Inter')")
# moving marks, rotor and flame run on the clock of the finished video, so they keep their speed where the story is slowed down
R("window.frame=(t,qual=.94)=>{","let RT=0;window.frame=(t,rt=t,qual=.94)=>{RT=rt;");R("window.frame(o.t,.95)","window.frame(o.t,o.t,.95)")
R("const th=t*D.spin","const th=RT*D.spin");R("(i/n)+t*75/L","(i/n)+RT*75/L")
i=m.index("const fl=band(");k=m.index(" cold(t,190");seg=m[i:k]
for a in('t*23','t*37','t*.9','t*5','t*17'):assert a in seg,a;seg=seg.replace(a,'R'+a.replace('t*','T*'))
m=m[:i]+seg+m[k:]
R("cold(t,190","cold(RT,190");R("inflow(t,.95","inflow(RT,.95");R("hot(t,230","hot(RT,230")
R("(1-ss(D.end-.7,D.end-.05,t))","(1-ss(214.1,215.1,RT))")
open(v,'w').write(m)
for d in('video6','mfg6'):
    m=open(f'/home/user/{d}/go.mjs').read()
    R("p.evaluate(t=>frame(t),t)","p.evaluate((t,r)=>frame(t,r),mode=='stills'?t:MAP[n],t)" if d=='video6' else "p.evaluate(t=>frame(t),mode=='stills'?t:MAP[n])")
    R("const ts=mode","const MAP=mode=='stills'?0:JSON.parse(fs.readFileSync('frames.json'));const ts=mode")
    open(f'/home/user/{d}/go.mjs','w').write(m)
