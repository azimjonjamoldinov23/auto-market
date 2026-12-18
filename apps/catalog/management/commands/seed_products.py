"""
Idempotent Django management command to populate AUTO MARKET with 108 realistic
Uzbek demo automotive products across 12 categories, unique WebP studio images,
brands, car models, delivery regions, banners, FAQs, coupons, and demo reviews.

Safe to re-run: NEVER duplicates products and NEVER deletes admin-added records.
"""
import sys
from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.utils.text import slugify

from apps.catalog.models import Brand, CarModel, Category, Product
from apps.core.models import Banner, ContactInfo, FAQ, SiteSettings
from apps.coupons.models import Coupon
from apps.orders.models import DeliveryRegion
from apps.reviews.models import Review

# Add scripts dir to path for media generator
SCRIPTS_DIR = Path(settings.BASE_DIR) / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))


CATEGORIES_DATA = [
    ("Rul va boshqaruv", "rul-va-boshqaruv", "Sport va OEM rullar, multi-rul tugmalari, rul g'iloflari va boshqaruv elementlari.", 1),
    ("Avto-akustika va kalonkalar", "avto-akustika", "Avtomobil kalonkalari, sabvuferlar, usilitellar, tweeter va magnitolalar.", 2),
    ("Dvigatel", "dvigatel", "Dvigatel qismlari, kamarlar, nasoslar, svechalar va turbina elementlari.", 3),
    ("Tormoz tizimi", "tormoz-tizimi", "Tormoz disklari, kolodkalar, supportlar va tormoz suyuqliklari.", 4),
    ("Moy va filtrlar", "moy-va-filtrlar", "Sintetik motor moylari, moy, havo, salon va yoqilg'i filtrlari.", 5),
    ("Akkumulyatorlar", "akkumulyatorlar", "AGM, EFB va kalsiyli yuqori quvvatli avtomobil akkumulyatorlari.", 6),
    ("Shinalar", "shinalar", "Yozgi, qishki va barcha mavsumlarga mos yengil hamda SUV shinalari.", 7),
    ("Disklar", "disklar", "Yengil qotishmali quyma va zarb qilingan (forged) avtomobil disklari.", 8),
    ("Podveska va amortizatorlar", "podveska", "Amortizatorlar, prujinalar, richaglar, sharovoy va podshipniklar.", 9),
    ("Chiqarish tizimi", "chiqarish-tizimi", "Glushitellar, sport nasadkalar, kollektor va katalizatorlar.", 10),
    ("Kuzov", "kuzov", "Bamperlar, yon oynalar, kapot, qanot va radiator panjaralari.", 11),
    ("Faralar", "faralar", "LED, Bi-LED, ksenon va kunduzgi yurish chiroqlari hamda lampalar.", 12),
    ("Salon aksessuarlari", "salon-aksessuarlari", "Premium poliklar, chexollar, rul g'iloflari va organizerlar.", 13),
    ("Elektronika", "elektronika", "Videoregistratorlar, Android monitorlar, parktronik va sensorlar.", 14),
    ("Avtomobil parvarishi", "avtomobil-parvarishi", "Keramik qoplamalar, shampunlar, polirovkalar va mikrofibra to'plamlari.", 15),
    ("Asbob-uskunalar", "asbob-uskunalar", "Professional klyuchlar, domkratlar, kompressorlar va diagnostika asboblari.", 16),
]

BRANDS_DATA = [
    ("Bosch", "Germaniya"),
    ("Brembo", "Italiya"),
    ("Castrol", "Buyuk Britaniya"),
    ("Mobil 1", "AQSh"),
    ("Shell", "Niderlandiya"),
    ("Liqui Moly", "Germaniya"),
    ("Mahle", "Germaniya"),
    ("Mann-Filter", "Germaniya"),
    ("NGK", "Yaponiya"),
    ("Denso", "Yaponiya"),
    ("Varta", "Germaniya"),
    ("Michelin", "Fransiya"),
    ("Continental", "Germaniya"),
    ("Osram", "Germaniya"),
    ("Philips", "Niderlandiya"),
    ("KYB", "Yaponiya"),
    ("Pioneer", "Yaponiya"),
    ("Meguiar's", "AQSh"),
    ("Yato", "Polsha"),
    ("Mutlu", "Turkiya"),
    ("JBL", "AQSh"),
    ("Alpine", "Yaponiya"),
    ("Momo", "Italiya"),
    ("Sparco", "Italiya"),
    ("Bilstein", "Germaniya"),
    ("Sachs", "Germaniya"),
    ("Akrapovič", "Sloveniya"),
]

CAR_MODELS_DATA = [
    ("Chevrolet", "Cobalt", "2013-2026"),
    ("Chevrolet", "Gentra", "2013-2025"),
    ("Chevrolet", "Nexia 3", "2016-2025"),
    ("Chevrolet", "Spark", "2010-2022"),
    ("Chevrolet", "Lacetti", "2008-2015"),
    ("Chevrolet", "Malibu 2", "2017-2026"),
    ("Chevrolet", "Tracker 2", "2020-2026"),
    ("Chevrolet", "Onix", "2022-2026"),
    ("Chevrolet", "Equinox", "2018-2026"),
    ("Kia", "K5", "2020-2026"),
    ("Kia", "Sportage", "2019-2026"),
    ("Hyundai", "Sonata", "2019-2026"),
    ("Hyundai", "Tucson", "2019-2026"),
    ("Toyota", "Camry", "2018-2026"),
    ("Toyota", "Corolla", "2019-2026"),
    ("BYD", "Song Plus", "2022-2026"),
    ("Chery", "Tiggo 7 Pro", "2021-2026"),
    ("Jetour", "X70", "2021-2026"),
]

# 9 distinct realistic products per category = 108 total products!
PRODUCTS_CATALOG = {
    "rul-va-boshqaruv": [
        ("AM-STR-001", "Momo Sport D-Shaped charm rul (350 mm, qizil chok)", "Momo", 1450000, 1290000, 18, ["Cobalt", "Gentra", "Lacetti", "Nexia 3"], {"Diametr": "350 mm", "Material": "Tabiiy charm", "Shakl": "D-Shaped sport"}),
        ("AM-STR-002", "Carbon Fiber LED multi-rul (Malibu / Camaro uslubi)", "Momo", 3650000, 3290000, 9, ["Malibu 2", "Equinox", "Tracker 2", "Onix"], {"Material": "Haqiqiy karbon + charm", "LED indikator": "Mavjud", "Tugmalar": "Multi-boshqaruv"}),
        ("AM-STR-003", "OEM Multi-Rul kruiz-kontrol tugmalar bloki", "Bosch", 590000, 520000, 27, ["Cobalt", "Gentra", "Nexia 3", "Onix"], {"Funksiyalar": "Kruiz + Audio + Qo'ng'iroq", "Ulanish": "Plug & Play", "Kafolat": "12 oy"}),
        ("AM-STR-004", "Sparco Alcantara & charm tikiladigan rul g'ilofi", "Sparco", 220000, 185000, 62, ["Cobalt", "Gentra", "Camry", "Kia K5"], {"Diametr": "37-38 sm", "Material": "Alcantara / Eko-charm", "To'plam": "Ip + igna bilan"}),
        ("AM-STR-005", "Sparco R383 Racing sport ruli (330 mm)", "Sparco", 1890000, 1690000, 12, ["Lacetti", "Gentra", "Nexia 3"], {"Diametr": "330 mm", "Chuqurlik": "39 mm", "Material": "Zamsh"}),
        ("AM-STR-006", "Rul reyka va gidrousilitel ta'mirlash komplekti", "Bosch", 480000, None, 21, ["Cobalt", "Gentra", "Lacetti", "Spark"], {"Turi": "OEM salnik va vtulka", "Kafolat": "6 oy"}),
        ("AM-STR-007", "Alyuminiy paddle-shift rul lepeslari (juft)", "Sparco", 340000, 289000, 34, ["Malibu 2", "Kia K5", "Hyundai Sonata", "Camry"], {"Material": "CNC alyuminiy", "Rang": "Anodlangan qora/ko'k"}),
        ("AM-STR-008", "Rul shleyfi (Clock Spring Airbag lenta)", "Denso", 310000, 269000, 29, ["Cobalt", "Gentra", "Nexia 3", "Malibu 2"], {"Turi": "OEM shleyf", "Kafolat": "12 oy"}),
    ],
    "avto-akustika": [
        ("AM-AUD-001", "JBL Stage 1210 12\" kuchli avtomobil sabvuferi (1000W)", "JBL", 1290000, 1150000, 22, ["Cobalt", "Gentra", "Malibu 2", "Lacetti"], {"Diametr": "30 sm (12\")", "Maks. quvvat": "1000W", "Qarshilik": "4 Ohm"}),
        ("AM-AUD-002", "Pioneer TS-A1670F eshik kalonkalari (juft, 320W)", "Pioneer", 540000, 485000, 45, ["Cobalt", "Gentra", "Nexia 3", "Lacetti"], {"O'lcham": "16 sm (6.5\")", "Maks. quvvat": "320W", "Yo'lak": "3-polosali"}),
        ("AM-AUD-003", "Alpine S-A32F 4-kanalli avtomobil usiliteli", "Alpine", 1980000, 1790000, 14, ["Malibu 2", "Kia K5", "Hyundai Sonata", "Gentra"], {"Kanallar": "4 kanal", "Quvvat": "4x80W RMS", "Himoya": "Qizish va qisqa tutashuv"}),
        ("AM-AUD-004", "JBL Club 750T ipak gumbazli tweeter (pishalka, juft)", "JBL", 420000, 369000, 36, ["Cobalt", "Gentra", "Onix", "Tracker 2"], {"Turi": "Komponent tweeter", "Quvvat": "135W", "To'plam": "2 dona + krossover"}),
        ("AM-AUD-005", "Pioneer MVH-S320BT Bluetooth avto-magnitola", "Pioneer", 980000, 890000, 28, ["Cobalt", "Gentra", "Nexia 3", "Spark"], {"Aloqa": "Bluetooth / USB / AUX", "Quvvat": "4x50W MOSFET", "RCA": "2 juft"}),
        ("AM-AUD-006", "Alpine SBG-1244BP yopiq qutili aktiv sabvufer", "Alpine", 2350000, 2090000, 11, ["Malibu 2", "Equinox", "BYD Song Plus", "Camry"], {"Diametr": "12\"", "Korpus": "Band-Pass LED", "Quvvat": "800W Peak"}),
        ("AM-AUD-007", "JBL Stage3 9637 oval orqa kalonkalar (6x9\", 375W)", "JBL", 690000, 615000, 33, ["Nexia 3", "Lacetti", "Gentra", "Spark"], {"O'lcham": "6x9 dyuym", "Maks. quvvat": "375W", "Soni": "2 dona"}),
        ("AM-AUD-008", "Pioneer TS-G1020S old panel kalonkalari (10 sm)", "Pioneer", 320000, 279000, 51, ["Spark", "Nexia 3", "Cobalt"], {"O'lcham": "10 sm (4\")", "Quvvat": "210W Peak", "Soni": "2 dona"}),
    ],
    "dvigatel": [
        ("AM-ENG-001", "NGK Iridium IX yoqish svechasi (4 dona to'plam)", "NGK", 265000, 229000, 48, ["Cobalt", "Gentra", "Nexia 3", "Lacetti"], {"Material": "Iridiy elektrodlari", "To'plam": "4 dona", "Kafolat": "6 oy"}),
        ("AM-ENG-002", "Bosch GRM tishli kamar to'plami (roliklar bilan)", "Bosch", 640000, 585000, 24, ["Gentra", "Lacetti", "Nexia 3"], {"Tarkibi": "Kamar + 2 rolik", "Resurs": "80 000 km", "Ishlab chiqarilgan": "Germaniya"}),
        ("AM-ENG-003", "Denso Original yoqilg'i forsunkasi", "Denso", 490000, None, 31, ["Toyota Camry", "Toyota Corolla"], {"Turi": "Benzin injektor", "Voltaj": "12V", "Kafolat": "1 yil"}),
        ("AM-ENG-004", "Mahle termostat korpusi bilan (92°C)", "Mahle", 345000, 299000, 19, ["Cobalt", "Onix", "Tracker 2"], {"Harorat": "92°C", "Material": "Alyuminiy / Termoplastik", "Kafolat": "12 oy"}),
        ("AM-ENG-005", "Bosch suv nasosi (pompa) metall qanotli", "Bosch", 480000, 425000, 22, ["Gentra", "Lacetti", "Cobalt"], {"Turi": "Mexanik pompa", "Prokladka": "To'plamda bor", "Kafolat": "1 yil"}),
        ("AM-ENG-006", "Denso zapalenie katushkasi (Ignition Coil)", "Denso", 390000, None, 36, ["Malibu 2", "Equinox", "Camry"], {"Qarshilik": "Standart OEM", "Soni": "1 dona", "Ishlab chiqarilgan": "Yaponiya"}),
        ("AM-ENG-007", "Mahle piston halqalari to'plami (STD)", "Mahle", 720000, 660000, 14, ["Cobalt", "Gentra", "Nexia 3"], {"O'lcham": "Standart (STD)", "To'plam": "4 silindr uchun", "Material": "Po'lat qotishma"}),
        ("AM-ENG-008", "Bosch generator tasmasi (6PK1555)", "Bosch", 185000, None, 55, ["Kia K5", "Hyundai Sonata", "Tucson"], {"Profil": "6PK", "Uzunligi": "1555 mm", "Material": "EPDM rezina"}),
        ("AM-ENG-009", "Mahle turbokompressor havo sovutish trubkasi", "Mahle", 890000, 795000, 9, ["Malibu 2", "Tracker 2", "Equinox"], {"Bosim": "2.8 bar gacha", "Material": "Armirlangan silikon", "Kafolat": "12 oy"}),
    ],
    "tormoz-tizimi": [
        ("AM-BRK-001", "Brembo teshilgan old tormoz disklari (juft)", "Brembo", 1180000, 1050000, 16, ["Malibu 2", "Camry", "Kia K5"], {"Turi": "Ventilyatsiyali, teshilgan", "Diametr": "320 mm", "To'plam": "2 dona"}),
        ("AM-BRK-002", "Brembo Premium old tormoz kolodkalari", "Brembo", 460000, 399000, 42, ["Cobalt", "Gentra", "Nexia 3", "Onix"], {"Tarkibi": "Keramik aralashma", "Shovqin darajasi": "Past", "Kafolat": "6 oy"}),
        ("AM-BRK-003", "Bosch QuietCast orqa tormoz kolodkalari", "Bosch", 315000, None, 37, ["Malibu 2", "Equinox", "Hyundai Sonata"], {"O'rnatish": "Orqa o'q", "Sensor": "Mavjud", "To'plam": "4 dona"}),
        ("AM-BRK-004", "Brembo DOT 4 LV tormoz suyuqligi (1 L)", "Brembo", 135000, 115000, 68, ["Cobalt", "Camry", "Kia K5", "BYD Song Plus"], {"Hajm": "1 litr", "Qaynash nuqtasi": "265°C", "Standart": "DOT 4 LV"}),
        ("AM-BRK-005", "Bosch old tormoz diski (standart OEM, juft)", "Bosch", 780000, 695000, 20, ["Cobalt", "Gentra", "Nexia 3"], {"Diametr": "256 mm", "Qoplama": "Korroziyaga qarshi", "To'plam": "2 dona"}),
        ("AM-BRK-006", "KYB tormoz shlangi to'plami (old)", "KYB", 240000, None, 29, ["Lacetti", "Gentra", "Spark"], {"Bosim": "Yuqori bosimli", "Uzunlik": "460 mm", "Soni": "2 dona"}),
        ("AM-BRK-007", "Brembo performance qizil support remkomplekti", "Brembo", 295000, 259000, 18, ["Malibu 2", "Kia K5", "Hyundai Sonata"], {"Turi": "Manjet va porshen", "Harorat": "Yuqori chidamli", "Kafolat": "6 oy"}),
        ("AM-BRK-008", "Bosch ABS tezlik datchigi (old chap/o'ng)", "Bosch", 365000, None, 25, ["Onix", "Tracker 2", "Equinox"], {"Tur": "Hall sensori", "Ulagich": "2 pin", "Kafolat": "1 yil"}),
        ("AM-BRK-009", "Brembo orqa tormoz barabanlari (juft)", "Brembo", 620000, 560000, 15, ["Spark", "Cobalt", "Nexia 3"], {"Turi": "Chuyan OEM", "To'plam": "2 dona", "Kafolat": "12 oy"}),
    ],
    "moy-va-filtrlar": [
        ("AM-OIL-001", "Castrol EDGE 5W-30 LL to'liq sintetik moy (4 L)", "Castrol", 590000, 535000, 74, ["Cobalt", "Malibu 2", "Kia K5", "Hyundai Sonata"], {"Qovushqoqlik": "5W-30", "Hajm": "4 litr", "Turi": "To'liq sintetik"}),
        ("AM-OIL-002", "Mobil 1 ESP 0W-20 sintetik motor moyi (4 L)", "Mobil 1", 675000, 619000, 44, ["Toyota Camry", "Toyota Corolla", "BYD Song Plus"], {"Qovushqoqlik": "0W-20", "Hajm": "4 litr", "Standart": "API SP / ILSAC GF-6A"}),
        ("AM-OIL-003", "Shell Helix Ultra 5W-40 motor moyi (4 L)", "Shell", 510000, 469000, 82, ["Gentra", "Lacetti", "Nexia 3", "Spark"], {"Qovushqoqlik": "5W-40", "Hajm": "4 litr", "Texnologiya": "PurePlus"}),
        ("AM-OIL-004", "Liqui Moly Molygen 5W-30 yashil motor moyi (4 L)", "Liqui Moly", 740000, 680000, 32, ["Tracker 2", "Onix", "Equinox", "Chery Tiggo 7 Pro"], {"Qovushqoqlik": "5W-30", "Hajm": "4 litr", "Ishlab chiqarilgan": "Germaniya"}),
        ("AM-OIL-005", "Mann-Filter W 712/95 original moy filtri", "Mann-Filter", 95000, 82000, 120, ["Cobalt", "Gentra", "Nexia 3", "Spark"], {"Turi": "Spin-on moy filtri", "Sinfi": "Premium OEM", "Ishlab chiqarilgan": "Germaniya"}),
        ("AM-OIL-006", "Mahle LX havo filtri (yuqori samarali)", "Mahle", 115000, None, 86, ["Malibu 2", "Equinox", "Tracker 2"], {"Material": "Sintetik qog'oz", "Filtrlash": "99.8%", "Almashtirish": "15 000 km"}),
        ("AM-OIL-007", "Mann-Filter FreciousPlus ko'mirli salon filtri", "Mann-Filter", 145000, 129000, 65, ["Kia K5", "Hyundai Sonata", "Tucson", "Sportage"], {"Turi": "Faollashtirilgan ko'mir", "Allergen himoya": "Bor", "Turi2": "Antibakterial"}),
        ("AM-OIL-008", "Bosch yoqilg'i filtri (benzin injektor)", "Bosch", 165000, None, 54, ["Gentra", "Lacetti", "Cobalt"], {"Turi": "Metall korpus", "Bosim": "6 bar gacha", "Kafolat": "6 oy"}),
        ("AM-OIL-009", "Liqui Moly ATF Top Tec 1800 avtomat karobka moyi (4 L)", "Liqui Moly", 620000, 575000, 27, ["Cobalt", "Gentra", "Malibu 2", "Onix"], {"Turi": "Dexron VI ATF", "Hajm": "4 litr", "Rang": "Qizil"}),
    ],
    "akkumulyatorlar": [
        ("AM-BAT-001", "Varta Silver Dynamic AGM 70Ah 760A", "Varta", 1980000, 1820000, 18, ["Malibu 2", "Kia K5", "Hyundai Sonata", "Camry"], {"Sig'im": "70 Ah", "Start toki": "760 A", "Texnologiya": "AGM Start-Stop"}),
        ("AM-BAT-002", "Varta Blue Dynamic 60Ah 540A", "Varta", 1190000, 1080000, 34, ["Cobalt", "Gentra", "Nexia 3", "Lacetti"], {"Sig'im": "60 Ah", "Start toki": "540 A", "Kafolat": "18 oy"}),
        ("AM-BAT-003", "Mutlu SFB Series 3 60Ah 540A", "Mutlu", 980000, 899000, 41, ["Cobalt", "Nexia 3", "Gentra"], {"Sig'im": "60 Ah", "Start toki": "540 A", "Davlat": "Turkiya"}),
        ("AM-BAT-004", "Bosch S5 A08 AGM 70Ah 760A", "Bosch", 2050000, None, 15, ["Equinox", "Kia Sportage", "Hyundai Tucson"], {"Sig'im": "70 Ah", "Start toki": "760 A", "Texnologiya": "AGM"}),
        ("AM-BAT-005", "Mutlu EFB 65Ah Start-Stop akkumulyator", "Mutlu", 1290000, 1185000, 22, ["Onix", "Tracker 2", "Chery Tiggo 7 Pro"], {"Sig'im": "65 Ah", "Start toki": "600 A", "Texnologiya": "EFB"}),
        ("AM-BAT-006", "Varta Black Dynamic 45Ah 400A", "Varta", 890000, None, 29, ["Spark", "Toyota Corolla"], {"Sig'im": "45 Ah", "Start toki": "400 A", "Qutb": "Teskari"}),
        ("AM-BAT-007", "Bosch S4 74Ah 680A yuqori quvvatli", "Bosch", 1420000, 1320000, 19, ["Jetour X70", "Toyota Camry", "Kia K5"], {"Sig'im": "74 Ah", "Start toki": "680 A", "Kafolat": "24 oy"}),
        ("AM-BAT-008", "Mutlu Heavy Duty 95Ah 800A SUV uchun", "Mutlu", 1680000, 1560000, 12, ["BYD Song Plus", "Equinox", "Sportage"], {"Sig'im": "95 Ah", "Start toki": "800 A", "Korpus": "Kuchaytirilgan"}),
        ("AM-BAT-009", "Bosch C7 aqlli akkumulyator zaryadlovchi qurilmasi", "Bosch", 940000, 845000, 14, ["Cobalt", "Malibu 2", "Camry", "BYD Song Plus"], {"Rejimlar": "12V / 24V (6 rejim)", "Tok": "7A gacha", "Himoya": "Qisqa tutashuvdan"}),
    ],
    "shinalar": [
        ("AM-TIR-001", "Michelin Primacy 4 205/55 R16 yozgi shina", "Michelin", 1280000, 1170000, 40, ["Cobalt", "Gentra", "Onix", "Corolla"], {"O'lcham": "205/55 R16", "Mavsum": "Yozgi", "Indeks": "91V"}),
        ("AM-TIR-002", "Continental UltraContact 195/65 R15", "Continental", 990000, 899000, 52, ["Cobalt", "Nexia 3", "Lacetti", "Gentra"], {"O'lcham": "195/65 R15", "Mavsum": "Yozgi", "Indeks": "91H"}),
        ("AM-TIR-003", "Michelin Pilot Sport 5 225/45 R18 sport shina", "Michelin", 1960000, 1820000, 24, ["Malibu 2", "Kia K5", "Hyundai Sonata"], {"O'lcham": "225/45 R18", "Mavsum": "Yozgi", "Indeks": "95Y XL"}),
        ("AM-TIR-004", "Continental WinterContact TS 870 205/55 R16 qishki", "Continental", 1390000, 1265000, 32, ["Onix", "Cobalt", "Gentra", "Corolla"], {"O'lcham": "205/55 R16", "Mavsum": "Qishki", "Indeks": "91T"}),
        ("AM-TIR-005", "Michelin CrossClimate 2 225/65 R17 barcha mavsum", "Michelin", 1740000, None, 20, ["Tracker 2", "Equinox", "Hyundai Tucson", "Sportage"], {"O'lcham": "225/65 R17", "Mavsum": "All-Season", "Indeks": "102H"}),
        ("AM-TIR-006", "Continental PremiumContact 7 235/50 R19 SUV", "Continental", 2290000, 2090000, 16, ["BYD Song Plus", "Chery Tiggo 7 Pro", "Jetour X70"], {"O'lcham": "235/50 R19", "Mavsum": "Yozgi", "Indeks": "99V"}),
        ("AM-TIR-007", "Michelin Energy Saver 185/65 R15", "Michelin", 870000, 795000, 44, ["Spark", "Nexia 3", "Cobalt"], {"O'lcham": "185/65 R15", "Tejamkorlik": "A sinf", "Shovqin": "68 dB"}),
        ("AM-TIR-008", "Continental VikingContact 7 215/55 R17 qishki", "Continental", 1620000, 1495000, 18, ["Toyota Camry", "Tracker 2", "Malibu 2"], {"O'lcham": "215/55 R17", "Mavsum": "Qishki (Friktsion)", "Indeks": "98T XL"}),
        ("AM-TIR-009", "Michelin Primacy SUV+ 235/60 R18", "Michelin", 1980000, None, 22, ["Equinox", "Sportage", "BYD Song Plus"], {"O'lcham": "235/60 R18", "Mavsum": "Yozgi", "Kafolat": "2 yil"}),
    ],
    "disklar": [
        ("AM-WHL-001", "Forged Midnight Gunmetal R18 5x114.3 yengil disk (1 dona)", "Brembo", 2150000, 1950000, 16, ["Kia K5", "Hyundai Sonata", "Toyota Camry"], {"Diametr": "R18", "Bolt orasi": "5x114.3", "Material": "Zarb qilingan alyuminiy"}),
        ("AM-WHL-002", "Yengil qotishmali quyma disk R16 4x100 Matte Black", "Continental", 980000, 890000, 28, ["Cobalt", "Nexia 3", "Spark"], {"Diametr": "R16", "Bolt orasi": "4x100", "Rang": "Matte Black"}),
        ("AM-WHL-003", "Multi-Spoke sport disk R17 5x114.3 Dark Graphite", "Brembo", 1420000, 1290000, 20, ["Gentra", "Onix", "Tracker 2", "Camry"], {"Diametr": "R17", "Kenglik": "7.5J", "ET": "40"}),
        ("AM-WHL-004", "SUV Turbine quyma disk R19 5x108 Anthracite", "Continental", 2380000, None, 12, ["BYD Song Plus", "Chery Tiggo 7 Pro", "Jetour X70"], {"Diametr": "R19", "Kenglik": "8.0J", "Rang": "Anthracite"}),
        ("AM-WHL-005", "OEM Style 10-Spoke disk R15 4x100 Silver-Dark", "Bosch", 760000, 695000, 32, ["Cobalt", "Nexia 3", "Spark"], {"Diametr": "R15", "Material": "Alyuminiy", "Og'irlik": "7.4 kg"}),
        ("AM-WHL-006", "Premium Y-Spoke Forged disk R18 5x115", "Brembo", 2290000, 2090000, 12, ["Malibu 2", "Equinox"], {"Diametr": "R18", "Bolt orasi": "5x115", "Vazn": "8.9 kg"}),
        ("AM-WHL-007", "Disk markaziy qopqoqlari to'plami (4 dona, 60mm)", "Yato", 110000, 89000, 85, ["Cobalt", "Gentra", "Malibu 2", "Kia K5"], {"Diametr": "60 mm", "To'plam": "4 dona", "Material": "ABS + xrom"}),
        ("AM-WHL-008", "Sekretka xavfsizlik gaykalari to'plami (M12x1.5)", "Yato", 245000, None, 40, ["Cobalt", "Malibu 2", "Camry", "Kia K5"], {"Rezba": "M12x1.5", "Soni": "4 gayka + 2 kalit", "Material": "Po'lat 10.9"}),
        ("AM-WHL-009", "Alyuminiy disk boltlar to'plami qora (20 dona)", "Yato", 320000, 279000, 36, ["Gentra", "Tracker 2", "Onix", "Hyundai Sonata"], {"Soni": "20 dona", "Qoplama": "Anodlangan qora", "Kafolat": "1 yil"}),
    ],
    "kuzov": [
        ("AM-BDY-001", "Old sport bamper yig'ilgan holda (gruntlangan)", "Bosch", 1650000, 1490000, 8, ["Cobalt", "Gentra", "Nexia 3"], {"Material": "ABS plastmassa", "Rang": "Bo'yashga tayyor", "Holat": "Yangi"}),
        ("AM-BDY-002", "Yon oyna elektr sozlamali va isitish bilan (chap)", "Denso", 495000, 449000, 14, ["Gentra", "Lacetti", "Cobalt"], {"Funksiyalar": "Isitish + bukilish", "Tomon": "Chap", "Kafolat": "6 oy"}),
        ("AM-BDY-003", "Qora glossy radiator panjarasi (Black Edition)", "Bosch", 540000, 479000, 19, ["Malibu 2", "Onix", "Tracker 2"], {"Rang": "Glossy Black", "O'rnatish": "Standart kronshteyn", "Material": "ABS"}),
        ("AM-BDY-004", "Old qanot (krilo) ruxlangan po'latdan (o'ng)", "Mahle", 680000, None, 11, ["Cobalt", "Nexia 3"], {"Material": "Ruxlangan po'lat", "Qalinlik": "0.8 mm", "Tomon": "O'ng"}),
        ("AM-BDY-005", "Kapot amortizatorlari (gazli tayanch, juft)", "KYB", 295000, 255000, 33, ["Malibu 2", "Kia K5", "Hyundai Sonata", "Camry"], {"Turi": "Gazli", "To'plam": "2 dona", "O'rnatish": "Burg'ulashsiz"}),
        ("AM-BDY-006", "Kuzov eshik tutqichi xrom / qora to'plami (4 dona)", "Bosch", 275000, None, 27, ["Gentra", "Lacetti", "Cobalt"], {"To'plam": "4 dona", "Material": "ABS", "Rang": "Qora / Xrom"}),
        ("AM-BDY-007", "Bagaj spoyleri aerodynamic Matte Black", "Bosch", 430000, 379000, 16, ["Cobalt", "Malibu 2", "Kia K5"], {"Material": "Poliuretan", "O'rnatish": "3M lenta bilan", "Rang": "Matte Black"}),
        ("AM-BDY-008", "Ostki dvigatel himoya listi (po'lat 2 mm)", "Yato", 390000, 345000, 23, ["Cobalt", "Gentra", "Onix", "Tracker 2"], {"Material": "Po'lat 2 mm", "Qoplama": "Poroshokli bo'yoq", "Boltlar": "To'plamda bor"}),
        ("AM-BDY-009", "Old oyna tozalagich (dvorink) Bosch AeroTwin juft", "Bosch", 240000, 199000, 64, ["Cobalt", "Malibu 2", "Camry", "Kia K5", "BYD Song Plus"], {"Turi": "Karkassiz AeroTwin", "To'plam": "2 dona", "Mavsum": "Barcha mavsum"}),
    ],
    "faralar": [
        ("AM-LGT-001", "Bi-LED linzali old fara juft (Midnight DRL)", "Osram", 2850000, 2590000, 10, ["Cobalt", "Gentra", "Nexia 3"], {"Turi": "Bi-LED Matrix", "Harorat": "5500K", "To'plam": "2 dona"}),
        ("AM-LGT-002", "Osram Night Breaker Laser H7 galogen lampa (juft)", "Osram", 345000, 299000, 58, ["Cobalt", "Gentra", "Lacetti", "Kia K5"], {"Tsokol": "H7", "Yorqinlik": "+150%", "Quvvat": "55W"}),
        ("AM-LGT-003", "Philips Ultinon Pro9000 LED lampa H4 (juft)", "Philips", 690000, 625000, 26, ["Cobalt", "Nexia 3", "Spark"], {"Tsokol": "H4", "Harorat": "5800K", "Sovutish": "Ventilyatorli"}),
        ("AM-LGT-004", "Orqa dinamik LED stop chiroqlar to'plami (Smoked)", "Osram", 1780000, 1590000, 9, ["Gentra", "Lacetti", "Malibu 2"], {"Turi": "Dinamik LED", "Rang": "Qoraytirilgan oyna", "To'plam": "Chap + O'ng"}),
        ("AM-LGT-005", "Tumanga qarshi LED fara (PTF) sarg'ish/oq rejimli", "Philips", 420000, 369000, 34, ["Cobalt", "Onix", "Tracker 2", "Camry"], {"Rejim": "3000K / 6000K", "Himoya": "IP67 suv o'tkazmas", "To'plam": "2 dona"}),
        ("AM-LGT-006", "Osram D3S Xenarc Original ksenon lampa", "Osram", 590000, None, 21, ["Malibu 2", "Equinox", "Hyundai Sonata"], {"Tsokol": "D3S", "Harorat": "4300K", "Ishlab chiqarilgan": "Germaniya"}),
        ("AM-LGT-007", "Philips W5W Ultinon LED gabarit lampalar (juft)", "Philips", 115000, 95000, 92, ["Cobalt", "Gentra", "Kia K5", "Camry"], {"Tsokol": "T10 / W5W", "Harorat": "6000K", "Soni": "2 dona"}),
        ("AM-LGT-008", "Salon yoritish LED to'plami (12 dona, Canbus)", "Osram", 195000, None, 47, ["Malibu 2", "Onix", "Tracker 2", "Chery Tiggo 7 Pro"], {"Canbus": "Xatosiz", "Soni": "12 dona", "Rang": "Sof oq 6000K"}),
        ("AM-LGT-009", "Avtomatik kunduzgi yurish chiroqlari (DRL tasma)", "Philips", 265000, 229000, 38, ["Spark", "Nexia 3", "Lacetti", "Jetour X70"], {"Uzunlik": "60 sm", "Funksiyasi": "DRL + dinamik povorotnik", "Voltaj": "12V"}),
    ],
    "salon-aksessuarlari": [
        ("AM-INT-001", "Premium 5D eko-charm poliklar (Diamond Stitch)", "Meguiar's", 890000, 790000, 26, ["Cobalt", "Gentra", "Malibu 2", "Kia K5"], {"Material": "5 qatlam eko-charm", "Rang": "Qora + ko'k chok", "Suv o'tkazmas": "Ha"}),
        ("AM-INT-002", "Perfokorlangan charm rul g'ilofi (universal 38 sm)", "Meguiar's", 165000, 139000, 62, ["Cobalt", "Gentra", "Nexia 3", "Camry", "Corolla"], {"Diametr": "37-38 sm", "Material": "Tabiiy/eko charm", "Tikuv": "Sport qora/ko'k"}),
        ("AM-INT-003", "Alcantara & eko-charm o'rindiq chexollari (to'liq)", "Meguiar's", 1590000, 1390000, 14, ["Cobalt", "Gentra", "Onix", "Tracker 2"], {"To'plam": "Old + orqa to'liq", "Airbag mosligi": "Bor", "Rang": "Qora grafit"}),
        ("AM-INT-004", "Magnit telefon tutqich (MagSafe / Ventilyatsiya)", "Pioneer", 125000, 99000, 88, ["Cobalt", "Malibu 2", "BYD Song Plus", "Kia K5"], {"Mahkamlash": "Kuchli magnit N52", "Aylanish": "360°", "Rang": "Anodlangan qora"}),
        ("AM-INT-005", "Bagaj uchun buklanadigan premium organizer (60L)", "Yato", 240000, 199000, 41, ["Tracker 2", "Equinox", "BYD Song Plus", "Chery Tiggo 7 Pro"], {"Hajm": "60 litr", "Material": "Oxford 1680D", "Bo'limlar": "3 ta asosiy"}),
        ("AM-INT-006", "Xotira effektli bo'yin yostiqchasi (juft)", "Meguiar's", 190000, None, 49, ["Malibu 2", "Camry", "Kia K5", "Hyundai Sonata"], {"Ichki to'ldirma": "Memory Foam", "To'plam": "2 dona", "Qoplama": "Alcantara"}),
        ("AM-INT-007", "EVA romb avtomobil gilamchalari (custom qirqim)", "Meguiar's", 380000, 329000, 54, ["Cobalt", "Gentra", "Nexia 3", "Spark"], {"Material": "EVA polimer", "Hidsiz": "Ha", "Chegara": "Kantli"}),
        ("AM-INT-008", "Salon uchun premium yog'ochli parfyum (Midnight Ocean)", "Meguiar's", 145000, 119000, 77, ["Cobalt", "Malibu 2", "Camry", "Kia K5"], {"Hid turi": "Sandal + Dengiz", "Davomiyligi": "60 kun", "Hajm": "100 ml"}),
        ("AM-INT-009", "Markaziy tirsak qo'ygich (podlokotnik) USB bilan", "Pioneer", 320000, 279000, 23, ["Cobalt", "Nexia 3", "Spark"], {"USB portlar": "3 old + 4 orqa", "Material": "Eko-charm", "O'rnatish": "Teshishsiz"}),
    ],
    "elektronika": [
        ("AM-ELC-001", "4K Dual GPS videoregistrator (old + orqa kamera)", "Pioneer", 1390000, 1190000, 22, ["Cobalt", "Malibu 2", "Kia K5", "BYD Song Plus"], {"Ruxsat": "4K Ultra HD + 1080P", "Wi-Fi": "Bor", "Tungi ko'rish": "Sony Starvis"}),
        ("AM-ELC-002", "Android 13 Multimedia Monitor 10\" (CarPlay / Android Auto)", "Pioneer", 2490000, 2250000, 15, ["Cobalt", "Gentra", "Nexia 3", "Lacetti"], {"Ekran": "10\" QLED IPS", "Xotira": "4 GB / 64 GB", "CarPlay": "Simsiz"}),
        ("AM-ELC-003", "Pioneer TS-A1670F eshik dinamiklari (juft, 320W)", "Pioneer", 540000, 485000, 31, ["Cobalt", "Gentra", "Lacetti", "Nexia 3"], {"O'lcham": "16 sm (6.5\")", "Maksimal quvvat": "320W", "Yo'laklar": "3-polosali"}),
        ("AM-ELC-004", "4-sensorli orqa parktronik tizimi LED displey bilan", "Bosch", 345000, 295000, 39, ["Cobalt", "Nexia 3", "Spark", "Lacetti"], {"Sensorlar": "4 dona suv o'tkazmas", "Masofa": "0.3 - 2.5 m", "Signal": "Ovozli + LED"}),
        ("AM-ELC-005", "Tez zaryadlovchi USB-C PD 65W avto-adapter", "Philips", 155000, 129000, 72, ["Malibu 2", "Camry", "Kia K5", "BYD Song Plus"], {"Quvvat": "65W PD + QC3.0", "Portlar": "2x USB-C + 1x USB-A", "Korpus": "Alyuminiy"}),
        ("AM-ELC-006", "AHD 1080P orqa ko'rinish kamerasi (tungi IR)", "Pioneer", 265000, None, 44, ["Cobalt", "Gentra", "Onix", "Tracker 2"], {"Ko'rish burchagi": "170°", "Himoya": "IP68", "Ruxsat": "1080P AHD"}),
        ("AM-ELC-007", "OBD2 Bluetooth 5.0 diagnostika skaneri", "Bosch", 195000, 165000, 56, ["Cobalt", "Gentra", "Malibu 2", "Kia K5", "Camry"], {"Aloqa": "Bluetooth 5.0", "Moslik": "Android / iOS", "Protokol": "Barcha OBD2"}),
        ("AM-ELC-008", "Pioneer TS-WX130DA ixcham o'rindiq osti sabvuferi", "Pioneer", 1680000, 1520000, 11, ["Malibu 2", "Gentra", "Onix", "Hyundai Sonata"], {"Quvvat": "160W", "O'lcham": "20x13 sm", "Pult": "To'plamda bor"}),
        ("AM-ELC-009", "TPMS shinalar bosimini nazorat qilish tizimi (quyosh batareyali)", "Bosch", 430000, 389000, 27, ["Tracker 2", "Equinox", "Chery Tiggo 7 Pro", "Jetour X70"], {"Datchiklar": "4 tashqi", "Quvvat": "Solar + USB", "Aniqlik": "±0.1 bar"}),
    ],
    "avtomobil-parvarishi": [
        ("AM-CAR-001", "Meguiar's Hybrid Ceramic Wax keramik qoplama (768 ml)", "Meguiar's", 315000, 279000, 46, ["Cobalt", "Malibu 2", "BYD Song Plus", "Kia K5"], {"Hajm": "768 ml", "Himoya": "Gidrofob SiO2", "Davomiyligi": "6 oy"}),
        ("AM-CAR-002", "Liqui Moly aktiv avtoshampun konsentrat (1 L)", "Liqui Moly", 145000, 125000, 63, ["Cobalt", "Gentra", "Camry", "Tracker 2"], {"Hajm": "1 litr", "pH": "Neytral (7.0)", "Ko'pik": "Qalin aktiv"}),
        ("AM-CAR-003", "Meguiar's Ultimate Black plastik tiklovchi (355 ml)", "Meguiar's", 225000, None, 38, ["Equinox", "Tracker 2", "Chery Tiggo 7 Pro", "Jetour X70"], {"Hajm": "355 ml", "UV himoya": "Bor", "Yuzalar": "Tashqi plastik"}),
        ("AM-CAR-004", "Professional mikrofibra sochiqlar to'plami (5 dona, 500 GSM)", "Meguiar's", 160000, 135000, 74, ["Cobalt", "Malibu 2", "Camry", "Kia K5"], {"Zichlik": "500 GSM", "Soni": "5 dona", "O'lcham": "40x40 sm"}),
        ("AM-CAR-005", "Liqui Moly charm salon tozalagich va konditsioner (250 ml)", "Liqui Moly", 185000, 159000, 42, ["Malibu 2", "Camry", "Kia K5", "Hyundai Sonata"], {"Hajm": "250 ml", "Effekt": "Matte + yumshatuvchi", "Hid": "Yengil"}),
        ("AM-CAR-006", "Shina qoraytirgich va himoya geli (500 ml)", "Meguiar's", 175000, None, 51, ["Cobalt", "Gentra", "Malibu 2", "BYD Song Plus"], {"Hajm": "500 ml", "Effekt": "Nam qora ko'rinish", "Suvga chidamli": "Ha"}),
        ("AM-CAR-007", "Antidojd — oyna uchun gidrofob qoplama (150 ml)", "Liqui Moly", 130000, 109000, 66, ["Cobalt", "Onix", "Tracker 2", "Corolla"], {"Hajm": "150 ml", "Tezlik effekti": "60 km/soat dan", "Davomiyligi": "3 oy"}),
        ("AM-CAR-008", "Disk tozalagich Iron Remover (750 ml)", "Meguiar's", 245000, 215000, 34, ["Malibu 2", "Kia K5", "Hyundai Sonata", "Camry"], {"Hajm": "750 ml", "Formula": "pH-balanced", "Xususiyat": "Metall changni eritadi"}),
        ("AM-CAR-009", "Oyna tozalagich va tumanlashga qarshi sprey (500 ml)", "Liqui Moly", 110000, None, 80, ["Cobalt", "Gentra", "Nexia 3", "Spark"], {"Hajm": "500 ml", "Izlarsiz": "Ha", "Mavsum": "Yil bo'yi"}),
    ],
    "podveska": [
        ("AM-SUS-001", "KYB Excel-G gazli old amortizator (juft)", "KYB", 980000, 890000, 26, ["Cobalt", "Gentra", "Nexia 3", "Lacetti"], {"Turi": "Ikki quvurli gazli", "To'plam": "Chap + O'ng", "Kafolat": "1 yil"}),
        ("AM-SUS-002", "Bilstein B6 Sport kuchaytirilgan amortizator", "Bilstein", 1850000, 1690000, 12, ["Malibu 2", "Kia K5", "Hyundai Sonata", "Camry"], {"Turi": "Monotube gazli", "Ishlab chiqarilgan": "Germaniya", "Kafolat": "2 yil"}),
        ("AM-SUS-003", "Sachs old stupitsa podshipnigi (ABS magnit bilan)", "Sachs", 345000, 299000, 38, ["Cobalt", "Onix", "Tracker 2", "Gentra"], {"Turi": "Ikki qatorli shariqli", "ABS halqa": "Bor", "Kafolat": "12 oy"}),
        ("AM-SUS-004", "KYB K-Flex orqa prujinalar (juft)", "KYB", 680000, 610000, 20, ["Cobalt", "Gentra", "Nexia 3"], {"Material": "Termo-ishlov berilgan po'lat", "To'plam": "2 dona"}),
        ("AM-SUS-005", "Sachs old pastki richag sharovoy bilan", "Sachs", 590000, 525000, 24, ["Malibu 2", "Equinox", "Camry"], {"Tarkibi": "Richag + saylentblok + sharovoy", "Kafolat": "1 yil"}),
        ("AM-SUS-006", "Bilstein B12 sport koylovar prujina to'plami", "Bilstein", 2950000, 2690000, 7, ["Kia K5", "Hyundai Sonata", "Malibu 2"], {"Pasayish": "-30 mm", "To'plam": "4 dona"}),
        ("AM-SUS-007", "KYB stabilizator stoykasi (juft)", "KYB", 220000, 189000, 56, ["Cobalt", "Gentra", "Onix", "Tracker 2"], {"O'rnatish": "Old o'q", "To'plam": "2 dona"}),
        ("AM-SUS-008", "Sachs oporniy podshipnik va yostiqcha", "Sachs", 265000, None, 41, ["Cobalt", "Nexia 3", "Spark", "Gentra"], {"Turi": "OEM standart", "Soni": "1 dona"}),
    ],
    "chiqarish-tizimi": [
        ("AM-EXH-001", "Akrapovič sport glushitel nasadkasi (Carbon, 2x90mm)", "Akrapovič", 890000, 780000, 19, ["Malibu 2", "Kia K5", "Hyundai Sonata", "Camry"], {"Material": "Karbon + zanglamas po'lat", "Kirish diametri": "63 mm"}),
        ("AM-EXH-002", "Universal zanglamas po'lat sport glushitel (Straight Flow)", "Akrapovič", 1180000, 1050000, 14, ["Cobalt", "Gentra", "Lacetti", "Nexia 3"], {"Material": "304 Stainless Steel", "Ovoz": "Chuqur bass sport"}),
        ("AM-EXH-003", "Gofrali chiqarish trubasi ulagichi (50x200 mm)", "Bosch", 195000, 165000, 48, ["Cobalt", "Gentra", "Nexia 3", "Spark"], {"O'lcham": "50x200 mm", "Material": "Ikki qavatli po'lat"}),
        ("AM-EXH-004", "Kislorod datchigi (Lyambda zond Euro-5)", "Denso", 480000, 425000, 29, ["Cobalt", "Gentra", "Onix", "Camry"], {"Turi": "Isitiladigan 4-simli", "Kafolat": "12 oy"}),
        ("AM-EXH-005", "Katalizator o'rniga plamegasitel (rezonator)", "Bosch", 430000, None, 22, ["Cobalt", "Gentra", "Lacetti", "Nexia 3"], {"Material": "Alyuminizatsiyalangan po'lat", "Harorat": "Yuqori chidamli"}),
        ("AM-EXH-006", "Xrom ikki tarmoqli glushitel uchi (Dual Tip)", "Akrapovič", 390000, 339000, 31, ["Cobalt", "Tracker 2", "Onix", "Equinox"], {"Rang": "Qora xrom / Gloss", "O'rnatish": "Xomut bilan"}),
    ],
    "asbob-uskunalar": [
        ("AM-TLS-001", "Yato YT-38841 professional asboblar to'plami (216 dona)", "Yato", 2450000, 2190000, 12, ["Cobalt", "Gentra", "Malibu 2", "Camry"], {"Donalar soni": "216 ta", "Material": "CrV po'lat", "Keys": "Zarbaga chidamli"}),
        ("AM-TLS-002", "Yato YT-0760 dinamometrik klyuch (1/2\", 42-210 Nm)", "Yato", 780000, 695000, 18, ["Cobalt", "Malibu 2", "Tracker 2", "Kia K5"], {"Diapazon": "42-210 Nm", "Kvadrat": "1/2\"", "Aniqlik": "±4%"}),
        ("AM-TLS-003", "Gidravlik podkatnoy domkrat 3 tonna (Low Profile)", "Yato", 1390000, 1250000, 15, ["Malibu 2", "Equinox", "BYD Song Plus", "Camry"], {"Yuk ko'tarish": "3 tonna", "Balandlik": "75 - 510 mm", "Vazn": "28 kg"}),
        ("AM-TLS-004", "Raqamli portativ havo kompressori 12V (avto-stop)", "Bosch", 490000, 429000, 34, ["Cobalt", "Gentra", "Nexia 3", "Tracker 2"], {"Maks. bosim": "10.3 bar (150 PSI)", "Quvvat": "12V prikurivatel", "Fonar": "LED"}),
        ("AM-TLS-005", "Yato YT-12681 golovkalar to'plami (94 dona, CrV)", "Yato", 1180000, 1050000, 20, ["Cobalt", "Gentra", "Lacetti", "Onix"], {"Donalar soni": "94 ta", "Kvadrat": "1/4\" va 1/2\"", "Material": "CrV 50BV30"}),
        ("AM-TLS-006", "Avtomobil tortish trosi 5 tonna (ilgaklari bilan, 5 m)", "Yato", 145000, 119000, 58, ["Cobalt", "Tracker 2", "Equinox", "Jetour X70"], {"Uzunlik": "5 metr", "Yuklama": "5 tonna", "Material": "Polipropilen"}),
        ("AM-TLS-007", "Prikurivatel / akkumulyator start kabellari 600A (3 m)", "Bosch", 240000, 199000, 42, ["Cobalt", "Malibu 2", "Camry", "Hyundai Sonata"], {"Tok kuchi": "600 A", "Uzunlik": "3 metr", "Kesim": "Mis qoplamali"}),
        ("AM-TLS-008", "Yato YT-73090 elektron shtangensirkul (150 mm)", "Yato", 320000, None, 25, ["Cobalt", "Gentra", "Malibu 2", "Kia K5"], {"Diapazon": "0-150 mm", "Aniqlik": "0.02 mm", "Material": "Zanglamas po'lat"}),
        ("AM-TLS-009", "Jump Starter 16000 mAh portativ ishga tushirgich", "Bosch", 980000, 865000, 19, ["Cobalt", "Malibu 2", "Camry", "BYD Song Plus"], {"Sig'im": "16000 mAh", "Peak tok": "1000 A", "Powerbank": "USB-C PD"}),
    ],
}

REGIONS_DATA = [
    ("Toshkent shahri", 25000, "Bugun / Ertaga (2-6 soat)", 1),
    ("Toshkent viloyati", 35000, "1 ish kuni", 2),
    ("Samarqand viloyati", 45000, "1-2 ish kuni", 3),
    ("Buxoro viloyati", 50000, "2 ish kuni", 4),
    ("Farg'ona viloyati", 45000, "1-2 ish kuni", 5),
    ("Andijon viloyati", 45000, "1-2 ish kuni", 6),
    ("Namangan viloyati", 45000, "1-2 ish kuni", 7),
    ("Qashqadaryo viloyati", 50000, "2 ish kuni", 8),
    ("Surxondaryo viloyati", 55000, "2-3 ish kuni", 9),
    ("Xorazm viloyati", 55000, "2-3 ish kuni", 10),
    ("Navoiy viloyati", 50000, "2 ish kuni", 11),
    ("Jizzax viloyati", 40000, "1-2 ish kuni", 12),
    ("Sirdaryo viloyati", 35000, "1 ish kuni", 13),
    ("Qoraqalpog'iston Resp.", 60000, "3 ish kuni", 14),
]

FAQS_DATA = [
    ("Buyurtma qancha vaqtda yetkazib beriladi?", "Toshkent shahri bo'ylab buyurtmalar 2-6 soat ichida yoki ertasi kuni yetkaziladi. Viloyatlarga esa 1-3 ish kuni ichida kuryerlik xizmati orqali jo'natiladi."),
    ("Mahsulotlar original ekanligiga kafolat bormi?", "Ha, AUTO MARKET katalogidagi barcha mahsulotlar rasmiy yetkazib beruvchilardan olinadi va har bir ehtiyot qismga ishlab chiqaruvchi hamda do'kon kafolati beriladi."),
    ("Avtomobilimga mos keladigan qismni qanday topaman?", "Qidiruv satriga avtomobil modelini (masalan, Cobalt, Malibu 2, Kia K5) yoki SKU artikulini yozing. Katalogda esa kategoriya, brend va narx bo'yicha qulay filtrlardan foydalanishingiz mumkin."),
    ("Qanday to'lov usullari mavjud?", "Hozirda naqd pul va buyurtma yetkazilganda to'lash (karta yoki naqd) usullari mavjud. Tez kunda Payme va Click onlayn to'lovlari ham ishga tushiriladi."),
    ("Mahsulotni qaytarish yoki almashtirish mumkinmi?", "Ha, mahsulot o'rnatilmagan va qadoqlanishi buzilmagan holatda 14 kun ichida almashtirish yoki qaytarish mumkin."),
    ("Kupon kodidan qanday foydalaniladi?", "Savatcha sahifasidagi «Kupon kodi» maydoniga kodni (masalan, AUTO10) kiriting va «Qo'llash» tugmasini bosing. Chegirma avtomatik hisoblanadi."),
    ("Bepul yetkazib berish qancha summadan boshlanadi?", "1 000 000 so'm va undan yuqori barcha buyurtmalar uchun yetkazib berish bepul amalga oshiriladi."),
    ("Ulgurji xaridorlar va avtoservislar uchun chegirmalar bormi?", "Ha, avtoservislar va doimiy hamkorlar uchun maxsus shartlar mavjud. «Aloqa» sahifasi orqali murojaat qoldiring."),
]

DEMO_REVIEWS = [
    ("Javohir T.", 5, "Mahsulot sifati juda zo'r, Cobalt uchun oldim — 100% mos tushdi. Toshkent bo'yicha 4 soatda yetkazib berishdi."),
    ("Dilshod M.", 5, "Narxlari bozordan ancha qulay va saytdan tanlash juda oson. Qadoqlanishi ham toza va ishonchli."),
    ("Sardor A.", 5, "Brembo kolodkalarni o'rnatdim — shovqin umuman yo'q, tormozlanishi a'lo. Tavsiya qilaman."),
    ("Otabek K.", 4, "Yetkazish biroz kechikdi, lekin operator oldindan ogohlantirdi. Sifatiga gap yo'q, hammasi original."),
    ("Bekzod R.", 5, "Sayt dizayni juda qulay, SKU bo'yicha darrov kerakli filtrni topdim. Doimiy mijozingizman."),
    ("Farrux N.", 5, "Avtoservisimiz uchun doimiy xarid qilamiz. Hujjatlar va kafolat tartibi juda aniq."),
]


class Command(BaseCommand):
    help = "Idempotent command to seed AUTO MARKET with 108 demo products and initial data."

    def add_arguments(self, parser):
        parser.add_argument(
            "--skip-images",
            action="store_true",
            help="Skip regenerating WebP media assets if they already exist.",
        )

    def handle(self, *args, **options):
        skip_images = options.get("skip_images", False)

        # 1. SiteSettings & ContactInfo (never overwrite admin edits)
        SiteSettings.objects.get_or_create(pk=1)
        ContactInfo.objects.get_or_create(pk=1)

        # 2. Fetch REAL photographs when requested (never draw fake shapes!)
        if not skip_images:
            try:
                import fetch_real_images
                products_by_cat = {
                    cat_slug: [(item[0], item[1]) for item in items]
                    for cat_slug, items in PRODUCTS_CATALOG.items()
                }
                fetch_real_images.build_all_real_media(products_by_cat)
            except Exception as exc:
                self.stdout.write(
                    self.style.WARNING(f"Rasmlarni yuklashda ogohlantirish: {exc}")
                )

        # 3. Banners (idempotent by title)
        Banner.objects.get_or_create(
            title="Avtomobilingiz uchun original ehtiyot qismlar",
            position=Banner.POS_HERO,
            defaults={
                "badge_text": "PREMIUM KATALOG • 2026",
                "subtitle": "Ishonchli jahon brendlari, tezkor yetkazib berish va kafolatli sifat — barchasi bitta platformada.",
                "image": "banners/hero-main.webp",
                "cta_text": "Xarid qilish",
                "cta_url": "/catalog/",
                "sort_order": 1,
                "is_active": True,
            },
        )
        Banner.objects.get_or_create(
            title="Tormoz tizimiga -15% chegirma",
            position=Banner.POS_PROMO,
            defaults={
                "badge_text": "AKSIYA",
                "subtitle": "Brembo va Bosch tormoz disklari hamda kolodkalari — xavfsizlikni tejamkor yangilang.",
                "image": "banners/promo-brakes.webp",
                "cta_text": "Tormoz qismlari",
                "cta_url": "/category/tormoz-tizimi/",
                "sort_order": 1,
                "is_active": True,
            },
        )
        Banner.objects.get_or_create(
            title="Premium quyma va forged disklar",
            position=Banner.POS_PROMO,
            defaults={
                "badge_text": "YANGI KOLLEKSIYA",
                "subtitle": "R15 dan R19 gacha zamonaviy Midnight uslubidagi yengil qotishmali disklar.",
                "image": "banners/promo-wheels.webp",
                "cta_text": "Disklarni ko'rish",
                "cta_url": "/category/disklar/",
                "sort_order": 2,
                "is_active": True,
            },
        )

        # 4. Categories
        categories_map = {}
        for name, slug, desc, order in CATEGORIES_DATA:
            cat, _ = Category.objects.get_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "description": desc,
                    "image": f"categories/{slug}.webp",
                    "sort_order": order,
                    "is_active": True,
                    "is_featured": True,
                    "is_demo": True,
                },
            )
            if not cat.image:
                cat.image = f"categories/{slug}.webp"
                cat.save(update_fields=["image"])
            categories_map[slug] = cat

        # 5. Brands
        brands_map = {}
        for b_name, country in BRANDS_DATA:
            b, _ = Brand.objects.get_or_create(
                slug=slugify(b_name),
                defaults={
                    "name": b_name,
                    "country": country,
                    "logo_text": b_name.upper(),
                    "is_featured": True,
                    "is_active": True,
                    "is_demo": True,
                },
            )
            brands_map[b_name] = b

        # 6. Car Models
        models_map = {}
        for make, model_name, years in CAR_MODELS_DATA:
            cm, _ = CarModel.objects.get_or_create(
                make=make,
                model_name=model_name,
                defaults={"year_range": years},
            )
            models_map[model_name] = cm
            models_map[f"{make} {model_name}"] = cm

        # 7. Products (108 demo products — strictly keyed by SKU)
        created_products = 0
        existing_products = 0
        global_idx = 0

        for cat_slug, items in PRODUCTS_CATALOG.items():
            category = categories_map[cat_slug]
            for local_idx, (sku, name, brand_name, price, disc_price, stock, compat_list, specs) in enumerate(items):
                global_idx += 1
                brand = brands_map[brand_name]
                existing = Product.objects.filter(sku=sku).first()
                if existing:
                    existing_products += 1
                    continue

                # Point to real downloaded WebP image (never draw fake vector shapes!)
                img_path = f"products/{sku.lower().replace('/', '-')}.webp"

                compat_text = ", ".join(compat_list)
                short_desc = f"{brand_name} original {category.name.lower()} mahsuloti. Mos modellar: {compat_text}."
                full_desc = (
                    f"{name} — {brand_name} brendining yuqori sifatli mahsuloti. "
                    f"Avtomobilning uzoq muddat va ishonchli ishlashi uchun ishlab chiqilgan. "
                    f"Har bir buyurtma jo'natilishdan oldin mutaxassislar tomonidan tekshiriladi va kafolat bilan yetkaziladi.\n\n"
                    f"Mos avtomobillar: {compat_text}.\n"
                    f"Artikul (SKU): {sku}."
                )

                is_featured = local_idx in (0, 1)
                is_new = local_idx in (2, 7, 8)
                is_bestseller = local_idx in (0, 3, 4)
                rating_val = Decimal(["4.9", "4.8", "4.7", "5.0", "4.6"][global_idx % 5])
                sold_val = 45 + ((global_idx * 17) % 210)

                product = Product.objects.create(
                    sku=sku,
                    name=name,
                    slug=slugify(f"{name}-{sku}")[:220],
                    category=category,
                    brand=brand,
                    compatibility_text=compat_text,
                    short_description=short_desc[:320],
                    description=full_desc,
                    specifications=specs,
                    price=Decimal(price),
                    discount_price=Decimal(disc_price) if disc_price else None,
                    stock=stock,
                    status=Product.STATUS_ACTIVE if stock > 0 else Product.STATUS_OUT,
                    image=img_path,
                    rating=rating_val,
                    reviews_count=0,
                    sold_count=sold_val,
                    is_active=True,
                    is_featured=is_featured,
                    is_new=is_new,
                    is_bestseller=is_bestseller,
                    is_demo=True,
                )

                matched_models = []
                for c_name in compat_list:
                    cm = models_map.get(c_name)
                    if cm:
                        matched_models.append(cm)
                if matched_models:
                    product.compatible_models.set(matched_models)

                created_products += 1

        # 8. Delivery Regions
        for r_name, fee, days, order in REGIONS_DATA:
            DeliveryRegion.objects.get_or_create(
                name=r_name,
                defaults={
                    "delivery_fee": Decimal(fee),
                    "estimated_days": days,
                    "sort_order": order,
                    "is_active": True,
                },
            )

        # 9. FAQs
        for idx, (q, a) in enumerate(FAQS_DATA, start=1):
            FAQ.objects.get_or_create(
                question=q,
                defaults={"answer": a, "sort_order": idx, "is_active": True},
            )

        # 10. Coupons
        Coupon.objects.get_or_create(
            code="AUTO10",
            defaults={
                "description": "Birinchi va umumiy xaridlar uchun 10% chegirma",
                "discount_type": Coupon.TYPE_PERCENT,
                "value": Decimal("10"),
                "min_order_amount": Decimal("300000"),
                "max_discount_amount": Decimal("250000"),
                "valid_until": timezone.now() + timezone.timedelta(days=365),
                "is_active": True,
            },
        )
        Coupon.objects.get_or_create(
            code="WELCOME50K",
            defaults={
                "description": "500 000 so'mdan yuqori xaridga 50 000 so'm chegirma",
                "discount_type": Coupon.TYPE_FIXED,
                "value": Decimal("50000"),
                "min_order_amount": Decimal("500000"),
                "valid_until": timezone.now() + timezone.timedelta(days=365),
                "is_active": True,
            },
        )

        # 11. Sample demo reviews (only if none exist yet for demo flag)
        if not Review.objects.filter(is_demo=True).exists():
            sample_products = list(Product.objects.filter(is_featured=True)[:6])
            for idx, (author, rating, comment) in enumerate(DEMO_REVIEWS):
                if idx < len(sample_products):
                    Review.objects.create(
                        product=sample_products[idx],
                        author_name=author,
                        rating=rating,
                        comment=comment,
                        is_approved=True,
                        is_verified=True,
                        is_demo=True,
                    )

        total_products = Product.objects.count()
        self.stdout.write(
            self.style.SUCCESS(
                f"Tayyor! Yangi mahsulotlar: {created_products}, mavjud (o'zgartirilmagan): {existing_products}, "
                f"jami bazada: {total_products} ta mahsulot."
            )
        )
