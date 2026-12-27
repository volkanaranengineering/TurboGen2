"""TG200 Revision 4.2 bill of materials. Reads the as-drawn part masses and the design data, writes the workbook.
   python3 bom.py  ->  TG200-BOM-R4.2.xlsx, bom.json"""
import csv,json,re,sys
from math import pi
from collections import OrderedDict
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.utils import get_column_letter as L
R=Path(__file__).resolve().parents[2]
CAD={r['file'][:-9]:r for r in csv.DictReader(open(R/'turbogen2-cad/review-r4.2/TG200-part-masses-r4.2.csv'))}
D=json.load(open(R/'turbogen2-design-r4.2/TG200-systems-r4.2.json'))
EX=D['externals'];DM={i['name']:i['kg'] for i in D['mass']['items']}
used=set()
def cad(*f,rho=None):
    used.update(f); return ('Drawn volume' if rho is None else 'Drawn volume x corrected density',sum(float(CAD[x]['mass_kg_total']) if rho is None else float(CAD[x]['volume_mm3'])*int(CAD[x]['count'])*rho*1e-9 for x in f))
def see(*f): used.update(f)
des=lambda n:('Design budget',DM[n]); fix=lambda kg,b:(b,kg)
hand=lambda gr:('Hand estimate',gr/1000)
V={} # vendor key -> dict
def v(k,name,country,scope,ev,gap,url,chk): V[k]=dict(name=name,country=country,scope=scope,ev=ev,gap=gap,url=url,chk=chk)
P,S_='Page read','Search result only'
v('pbs','PBS Velka Bites','Czechia','Turbine blade, vane and nozzle castings','Casts MAR-M 247 and IN 713LC in 7 vacuum furnaces, offers HIP; casts from 0.15 to 50 kg; AS9100','Smallest listed cast is 0.15 kg and TG200 blades are 0.02 to 0.03 kg: ask about clusters or a cast nozzle segment','https://www.pbs.cz/getmedia/192b7b33-26e2-4993-a845-fdf6d6ddcb2c/PBS-Brochure-Investment-casting-07-23.pdf.aspx',P)
v('cpp','CPP (with the former GF Novazzano foundries)','USA, Switzerland, Romania','Turbine airfoils and structural castings','Casts equiaxed, directionally solidified and single crystal airfoils. Bought the GF foundries in Novazzano and Arad on 30 September 2026; those cast In 718 structures to 800 mm and 55 kg','No alloys or smallest size on the CPP page. GE Aerospace agreed in September 2026 to buy CPP (closing expected in the second half of 2027): ask whether small outside orders continue','https://www.cppcorp.com/airfoils',P)
v('don','Doncasters','UK, USA, Mexico','Turbine airfoil castings','Equiaxed, DS and single crystal vacuum castings; UK site at Chard','Page names no alloys. Ask for DS MAR-M 247 LC in blades of 0.02 to 0.03 kg','https://doncasters.com/our-expertise/aerospace/airfoils-blades-and-vanes',P)
v('aub','Aubert & Duval','France','Forged discs and shafts in superalloy, titanium, steel','Forges superalloys, titanium and special steels; engine disc line with ultrasonic testing','Listed discs start near 20 kg; TG200 forgings are smaller','https://www.aubertduval.com/products/forgings-aerospace-titanium-steel-aluminum-superalloy-closed-die-hammer-drop-forge/',P)
v('boh','voestalpine BOHLER Aerospace','Austria','Die forgings in titanium, steel and nickel alloys','Die-forged aerospace parts in titanium, high-alloy steel and nickel alloys; engine discs','Exact alloys and smallest size to be asked','https://voestalpine.com/bohler-aerospace/app/uploads/sites/67/2024/06/BOHLER_Aerospace_25052023-Webversion-korr.pdf',P)
v('fuchs','Otto Fuchs','Germany','Rolled rings and forgings','Rings in nickel and titanium alloys for aircraft turbines','','https://www.otto-fuchs.com/en/competences/processes/manufacturing-processes',P)
v('turbo','TURBOCAM International','USA, UK, Romania','5-axis milled bladed parts','Blisks, blades and vanes for aero-engines in nickel and titanium alloys','Page read covers blades and blisks; confirm impellers','https://www.turbocam.com/blades',P)
v('voith','Voith','Germany','Hirth face teeth cut on customer parts; diaphragm couplings','Hirth teeth on customer parts up to 1,600 mm','Confirm Ti-6242 and 718','https://www.designworldonline.com/hirth-couplings-from-voith/',P)
v('voithc','Voith diaphragm couplings','Germany','High-speed flexible coupling','Diaphragm couplings up to 80,000 rpm','Standard sizes are for large machines; small size to be asked','https://www.voith.com/corp-en/drives-transmissions/turbo-gear-units/diaphragm-couplings.html',P)
v('mti','MTI Welding','USA, UK','Inertia friction welding','Contract shop with inertia welders; aerospace work; Inconel listed; Nadcap and AS9100','Contract inertia welding in the UK to be confirmed','https://www.mtiwelding.com/services/rfw-contract-welding-services/',P)
v('arn','Arnold Magnetic Technologies','USA, UK, Germany','Magnets, composite sleeves, complete high-speed rotors, thin laminations','RECOMA Sm-Co magnets, composite and Inconel sleeves, rotors above 50,000 rpm; Arnon 4 steel is 0.102 mm','','https://www.arnoldmagnetics.com/products/high-speed-high-efficiency-rotor-assemblies/',P)
v('waelz','Waelzholz','Germany','0.10 mm electrical steel strip','NO 10 grade, 0.10 mm','Strip only; stacking by another shop','https://waelzholz.com/en/newsroom/efficient-electric-vehicles-with-thin-electrical-steel-strip-grades.html',P)
v('vac','Vacuumschmelze (VAC)','Germany','Bonded lamination stacks','Glued stacks to 200 C, prototypes, 0.1 mm','Offers cobalt-iron and nickel-iron, not silicon steel: a higher-flux, dearer alternative','https://vacuumschmelze.com/products/soft-magnetic-materials-and-stamped-parts/lamination-stacks',P)
v('cero','CEROBEAR (MinebeaMitsumi)','Germany','Hybrid aero-engine bearings','Hybrid bearings for aircraft engines and APUs in M50 and Cronidur 30','','https://product.minebeamitsumi.com/en/product/category/bearing/cerobear/index.html',P)
v('fag','Schaeffler FAG HCB7007-C-T-P4S','Germany','Catalogue hybrid bearing 35 x 62 x 14','Limiting speed 53,000 rpm with oil, C 19.1 kN, 0.135 kg','Machine-tool grade: for rig tests; engine use needs an aerospace part','https://www.kugellager-express.de/Informationen/Datenblaetter/HCB7007-C-T-P4S-UL-EN.pdf',P)
v('skf','SKF 7007 CDGC/HCP4A','Sweden','Catalogue hybrid bearing 35 x 62 x 14','15 degrees, C 16.5 kN, 0.131 kg','As for FAG','https://docs.rs-online.com/3ea5/A700000016277072.pdf',P)
v('stein','Stein Seal','USA','Circumferential carbon seals','For aircraft engine main shafts, up to 183 m/s and 538 C; TG200 needs about 82 m/s','','https://steinseal.com/circumferential-seals/',P)
v('hay','Haynes International','USA','HAYNES 230, HASTELLOY X sheet','230 to 1,149 C for long exposure, used for combustion cans','','https://haynesintl.com/wp-content/uploads/2026/06/Aerospace-Alloy-Tech-Brief.pdf.pdf',P)
v('bohl','voestalpine BOHLER Edelstahl V124SC','Austria','4340 bar and forging stock, AMS 6414','V124SC is 4340 to AMS 6414, vacuum arc remelted; bars, forgings and forging stock; rolled round 12.5 to 150 mm','AMS 6415 is not on the pages read: use AMS 6414 stock for those parts too, or ask','https://www.bohler-edelstahl.com/en/products/v124sc-2',P)
v('smith','Smiths Advanced Metals','UK','2219 and other aerospace aluminium','2219 forgings (T6, T852); plate and sheet in its menu','T87 temper not on the page read: ask','https://smithsadvanced.com/2219-forgings.htm',P)
v('refm','Referans Metal','Turkey','2219-T87 sheet and plate','Lists 2219-T87 sheet and plate','Thickness range and AMS 4613 certificate to be asked','https://www.referansmetal.com/alasimli-aluminyum/product/109/levha-plaka/ams-qq-a-25030-alcu6mn-2219-t87?lang=en',P)
v('fine','Fine Tubes (AMETEK)','UK','Inconel 625 tube','Alloy 625 tube to AMS 5581','Size range to be asked for 4 to 8 mm tube','https://www.finetubes.co.uk/products/materials/nickel-alloy-tubes/alloy-625-uns-n06625-wnr-2-4856',P)
v('tfc','TFC Europe (Smalley wave springs)','UK, Germany, Czechia','Wave springs for bearing preload','17-7 stainless steel and Inconel X-750; standard 16 to 580 mm, custom sizes without tooling cost','Aerospace paperwork to be asked','https://blog.afceur.com/blog-listing-afc-europe/applications-bearing-pre-load',P)
v('met','Oerlikon Metco AlSi-polyester abradables','Switzerland','Abradable powder for the impeller shroud','Powder family for rub coatings in compressors','Data sheet could not be opened: maker to confirm about 325 C limit, bond to titanium and rub test','https://oerlikon.com/ecoma/files/DSM-0225.6_AlSi-Poly_Abradables.pdf',S_)
v('lem','LEM HAH3DR 1200-S07','Switzerland','Phase current sensor','Three phases in one unit, +/-1,200 A each, 5 V supply, -40 to 125 C, 115 g','Automotive part','https://www.lem.com/sites/default/files/products_datasheets/hah3dr_800_1200-s07_sp32_public.pdf',P)
v('msm','MSM Aerospace Fabricators','UK','Formed and welded hot sheet parts','Inconel 625, 718 and titanium; exhausts, intakes, tanks; AS9100, Nadcap, EASA-approved weld repair','','https://www.aerospacewalesforum.com/item/msm-aerospace-fabricators/',P)
v('eld','Oerlikon Eldim','Netherlands, Hungary','EDM, fast hole drilling, sheet work for turbine parts','Fast hole drilling, sink and wire EDM, sheet metal, honeycomb','Laser drilling not listed','https://www.oerlikon.com/en/portfolio/eldim/technical-machining-services/',P)
v('all','Alleima','Sweden','Aerospace tube in 321','ASTM 321 tube to AMS 5557/5570, 0.25 to 50.8 mm; AS9100, Nadcap','','https://www.alleima.com/en/products/tube-pipe/tubular-products/aerospace-tubes',P)
v('tec','Tecalemit Aerospace','France','Bent and assembled rigid and flexible pipes','Complete pipe systems for fuel, air and hydraulics on aircraft','Materials and approvals not on the page','https://cnes.fr/sites/default/files/2024-06/TECALEMIT_AEROSPACE_2023-06-02.pdf',P)
v('pcc','PCC Fasteners (SPS)','USA','Superalloy bolts and nuts','Bolts in A-286, 718, Waspaloy, MP35N and MP159 (260 ksi; MP159 to 593 C)','','https://www.pccfasteners.com/assets/local/documents/product-literature/superalloy_brochure.pdf',P)
v('wolf','Wolfspeed CAB450M12XM3','USA','SiC half-bridge module','1,200 V, 450 A, 80 x 53 x 19 mm, active','GBP 739.97 each at DigiKey UK, 20 weeks standard lead time; industrial grade','https://www.digikey.co.uk/en/products/detail/wolfspeed-inc/CAB450M12XM3/10248983',P)
v('tdk','TDK Electronics','Germany','DC link film capacitors','DC link range for SiC inverters (xEVCap, ModCap)','Size not chosen','https://www.tdk-electronics.tdk.com/en/2804170/products/product-catalog/dc-link-capacitors',S_)
v('gig','Sensata GIGAVAC GX16','USA','Main contactor','600 A max, 12 to 800 V, 0.3 mOhm max, 0.9 kg, 24 V coil','85 C normal limit; design estimates 80 C in the box and 93 C at the bars. USD 370.65 each, 16 weeks','https://www.digikey.com/en/products/detail/sensata-gigavac-clean-energy/GX16CEC/17867977',P)
v('tt','TT Electronics Altitude DC','UK','Aircraft DC-DC converter to 28 V','Family for 270 to 1,000 V input, 1 to 8 kW, 2.3 kg, liquid cooling available','Launch unit is 270 V, 1 kW: ask for a 250 to 500 V, 2 kW version that stands 600 V for 100 ms and has two isolated outputs','https://www.ttelectronics.com/getmedia/3abf4a93-87b8-49a0-b16b-b03333b26772/Altitude_DC_Brochure.pdf',P)
v('vic','Vicor DCM5614','USA','28 V converter module','1,300 W per module at 28 V','Input stops at 400 V; Revision 4.2 asks for 500 V continuous and 600 V for 100 ms','https://www.digikey.com.au/en/product-highlight/v/vicor/dcm5614-via-family-of-isolated-regulated-dc-converters',P)
v('cre','Cressall','UK','Liquid-cooled brake resistor','EV2 module 25 kW continuous (18 kW with glycol)','TG200 needs a 240 kW, 200 kJ pulse: pulse rating must be tested','https://www.emobility-engineering.com/?p=6818',P)
v('cas','Cascon','USA','UAV fuel metering pumps','28 V metering pump, 0.45 kg, 0.33 gpm','Stops at 6.9 bar; TG200 needs 13 bar','https://www.casconpump.com/product/military-unmanned-aerial-vehicle/',P)
v('parf','Parker smart fuel metering pump','USA','Fuel metering pump','Motor-driven gear pump, 318 kg/h at 48 bar, talks to the engine controller','11.3 kg and 46 V: too large, needs a small version (1.6 kg budget)','https://ph.parker.com/us/de/smart-fuel-metering-motor-driven-pump',P)
v('paro','Parker lubrication and scavenge pumps','USA','Oil pump pack','1 to 11 gerotor sections, 28 V brushless, to 12,000 rpm','Made to order','https://phdevv9.parker.com/us/en/electric-motor-driven-lubrication-and-scavenge-pumps',P)
v('parn','Parker Gas Turbine Fuel Systems','USA','Fuel nozzles and manifolds','Division for engine fuel and combustion parts','Product details not readable; small-engine interest to be asked','https://www.parker.com/us/en/divisions/gas-turbine-fuel-systems-division.html',P)
v('wood','Woodward','USA','Fuel nozzles','Lists aerospace fuel nozzles','Seen in search only','https://wpdev.woodward.com/products/aerospace/fuel-nozzle',S_)
v('val','Valcor Engineering','USA','Fuel and bleed air valves','2-way aircraft shut-off valves to 1,200 psi; bleed valve to 482 C and 2 inch lines','28 V and 25 ms closing to be confirmed','https://valcor.com/aircraft/aircraft-solenoid-valves/',P)
v('cir','CIRCOR Aerospace','USA','Fuel valves','Aircraft fuel valve range','Seen in search only','https://aerospace.circor.com/products/fluid-controls/hydraulic-fuel-valves/hydraulic-fuel-valves',S_)
v('parb','Parker handling bleed valve','USA','Handling bleed valve','Engine handling bleed valve range','Larger type','https://phdevv9.parker.com/us/en/handling-bleed-valve-hbv',S_)
v('fti','FTI Flow Technology','USA','Fuel flow meter','Onboard turbine meters used on UAVs, custom aluminium body','No model or range on the page','https://ftimeters.com/industries/aerospace/onboard-flow-measurements-turbine-flowmeters/',P)
v('pall','Pall Aerospace','USA','Fuel and oil filters','Engine fuel and lube filter assemblies, pressure-difference indicators','Size to be selected','https://www.pall.com/en/aerospace/engine.html',P)
v('boyd','Boyd','USA','Oil cooler, heater, radiator','Aluminium oil coolers, plate-fin and liquid-to-liquid exchangers for aerospace','Custom core','https://www.boydcorp.com/thermal/heat-exchangers.html',P)
v('emp','EMP / Concentric WP32','USA','24 V coolant pump','18 to 32 V, -40 to 95 C','2.9 kg against a 1.3 kg budget; flow curve to be asked','https://www.emp-corp.com/wp-content/uploads/2021/03/WP32-Water-Pump-Spec-Sheet-2021.pdf',P)
v('pie','Pierburg CWA100-2','Germany','Coolant pump','About 1.0 kg, 30 to 35 L/min at 0.75 bar','12.5 V only (8 to 16 V); TG200 needs 28 V and 1.04 bar','https://tecomotive.de/download/datasheets/CWA100_EN.pdf',P)
v('spal','SPAL VA89-BBL305','Italy','Radiator fan','16 to 32 V brushless, 3,234 m3/h maximum, 2.2 kg, GBP 150','305 mm, design has 280 mm; flow at 180 Pa to be checked; automotive grade','https://t7design.co.uk/spal-brushless-radiator-fan-12-0-305mm-va89-bbl305-94a-24v-va89-bbl305-94a.html',P)
v('cha','Champion Aerospace','USA','Ignition exciter and igniters','CH92133: 14 to 30 V, 1.4 J, 0.64 kg, USD 3,945; igniters USD 489 to 7,008','Igniter type to be matched to the burner','https://www.aircraftspruce.com/catalog/eppages/champion_exciters.php',P)
v('kul','Kulite','USA','Pressure sensors','XTEH-10L-190, to 538 C; ETMT-712 for oil','Data from the Revision 3 study','https://www.ibselectronics.biz/datasheet/XTEH-10L-190.pdf',S_)
v('pcb','PCB Piezotronics','USA','Vibration sensors','357B61 (10 pC/g, 30 g) and 357B69 (16 g), rated above 480 C','','https://www.pcb.com/Industrial-Sensors/Accelerometers/High-Temperature/Up-to-1200-F',P)
v('hon','Honeywell VRS','USA','Front speed sensors','Variable reluctance types to 205 to 230 C','Taken from the design data; page not opened','',S_)
v('meg','Meggitt (Parker Meggitt)','UK','Temperature sensors, fire detectors','Type K probes to 1,000 C continuous, PT100 to 250 C; pneumatic fire detectors','','https://www.meggitt.com/products-services/temperature-sensors/',P)
v('aux','Auxitrol Weston','France','Exhaust temperature and speed sensor harness','Engine thermocouple harnesses, mineral-insulated cable to over 900 C','Best European candidate for the special rear speed probe','https://www.directindustry.com/prod/auxitrol-weston/product-4567553-2561614.html',P)
v('nav','New Avionics Ice*Meister 9732','USA','Ice sensor','Inflight ice sensor, under 5 W','From the Revision 3 study','https://aviationpros.com/aircraft/maintenance-providers/accessory-maintenance/press-release/12102556/new-avionics-corp-new-inflight-ice-sensor',S_)
v('eat','Eaton Zapper','USA','Oil chip detector','Burn-off chip detector for engine oil systems','Helicopter sizes','https://www.eaton.com/us/en-us/catalog/engine-sensors/zapper.html',P)
v('bae','BAE Systems','UK, USA','Engine controller','Electronic engine controls and FADEC','Interest in a small engine to be asked','https://www.baesystems.com/en-us/product/electronic-engine-controls',P)
v('silv','Silver Atena','Germany','Engine controller, power electronics','Diesel engine FADEC units','Seen in search only','https://pdf.aeroexpo.online/pdf/silver-atena/universal-diesel-fadec/184619-6665.html',S_)
v('amp','Amphenol PCD','USA','Connectors and clamps','Circular connectors, cable and pipe clamps for UAVs','','https://www.amphenolpcd.com/product-markets/uav/',P)
v('col','Collins Aerospace (Kidde)','USA','Fire extinguisher','Aircraft fire protection','Small UAV size to be asked','https://www.rtx.com/collinsaerospace/what-we-do/industries/business-aviation/cabin/fire-protection',S_)
v('pro','Promat Aeroguard','Belgium','Microporous blanket','1,000 C, 0.027 W/m K at 200 C','Thinnest standard panel to be checked against 5 mm','https://www.promat.com/siteassets/industry/downloads/technical-data-sheets-tds/microporous/eng/promat-aeroguard-product-data-sheet.pdf',P)
v('eas','Eastman Turbo Oil 2389','USA','Engine oil','MIL-PRF-7808 grade 3','','https://www.eastman.com/en/products/product-detail/71097796/turbo-oil-2389',S_)
v('open','Local machine or trade shop','','General parts','No special vendor needed','','','')
A=OrderedDict([('100','Rotor'),('200','Compressor and front bearing case'),('300','Burner'),('400','Turbine case and nozzles'),('500','Rear frame, exhaust and fire zone'),('600','Alternator and coupling'),('700','Power electronics'),('800','Air inlet'),('850','Bleed and anti-ice air'),('900','Fuel system'),('1000','Oil and vent system'),('1100','Cooling on the engine'),('1200','Control, sensors and wiring'),('1300','Ignition'),('1400','Fire protection'),('1500','Structure, mounts and clamps'),('1600','Cooling on the aircraft'),('1700','Fluids and aircraft-side items')])
B=[]
DR,CT,ND,NX='Drawn','Drawn as a block, type to be selected','In design data, not drawn','Not designed yet'
def b(a,name,q,mat,spec,proc,mb,mass,ven,risk,st=DR,crit='',ref='',note='',dry=True,unit='pc'):
    B.append(dict(a=a,name=name,q=q,unit=unit,mat=mat,spec=spec,proc=proc,mb=mb,basis=mass[0] if mass else 'No mass yet',tot=mass[1] if mass else None,ven=ven.split(),risk=risk,st=st,crit=crit,ref=ref,note=note,dry=dry))
N718='Inconel 718';T64='Ti-6Al-4V';S321='Stainless steel 321';TC='Critical part'
a='100'
b(a,'Compressor impeller',1,'Ti-6Al-2Sn-4Zr-2Mo','AMS 4976 forging','Forge, 5-axis mill, Hirth teeth, balance, spin test','Make',cad('impeller'),'turbo aub boh voith','High',crit=TC,note='15 full and 15 splitter blades, 215.9 mm. Blade shape still assumed')
b(a,'Front shaft',1,'AISI 4340','AMS 6414 bar','Turn, heat treat, grind, Hirth teeth','Make',cad('core_shaft'),'bohl aub voith','Medium',crit=TC)
b(a,'Tunnel shaft',1,'AISI 4340','AMS 6414 bar or forging','Turn, heat treat, grind, Hirth teeth','Make',cad('tunnel_shaft'),'bohl aub voith','Medium',crit=TC,note='Runs inside the burner: metal temperature must be calculated before 4340 is confirmed')
b(a,'Turbine drum, welded from 3 discs',1,N718,'AMS 5662 / 5663 forgings','Forge 3 discs, inertia weld, age, turn, broach or EDM 93 fir-tree slots, spin test','Make',cad('turbine_drum'),'aub boh mti','High',crit=TC,note='Two welds at x 719 and 775. Weld trials first')
for i,(m) in enumerate((1,2,3)): b(a,f'Turbine blade, stage {m}',31,'MAR-M 247 LC, directionally solidified','Vacuum investment casting, grain within 15 degrees of the span, HIP','Cast, HIP, heat treat, check grain direction, grind root, X-ray and dye check','Make',cad(f'blade{m}'),'don cpp','High',crit=TC,note=f'Solid. Finished blade must stay below {(18.5,23.0,29.7)[m-1]} g, because the containment ring is sized for it. No casting tools before a 3D blade vibration analysis. Order about 20% extra')
b(a,'Stretch bolt, M16, front and rear',2,N718,'AMS 5662 bar','Turn, roll thread, crack check, serial number','Make',cad('stretch_bolts',rho=8220),'pcc aub','High',crit=TC,note='745 MPa preload, 72% of yield. Solid film lubricant in the titanium thread; no silver or cadmium plating there')
b(a,'Drum flange bolt and nut, M5',12,N718,'Aerospace bolt, 1,275 MPa class','Roll thread, silver-plated nut','Buy',cad('flange_bolts',rho=8220),'pcc','High',crit=TC,note='599 MPa preload, 58% of yield')
b(a,'Hybrid bearing 35 x 62 x 14, 15 degree',2,'M50 or Cronidur 30 rings, silicon nitride balls','Aerospace grade; PEEK cage','Precision bearing','Buy',fix(.27,'Catalogue mass'),'cero fag skf','High',crit='Flight safety',ref='FAG HCB7007-C-T-P4S or SKF 7007 CDGC/HCP4A for rig tests',note='45,000 rpm. Life only 1,250 to 3,000 h by estimate')
see('core_brg_a_balls','core_brg_a_cage','core_brg_a_inner','core_brg_a_outer','core_brg_f_balls','core_brg_f_cage','core_brg_f_inner','core_brg_f_outer')
b(a,'Bearing lock nut with key washer, front M35',1,'AISI 4340','AMS 6415','Turn, grind','Make',fix(cad('bearing_nuts')[1]/2,'Drawn volume'),'bohl aub','Low')
b(a,'Rear lock nut and speed target, M35, 6 slots, 8 mm wide',1,'AISI 410 or 17-4PH','To be confirmed near 200 C, must stay magnetic','Turn, mill slots','Make',fix(float(CAD['bearing_nuts']['mass_kg_total'])/2,'Drawn volume'),'open','Medium')
a='200'
b(a,'Inlet case with 5 bearing struts',1,'Aluminium 2618-T61','AMS 4132 forged ring','Forge, 5-axis mill, drill oil and vent ways','Make',cad('inlet_case'),'smith fuchs','High',note='At least 240 MPa yield needed when warm; not a casting')
b(a,'Compressor case with blade ring',1,T64,'AMS 4928 ring or AMS 4991 casting','Cast or roll, machine','Make',cad('cold_case'),'fuchs cpp','Medium',note='5 mm thick ring over the impeller exit')
b(a,'Impeller shroud and bellmouth',1,T64,'AMS 4928 ring','Turn, 1.0 mm recess for the lining','Make',cad('shroud'),'fuchs turbo','Medium',note='3.0 mm of titanium stays under the lining')
b(a,'Impeller shroud lining, 1.0 mm',1,'Aluminium-silicon with polyester','Sprayed abradable, about 1,800 kg/m3 assumed','Spray, turn to size, bond test','Buy',cad('shroud_lining'),'met','High',DR,note='New. Keeps the titanium impeller from rubbing on titanium (fire risk). Air reaches 239 C; maker to confirm the limit. Must stay thicker than the largest rub, 0.5 mm')
b(a,'Diffuser back wall',1,T64,'AMS 4928 ring','Turn, mill','Make',cad('diffuser'),'fuchs','Medium')
b(a,'Diffuser vane',19,T64,'Milled with the back wall','5-axis mill','Make',cad('diffuser_vanes'),'turbo','Medium',note='Vane shape sets the surge margin: needs CFD')
b(a,'Deswirl vane',45,T64,'AMS 4991 casting or milled','Cast or mill','Make',cad('deswirl_vane'),'turbo cpp','Low',note='Count and angles are placeholders in the drawing')
b(a,'Centrebody fairing',1,'Aluminium 6061-T6','AMS 4027 sheet','Spin','Make',cad('centrebody'),'open','Low')
b(a,'Front damper housing',1,'AISI 4340','AMS 6415','Turn, grind','Make',cad('core_carrier_f'),'bohl aub','Medium')
b(a,'Squirrel cage, front (16 slots)',1,'AISI 4340','AMS 6414','Turn, wire EDM slots','Make',cad('cage_f'),'bohl aub eld','Medium',note='16 bars, 3.4 wide and 2.2 thick, 40 MN/m; older bars were twice too stiff. Confirm by a stiffness test')
b(a,'Squirrel cage, rear (15 slots)',1,'AISI 4340','AMS 6414','Turn, wire EDM slots','Make',cad('cage_a'),'bohl aub eld','Medium',note='15 bars, 3.5 wide and 2.2 thick, 39.5 MN/m')
b(a,'Squirrel cage bolt, M4',20,'A-286','AMS 5732','Standard','Buy',cad('cage_bolts'),'pcc','Low',note='Head mass only')
b(a,'Bearing labyrinth seal',3,'AISI 4340','AMS 6415','Turn, abradable land','Make',cad('seals'),'bohl aub','Low')
b(a,'Floating carbon ring seal',3,'Carbon-graphite in steel housing','Seal maker grade','Grind','Buy',None,'stein','High',ND,note='0.035 mm gap. Quantity assumes one per labyrinth; three per labyrinth stage to be confirmed')
b(a,'Damper piston ring',4,'Cast iron or steel','Seal maker grade','Grind','Buy',None,'open','Medium',ND,note='Two per core bearing; gap set on a rig')
b(a,'Wave spring, 300 N preload',1,'17-7PH','AMS 5529','Standard or custom','Buy',None,'tfc','Low',ND)
b(a,'Inlet flange bolt, M5',24,'A-286','AMS 5732','Standard','Buy',cad('inlet_bolts'),'pcc','Low',note='Head mass only')
a='300'
b(a,'Burner pressure case',1,N718,'AMS 5596 sheet, AMS 5662 rings','Spin, weld, age, machine flanges','Make',cad('burner_case'),'msm fuchs','High')
b(a,'Inner burner case',1,N718,'AMS 5596 sheet','Spin, weld, age','Make',cad('inner_case'),'msm','Medium')
b(a,'Outer liner with 4 film slots',1,'HAYNES 230','AMS 5878 sheet, 1 mm; skirts 0.8 mm','Spin, weld skirts, mill 0.4 mm ribs, drill, coat the hot side','Make',cad('liner_outer',rho=8970),'msm eld hay','High',note='480 cooling holes of 1.6 mm, 16 primary holes 11.0, 16 dilution holes 12.9, two igniter holes 9.0. Estimated 847 to 910 C: see open point 1')
b(a,'Inner liner',1,'HAYNES 230','AMS 5878 sheet','Spin, weld, drill, thermal barrier coating','Make',cad('liner_inner',rho=8970),'msm eld hay','High',note='16 primary holes 8.6, 16 dilution holes 12.2, no slots. Estimated 815 to 865 C')
b(a,'Burner dome with 16 swirlers',1,'HASTELLOY X','AMS 5390 investment casting','Cast, machine','Make',cad('burner_dome',rho=8220),'cpp pbs','High',note='Ask the foundry for HASTELLOY X; not in the alloy lists read')
b(a,'Liner support pin',6,N718,'AMS 5662 bar','Turn','Make',cad('liner_pins',rho=8220),'open','Low')
b(a,'Liner piston ring seal',2,'Inconel X-750 or 718','Bar or ring','Turn, split','Make',cad('liner_seals'),'open','Medium')
b(a,'Fuel injector, each with main and pilot tip',16,'Inconel 625 and stainless 321','Nozzle maker','Machine, braze, flow test','Buy',cad('injector'),'parn wood','High',crit='Flight safety',note='Main hole 0.35 mm, pilot 0.20 mm with a 75 micron inlet screen: easily blocked, needs a coking test (open point 15)')
b(a,'Burner flange bolt, M5',30,'A-286','AMS 5732','Standard','Buy',cad('barrel_bolts'),'pcc','Low',note='Head mass only')
b(a,'Inner case screw, M4',12,'A-286','AMS 5732','Standard, locked','Buy',cad('inner_case_screws'),'pcc','Low')
a='400'
b(a,'Turbine case, 2 halves',1,N718,'AMS 5662 rolled ring','Roll, split, machine as a pair','Make',cad('turbine_case'),'fuchs aub','High',unit='set')
b(a,'Blade containment ring, 7 / 8 / 9 mm',1,N718,'AMS 5662 rolled ring','Roll, turn','Make',cad('containment_ring',rho=8220),'fuchs aub','High',crit='Containment',note='Sized by an energy estimate for one blade, not for a disc burst. Needs impact analysis and test')
for m,x in((1,'cooled'),(2,'solid'),(3,'solid')):
    b(a,f'Nozzle half-ring with 17 {x} vanes, stage {m}',2,'MAR-M 247','Vacuum investment casting, one piece','Cast'+(' with cores' if m==1 else '')+', HIP, coat, machine hooks and split faces','Make',cad(f'vane{m}',f'nozzle_ring{m}',rho=8540),'pbs don','High' if m==1 else 'Medium',note='Vanes and ring in one casting; needs a casting trial'+('; drawn weight does not subtract the cooling passages' if m==1 else ''))
for m in(1,2,3): b(a,f'Tip shroud, stage {m}',1,'HAYNES 230','AMS 5891 ring','Turn, abradable or honeycomb land, grind','Make',cad(f'tip_shroud{m}',rho=8970),'fuchs hay eld','Medium',note='Tip clearance to be recalculated for this alloy')
b(a,'Split line bolt and nut, M4',14,'Waspaloy','Aerospace bolt','Silver-plated nut','Buy',cad('split_bolts',rho=8190),'pcc','Medium')
b(a,'Turbine flange bolt, M4',24,'Waspaloy','Aerospace bolt','Silver-plated nut','Buy',cad('turbine_bolts',rho=8190),'pcc','Medium')
b(a,'Sheet seals and dowels for the split nozzles',3,'Cobalt alloy L-605','Sheet','Cut, form','Make',None,'eld','Medium',ND,unit='set')
a='500'
b(a,'Turbine rear frame, 5 struts',1,N718,'AMS 5383 casting','Cast, HIP, machine','Make',cad('rear_frame'),'cpp','High',note='Two struts 17 mm thick carry oil, air and vent pipes')
b(a,'Closed rear bearing cover',1,'AISI 4340','AMS 6415','Turn','Make',cad('rear_cover'),'bohl aub','Low')
b(a,'Exhaust duct, inner and outer',1,N718+' (Inconel 625 is easier to form)','AMS 5596 or AMS 5599 sheet','Spin, weld','Make',cad('exhaust_duct'),'msm','Medium',unit='set')
b(a,'Exhaust flange bolt, M4',24,'Waspaloy','Aerospace bolt','Silver-plated nut','Buy',cad('exhaust_bolts',rho=8190),'pcc','Low',note='Small 12-point flange head, at most 7.4 mm, no washer: a standard M4 washer does not fit')
b(a,'Fire shroud with raised name "volkanaran"',1,S321,'AMS 5510 sheet, 0.4 to 0.65 mm','Roll, bead, seam weld','Make',cad('heat_shield','shroud_name'),'msm','Medium',unit='set')
b(a,'Fire bulkhead, front and rear',2,S321,'AMS 5510 sheet, 0.4 mm','Form','Make',cad('fire_bulkheads'),'msm','Medium')
b(a,'Fire seal frames, sliding plates and fittings',1,S321,'AMS 5510 / AMS 5645','Machine, weld','Make',cad('fire_seal_frames','fire_seal_plates','bulkhead_fittings'),'msm','Medium',unit='set',note='Needs a fire test')
b(a,'Exhaust fire seal',1,'Ceramic fibre in steel mesh','','Mould','Buy',cad('exhaust_seal'),'pro','Medium')
b(a,'Fuel pipe bellows seal',2,S321,'Made to order','Form, weld','Buy',cad('fuel_seals'),'tec','Medium',note='3 mm travel each way')
b(a,'Heat shield at the exhaust flange',1,S321,'AMS 5510','Fold','Make',cad('pipe_heat_shields'),'open','Low',unit='set')
a='600'
b(a,'Alternator shaft and yoke',1,'AISI 4340','AMS 6414 bar','Turn, heat treat, grind','Make',fix(cad("pma_shaft")[1],'Drawn volume'),'bohl aub','Medium',crit=TC,note='35 mm bearing seats with shoulders; coupling seat stays 32 mm')
b(a,'Magnet segment',28,'Sm2Co17','30 to 35 MGOe grade, to 350 C','Sinter, grind, coat, magnetise','Buy',cad('magnets'),'arn','High',ref='RECOMA 35E class',note='4 poles x 7 axial pieces as drawn')
b(a,'Magnet sleeve, 4 mm wall',1,'Carbon fibre and epoxy','High-strength fibre, press fit','Filament wind, grind, press on','Buy',cad('sleeve'),'arn','High',crit=TC,note='Buy magnets, sleeve and shaft as one balanced rotor')
b(a,'Stator core, 36 slots, 160 mm stack',1,'Electrical steel, 0.10 mm','NO10 or Arnon 4','Laser cut or stamp, bond','Buy',fix(7.958,'Design budget'),'arn waelz vac','High',note='About 1,500 sheets. Model volume gives 9.9 kg because the slots are only sketched')
see('stator_core','winding')
b(a,'Stator winding, 3 phase',1,'Copper litz, 220 C insulation','IEC 60317 class 220','Wind, insert, impregnate, partial discharge test','Make',fix(3.314,'Design budget'),'open','High',unit='set',note='6 temperature sensors inside. No winding shop chosen; model volume gives 5.7 kg')
b(a,'Housing with cooling jacket',1,'Aluminium 6061-T6','AMS 4027 or tube','Mill channels, close by welding, leak test','Make',cad('pma_housing'),'open','Medium')
b(a,'End bell with oil galleries',2,'Aluminium 6061-T6','AMS 4027','Mill, drill','Make',cad('pma_end_bells','oil_galleries'),'open','Medium',note='Bore 69.6 for the damper sleeve, wall to 75.6. Oil galleries end at radius 48')
b(a,'Alternator hybrid bearing 35 x 62 x 14, 15 degree',2,'M50 or Cronidur 30 rings, silicon nitride balls','Aerospace grade; PEEK cage','Precision bearing','Buy',fix(.27,'Catalogue mass'),'cero fag skf','High',crit='Flight safety',ref='FAG HCB7007-C-T-P4S or SKF 7007 CDGC/HCP4A for rig tests',note='Same part as the core bearings. Rear bearing locates the rotor; front one slides under the wave spring. Maker to confirm preload and life')
see(*[f'pma_brg_{e}_{p}' for e in 'af' for p in('balls','cage','inner','outer')])
b(a,'Alternator bearing cage, 16 bars',2,'AISI 4340','AMS 6414, 1,100 MPa yield','Turn, wire EDM slots, grind damper land','Make',cad('pma_cage_f','pma_cage_a'),'bohl aub eld','Medium',DR,note='New. Same part front and rear. 14.6 MN/m; land 66.4 with 0.06 mm oil film gap')
b(a,'Damper sleeve',2,'AISI 4340','AMS 6414','Turn, grind bore 66.52 after the shrink fit','Make',cad('pma_damper_sleeves'),'bohl aub','Medium',DR,note='New. Shrunk into the aluminium end bell so the gap stays the same when hot')
b(a,'Cage screw, M4 countersunk',16,'A-286','AMS 5732','Standard, locked','Buy',cad('pma_cage_bolts'),'pcc','Low',DR,note='New. 8 at each end, flush, on an 82 mm circle')
b(a,'Bearing ring nut, M64 x 0.75',2,'AISI 4340','AMS 6414','Turn, cut thread, lock','Make',cad('pma_ring_nuts'),'bohl aub','Low',DR,note='New. Clamps bearing and cage as a cartridge')
b(a,'Wave spring, 150 N, front bearing',1,'17-7PH','AMS 5529','Custom','Buy',cad('pma_wave_spring'),'tfc','Low',DR,note='New. Solid stops at 0.5 mm each way; drawn as a simple ring')
b(a,'Spacer ring, 2.5 mm, rear bearing',1,'AISI 4340','AMS 6414','Turn, grind','Make',cad('pma_spacer'),'bohl aub','Low',DR,note='New. In place of the spring at the locating bearing')
b(a,'Cage shim, 0.5 mm, front',1,'Stainless steel','Sheet','Cut','Buy',hand(13.8),'open','Low',ND,note='New. Sets the front cage 0.5 mm outboard')
b(a,'Rotor angle magnet ring: 4 magnets in a rim',1,'Sm2Co17 in an Inconel 718 rim','Concept only: rim 42 to 54 diameter, 6 wide','Press fit, bond, balance with the coupling','Buy',cad('angle_magnets','angle_ring_rim'),'arn','Medium',crit=TC,note='New. Target of the starting angle sensor (RP), set in the coupling hub. Holding the magnets at 45,000 rpm and 120% overspeed is not calculated',unit='set')
b(a,'Structural cone to the core',1,'Aluminium 6061-T6','AMS 4027','Machine','Make',cad('structural_cone'),'open','Medium')
b(a,'Cone bolt, alternator end, M5',16,'A-286','AMS 5732','Standard','Buy',fix(cad('cone_bolts')[1]*16/31,'Drawn volume'),'pcc','Low')
b(a,'Cone fitted shank screw, core end, M5',15,'A-286, cold worked','At least 900 MPa yield','Ground shank, 7.7 kN preload','Buy',fix(float(CAD['cone_bolts']['mass_kg_total'])*15/31,'Drawn volume'),'pcc','Medium',note='Reamed holes; slip margin 1.1')
b(a,'Nut plate set for the cone',1,'AISI 4340','AMS 6415','Machine','Make',cad('cone_nut_plates'),'bohl aub','Low',unit='set')
b(a,'Alternator cover bolt, M5',16,'A-286','AMS 5732','Standard','Buy',cad('pma_bolts'),'pcc','Low')
b(a,'Flexible disc coupling with 6-tooth speed wheel',1,'AISI 4340; discs 17-7PH or 718','Custom','Turn, stack, balance','Buy',cad('coupling'),'voithc','High',crit=TC,note='45,000 rpm and 95 Nm. Drawn as one body, not designed in detail. Its hub also holds the angle magnet ring')
b(a,'Coupling bolt and nut, M4',8,'A-286','Aerospace bolt','Matched mass','Buy',cad('coupling_bolts'),'pcc','Medium')
a='700'
rp=[cad('rectifier_box'),cad('power_modules'),cad('dc_capacitors'),cad('gate_board'),cad('busbars'),cad('bar_cover','bar_sleeves'),cad('hv_links')]
b(a,'Rectifier housing with cold plate',1,'Aluminium 6061-T6','AMS 4027 or casting','Mill, braze channels, leak test','Make',rp[0],'open','Medium')
b(a,'SiC half-bridge module, 1,200 V, 450 A',6,'Silicon carbide module','','','Buy',rp[1],'wolf','Medium',CT,ref='CAB450M12XM3',note='Two in parallel per phase for 526 A line current; needs current sharing and derating check')
b(a,'DC link capacitor',6,'Polypropylene film','At least 600 V','','Buy',rp[2],'tdk','Medium',CT,note='Drawn size is a placeholder')
b(a,'Gate drive and control board',1,'FR4 assembly','','Assemble, coat','Buy',rp[3],'silv','High',CT,note='Also runs the alternator as starter')
b(a,'Rectifier contents not drawn: bars, current sensors, filter, connectors',1,'Mixed','','','Make',fix(12.5-sum(x[1] for x in rp),'Balance to the 12.5 kg design budget'),'open','Medium',NX,unit='set')
b(a,'Phase busbar, 16 x 4',3,'Copper, C110','ASTM B187','Bend, plate','Make',rp[4],'open','Low')
b(a,'Busbar insulation and earthed cover',1,'PEEK; aluminium 6061','1.0 mm void-free','Mould; fold','Make',rp[5],'open','Medium',unit='set',note='Partial discharge test at 20,000 ft pressure')
b(a,'High-voltage link, rectifier to contactors',2,'Copper with PEEK','','','Make',rp[6],'open','Low')
b(a,'Main contactor, 600 A',2,'Sealed contactor','24 V coil','','Buy',fix(1.8,'Catalogue mass'),'gig','Medium',CT,ref='GIGAVAC GX16CEC class',note='Temperature margin is thin: see open point 6')
see('contactor_box')
b(a,'Contactor box: housing, cold plate, fuse, precharge, sensors',1,'Mixed','','','Make',fix(3.1-1.8,'Balance to the 3.1 kg design budget'),'open','Medium',CT,unit='set')
b(a,'28 V converter, 2 kW, two isolated outputs',1,'Electronics','Input 250 to 500 V, 600 V for 100 ms','','Buy',des('28 V power converter'),'tt vic','High',CT,note='See open point 5');see('converter')
b(a,'Brake resistor and chopper, 240 kW peak, 200 kJ',1,'Resistor in aluminium','0.67 ohm, coolant cooled','','Buy',des('Brake resistor and chopper'),'cre','High',CT);see('brake_unit')
a='800'
b(a,'Inlet shell, 2 halves with mount ring',1,T64,'AMS 4911 sheet, AMS 4928 ring','Roll, weld, machine','Make',cad('inlet_shell'),'msm fuchs','High',crit='Mount load path',unit='set')
b(a,'Service plate, front part with flange',5,T64,'AMS 4911 sheet, 0.6 mm','Form, weld','Make',cad('inlet_plates_front','inlet_plate_flanges'),'msm','Medium')
b(a,'Service plate, rear part',5,T64,'AMS 4911 sheet, 0.6 mm','Form, weld','Make',cad('inlet_plates_rear'),'msm','Medium')
b(a,'Inner liner and hub fairing',1,'Aluminium 6061-T6','AMS 4027 sheet, 0.8 mm','Roll, spin','Make',cad('inlet_liner'),'open','Low',unit='set')
b(a,'Contraction ring, 5 segments',1,'Aluminium 6061-T6','AMS 4027 sheet, 1.2 mm','Spin, cut','Make',cad('contraction_ring'),'open','Low',unit='set')
b(a,'Heated nose dome',1,T64,'AMS 4911 sheet','Spin or hot form','Make',cad('inlet_nose'),'msm','Medium')
b(a,'Shell joint bolt, M8',4,'A-286','AMS 5732','Standard','Buy',None,'pcc','Low',ND,note='Two per joint, two joints')
a='850'
b(a,'Anti-ice ring at the front lip',1,S321,'AMS 5557 tube','Bend, weld, drill','Make',cad('anti_ice_ring'),'tec','Low')
b(a,'Handling bleed valve, 20 mm',1,'Bought unit','Spring-open, 28 V, air to 238 C','','Buy',des('Handling bleed valve'),'val parb','Medium',CT);see('bleed_valve')
b(a,'Anti-ice valve, 8 mm',1,'Bought unit','Spring-closed, 28 V','','Buy',des('Inlet anti-ice valve'),'val','Medium',CT);see('anti_ice_valve')
def tubes(pre,sys=None):
    r=[l for l in D['lines'] if any(l['tag'].startswith(p) for p in pre)]
    assert r,pre
    return r,sum(pi*(l['od']-l['wall'])*l['wall']*l['length_mm']*(2700 if '6061' in l['material'] else 7900)*1e-9 for l in r)
def pipe(a,name,pre,ven='all tec',dry=True,mat=S321+' tube',spec='AMS 5557',note=''):
    r,m=tubes(pre);b(a,name,len(r),mat,spec,'Bend, weld ends, pressure test','Make',fix(m,'Tube length x section'),ven,'Low',note=(f'{sum(l["length_mm"] for l in r)/1000:.2f} m in all. '+note).strip(),dry=dry);return m
see('air_lines','buffer_air_lines','fuel_lines','oil_feed_lines','oil_scavenge_lines','vent_lines','extinguisher_line','pressure_tubes','coolant_lines')
m=pipe(a,'Bleed and anti-ice pipe',['bleed_','anti_ice_'])
m+=pipe(a,'Seal air pipe',['buffer_air'])
b(a,'Air pipe fittings and flanges',1,S321,'AMS 5645','Machine','Buy',fix(max(DM['Air ducts and lines']-m,0),'Balance to the design budget'),'tec','Low',ND,unit='set')
a='900'
b(a,'Upstream shut-off valve, motor driven',1,'Bought unit','28 V ball valve, fireproof','','Buy',des('Upstream fuel shut-off valve'),'cir val','Medium',CT,crit='Flight safety');see('fuel_inlet_valve')
b(a,'Oil to fuel heater',1,'Aluminium or stainless brazed','20 W/K','Braze','Buy',des('Oil to fuel heater'),'boyd','Medium',CT);see('fuel_heater')
b(a,'Fuel filter, 10 micron absolute, with bypass',1,'Bought unit','','','Buy',des('Fuel filter'),'pall','Low',CT,note='Bypass opening is stored as a fault and needs service before the next start');see('fuel_filter')
b(a,'Fuel metering pump, 141 kg/h at 13 bar',1,'Bought unit','28 V motor, two windings','','Buy',des('Fuel metering pump'),'parf cas','High',CT,crit='Flight safety',note='See open point 4');see('fuel_pump')
b(a,'Fuel flow meter',1,'Bought unit','8 to 150 kg/h','','Buy',des('Fuel flow meter'),'fti','Low',CT);see('flow_meter')
b(a,'Shut-off and staging block: 2 shut-off, 1 staging valve',1,'Bought unit','28 V, spring closed, 25 ms','','Buy',des('Shut-off and staging block'),'val cir','High',CT,crit='Flight safety');see('fuel_valves')
b(a,'Pressurising valve, 1.5 bar',1,'Bought unit','In the main fuel pipe','','Buy',None,'val','Medium',ND)
b(a,'Main fuel manifold',1,'Inconel 625 or stainless 321 tube','AMS 5581 / AMS 5557 tube','Bend, braze, flow test','Make',cad('fuel_rail'),'parn tec fine','Medium')
b(a,'Pilot fuel manifold, 16 outlets',1,'Inconel 625 or stainless 321 tube','AMS 5581 / AMS 5557 tube','Bend, braze, flow test','Make',cad('pilot_rail'),'parn tec fine','Medium',note='One outlet for each injector')
b(a,'Pilot feed screen, 40 micron',1,'Stainless steel 316L','About 10 cm2, no bypass','Sinter or weld mesh in a housing','Buy',cad('pilot_screen'),'pall','Medium',DR,note='New. After the staging valve. Size chosen in the 3D model')
b(a,'Manifold and injector fittings, drain valve',1,'Mixed','','','Buy',fix(DM['Pilot and main manifolds, 16 injectors, drain valve']-sum(float(CAD[x]['mass_kg_total']) for x in('fuel_rail','pilot_rail','injector')),'Balance to the 3.6 kg design budget'),'parn','Medium',ND,unit='set')
m=pipe(a,'Fuel pipe',['fuel_'])
b(a,'Fuel pipe fittings',1,S321,'AMS 5645','Flareless or welded unions','Buy',fix(DM['Fuel lines and fittings']-m,'Balance to the design budget'),'tec','Low',ND,unit='set')
b(a,'Fuel pipe sleeve and heat shield',1,'Glass fibre and silicone; stainless 321','','','Buy',des('Fuel line sleeves and heat shield'),'pro','Low',ND,unit='set')
a='1000'
b(a,'Oil tank, 4.8 L, with deaerator',1,S321,'AMS 5510 sheet','Form, weld, pressure and fire test','Make',des('Oil tank'),'msm','Medium');see('oil_tank')
b(a,'Oil tank heater, 300 W',1,'Bought unit','28 V','','Buy',des('Oil tank heater, 300 W'),'open','Low',ND)
b(a,'Oil pump pack, 1 pressure and 4 scavenge elements',1,'Aluminium body, steel gerotors','28 V motor, two windings, 5,000 rpm','','Buy',des('Oil pump pack'),'paro','High',CT,crit='Flight safety');see('oil_pump')
b(a,'Oil filter, 10 micron absolute, with bypass',1,'Bought unit','','','Buy',des('Oil filter'),'pall','Low',CT);see('oil_filter')
b(a,'Oil to coolant cooler, 4.8 kW',1,'Aluminium brazed plates','270 W/K, thermostatic bypass','Vacuum braze','Buy',des('Oil to coolant cooler'),'boyd','Medium',CT);see('oil_cooler')
b(a,'Air and oil separator',1,'Aluminium body, coalescing element','242 L/min at 20,000 ft','','Buy',des('Air and oil separator'),'pall','Medium',CT);see('vent_separator')
m=pipe(a,'Oil pressure pipe',['oil_tank','oil_pump','oil_filter','oil_heater','oil_feed'])+pipe(a,'Oil scavenge pipe',['oil_scavenge'])+pipe(a,'Vent pipe',['vent_'])
b(a,'Oil and vent pipe fittings, jets',1,S321,'AMS 5645','Flareless or welded unions','Buy',fix(max(DM['Oil lines and fittings']-m,.0),'Balance to the design budget') if DM['Oil lines and fittings']>m else None,'tec','Low',ND,unit='set',note='' if DM['Oil lines and fittings']>m else f'The pipes alone weigh {m:.2f} kg, more than the {DM["Oil lines and fittings"]:.1f} kg budget for pipes and fittings')
OILTUBE=m
b(a,'Insulated fireproof pipe sleeve, rear',4,'Microporous fill in 0.3 mm stainless 321','','Wrap, weld','Make',cad('oil_sleeves'),'pro msm','Medium')
a='1100'
b(a,'Coolant pump, 35 L/min at 1.04 bar',1,'Bought unit','28 V','','Buy',des('Coolant pump'),'emp pie','High',CT,note='See open point 5');see('coolant_pump')
b(a,'Coolant reservoir, 0.45 L, 1.0 bar cap',1,'PEEK or PA66-GF','','Mould or print','Make',des('Coolant reservoir'),'open','Low');see('coolant_tank')
m=pipe(a,'Coolant pipe',['coolant_'],mat='Aluminium 6061-T6 tube',spec='AMS 4082',ven='tec')
b(a,'Coolant hoses, clips and fittings',1,'Silicone hose, aluminium','','','Buy',fix(DM['Coolant lines and hoses']-m,'Balance to the design budget'),'tec','Low',ND,unit='set')
a='1200'
b(a,'Engine controller, two channels',1,'Electronics in aluminium','Two 28 V feeds','','Buy',des('Engine controller, two channels'),'bae silv','High',CT,crit='Flight safety',note='Software is a large part of the work');see('controller')
b(a,'Independent overspeed unit',1,'Electronics in aluminium','2 of 3 vote; trips at 105% and at 47% of rated speed per second','','Buy',des('Independent overspeed unit'),'bae silv','High',CT,crit='Flight safety');see('overspeed_unit')
SV=dict(NS='hon aux',NR='aux',RP='open',EGT='aux meg',T3='aux meg',P3='kul',P3F='kul',P2='kul',IC='nav',TL='meg',TY='meg',T1='meg',P0='kul',VF='pcb',VR='pcb',VA1='pcb',VA2='pcb',CH='eat',FF='fti',PO='kul',PF='kul',PH='kul',FF2='meg',FD='meg',DO='pall',DF='pall',IV='lem')
for s in D['sensors']:
    if s['tag']=='FF': continue
    t=s['tag'];b(a,'Sensor '+t+': '+s['measures'][0].lower()+s['measures'][1:] if not s['measures'].startswith(('EGT',)) else s['measures'],s['count'],'Bought unit',s['type'],'','Buy',fix(s['count']*s['mass_g']/1000,'Design data') if s['mass_g'] else None,SV.get(t,'meg'),'High' if t=='NR' else 'Low',CT if t not in('TW',) else ND,ref='LEM HAH3DR 1200-S07 for the three phases' if t=='IV' else (s.get('ref') or '') if t!='NR' else '',note=('Made to order: 3.6 mm stem, ceramic-insulated coil, 190 to 240 C' if t=='NR' else 'PCB 357B61 or 357B69 fit the temperature' if t=='VR' else 'Range 0 to 600 V, phases +/-1,200 A. The LEM unit alone weighs 115 g, against 140 g for all seven' if t=='IV' else 'Range '+s['range']))
see('sensors','speed_leads','fire_loops','leads','battery_plug')
lo=[l for l in D['lines'] if 'harness' in l['tag']]
b(a,'Wiring looms with connectors and battery plug',len(lo),'Nickel-plated copper, PTFE or ETFE, shielded','EN 2267 / MIL-DTL-38999','Assemble, test','Make',des('Harness and connectors'),'amp','Medium',note=f'{sum(l["length_mm"] for l in lo)/1000:.2f} m of main looms; last leads not drawn')
pipe(a,'P2 and P3 pressure tube, 4 x 0.8',['p3_','p2_'])
a='1300'
b(a,'Ignition exciter, 1.4 J',2,'Bought unit','28 V','','Buy',fix(1.28,'Catalogue mass'),'cha','Low',CT,ref='Champion CH92133');see('exciter_1','exciter_2')
b(a,'Igniter plug',2,'Bought unit','To suit the exciter and burner depth','','Buy',cad('igniters'),'cha','Medium',CT,note='Type not selected')
b(a,'Ignition lead with boot',2,'Shielded high-voltage cable','','','Buy',fix(DM['Igniters and leads']-cad('igniters')[1],'Balance to the 0.7 kg design budget'),'cha','Low');see('igniter_boots')
a='1400'
b(a,'Fire extinguisher bottle with 0.5 kg agent',1,'Stainless or titanium bottle','One shot; agent open','','Buy',des('Fire extinguisher bottle'),'col','Medium',CT,note='Mass 1.7 kg; whether that includes the agent is not stated');see('fire_bottle')
m=pipe(a,'Extinguisher pipe',['extinguisher'])
b(a,'Nozzles, housing drains and forward fire tray',1,S321,'AMS 5510','Form, weld','Make',fix(max(DM['Housing drains, forward fire tray, extinguisher nozzles']-m,0),'Balance to the design budget'),'msm','Low',ND,unit='set');see('fire_fittings')
a='1500'
b(a,'Front mount yoke',1,T64,'AMS 4928 forging','Mill','Make',cad('front_mount'),'aub fuchs','Medium',crit='Mount load path')
b(a,'Front mount pin set',1,'A-286 or 17-4PH','','Grind','Buy',cad('front_pins'),'pcc','Medium',crit='Mount load path',unit='set')
b(a,'Rear mount yoke',1,'AISI 4340','AMS 6415','Mill','Make',cad('rear_mount'),'bohl aub','Medium',crit='Mount load path')
b(a,'Rear sliding pin set',1,'A-286 or 17-4PH','','Grind, coat','Buy',cad('rear_pins'),'pcc','Medium',crit='Mount load path',unit='set')
see('front_ring','deck_posts','longerons','upper_deck','aft_base_plate','box_struts','exciter_2_bracket','controller_mounts','converter_spacers','case_blanket','pipe_clamps')
G=OrderedDict()
for s in EX['structure']:
    nm=re.sub(r'[,]? ?(left|right|upper|lower|left upper)\b','',s['part']) if 'post' in s['part'] or 'longeron' in s['part'] or 'rail' in s['part'] or 'pipe bracket' in s['part'] or 'beam' in s['part'] else s['part']
    nm=nm.replace('Exciter 1 post','Exciter 1 post').strip(' ,')
    g=G.setdefault((nm,s['material']),[0,0]);k=s.get('count',1) if nm=='Deck spacers' else 1;g[0]+=k;g[1]+=EX['structure_mass_kg'][s['tag']]
SP={'Ti-6Al-4V':'AMS 4911 sheet, AMS 4928 bar','2219-T87 aluminium':'AMS 4613 sheet or plate, bought as T87','321 stainless steel':'AMS 5510'}
for (nm,mt),(q,kg) in G.items():
    alu='2219' in mt
    b(a,nm.replace('Upper deck base plate under the brake unit, converter, reservoir and contactor box, also heat shield over the compressor case','Upper deck base plate, ribbed'),q,mt[0].upper()+mt[1:],SP.get(mt,''),'Machine, bond, bolt; no brazing or welding, heat removes T87' if alu else 'Bond, bolt' if 'base plate' in nm else 'Cut' if 'blanket' in nm else 'Machine or fold, weld','Buy' if 'Rubber' in nm or 'spacer' in nm else 'Make',fix(kg,'Design budget'),'pro' if 'blanket' in nm else 'refm smith' if alu else 'open' if 'Rubber' in nm or 'spacer' in nm else 'msm','Medium' if 'beam' in nm or 'post' in nm or 'base plate' in nm or 'ring' in nm else 'Low')
b(a,'Cushioned pipe and loom clamp',len(EX['clamps']),'Stainless 321 with silicone or metal cushion','MS21919 type','Standard','Buy',cad('line_clamps'),'amp','Low')
b(a,'Structure fasteners: M5 and M6 bolts, inserts, rivets',1,'A-286, titanium','','Standard','Buy',None,'pcc','Low',NX,unit='set',note='Not drawn or counted')
b(a,'Earth straps, gaskets, O-rings, lock wire',1,'Mixed','','','Buy',None,'open','Low',NX,unit='set',note='O-rings: fluorocarbon for fuel and oil, check cold limit')
a='1600'
b(a,'Radiator core, 580 x 300 x 45',1,'Aluminium brazed','23 kW','Braze','Buy',des('Radiator module'),'boyd','Medium',CT,dry=False);see('radiator')
b(a,'Radiator fan, 28 V',2,'Bought unit','1,673 m3/h each at 180 Pa','','Buy',fix(4.6,'Design budget'),'spal','Medium',CT,dry=False,ref='SPAL VA89-BBL305 as nearest type');see('fan_1','fan_2')
b(a,'Radiator shroud',1,'Carbon fibre or aluminium','','','Make',des('Radiator shroud'),'open','Low',ND,dry=False)
a='1700'
b(a,'Engine oil, 3.6 L',3.6,'Ester turbine oil','MIL-PRF-7808 grade 3','','Buy',None,'eas','Low',ND,dry=False,unit='L',ref='Eastman Turbo Oil 2389',note='Oil, coolant and other fluids are 8.6 kg in the design budget')
b(a,'Coolant, 60% glycol',1,'Ethylene glycol and water, inhibited','','','Buy',None,'open','Low',ND,dry=False,unit='fill')
b(a,'28 V battery, 250 Wh',1,'Lithium battery','22 to 29 V; two cold starts, 5 minutes without converter, run-on and oil heating','','Buy',None,'open','Medium',NX,dry=False,note='One per engine; 165 Wh is enough if the ground supply heats the oil tank. Check capacity at -45 C with the cell maker. Mass not in the engine budget')
miss=set(CAD)-used
assert not miss,miss
# ---------- output
seq={};B=[x for k in A for w_ in(False,True) for x in B if x['a']==k and x['note'].startswith('New. ')==w_]  # new lines last, so older part numbers stay the same
for r in B:
    seq[r['a']]=seq.get(r['a'],0)+1;r['pn']=f"TG200-{int(r['a']):04d}-{seq[r['a']]:02d}"
OP=[
('1','Outer liner cooling','High','Revision 4.2 has a cooling design: 4 film slots, 480 holes, ribs and a coating. A hand estimate gives 847 to 910 C metal, against 990 to 1,070 C without cooling. The air split, relight and exit temperature pattern are not calculated.','Combustor analysis, then a rig test, before the liner is ordered.','Burner'),
('2','Nozzle castings','High','One-piece MAR-M 247 half-rings with 17 vanes, 1.0 to 1.2 kg each. Heat stress between vanes and bands, and the cores of stage 1, are not calculated.','Ask Doncasters and PBS for a casting trial; keep segments of 3 to 5 vanes as the fallback.','Turbine'),
('3','Tip clearance and alternator bearings','Medium','All three tip shrouds are now HAYNES 230 and grow differently from Inconel 718. The alternator bearing support is designed, but preload, life and contact direction come from hand rules.','Recalculate cold clearances. Have the bearing maker confirm the 150 N preload.','Turbine, alternator'),
('4','Fuel metering pump','High','Cascon unit stops at 6.9 bar (13 bar needed). Parker unit gives 318 kg/h at 48 bar but weighs 11.3 kg (budget 1.6 kg).','Ask both for a development pump. Start early.','Fuel'),
('5','28 V equipment','High','Pierburg CWA100-2 runs on 8 to 16 V, and the maker plans a 24 V version of the larger CWA 400+ only for 2027. EMP WP32 suits 18 to 32 V but weighs 2.9 kg (budget 1.3 kg). Converter input is now 250 to 500 V with 600 V for 100 ms; Vicor DCM5614 ends at 400 V.','Choose a 24 V pump and accept about 1.6 kg more, or pay for a custom pump. Ask TT Electronics for a converter to the new input range.','Cooling, power'),
('6','Contactor temperature','Medium','GX16 normal limit is 85 C. The design estimates 80 C inside the box and 93 C at the bars.','Get the derating curve from Sensata, or cool the bars more.','Power'),
('7','Bolt loads','Medium','Bolt materials are now named. Only the stretch bolts, drum flange bolts and cone screws have a preload calculation.','Calculate the other joints with heat and gas load before ordering.','Several'),
('8','Tunnel shaft temperature','Medium','4340 shaft runs inside the burner; no metal temperature is available.','Calculate before ordering the forging.','Rotor'),
('9','TG400','Low','The larger engine uses the same liner, nozzle and bolt materials as the old TG200 and was not changed.','Apply the same changes if TG400 is continued.','TG400'),
('10','Not designed yet','Medium','Seals and O-rings, small fasteners, earth straps, last sensor leads, battery type, rectifier contents.','Count and weigh in the next revision.','Several'),
('11','Weight of oil and vent pipes','Low',f'Tubes alone weigh {OILTUBE:.2f} kg from length and wall; the design budget for pipes and fittings is 1.2 kg.','Correct the mass budget.','Oil'),
('13','Dry mass','High','Parts as drawn add up to about 7.3 kg more than the 170.8 kg design mass, before gaskets, small fasteners and seals. The early mass estimate has no line for the inner burner case, burner dome, nozzle rings and tip shrouds (over 12 kg together).','Take the BOM mass plus an allowance as the working mass, then cut weight in the static hot parts. See the Mass check sheet.','Several'),
('14','Turbine blade castings','High','Blades are now directionally solidified. They weigh only 0.02 to 0.03 kg, and no vendor page confirms this size. The vibration margin comes from a beam model that may be 10% wrong.','Ask Doncasters and CPP for a trial of small DS blades. Do a 3D blade analysis before tools are cut.','Rotor'),
('15','Pilot holes of 0.20 mm','Medium','16 pilot tips replace 8. The smaller holes block more easily, and fuel can leave carbon in them.','Coking test, and a check of the 40 micron screen.','Fuel'),
('16','Impeller shroud lining','Medium','The lining limits the risk of a titanium fire. Its temperature limit, bond to titanium and rub behaviour are assumed; the maker data sheet could not be opened.','Get the data sheet from Oerlikon Metco and run a rub test.','Compressor'),
('17','Vendor ownership and supply','Medium','GF Novazzano has belonged to CPP since 30 September 2026, and GE Aerospace has agreed to buy CPP. Liberty Speciality Steels, the former 4340 source, has been in liquidation since August 2025, and the UK government plans to take it over.','Keep Doncasters as first choice for blades and voestalpine BOHLER for 4340. Ask CPP about small outside orders.','All'),
('12','Export and approval','Medium','Many vendors are in the USA, and a drone engine may need an export licence.','Ask each vendor for the export class, and prefer European sources where two are equal.','All'),
]
RL='Material specifications without a link are from general engineering knowledge and must be confirmed by a materials engineer.'
if __name__=='__main__':
    wb=Workbook();F='Arial';H=PatternFill('solid',fgColor='1F3A4D');SUB=PatternFill('solid',fgColor='E3EAEE');YEL=PatternFill('solid',fgColor='FFF7CC');th=Side(style='thin',color='D0D5D9')
    def head(ws,row,cols,widths):
        for i,(c,w) in enumerate(zip(cols,widths),1):
            x=ws.cell(row,i,c);x.font=Font(name=F,bold=True,color='FFFFFF',size=10);x.fill=H;x.alignment=Alignment(wrap_text=True,vertical='center');ws.column_dimensions[L(i)].width=w
        ws.row_dimensions[row].height=32
    def put(ws,r,c,val,fmt=None,bold=False,color='000000',wrap=True,fill=None):
        x=ws.cell(r,c,val);x.font=Font(name=F,size=9,bold=bold,color=color);x.alignment=Alignment(wrap_text=wrap,vertical='top');x.border=Border(bottom=th)
        if fmt:x.number_format=fmt
        if fill:x.fill=fill
        return x
    def title(ws,t,s):
        ws['A1']=t;ws['A1'].font=Font(name=F,bold=True,size=14);ws['A2']=s;ws['A2'].font=Font(name=F,size=9,color='555555')
    s0=wb.active;s0.title='Summary';w=wb.create_sheet('BOM')
    title(w,'TG200 bill of materials, Design Revision 4.2','First-pass concept, not for manufacture. Part numbers are proposed. Quantities are for one engine. Yellow columns are for your quotes.')
    cols=['Part number','Assembly','Part','Qty','Unit','Material','Specification or stock form','Process','Make or buy','Mass each, kg','Mass total, kg','Mass basis','In dry engine','Safety class','Sourcing risk','Vendor 1','Vendor 2','Vendor 3','Reference part','Design status','Note','Quoted price each','Currency','Lead time, weeks']
    head(w,4,cols,[16,22,38,7,6,28,30,32,8,9,9,20,8,14,10,24,24,24,26,20,48,11,9,10])
    r=5;f0=r
    for x in B:
        vs=[V[k]['name'] for k in x['ven']]+['']*3
        vals=[x['pn'],f"{x['a']} {A[x['a']]}",x['name'],x['q'],x['unit'],x['mat'],x['spec'],x['proc'],x['mb'],(x['tot']/x['q'] if x['tot'] is not None else None),f'=IF(J{r}="","",D{r}*J{r})',x['basis'],'Yes' if x['dry'] else 'No',x['crit'],x['risk'],*vs[:3],x['ref'],x['st'],x['note'],None,None,None]
        for i,q in enumerate(vals,1):
            put(w,r,i,q,'0.0000' if i==10 else '0.000' if i==11 else None,color='0000FF' if i in(4,10) else '000000',fill=YEL if i>21 else None)
        if x['risk']=='High': w.cell(r,15).fill=PatternFill('solid',fgColor='F6CFC4')
        elif x['risk']=='Medium': w.cell(r,15).fill=PatternFill('solid',fgColor='FBE8C2')
        r+=1
    f1=r-1;w.freeze_panes='D5';w.auto_filter.ref=f'A4:X{f1}'
    rng=lambda c:f'BOM!${c}${f0}:${c}${f1}'
    title(s0,'TG200 bill of materials: summary','Design Revision 4.2, 27 December 2026. First-pass concept, not checked by a qualified engineer and not for manufacture.')
    head(s0,4,['Assembly','Lines','Mass in BOM, kg','Lines with high sourcing risk','Lines without a mass'],[46,14,18,22,20])
    r=5
    for k,n_ in A.items():
        t=f'{k} {n_}';put(s0,r,1,t);put(s0,r,2,f'=COUNTIF({rng("B")},A{r})');put(s0,r,3,f'=SUMIFS({rng("K")},{rng("B")},A{r})','0.00');put(s0,r,4,f'=COUNTIFS({rng("B")},A{r},{rng("O")},"High")');put(s0,r,5,f'=COUNTIFS({rng("B")},A{r},{rng("L")},"No mass yet")');r+=1
    put(s0,r,1,'Total',bold=True)
    for c in 'BCDE': put(s0,r,'ABCDE'.index(c)+1,f'=SUM({c}5:{c}{r-1})','0.00' if c=='C' else None,bold=True)
    r+=2;head(s0,r,['Mass check','Value','','Meaning',''],[46,14,18,22,20]);r+=1;q=r
    put(s0,q,1,'Dry engine from this BOM, kg',bold=True);put(s0,q,2,f'=SUMIFS({rng("K")},{rng("M")},"Yes")','0.0',bold=True);put(s0,q,4,'Lines marked In dry engine')
    put(s0,q+1,1,'Dry engine in the design data, kg');put(s0,q+1,2,170.8,'0.0',color='0000FF');put(s0,q+1,4,'Design Revision 4 mass budget, not updated in 4.2')
    put(s0,q+2,1,'Difference, kg');put(s0,q+2,2,f'=B{q}-B{q+1}','0.0;-0.0;0.0');put(s0,q+2,4,'See the Mass check sheet')
    put(s0,q+3,1,'Difference, share of design mass');put(s0,q+3,2,f'=B{q+2}/B{q+1}','0.0%')
    put(s0,q+4,1,'Aircraft-mounted cooling, kg');put(s0,q+4,2,f'=SUMIFS({rng("K")},{rng("M")},"No")','0.0');put(s0,q+4,4,'Radiator, fans, shroud')
    put(s0,q+5,1,'Pieces per engine, without fluids');put(s0,q+5,2,f'=SUM({rng("D")})-SUMIFS({rng("D")},{rng("E")},"L")-SUMIFS({rng("D")},{rng("E")},"fill")','#,##0');put(s0,q+5,4,'A set counts as one piece')
    r=q+7
    for t in ['How to use: filter the BOM sheet by assembly, vendor or risk. Fill the yellow columns with quotes.','Blue numbers are inputs from the design data, the 3D model or a catalogue. Black numbers are formulas.','Mass basis "Drawn volume" is part volume in the 3D model times density. Drawn bolts are heads only, so real bolts are heavier.','Drawn volumes come from the Revision 4.2 3D model. Nozzle vane ends are counted twice where they run into the rings, a small excess.','Sourcing risk is a judgement: High means long lead, special process, no catalogue part, or a safety part.',RL,'Prices appear only where a public price was found (Prices sheet). No total cost is given, because most parts need a quote.','Vendors are candidates found from public pages. None has been contacted.']:
        s0.cell(r,1,t).font=Font(name=F,size=9);r+=1
    mc=wb.create_sheet('Mass check');title(mc,'Mass check by group, dry engine','Design values: the parametric core estimate (Revision 3 core data) and the Revision 4 systems list. BOM values: Revision 4.2 drawn volumes, catalogue data and design budgets.')
    head(mc,4,['Group','BOM, kg','Design, kg','Difference, kg','Main reason'],[52,14,14,16,90])
    U=lambda *a:'+'.join(f'SUMIFS({rng("K")},{rng("B")},"{k} {A[k]}",{rng("M")},"Yes")' for k in a)
    nr=lambda t:f0+[i for i,x in enumerate(B) if x['name'].startswith(t)][0]
    inj=f'BOM!K{nr("Fuel injector")}';mt='+'.join(f'BOM!K{nr(t)}' for t in('Front mount yoke','Front mount pin','Rear mount yoke','Rear sliding pin'))
    G=[('Rotor with core bearings','='+U('100'),21.01,'Drum drawn slightly lighter than calculated'),
       ('Compressor and front bearing case','='+U('200'),13.94,'Design holds 2.0 kg for cages and dampers and 0.5 kg for seals and nuts; ring seals are not weighed in the BOM'),
       ('Burner without injectors','='+U('300')+'-'+inj,5.56,'Design estimate has no line for the inner burner case (3.3 kg) and the dome (1.5 kg); the cooled outer liner adds 0.26 kg'),
       ('Turbine case and nozzles','='+U('400'),14.70,'Design estimate has no line for nozzle rings (4.9 kg) and tip shrouds (2.4 kg); Revision 4.2 adds 0.8 kg to the containment ring'),
       ('Rear frame, exhaust, fire zone, engine mounts','='+U('500')+'+'+mt,14.04,'Rear frame as drawn is 7.3 kg; the design holds 6.0 kg for all mounts and ties'),
       ('Alternator and coupling','='+U('600'),23.31,'Revision 4.2 adds the bearing cages, damper sleeves and ring nuts'),
       ('Power electronics','='+U('700'),21.00,'Both use the same budgets'),
       ('All other systems, inlet and structure','='+U('800','850','900','1000','1100','1200','1300','1400','1500')+'+'+inj+'-('+mt+')',49.90,'Inlet and small fittings differ slightly'),
       ('General allowance for fittings',0,7.36,'7% of the core estimate. The BOM has no allowance, so unweighed lines are extra')]
    for i,g in enumerate(G):
        r=5+i;put(mc,r,1,g[0]);put(mc,r,2,g[1],'0.0');put(mc,r,3,g[2],'0.0',color='0000FF');put(mc,r,4,f'=B{r}-C{r}','+0.0;-0.0;0.0');put(mc,r,5,g[3])
    r=5+len(G);put(mc,r,1,'Dry engine',bold=True)
    for c in(2,3,4): put(mc,r,c,f'=SUM({L(c)}5:{L(c)}{r-1})','+0.0;-0.0;0.0' if c==4 else '0.0',bold=True)
    m=wb.create_sheet('Materials');title(m,'Finished mass by material','Finished part mass, not the mass to buy. Forged and milled parts need several times more stock.')
    MG=[('Inconel 718','718','Discs, cases, frame, bolts','AMS 5662/5663 bar and forging, AMS 5596 sheet, AMS 5383 casting','aub boh fuchs cpp'),('MAR-M 247 and MAR-M 247 LC','MAR-M','Turbine blades (directional), nozzle half-rings (equiaxed)','Vacuum investment casting with HIP','don cpp pbs'),('HAYNES 230','HAYNES','Burner liners, tip shrouds','AMS 5878 sheet, AMS 5891 ring','hay'),('Ti-6Al-2Sn-4Zr-2Mo','6242','Impeller','AMS 4976 forging','aub boh'),('Ti-6Al-4V','Ti64','Inlet shell, compressor cases, structure','AMS 4911 sheet, AMS 4928 bar and forging','aub fuchs'),('AISI 4340','4340','Shafts, cages, rear mount','AMS 6414 / 6415','bohl aub'),('Stainless steel 321','321','Pipes, fire shroud, tank','AMS 5510 sheet, AMS 5557 tube','all'),('Aluminium 6061','6061','Alternator housing, liner, coolant pipes','AMS 4027 plate, AMS 4082 tube','smith'),('Aluminium 2219','2219','Upper deck','AMS 4613, T87','refm smith'),('Aluminium 2618','2618','Inlet case','AMS 4132 forging','smith fuchs'),('Sm2Co17','SmCo','Magnets','Up to 350 C grade','arn'),('Electrical steel','Esteel','Stator','NO10 or Arnon 4, 0.10 mm','waelz arn'),('Copper','Cu','Winding and bars','Class 220 wire, C110 bar','open'),('Other and bought units','Other','Everything else','See BOM','')]
    def key(x):
        s=x['mat']
        for g,p in(('HAYNES','HAYNES'),('MAR-M','MAR-M 247'),('6242','2Sn-4Zr'),('Ti64','Ti-6Al-4V'),('2219','2219'),('2618','2618'),('SmCo','Sm2Co17'),('Esteel','Electrical steel')):
            if s.startswith(p) or p in s: return g
        if s.startswith('Inconel 718'): return '718'
        if s.startswith('AISI 4340'): return '4340'
        if s.startswith(('Stainless steel 321','321 stainless')): return '321'
        if s.startswith('Aluminium 6061'): return '6061'
        if s.startswith('Copper'): return 'Cu'
        return 'Other'
    w.cell(4,25,'Material group').font=Font(name=F,bold=True,color='FFFFFF',size=10);w.cell(4,25).fill=H;w.column_dimensions['Y'].width=22
    nm={g[1]:g[0] for g in MG}
    for i,x in enumerate(B): x['mg']=key(x);put(w,f0+i,25,nm[x['mg']])
    w.auto_filter.ref=f'A4:Y{f1}'
    head(m,4,['Material','Finished mass, kg','Share','Used for','Specification or form','Vendors'],[26,16,10,40,48,60])
    for i,g in enumerate(MG):
        r=5+i;put(m,r,1,g[0]);put(m,r,2,f'=SUMIFS({rng("K")},{rng("Y")},A{r})','0.00');put(m,r,3,f'=B{r}/B{5+len(MG)}','0%');put(m,r,4,g[2]);put(m,r,5,g[3]);put(m,r,6,', '.join(V[k]['name'] for k in g[4].split()))
    r=5+len(MG);put(m,r,1,'Total',bold=True);put(m,r,2,f'=SUM(B5:B{r-1})','0.00',bold=True);put(m,r,3,f'=SUM(C5:C{r-1})','0%',bold=True);m.cell(r+2,1,RL).font=Font(name=F,size=9)
    q=wb.create_sheet('Vendors');title(q,'Candidate vendors','Found from public pages on 27 December 2026. None contacted. "Page read" means the vendor or distributor page was opened; "Search result only" means the capability is not verified.')
    head(q,4,['Vendor or product','Country','For','What the source says','Gap or question','Source check','Source link','BOM lines'],[32,18,34,52,48,14,48,9])
    r=5
    for k,x in V.items():
        if k=='open': continue
        for i,z in enumerate([x['name'],x['country'],x['scope'],x['ev'],x['gap'],x['chk'],x['url'],f'=COUNTIF({rng("P")},A{r})+COUNTIF({rng("Q")},A{r})+COUNTIF({rng("R")},A{r})'],1): put(q,r,i,z)
        if x['url']: q.cell(r,7).hyperlink=x['url'];q.cell(r,7).font=Font(name=F,size=9,color='0000FF',underline='single')
        r+=1
    q.freeze_panes='B5';q.auto_filter.ref=f'A4:H{r-1}'
    pr=wb.create_sheet('Prices');title(pr,'Public prices found','Single-piece web prices seen on 27 December 2026, without tax or freight. Everything else needs a quote.')
    head(pr,4,['Part','Qty','Price each','Currency','Extended','Source','Standard lead time','Note'],[40,8,12,10,12,60,18,60])
    for i,x in enumerate([('SiC module CAB450M12XM3',6,739.97,'GBP',V['wolf']['url'],'20 weeks','Industrial grade'),('Contactor GX16CEC',2,370.65,'USD',V['gig']['url'],'16 weeks','Coil 24 V'),('Ignition exciter CH92133',2,3945,'USD',V['cha']['url'],'','Helicopter engine part, Rolls-Royce M250'),('Radiator fan VA89-BBL305',2,150,'GBP',V['spal']['url'],'','Automotive part, 305 mm'),('Igniter plug, type not selected',2,None,'USD','https://www.aircraftspruce.com/pages/ap/jet/championIgnseries21.php','','Champion igniters list from USD 489 to 7,008 each')]):
        r=5+i
        for c,z in enumerate([x[0],x[1],x[2],x[3],f'=IF(C{r}="","",B{r}*C{r})',x[4],x[5],x[6]],1): put(pr,r,c,z,'#,##0.00' if c in(3,5) else None,color='0000FF' if c in(2,3) else '000000')
    li=wb.create_sheet('Pipes and looms');title(li,'Pipes and looms, as drawn','Lengths are routed lengths without cutting allowance. Tube mass is length times section, without fittings.')
    head(li,4,['Line','System','Outside, mm','Wall, mm','Material','Length, mm','Density, kg/m3','Tube mass, kg','Fireproof'],[36,14,11,10,20,11,12,12,10])
    for i,l in enumerate(D['lines']):
        r=5+i
        for c,z in enumerate([l['tag'].replace('_',' '),l['system'],l['od'],l['wall'] or None,l['material'],l['length_mm'],(2700 if '6061' in l['material'] else 7900) if l['wall'] else None,f'=IF(D{r}="","",PI()*(C{r}-D{r})*D{r}*F{r}*G{r}/1000000000)','Yes' if l['fireproof'] else 'No'],1): put(li,r,c,z,'0.000' if c==8 else None,color='0000FF' if c in(3,4,6,7) else '000000')
    r=5+len(D['lines']);put(li,r,1,'Total',bold=True);put(li,r,6,f'=SUM(F5:F{r-1})','#,##0',bold=True);put(li,r,8,f'=SUM(H5:H{r-1})','0.00',bold=True);li.freeze_panes='B5'
    o=wb.create_sheet('Open points');title(o,'Open points found while making the BOM','Settle the High ones before asking for binding quotes.')
    head(o,4,['No.','Subject','Priority','Finding','Proposed action','Area'],[6,28,10,80,70,18])
    for i,x in enumerate(sorted(OP,key=lambda z:int(z[0]))):
        for c,z in enumerate(x,1): put(o,5+i,c,int(z) if c==1 else z)
    for ws in wb:
        ws.sheet_view.showGridLines=False;ws.page_setup.orientation='landscape';ws.page_setup.paperSize=8;ws.page_setup.fitToWidth=1;ws.page_setup.fitToHeight=0;ws.sheet_properties.pageSetUpPr.fitToPage=True;ws.print_title_rows='4:4'
    out=sys.argv[1] if len(sys.argv)>1 else 'TG200-BOM-R4.2.xlsx';wb.save(out);json.dump(dict(B=B,V=V,OP=OP),open('bom.json','w'),indent=1)
    dry=sum(x['tot'] or 0 for x in B if x['dry']);print(len(B),'lines dry',round(dry,2))
    for k in A: print(k,A[k],sum(x['a']==k for x in B),round(sum(x['tot'] or 0 for x in B if x['a']==k),2))
    print({k for k in V if not any(k in x['ven'] for x in B)})
    for x in B:
        if x['tot'] is not None and x['tot']<=0: print('ZERO',x['name'],x['tot'])
    for x in B:
        if x['a']=='1500':print(x['name'],x['q'],x['mat'],round(x['tot'] or 0,3))
