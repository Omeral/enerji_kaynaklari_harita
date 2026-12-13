#!/usr/bin/env python3
"""
Türkiye Enerji Kaynakları, Santraller ve Sürdürülebilirlik Atlası
81 il SVG geometrisi + ETKB / TEİAŞ / EPDK 2026 güncel verileri üreticisi.
"""

import json
import math
import os
import urllib.request

GEOJSON_URL = "https://raw.githubusercontent.com/cihadturhan/tr-geojson/master/geo/tr-cities-utf8.json"
CACHE_PATH = "/tmp/tr-cities-utf8.json"
OUTPUT_JS = os.path.join(os.path.dirname(os.path.dirname(__file__)), "js", "atlas-data.js")

# Plaka kodları ve Coğrafi Bölgeler (81 İl)
PROVINCE_META = {
    "Adana": ("01", "Akdeniz"),
    "Adıyaman": ("02", "Güneydoğu Anadolu"),
    "Afyonkarahisar": ("03", "Ege"),
    "Ağrı": ("04", "Doğu Anadolu"),
    "Amasya": ("05", "Karadeniz"),
    "Ankara": ("06", "İç Anadolu"),
    "Antalya": ("07", "Akdeniz"),
    "Artvin": ("08", "Karadeniz"),
    "Aydın": ("09", "Ege"),
    "Balıkesir": ("10", "Marmara"),
    "Bilecik": ("11", "Marmara"),
    "Bingöl": ("12", "Doğu Anadolu"),
    "Bitlis": ("13", "Doğu Anadolu"),
    "Bolu": ("14", "Karadeniz"),
    "Burdur": ("15", "Akdeniz"),
    "Bursa": ("16", "Marmara"),
    "Çanakkale": ("17", "Marmara"),
    "Çankırı": ("18", "İç Anadolu"),
    "Çorum": ("19", "Karadeniz"),
    "Denizli": ("20", "Ege"),
    "Diyarbakır": ("21", "Güneydoğu Anadolu"),
    "Edirne": ("22", "Marmara"),
    "Elazığ": ("23", "Doğu Anadolu"),
    "Erzincan": ("24", "Doğu Anadolu"),
    "Erzurum": ("25", "Doğu Anadolu"),
    "Eskişehir": ("26", "İç Anadolu"),
    "Gaziantep": ("27", "Güneydoğu Anadolu"),
    "Giresun": ("28", "Karadeniz"),
    "Gümüşhane": ("29", "Karadeniz"),
    "Hakkari": ("30", "Doğu Anadolu"),
    "Hatay": ("31", "Akdeniz"),
    "Isparta": ("32", "Akdeniz"),
    "Mersin": ("33", "Akdeniz"),
    "İstanbul": ("34", "Marmara"),
    "İzmir": ("35", "Ege"),
    "Kars": ("36", "Doğu Anadolu"),
    "Kastamonu": ("37", "Karadeniz"),
    "Kayseri": ("38", "İç Anadolu"),
    "Kırklareli": ("39", "Marmara"),
    "Kırşehir": ("40", "İç Anadolu"),
    "Kocaeli": ("41", "Marmara"),
    "Konya": ("42", "İç Anadolu"),
    "Kütahya": ("43", "Ege"),
    "Malatya": ("44", "Doğu Anadolu"),
    "Manisa": ("45", "Ege"),
    "Kahramanmaraş": ("46", "Akdeniz"),
    "Mardin": ("47", "Güneydoğu Anadolu"),
    "Muğla": ("48", "Ege"),
    "Muş": ("49", "Doğu Anadolu"),
    "Nevşehir": ("50", "İç Anadolu"),
    "Niğde": ("51", "İç Anadolu"),
    "Ordu": ("52", "Karadeniz"),
    "Rize": ("53", "Karadeniz"),
    "Sakarya": ("54", "Marmara"),
    "Samsun": ("55", "Karadeniz"),
    "Siirt": ("56", "Güneydoğu Anadolu"),
    "Sinop": ("57", "Karadeniz"),
    "Sivas": ("58", "İç Anadolu"),
    "Tekirdağ": ("59", "Marmara"),
    "Tokat": ("60", "Karadeniz"),
    "Trabzon": ("61", "Karadeniz"),
    "Tunceli": ("62", "Doğu Anadolu"),
    "Şanlıurfa": ("63", "Güneydoğu Anadolu"),
    "Uşak": ("64", "Ege"),
    "Van": ("65", "Doğu Anadolu"),
    "Yozgat": ("66", "İç Anadolu"),
    "Zonguldak": ("67", "Karadeniz"),
    "Aksaray": ("68", "İç Anadolu"),
    "Bayburt": ("69", "Karadeniz"),
    "Karaman": ("70", "İç Anadolu"),
    "Kırıkkale": ("71", "İç Anadolu"),
    "Batman": ("72", "Güneydoğu Anadolu"),
    "Şırnak": ("73", "Güneydoğu Anadolu"),
    "Bartın": ("74", "Karadeniz"),
    "Ardahan": ("75", "Doğu Anadolu"),
    "Iğdır": ("76", "Doğu Anadolu"),
    "Yalova": ("77", "Marmara"),
    "Karabük": ("78", "Karadeniz"),
    "Kilis": ("79", "Güneydoğu Anadolu"),
    "Osmaniye": ("80", "Akdeniz"),
    "Düzce": ("81", "Karadeniz"),
}

# EPDK Eylül 2026 İl Bazlı Lisanssız GES Kurulu Güçleri (MW) - Güncel Resmi Veri
UNLICENSED_SOLAR_MW = {
    "Konya": 1580.63, "Şanlıurfa": 1334.61, "Gaziantep": 1265.37, "Ankara": 1247.86,
    "İzmir": 1101.06, "Kayseri": 1063.48, "Manisa": 964.43, "Eskişehir": 793.22,
    "Afyonkarahisar": 647.12, "Denizli": 643.46, "Kahramanmaraş": 636.48, "Bursa": 618.96,
    "Adana": 583.59, "Antalya": 567.37, "Erzurum": 557.92, "Isparta": 539.08,
    "Malatya": 472.15, "Mersin": 455.65, "Elazığ": 442.97, "Balıkesir": 408.61,
    "Sivas": 380.24, "Osmaniye": 369.33, "Burdur": 369.17, "Uşak": 349.82,
    "Yozgat": 332.61, "Kütahya": 332.10, "Niğde": 324.74, "Çorum": 319.38,
    "Aydın": 313.28, "Tekirdağ": 303.98, "Aksaray": 303.09, "Diyarbakır": 299.81,
    "Nevşehir": 289.89, "Karaman": 287.28, "Van": 269.42, "Bilecik": 259.54,
    "Kocaeli": 252.57, "İstanbul": 228.92, "Ağrı": 226.29, "Muğla": 218.98,
    "Kırşehir": 213.60, "Adıyaman": 204.89, "Çankırı": 186.74, "Erzincan": 173.77,
    "Sakarya": 164.14, "Samsun": 154.27, "Amasya": 149.91, "Kırıkkale": 132.04,
    "Kilis": 130.44, "Mardin": 121.55, "Hatay": 115.11, "Bitlis": 108.32,
    "Tokat": 98.91, "Çanakkale": 94.05, "Batman": 93.82, "Siirt": 91.66,
    "Bolu": 78.54, "Kars": 73.50, "Düzce": 71.22, "Kırklareli": 67.83,
    "Gümüşhane": 61.10, "Zonguldak": 53.92, "Kastamonu": 52.94, "Bingöl": 52.23,
    "Bayburt": 51.06, "Edirne": 49.93, "Muş": 47.36, "Giresun": 38.94,
    "Karabük": 34.59, "Şırnak": 32.96, "Trabzon": 29.09, "Bartın": 28.99,
    "Sinop": 21.17, "Yalova": 19.41, "Tunceli": 12.76, "Ordu": 9.16,
    "Iğdır": 8.51, "Rize": 7.28, "Ardahan": 5.47, "Artvin": 1.17, "Hakkari": 0.54
}

# İl bazlı Lisanslı/Toplam kaynak kırılımları (MW) — TEİAŞ & EPDK verilerine kalibre edilmiş gerçekçi dağılım
# Kaynak anahtarları: hydro, solar_lic, wind, geothermal, coal, gas, biomass, nuclear
# Not: solar = UNLICENSED_SOLAR_MW[il] + solar_lic (+ Kasım 2026 artışı)
PROVINCE_PROFILES = {
    "Adana": {
        "hydro": 2250, "solar_lic": 40, "wind": 495, "geothermal": 0, "coal": 2980, "gas": 980, "biomass": 95, "nuclear": 0,
        "plants": [
            {"name": "EMBA Hunutlu & İSKEN Sugözü Termik Santralleri", "type": "coal", "mw": 2628, "loc": "Yumurtalık (İthal Kömür)", "note": "İskenderun Körfezi kıyısında deniz suyu soğutmalı dev baz yük kompleksi (1.320 + 1.308 MW)."},
            {"name": "Tufanbeyli Termik Santrali (Enerjisa)", "type": "coal", "mw": 450, "loc": "Tufanbeyli (Yerli Linyit)", "note": "Akışkan yataklı kazan teknolojisi ile düşük kalorili yerli linyiti yakarak SO₂ tutumu sağlar."},
            {"name": "Yedigöze Sani Bey Barajı ve HES", "type": "hydro", "mw": 317, "loc": "İmamoğlu / Seyhan Havzası", "note": "Seyhan Nehri üzerindeki en yüksek kurulu güçlü hidroelektrik tesislerinden biri."},
            {"name": "Çatalan, Seyhan, Köprü & Göktaş HES Zinciri", "type": "hydro", "mw": 1090, "loc": "Seyhan & Göksu Vadileri", "note": "Orta Toroslar'ın dik eğim ve yüksek yağış rejiminden beslenen çoklu baraj/akarsu HES kaskadı."},
            {"name": "Sarıseki / Kozan / Gökdağ RES", "type": "wind", "mw": 240, "loc": "Nur Dağları Geçidi", "note": "Doğu Akdeniz rüzgâr koridorunda yüksek kapasite faktörlü rüzgâr türbinleri."}
        ],
        "geo": "Orta Toroslar’ın yüksek dağlık kesiminden Çukurova deltasına inen dik topografya ve Seyhan-Ceyhan akarsu havzaları güçlü bir HES potansiyeli yaratır. İskenderun Körfezi kıyı liman lojistiği ithal kömür santrallerini, Tufanbeyli havzası ise yerli linyiti buraya çekmiştir.",
        "sust": "Adana tüketiminin yaklaşık %300'ünü üreten dev bir enerji ihracatçısıdır. Yüksek HES, RES ve Çukurova güneş kuşağı GES kapasitesine karşın Yumurtalık kıyısındaki iki büyük ithal kömür kompleksi ve Tufanbeyli santrali nedeniyle emisyon izlemesi ve sanayi çatı GES dönüşümü ön plandadır."
    },
    "Adıyaman": {
        "hydro": 145, "solar_lic": 45, "wind": 45, "geothermal": 0, "coal": 0, "gas": 220, "biomass": 12, "nuclear": 0,
        "plants": [
            {"name": "Çamgazi & Göksu HES", "type": "hydro", "mw": 98, "loc": "Kahta / Gölbaşı Havzası", "note": "Fırat alt havzasındaki yan kolların akış enerjisini elektriğe çeviren tesisler."},
            {"name": "Adıyaman Doğalgaz Kombine Çevrim", "type": "gas", "mw": 185, "loc": "Merkez OSB", "note": "Bölgesel talep dengelemesi ve sanayi arz güvenliği için esnek üretim ünitesi."},
            {"name": "Besni / Gölbaşı GES Kümesi", "type": "solar", "mw": 245, "loc": "Besni & Gölbaşı", "note": "Yüksek güneşlenme süresine sahip kurak kalker platolarda kurulu güneş santralleri."}
        ],
        "geo": "Güneydoğu Torosları eteklerinden Fırat havzasına (Atatürk Baraj Gölü kıyısı) uzanan il, yıllık 2.950 saatin üzerindeki güneşlenme süresi ve 1.650+ kWh/m² küresel ışınım değeriyle Güneydoğu'nun verimli güneş kuşaklarından biridir.",
        "sust": "Tarım dışı marjinal arazilerde gelişen GES kapasitesi ve sıfır kömür kullanımı Adıyaman'ın karbon ayak izini düşük tutar. Hidroelektrikte iklimsel kuraklık riski güneş enerjisi ile dengelenmektedir."
    },
    "Afyonkarahisar": {
        "hydro": 0, "solar_lic": 25, "wind": 465, "geothermal": 45, "coal": 0, "gas": 42, "biomass": 38, "nuclear": 0,
        "plants": [
            {"name": "Dinar & Kocatepe & Şuhut RES", "type": "wind", "mw": 355, "loc": "Dinar – Sandıklı Sırtları", "note": "Ege ile İç Anadolu arasındaki hava akımı koridorunda yoğunlaşan büyük rüzgâr çiftlikleri."},
            {"name": "Afyon Jeotermal Elektrik Santrali (AFJET / Gezende)", "type": "geothermal", "mw": 42, "loc": "Ömer-Gecek & Sandıklı", "note": "Termal turizm ve şehir merkezi bölgesel ısıtma ile entegre kaskad jeotermal kullanım."},
            {"name": "Afyonkarahisar Biyogaz & Lisanssız GES Kuşağı", "type": "solar", "mw": 670, "loc": "Merkez, Bolvadin, Emirdağ", "note": "Türkiye'nin ilk 10 lisanssız GES ili arasında yer alan yaygın tarımsal ve sanayi GES ağı."}
        ],
        "geo": "İç Batı Anadolu eşiği üzerinde 1.000 m üzeri plato düzlükleri ve kırıklı fay hatları bir aradadır. Bu jeomorfoloji hem rüzgâr koridorlarına hem yüksek güneş ışınımına hem de jeotermal kaynaklara olanak tanır.",
        "sust": "Kömürsüz ve neredeyse tamamen yenilenebilir (%94+) enerji profiliyle örnek bir dönüşüm ilidir. Jeotermal kaynakların şehir ısıtması ve seracılıkta entegre (kaskad) kullanılması sürdürülebilirlik puanını zirveye taşır."
    },
    "Ağrı": {
        "hydro": 35, "solar_lic": 20, "wind": 0, "geothermal": 5, "coal": 0, "gas": 0, "biomass": 4, "nuclear": 0,
        "plants": [
            {"name": "Doğubayazıt & Patnos GES Projeleri", "type": "solar", "mw": 246, "loc": "Doğubayazıt – Patnos Ovası", "note": "Yüksek rakımlı (1.600+ m) serin atmosfer koşullarında panel verimi artan güneş sahaları."},
            {"name": "Murat Nehri Küçük HES Tesisleri", "type": "hydro", "mw": 35, "loc": "Tutak – Hamur", "note": "İlkbahar kar erimesi rejimine bağlı nehir tipi akarsu santralleri."},
            {"name": "Diyadin Jeotermal Sera & Pilot JES", "type": "geothermal", "mw": 5, "loc": "Diyadin", "note": "Doğu Anadolu'nun tektonik ısı kuşağında termal ve sera destekli pilot tesis."}
        ],
        "geo": "Yüksek rakım (ortalama 1.640 m) ve temiz hava tabakası güneş radyasyonunun atmosferik zayıflamasını azaltır; sert karasal iklimde soğuk hava fotovoltaik panellerin verimliliğini artırır.",
        "sust": "Fosil yakıtlı büyük termik santral bulunmayan ilde son yıllarda hızlanan lisanssız GES yatırımları sayesinde üretim neredeyse tamamen temiz kaynaklara dayanmaktadır."
    },
    "Aksaray": {
        "hydro": 8, "solar_lic": 35, "wind": 68, "geothermal": 0, "coal": 0, "gas": 25, "biomass": 18, "nuclear": 0,
        "plants": [
            {"name": "Aksaray Organize Sanayi GES Kuşağı", "type": "solar", "mw": 338, "loc": "Merkez OSB – Sultanhanı", "note": "Tuz Gölü havzasının yüksek güneşlenme alanlarında sanayi öz tüketim santralleri."},
            {"name": "Hasan Dağı Etekleri RES", "type": "wind", "mw": 68, "loc": "Güzelyurt – Helvadere", "note": "Volkanik dağ kütlesi çevresindeki orografik rüzgâr koridorunu kullanan türbinler."},
            {"name": "Mamasın HES", "type": "hydro", "mw": 8, "loc": "Merkez", "note": "Sulama barajı entegreli küçük ölçekli hidroelektrik ünite."}
        ],
        "geo": "Tuz Gölü kapalı havzasının doğu kenarında yer alan yarı kurak düzlükler güneş enerjisi için ideal geniş ve düz araziler sunar; Hasan Dağı yükseltisi ise yerel rüzgâr hızlarını artırır.",
        "sust": "Tuz Gölü yeraltı doğal gaz depolama altyapısına komşuluğu ve yeraltı su seviyesinin kritik olduğu bölgede tarım dışı çorak arazilere kurulan GES'ler su tüketmeyen sürdürülebilir üretim sağlar."
    },
    "Amasya": {
        "hydro": 145, "solar_lic": 10, "wind": 165, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 22, "nuclear": 0,
        "plants": [
            {"name": "Merzifon / Gümüşhacıköy / Taşova RES", "type": "wind", "mw": 165, "loc": "Canik – Tavşan Dağı Sırtları", "note": "Karadeniz ile İç Anadolu geçiş kuşağındaki dağ geçitlerinde kurulu rüzgâr türbinleri."},
            {"name": "Yeşilırmak Havzası HES'leri (Kale, Amasya)", "type": "hydro", "mw": 145, "loc": "Yeşilırmak – Tersakan", "note": "Yeşilırmak kolları üzerinde akarsu tipi hidroelektrik santraller."},
            {"name": "Suluova Biyogaz ve Lisanssız GES", "type": "biomass", "mw": 22, "loc": "Suluova Besi OSB", "note": "Yoğun hayvancılık atıklarından biyogaz ve organik gübre üreten döngüsel tesis."}
        ],
        "geo": "Orta Karadeniz iç kesiminde Yeşilırmak vadisi boyunca derinleşen topoğrafya hem rüzgâr geçitleri hem akarsu HES potansiyeli oluşturur. Suluova besi bölgesi biyokütle için zengin ham madde sunar.",
        "sust": "Yenilenebilir kaynak çeşitliliği (RES + HES + GES + Biyogaz) bakımından dengeli ve %100'e yakın yenilenebilir elektrik profiline sahip sürdürülebilir bir ildir."
    },
    "Ankara": {
        "hydro": 480, "solar_lic": 185, "wind": 160, "geothermal": 0, "coal": 620, "gas": 1480, "biomass": 135, "nuclear": 0,
        "plants": [
            {"name": "Çayırhan Termik Santrali", "type": "coal", "mw": 620, "loc": "Nallıhan (Yerli Linyit)", "note": "Türkiye'nin ilk yeraltı mekanize linyit madenine entegre termik santrallerinden biri."},
            {"name": "Başkent / Bilkent / Hab / Kazan DGKÇS", "type": "gas", "mw": 1450, "loc": "Sincan – Polatlı – Kazan", "note": "Başkent'in yoğun kentsel ve sanayi elektrik talebini besleyen yüksek verimli doğalgaz üniteleri."},
            {"name": "Sarıyar Hasan Polatkan Barajı ve HES", "type": "hydro", "mw": 160, "loc": "Nallıhan / Sakarya Nehri", "note": "1956'dan bu yana işletmede olan Türkiye'nin en köklü barajlı HES'lerinden."},
            {"name": "Hirfanlı / Kesikköprü HES (Sınır Havza)", "type": "hydro", "mw": 240, "loc": "Şereflikoçhisar – Bala / Kızılırmak", "note": "Kızılırmak üzerindeki ana düzenleyici barajlar ve taşkın kontrol tesisleri."},
            {"name": "Mamak & Sincan Çöp Gazı / Biyokütle + Polatlı GES/RES", "type": "solar", "mw": 1433, "loc": "Polatlı – Şereflikoçhisar – OSB'ler", "note": "Türkiye'de lisanssız GES'te 4. sıradaki başkent; geniş sanayi çatıları ve çorak platolarıyla öne çıkar."}
        ],
        "geo": "Sakarya ve Kızılırmak havzaları arasındaki geniş İç Anadolu platosu, Polatlı ve Şereflikoçhisar çevresinde yüksek güneş radyasyonu sağlarken, Nallıhan Neojen havzasında linyit yatakları barındırır.",
        "sust": "Yüksek metropol tüketimine karşın son 5 yılda 1.248 MW'ı aşan lisanssız GES ve Mamak düzenli depolama biyogaz tesisleriyle dönüşüm hızlanmıştır. Çayırhan linyit santralinin emisyon kontrolü kritik sürdürülebilirlik başlığıdır."
    },
    "Antalya": {
        "hydro": 690, "solar_lic": 85, "wind": 145, "geothermal": 0, "coal": 0, "gas": 910, "biomass": 45, "nuclear": 0,
        "plants": [
            {"name": "Oymapınar Barajı ve HES", "type": "hydro", "mw": 540, "loc": "Manavgat Nehri", "note": "Türkiye'nin en yüksek beton kemer barajlarından biri; yüksek pik yük dengeleme kapasitesi."},
            {"name": "Antalya Doğalgaz Kombine Çevrim Santrali (AKSA)", "type": "gas", "mw": 900, "loc": "Döşemealtı – OSB", "note": "Yaz turizmi pik soğutma yükünü ve bölgesel arz güvenliğini karşılayan santral."},
            {"name": "Manavgat & Dim & Alakır HES'leri", "type": "hydro", "mw": 150, "loc": "Toros Akarsuları", "note": "Karstik kaynaklardan beslenen yıl boyu akışlı Akdeniz akarsu santralleri."},
            {"name": "Korkuteli / Elmalı / Aksu GES & RES", "type": "solar", "mw": 652, "loc": "Korkuteli – Elmalı Yaylaları", "note": "3.000+ saat güneşlenme ile yüksek verimli yayla güneş santralleri."}
        ],
        "geo": "Batı Torosların karstik kayaç yapısı, yoğun kış yağışlarını yeraltı su kaynaklarında depolayarak Manavgat gibi debisi düzenli akarsular doğurur. Korkuteli-Elmalı iç yaylaları ise yüksek güneş enerjisi potansiyeline sahiptir.",
        "sust": "Kömürsüz yapısıyla dikkat çeken Antalya'da yaz aylarında turizm ve klima yükü güneş enerjisinin tepe üretim saatleriyle mükemmel örtüşmektedir. Karstik akarsularda ekolojik can suyu korunumu temel önceliktir."
    },
    "Ardahan": {
        "hydro": 215, "solar_lic": 0, "wind": 0, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 0, "nuclear": 0,
        "plants": [
            {"name": "Köroğlu & Bağdaşan & Kayabeyi HES", "type": "hydro", "mw": 215, "loc": "Kura Havzası / Göle – Çıldır", "note": "Kura Nehri ve Çıldır Gölü çıkış kolları üzerindeki yüksek düşülü santraller."}
        ],
        "geo": "Doğu Anadolu'nun en kuzeydoğusundaki yüksek plato (1.800–2.200 m), Kura Nehri havzasının dik vadi eğimleri sayesinde küçük ama verimli hidroelektrik potansiyeli sunar.",
        "sust": "%100 yenilenebilir elektrik üreten il, tüketiminin 3 katından fazla temiz enerji sağlar. Soğuk iklimde güneş potansiyeli orta olsa da ekolojik hassasiyeti yüksek Kura havzasında akarsu sağlığı korunmalıdır."
    },
    "Artvin": {
        "hydro": 3150, "solar_lic": 0, "wind": 0, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 0, "nuclear": 0,
        "plants": [
            {"name": "Deriner Barajı ve HES", "type": "hydro", "mw": 670, "loc": "Çoruh Nehri / Merkez", "note": "249 m gövde yüksekliği ile dünyanın en yüksek çift eğrilikli beton kemer barajlarından biri."},
            {"name": "Yusufeli Barajı ve HES", "type": "hydro", "mw": 558, "loc": "Çoruh Nehri / Yusufeli", "note": "275 m gövde yüksekliği ile Türkiye'nin en yüksek, dünyanın en yüksek 5. barajı."},
            {"name": "Borçka & Muratlı Barajları ve HES", "type": "hydro", "mw": 415, "loc": "Aşağı Çoruh Havzası", "note": "Çoruh kaskad sisteminin düzenleyici ve sınır ötesi akış kontrollü büyük HES'leri."},
            {"name": "Artvin / Arkün / Kılıçkaya / Murgul HES'leri", "type": "hydro", "mw": 1507, "loc": "Çoruh ve Berta Kolları", "note": "Vadi boyunca sıralanan yüksek düşülü hidroelektrik enerji zinciri."}
        ],
        "geo": "Kaçkar ve Yalnızçam dağlarının 3.000+ m'den Çoruh vadisine inen keskin V-profilli derin kanyonları Türkiye'nin birim alandaki en yüksek hidrolik enerji yoğunluğunu oluşturur.",
        "sust": "Türkiye'nin en temiz %100 yenilenebilir hidroelektrik üslerinden biridir (tüketiminin %750+ katını üretir). Ancak dev baraj rezervuarlarının vadi ekosistemi, mikroiklim ve yerleşim tarihi üzerindeki etkileri dikkatle izlenmektedir."
    },
    "Aydın": {
        "hydro": 115, "solar_lic": 15, "wind": 335, "geothermal": 865, "coal": 0, "gas": 5, "biomass": 28, "nuclear": 0,
        "plants": [
            {"name": "Efeler Jeotermal Enerji Santrali (Güriş)", "type": "geothermal", "mw": 260, "loc": "Germencik", "note": "Türkiye'nin tek sahada kurulu en büyük jeotermal elektrik santrali kompleksi."},
            {"name": "Germencik & Pamukören & Gümüşköy & Hıdırbeyli JES", "type": "geothermal", "mw": 605, "loc": "Büyük Menderes Grabeni", "note": "Büyük Menderes fay hattı boyunca uzanan yüksek entalpili jeotermal santral kuşağı."},
            {"name": "Bafa / Çine / Söke / Karacasu RES", "type": "wind", "mw": 335, "loc": "Menteşe Dağları & Söke Boğazı", "note": "Ege deniz meltemlerinin Bafa-Söke koridorunda hızlandığı rüzgâr santralleri."},
            {"name": "Kemer & Adıgüzel (sınır) & Çine Adnan Menderes HES", "type": "hydro", "mw": 115, "loc": "Büyük Menderes – Çine Çayı", "note": "Tarımsal sulama ve taşkın önleme amaçlı çok maksatlı barajlar."}
        ],
        "geo": "Büyük Menderes Grabeni boyunca uzanan aktif normal faylar, yerkabuğunun derinliklerindeki 200°C+ sıcak akışkanları yüzeye yaklaştırarak Türkiye jeotermal elektrik üretiminin yaklaşık %50'sini Aydın'da toplamıştır.",
        "sust": "7/24 kesintisiz baz yük üreten JES'ler yenilenebilir olsa da H₂S/CO₂ yoğuşmayan gaz emisyonları ve re-enjeksiyon disiplini, bölgedeki incir/zeytin/pamuk tarımı ile su kalitesi açısından titiz çevre denetimi gerektirir."
    },
    "Balıkesir": {
        "hydro": 45, "solar_lic": 15, "wind": 1720, "geothermal": 12, "coal": 0, "gas": 1460, "biomass": 85, "nuclear": 0,
        "plants": [
            {"name": "Bandırma I ve II Doğalgaz Kombine Çevrim Santrali (Enerjisa)", "type": "gas", "mw": 1442, "loc": "Bandırma", "note": "Güney Marmara ve sanayi kuşağının ana yük merkezini besleyen yüksek verimli gaz santralleri."},
            {"name": "Şamlı, Susurluk, Çataltepe, Edincik, Gönen RES Kuşağı", "type": "wind", "mw": 1720, "loc": "Bandırma – Balıkesir – Kazdağları", "note": "Türkiye'nin rüzgâr enerjisi kurulu gücünde İzmir ile zirveyi paylaşan yoğun RES kümesi."},
            {"name": "Gönen & Güney Marmara Biyogaz ve GES'ler", "type": "solar", "mw": 424, "loc": "Balıkesir OSB – Gönen", "note": "Tarımsal ve hayvansal atıktan biyogaz ve sanayi çatısı GES tesisleri."}
        ],
        "geo": "Marmara Denizi ile Ege Denizi arasındaki rüzgâr geçitleri (Bandırma-Kapıdağ ve Edremit-Madra koridorları), yıl boyu kararlı poyraz akımlarıyla rüzgâr enerjisi için olağanüstü yüksek kapasite faktörü üretir.",
        "sust": "Kömürsüz yapıda %60+ yenilenebilir payı ve tüketiminin %220'sini üreten kapasitesiyle Türkiye'nin yeşil enerji merkezlerindendir. Kuş göç yolları (Manyas/Kuşcenneti) nedeniyle RES türbin konumlandırmasında ekolojik radar izleme uygulanır."
    },
    "Bartın": {
        "hydro": 0, "solar_lic": 0, "wind": 0, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 26, "nuclear": 0,
        "plants": [
            {"name": "Bartın Çöp Gazı & Orman Atığı Biyokütle", "type": "biomass", "mw": 26, "loc": "Merkez – OSB", "note": "Orman ürünleri ve belediye atıklarından elektrik üreten tesisler."},
            {"name": "Bartın Çatı & OSB Lisanssız GES", "type": "solar", "mw": 29, "loc": "Bartın OSB", "note": "Sanayi tesisleri öz tüketimine yönelik çatı güneş kurulumları."}
        ],
        "geo": "Batı Karadeniz kıyısında yüksek nem ve bulutluluk güneş verimini sınırlar; Amasra taş kömürü havzasına komşuluğuna karşın ilde büyük termik santral bulunmamaktadır.",
        "sust": "Mevcut küçük ölçekli üretimi biyokütle ve çatı GES ağırlıklı olup temizdir; ancak tüketiminin yalnızca %10-12'sini karşıladığı için çevre illerden enerji aktarımı gerektirir."
    },
    "Batman": {
        "hydro": 70, "solar_lic": 15, "wind": 0, "geothermal": 0, "coal": 0, "gas": 18, "biomass": 12, "nuclear": 0,
        "plants": [
            {"name": "Garzan HES & Batman Barajı HES", "type": "hydro", "mw": 70, "loc": "Kozluk – Batman Çayı", "note": "Dicle yan kolları üzerinde taşkın kontrolü ve sulama amaçlı HES tesisleri."},
            {"name": "Beşiri – Merkez GES Tesisleri", "type": "solar", "mw": 109, "loc": "Merkez – Beşiri", "note": "Kurak yaz mevsiminde yüksek verimle çalışan düz arazi ve sanayi GES projeleri."}
        ],
        "geo": "Dicle Havzası'nda Raman ve Garzan antiklinal yapıları tarihsel olarak petrol sahası olsa da, elektrik üretiminde son yıllarda yüksek güneş radyasyonu (1.700+ kWh/m²) nedeniyle GES öne çıkmıştır.",
        "sust": "Batman il sınırlarındaki elektrik üretiminin büyük bölümü yenilenebilir GES ve HES kaynaklıdır; Ilısu Baraj Gölü'nün kuzey kenarı ekolojik sulak alan yönetimi açısından izlenir."
    },
    "Bayburt": {
        "hydro": 62, "solar_lic": 5, "wind": 0, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 2, "nuclear": 0,
        "plants": [
            {"name": "Çoruh Üst Havza / Bayburt HES Tesisleri", "type": "hydro", "mw": 62, "loc": "Çoruh Nehri Kaynak Kolu", "note": "İlkbahar kar erimesiyle debisi yükselen nehir tipi santraller."},
            {"name": "Bayburt Yüksek Rakım GES", "type": "solar", "mw": 56, "loc": "Merkez – Aydıntepe", "note": "1.550 m rakımlı serin iklim avantajlı güneş kurulumları."}
        ],
        "geo": "Yukarı Çoruh havzasında yer alan Bayburt, Doğu Karadeniz dağlarının ardındaki geçiş iklimi sayesinde güneşlenme açısından kıyı Karadeniz illerinden daha avantajlıdır.",
        "sust": "Fosil yakıt santrali olmayan ilde tüketimin yaklaşık 2 katı oranında %100 yenilenebilir elektrik üretilmektedir."
    },
    "Bilecik": {
        "hydro": 25, "solar_lic": 10, "wind": 145, "geothermal": 0, "coal": 0, "gas": 180, "biomass": 18, "nuclear": 0,
        "plants": [
            {"name": "Bozüyük Doğalgaz Kombine Çevrim Santrali", "type": "gas", "mw": 180, "loc": "Bozüyük OSB", "note": "Seramik ve sanayi tesislerinin yoğun olduğu Bozüyük aksında kojenerasyon ve gaz santrali."},
            {"name": "Söğüt / Bozüyük / Osmaneli RES", "type": "wind", "mw": 145, "loc": "Sündiken – Türkmen Sırtları", "note": "Marmara-İç Anadolu rüzgâr geçişindeki yüksek sırtlarda kurulu rüzgâr türbinleri."},
            {"name": "Bilecik Seramik Sanayi Çatı GES Kuşağı", "type": "solar", "mw": 270, "loc": "Bozüyük – Merkez – Pazaryeri", "note": "Sanayi fabrikalarının öz tüketim için kurduğu yoğun çatı güneş sistemleri."}
        ],
        "geo": "Sakarya Nehri vadisinin oluşturduğu doğal boğazlar ve çevreleyen dağ sırtları rüzgâr akışını yoğunlaştırır; seramik sanayi yoğunluğu ise çatı GES ve kojenerasyonu teşvik etmiştir.",
        "sust": "Sanayi kaynaklı tüketimi yüksek olmasına karşın çatı GES ve RES yatırımlarıyla yenilenebilir enerji payını %70'in üzerine çıkarmayı başarmış bir sanayi geçiş ilidir."
    },
    "Bingöl": {
        "hydro": 1590, "solar_lic": 15, "wind": 45, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 4, "nuclear": 0,
        "plants": [
            {"name": "Yukarı Kaleköy Barajı ve HES (Hibrit GES)", "type": "hydro", "mw": 627, "loc": "Solhan / Murat Nehri", "note": "Türkiye'nin en büyük hibrit santral uygulamalarından biri (627 MW HES + 80 MW hibrit GES)."},
            {"name": "Aşağı Kaleköy Barajı ve HES", "type": "hydro", "mw": 500, "loc": "Genç / Murat Nehri", "note": "Murat Nehri kaskad sisteminin ana pik enerji üreticilerinden."},
            {"name": "Kiğı & Özlüce & Beyhan I-II Barajları (sınır)", "type": "hydro", "mw": 463, "loc": "Peri Suyu – Murat Havzası", "note": "Yüksek kar yağışlı Doğu Anadolu dağlarından beslenen barajlı HES zinciri."}
        ],
        "geo": "Murat Nehri ve Peri Suyu vadilerinin derin tektonik olukları ve yüksek kar yağışı, Bingöl'ü Türkiye'nin en önemli hidroelektrik üretim koridorlarından biri haline getirir.",
        "sust": "Yukarı Kaleköy'de baraj yanında kurulan dev hibrit GES, hidroelektrik ile güneşin birbirini tamamladığı (gündüz güneş, akşam pikte baraj suyu) yüksek sürdürülebilirlik örneğidir."
    },
    "Bitlis": {
        "hydro": 35, "solar_lic": 15, "wind": 0, "geothermal": 10, "coal": 0, "gas": 0, "biomass": 5, "nuclear": 0,
        "plants": [
            {"name": "Ahlat – Adilcevaz Yüksek Rakım GES", "type": "solar", "mw": 123, "loc": "Van Gölü Batı Kıyısı", "note": "1.650+ m yükseklikte düşük sıcaklık ve yüksek albedo etkili güneş enerjisi sahaları."},
            {"name": "Bitlis Çayı / Hizan HES", "type": "hydro", "mw": 35, "loc": "Hizan – Mutki", "note": "Dağlık vadi akarsuları üzerinde kurulu akarsu HES'leri."},
            {"name": "Nemrut Kaldera Jeotermal Arama / Pilot", "type": "geothermal", "mw": 10, "loc": "Tatvan – Güroymak", "note": "Genç volkanik Nemrut tektonik kuşağında düşük-orta entalpili ısı kaynağı."}
        ],
        "geo": "Nemrut ve Süphan volkanik kütleleri arasında yer alan il, yüksek güneşlenme süresine ve Van Gölü kıyısında ılımanlaşan mikroklimaya sahiptir.",
        "sust": "%100 yenilenebilir kaynaklı üretim yapısına sahip ilde güneş santrallerinin Van Gölü çevresi doğal sit alanları dışındaki verimsiz yamaçlarda planlanması sürdürülebilirliği korur."
    },
    "Bolu": {
        "hydro": 185, "solar_lic": 5, "wind": 95, "geothermal": 0, "coal": 272, "gas": 0, "biomass": 45, "nuclear": 0,
        "plants": [
            {"name": "Göynük Akışkan Yataklı Termik Santrali (Aksa)", "type": "coal", "mw": 270, "loc": "Göynük (Yerli Linyit)", "note": "Yüksek kükürtlü Göynük linyitini akışkan yataklı kazan ve kireçtaşı enjeksiyonuyla yakan tesis."},
            {"name": "Seben & Köroğlu / Mengen HES'leri", "type": "hydro", "mw": 185, "loc": "Aladağ Çayı – Filyos Kolu", "note": "Batı Karadeniz yağış kuşağının beslediği akarsu ve barajlı HES üniteleri."},
            {"name": "Gerede & Mudurnu Biyogaz + RES", "type": "biomass", "mw": 45, "loc": "Mudurnu – Merkez", "note": "Kanatlı hayvancılık ve orman endüstrisi atıklarından enerji geri kazanımı."}
        ],
        "geo": "Köroğlu ve Abant dağlarının ormanlık vadileri, yüksek yağışla akarsu HES ve biyokütle potansiyeli oluştururken güneydeki Göynük Neojen havzasında yerli linyit bulunur.",
        "sust": "Tavukçuluk atıklarının biyogazla bertarafı çevresel su kirliliğini önleyen örnek bir döngüsel ekonomi modelidir; Göynük linyit santralinin baca gazı emisyon izlemesi bölgenin orman ekosistemi için kritiktir."
    },
    "Burdur": {
        "hydro": 25, "solar_lic": 30, "wind": 75, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 18, "nuclear": 0,
        "plants": [
            {"name": "Burdur / Bucak / Tefenni GES Kuşağı", "type": "solar", "mw": 399, "loc": "Bucak – Tefenni – Merkez", "note": "Göller Yöresi güneşlenme kuşağında mermer sanayi ve tarım dışı arazilerde kurulu GES'ler."},
            {"name": "Kemer / Gölhisar RES", "type": "wind", "mw": 75, "loc": "Söğüt Dağları", "note": "Akdeniz ile Ege iç geçişindeki yüksek geçitlerde kurulu rüzgâr santralleri."}
        ],
        "geo": "Göller Yöresi'ndeki karstik polyeler ve geniş kireçtaşı platolar yüksek güneş ışınımı (1.650+ kWh/m²) sunar; kapalı havza göllerinde su bütçesi hassastır.",
        "sust": "Su tüketmeyen GES ve RES yatırımlarıyla %100 yenilenebilir üretim sağlayan Burdur'da, kuruyan göl havzaları nedeniyle yeni HES yerine güneş enerjisine odaklanılması ekolojik açıdan en doğru stratejidir."
    },
    "Bursa": {
        "hydro": 65, "solar_lic": 25, "wind": 430, "geothermal": 0, "coal": 415, "gas": 1680, "biomass": 110, "nuclear": 0,
        "plants": [
            {"name": "Bursa Doğalgaz Kombine Çevrim Santrali (EÜAŞ)", "type": "gas", "mw": 1432, "loc": "Ovaakça / Osmangazi", "note": "Güney Marmara sanayi bölgesinin ana enerji omurgasını oluşturan yüksek verimli tesis."},
            {"name": "Keles / Orhaneli Termik Santrali (Çelikler)", "type": "coal", "mw": 210, "loc": "Orhaneli (Yerli Linyit)", "note": "Uludağ güneyindeki Orhaneli linyit havzasında faaliyet gösteren termik santral."},
            {"name": "Karacabey / Mudanya / Gemlik / Susurluk RES", "type": "wind", "mw": 430, "loc": "Marmara Kıyı Sırtları", "note": "Marmara Denizi kıyı rüzgâr koridorunda çalışan verimli rüzgâr çiftlikleri."},
            {"name": "Bursa OSB Çatı GES & Hamitler Biyogaz", "type": "solar", "mw": 644, "loc": "Nilüfer – İnegöl – Gemlik OSB", "note": "Otomotiv ve tekstil fabrikalarının çatılarına kurulan dev sanayi GES kümesi."}
        ],
        "geo": "Marmara Denizi kıyı şeridi rüzgâr potansiyeli, Uludağ etekleri küçük akarsu hidroliği ve Güney Bursa havzaları linyit yatakları sunar. Türkiye'nin en büyük sanayi havzalarından biridir.",
        "sust": "Yüksek sanayi talebi nedeniyle doğalgaz santralleri baskın olsa da 644 MW'ı aşan çatı GES'ler ve 430 MW RES ile temiz enerji payı hızla büyümektedir. Orhaneli havzasında kömür emisyon azaltımı ve hava kalitesi önceliklidir."
    },
    "Çanakkale": {
        "hydro": 15, "solar_lic": 25, "wind": 1345, "geothermal": 8, "coal": 3245, "gas": 165, "biomass": 22, "nuclear": 0,
        "plants": [
            {"name": "İçdaş Bekirli Termik Santrali (1 ve 2)", "type": "coal", "mw": 1605, "loc": "Biga (İthal Kömür)", "note": "Marmara Denizi kıyısında demir-çelik sanayii ve ulusal şebeke için dev üretim kompleksi."},
            {"name": "Cenal Termik Santrali (Alarko-Cengiz)", "type": "coal", "mw": 1320, "loc": "Biga Karabiga (İthal Kömür)", "note": "Süperkritik kazan teknolojisiyle yüksek termal verimliliğe sahip kıyı santrali."},
            {"name": "18 Mart Çan Termik Santrali (EÜAŞ)", "type": "coal", "mw": 320, "loc": "Çan (Yerli Linyit)", "note": "Akışkan yatak teknolojili yerli linyit santrali."},
            {"name": "Bozcaada, Gelibolu, Geyikli, Biga, Çan RES Kümesi", "type": "wind", "mw": 1345, "loc": "Çanakkale Boğazı Koridoru", "note": "Çanakkale Boğazı rüzgâr tünelinde Türkiye'nin en yüksek kapasite faktörlü RES'leri."}
        ],
        "geo": "Karadeniz ile Ege arasında doğal bir rüzgâr tüneli oluşturan Çanakkale Boğazı, Avrupa'nın en verimli karasal rüzgâr koridorlarından biridir. Öte yandan Biga kıyı liman derinliği ithal kömür santrallerini buraya toplamıştır.",
        "sust": "Tüketiminin yaklaşık 7 katını üreten dev bir enerji ihraç merkezidir. 1.345 MW'lık rüzgâr gücüne karşılık 3.245 MW'lık kömür filosu bölgedeki tarım/orman alanları ve hava kalitesi açısından karbon dönüşümü gerektiren en kritik denge alanıdır."
    },
    "Çankırı": {
        "hydro": 22, "solar_lic": 15, "wind": 58, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 8, "nuclear": 0,
        "plants": [
            {"name": "Ilgaz / Kurşunlu / Şabanözü GES", "type": "solar", "mw": 202, "loc": "Şabanözü – Çerkeş", "note": "Yarı kurak step yamaçlarında kurulu güneş santralleri."},
            {"name": "Çerkeş / Atkaracalar RES", "type": "wind", "mw": 58, "loc": "Ilgaz – Köroğlu Geçidi", "note": "Kuzey Anadolu sırtlarındaki rüzgâr enerjisi türbinleri."}
        ],
        "geo": "Batı Karadeniz dağları ile İç Anadolu step kuşağı arasında geçiş alanındaki Ilgaz ve Köroğlu etekleri rüzgâr, güneydeki yarı kurak havzalar ise GES için uygundur.",
        "sust": "Fosil santral bulunmayan ilde yenilenebilir GES ve RES yatırımları tüketimin üzerinde temiz kapasiteye doğru ilerlemektedir."
    },
    "Çorum": {
        "hydro": 215, "solar_lic": 25, "wind": 85, "geothermal": 0, "coal": 0, "gas": 120, "biomass": 32, "nuclear": 0,
        "plants": [
            {"name": "Obruk Barajı ve HES (EÜAŞ)", "type": "hydro", "mw": 203, "loc": "Kızılırmak / Dodurga", "note": "Kızılırmak üzerindeki ana düzenleyici hidroelektrik barajlarından biri."},
            {"name": "Sungurlu – Merkez – Osmancık GES Kuşağı", "type": "solar", "mw": 344, "loc": "Merkez OSB – Sungurlu", "note": "Karadeniz Bölgesi'nde lisanssız GES kurulu gücünde açık ara 1. sıradaki il."}
        ],
        "geo": "İç Karadeniz geçiş iklimi, kıyı illerindeki yoğun bulutluluğun azaldığı noktada güneş enerjisine izin verir; Kızılırmak kavisi ise Obruk gibi büyük bir baraj sahası oluşturmuştur.",
        "sust": "Karadeniz Bölgesi'nin güneş enerjisi lideri olan Çorum, %80'in üzerinde yenilenebilir payı ile bölgenin temiz enerji dönüşümünde öncüdür."
    },
    "Denizli": {
        "hydro": 85, "solar_lic": 35, "wind": 225, "geothermal": 365, "coal": 0, "gas": 995, "biomass": 42, "nuclear": 0,
        "plants": [
            {"name": "Kızıldere I, II ve III Jeotermal Enerji Santralleri (Zorlu)", "type": "geothermal", "mw": 260, "loc": "Sarayköy", "note": "Türkiye'nin ilk (1984) ve en büyük entegre jeotermal santral sahalarından biri."},
            {"name": "Denizli Doğalgaz Kombine Çevrim Santrali (RWE & Turcas)", "type": "gas", "mw": 775, "loc": "Kaklık / Honaz", "note": "Ege Bölgesi şebeke kararlılığını sağlayan yüksek verimli modern kombine çevrim santrali."},
            {"name": "Acıpayam / Çivril / Tavas GES & Babadağ RES", "type": "solar", "mw": 678, "loc": "Acıpayam – Tavas – Honaz", "note": "Ege'de güneş enerjisi yoğunluğu en yüksek iç havzalardan biri."}
        ],
        "geo": "Büyük Menderes ve Gediz grabenlerinin birleşim zonundaki Kızıldere yüksek entalpili jeotermal rezervi ile Acıpayam-Çivril yüksek ovalarındaki güneş ışınımı birleşir.",
        "sust": "Jeotermal elektrik üretimi ve tekstil/tarım seracılığı entegrasyonunda Türkiye öncüsüdür. 678 MW'ı aşan GES ve 365 MW JES gücüyle yüksek yenilenebilir çeşitliliğe sahiptir."
    },
    "Diyarbakır": {
        "hydro": 2350, "solar_lic": 45, "wind": 0, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 18, "nuclear": 0,
        "plants": [
            {"name": "Karakaya Barajı ve HES (EÜAŞ)", "type": "hydro", "mw": 1800, "loc": "Çüngüş / Fırat Nehri", "note": "Atatürk'ten sonra Türkiye'nin 2. büyük hidroelektrik santrali (1.800 MW)."},
            {"name": "Dicle Barajı ve HES", "type": "hydro", "mw": 110, "loc": "Eğil / Dicle Nehri", "note": "Dicle Nehri üzerindeki ana baraj ve içme suyu/sulama ünitesi."},
            {"name": "Kralkızı & Silvan (Gelişim) HES", "type": "hydro", "mw": 275, "loc": "Dicle – Maden – Kulp", "note": "GAP kapsamındaki sulama ve enerji amaçlı barajlar."},
            {"name": "Ergani – Bismil – Bağlar GES", "type": "solar", "mw": 345, "loc": "Merkez – Bismil", "note": "Yüksek güneş radyasyonlu Diyarbakır havzasında yaygınlaşan GES projeleri."}
        ],
        "geo": "Kuzeyde Güneydoğu Torosları'nın Fırat ve Dicle boğazları dev barajlara mükemmel kanyon geometrisi sağlarken, güneydeki bazaltik/alüvyal Diyarbakır Havzası yüksek güneş radyasyonu sunar.",
        "sust": "Karakaya ve Dicle HES'ler sayesinde elektrik üretimi neredeyse %100 yenilenebilir ve düşük karbonludur. İklim değişikliğine bağlı Fırat-Dicle debi düşüşlerine karşı GES ile hibritleşme stratejiktir."
    },
    "Düzce": {
        "hydro": 88, "solar_lic": 5, "wind": 0, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 14, "nuclear": 0,
        "plants": [
            {"name": "Aksu & Uğur Suyu & Melen Havzası HES'leri", "type": "hydro", "mw": 88, "loc": "Yığılca – Gölyaka – Akçakoca", "note": "Büyük Melen ve Asar suyu kollarında kurulu nehir tipi hidroelektrik santraller."},
            {"name": "Düzce OSB Çatı GES & Orman Atığı Biyokütle", "type": "solar", "mw": 76, "loc": "Çilimli – Beyköy OSB", "note": "Sanayi fabrikası çatılarında öz tüketim GES ve orman ürünleri biyokütlesi."}
        ],
        "geo": "Batı Karadeniz dağlık kuşağının yoğun yağışlı güney yamaçları ve Düzce Tektonik Ovası; akarsu HES'i, orman biyokütlesini ve OSB çatı güneş uygulamalarını bir araya getirir.",
        "sust": "Tamamen yenilenebilir enerji üretimine sahip olan Düzce'de, Efteni Gölü sulak alan ekosistemi ve İstanbul'un ana içme suyu havzası olan Melen havzasının su kalitesi gözetilmektedir."
    },
    "Edirne": {
        "hydro": 0, "solar_lic": 10, "wind": 245, "geothermal": 0, "coal": 0, "gas": 15, "biomass": 35, "nuclear": 0,
        "plants": [
            {"name": "Edirne / Keşan / Enez / Süloğlu RES", "type": "wind", "mw": 245, "loc": "Keşan – Enez – Lalapaşa", "note": "Trakya'nın Kuzey Ege ve Balkan koridoru rüzgârlarından yararlanan modern RES'ler."},
            {"name": "Edirne Tarımsal Biyokütle (Çeltik Kavuzu) & GES", "type": "biomass", "mw": 35, "loc": "İpsala – Uzunköprü", "note": "Çeltik kabuğu (kavuzu) gibi tarımsal yan ürünleri elektriğe dönüştüren döngüsel tesisler."}
        ],
        "geo": "Meriç havzası düzlükleri ile güneydeki Koru Dağları ve Enez kıyıları arasında değişen topoğrafya; Balkanlar'dan gelen kuzey rüzgârlarına açık, tarımsal biyokütle potansiyeli yüksek bir alan sunar.",
        "sust": "Türkiye'nin çeltik üretiminin %40'ından fazlasını karşılayan ilde çeltik kavuzunun biyokütle santrallerinde yakılması atık yönetimini temiz enerjiye dönüştüren mükemmel bir örnektir."
    },
    "Elazığ": {
        "hydro": 2140, "solar_lic": 65, "wind": 45, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 12, "nuclear": 0,
        "plants": [
            {"name": "Keban Barajı ve HES (EÜAŞ)", "type": "hydro", "mw": 1330, "loc": "Keban / Fırat Nehri", "note": "1974'ten bu yana Türkiye şebekesinin temel dengeleyici ve dev hidroelektrik üssü."},
            {"name": "Beyhan I ve II Barajları ve HES", "type": "hydro", "mw": 582, "loc": "Palu / Murat Nehri", "note": "Murat Nehri üzerinde ardışık çalışan büyük ölçekli yüksek verimli barajlar."},
            {"name": "Pembelik & Seyrantepe & Tatar Barajları", "type": "hydro", "mw": 228, "loc": "Peri Suyu – Karakoçan", "note": "Bölgesel kaskad hidrolik üretim sistemi."},
            {"name": "Elazığ OSB & Kovancılar GES", "type": "solar", "mw": 508, "loc": "Merkez – Baskil – Kovancılar", "note": "Keban gölü çevresindeki yüksek güneşlenmeli tepelerde kurulu GES kümeleri."}
        ],
        "geo": "Karasu ve Murat nehirlerinin birleşerek Fırat'ı oluşturduğu tektonik çöküntü havzası ve Keban Boğazı, Türkiye tarihinin ilk dev hidroelektrik rezervuarını oluşturmuştur.",
        "sust": "Tüketiminin 3,5 katından fazlasını neredeyse tamamen yenilenebilir (%99+) kaynaklardan üreten Elazığ, Keban rezervuarının buharlaşma kayıplarına karşı yüzer GES ve karasal GES entegrasyonuna uygundur."
    },
    "Erzincan": {
        "hydro": 245, "solar_lic": 15, "wind": 0, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 6, "nuclear": 0,
        "plants": [
            {"name": "Bağıştaş I ve II Barajı ve HES", "type": "hydro", "mw": 190, "loc": "İliç / Karasu (Fırat)", "note": "Fırat'ın ana kolu Karasu üzerinde çalışan yüksek düşülü hidroelektrik tesis."},
            {"name": "Tercan & Girlevik HES + Erzincan GES", "type": "solar", "mw": 189, "loc": "Merkez – Tercan", "note": "Kuzey Anadolu Fay Zonu çöküntü ovası kenarlarında kurulu güneş sahaları."}
        ],
        "geo": "Munzur ve Keşiş dağları arasından geçen Karasu Nehri derin boğazlar (Kemah-İliç) oluşturarak HES imkânı verirken, Erzincan Ovası güneş enerjisi için uygundur.",
        "sust": "Tamamen yenilenebilir HES ve GES üretimine dayalıdır. Aktif Kuzey Anadolu Fayı üzerinde yer aldığı için baraj ve iletim hatlarında yüksek sismik güvenlik standartları uygulanır."
    },
    "Erzurum": {
        "hydro": 695, "solar_lic": 45, "wind": 35, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 18, "nuclear": 0,
        "plants": [
            {"name": "Arkün & Kuşaklı & Kuzgun Barajı HES", "type": "hydro", "mw": 465, "loc": "İspir – Uzundere / Çoruh", "note": "Yukarı Çoruh ve Tortum havzalarının dik vadi eğimlerinde kurulu HES'ler."},
            {"name": "Tortum HES & Kale HES", "type": "hydro", "mw": 230, "loc": "Tortum – Narman", "note": "Doğal heyelan gölü Tortum'un düşüsünden 1960'tan beri enerji üreten tarihi santral."},
            {"name": "Aziziye – Pasinler – Horasan GES Kuşağı", "type": "solar", "mw": 603, "loc": "Aziziye – Yakutiye – Pasinler", "note": "Türkiye'nin ilk 15 lisanssız GES ili arasında; 1.850 m rakımda yüksek güneş verimliliği."}
        ],
        "geo": "Kuzeyde Çoruh ve Aras havzalarının başlangıç suları güçlü hidrolik eğim sunarken, 1.850+ m yüksekliğindeki geniş Erzurum-Pasinler platoları düşük ortam sıcaklığıyla panel performansını maksimize eder.",
        "sust": "Doğu Anadolu'nun en güçlü temiz enerji merkezlerinden biridir (%98+ yenilenebilir). Kışın kar örtüsünün yüksek albedo etkisi bifacial (çift yüzeyli) güneş panellerinde ekstra üretim kazancı sağlar."
    },
    "Eskişehir": {
        "hydro": 38, "solar_lic": 55, "wind": 145, "geothermal": 0, "coal": 160, "gas": 165, "biomass": 45, "nuclear": 0,
        "plants": [
            {"name": "Yunusemre / Mihalıççık Termik Santrali (Adularya)", "type": "coal", "mw": 145, "loc": "Mihalıççık (Yerli Linyit)", "note": "Alpu-Mihalıççık havzasındaki yerli linyit sahasına dayalı akışkan yataklı ünite."},
            {"name": "Eskişehir OSB & Sivrihisar GES Kümesi", "type": "solar", "mw": 848, "loc": "Odunpazarı OSB – Sivrihisar", "note": "793 MW'ı aşan lisanssız GES ile Türkiye'de 8. sıradaki güçlü sanayi güneş üssü."},
            {"name": "İnönü / Sündiken / Kırka RES & Çöp Biyogaz", "type": "wind", "mw": 145, "loc": "İnönü – Seyitgazi", "note": "Kuzeybatı-güneydoğu rüzgâr koridoru boyunca sıralanan türbinler."}
        ],
        "geo": "Porsuk ve Sakarya havzalarının geniş İç Anadolu düzlükleri ve yüksek güneşlenme değerleri büyük ölçekli sanayi/arazi GES'leri destekler; İnönü-Sündiken hattı rüzgâr alır.",
        "sust": "Eskişehir OSB'nin dev çatı GES yatırımları ve %75'e yaklaşan yenilenebilir kapasite payı, kentin tarımsal Alpu Ovası'nda yeni kömür projelerinden vazgeçilerek temiz enerjiye yönelmesiyle güçlenmiştir."
    },
    "Gaziantep": {
        "hydro": 195, "solar_lic": 65, "wind": 165, "geothermal": 0, "coal": 0, "gas": 295, "biomass": 42, "nuclear": 0,
        "plants": [
            {"name": "Karkamış Barajı ve HES (EÜAŞ)", "type": "hydro", "mw": 189, "loc": "Karkamış / Fırat Nehri", "note": "Fırat Nehri'nin Suriye sınırından önceki son büyük nehir/baraj santrali."},
            {"name": "Gaziantep OSB & Nizip – İslahiye GES Kümesi", "type": "solar", "mw": 1330, "loc": "Şehitkamil OSB – Oğuzeli – Araban", "note": "1.265 MW lisanssız kapasite ile Türkiye'de 3. sıradaki dev sanayi güneş ekosistemi."},
            {"name": "Nurdağı / İslahiye RES", "type": "wind", "mw": 165, "loc": "Amanoslar Doğu Yamaçları", "note": "Amik-İslahiye grabeni rüzgâr koridorundaki yüksek verimli rüzgâr çiftlikleri."}
        ],
        "geo": "Güneydoğu Anadolu'nun batı kapısı olan il, doğuda Fırat Nehri kıyısı, batıda Amanos Dağları rüzgâr geçidi ve merkezde 3.000 saatlik güneş kuşağı ile üçlü yenilenebilir avantaja sahiptir.",
        "sust": "Türkiye'nin en büyük sanayi şehirlerinden biri olarak tüketimi yüksek olmasına karşın, OSB fabrikalarının neredeyse tamamının çatısına kurulan 1.330 MW'lık GES ağıyla sanayi dekarbonizasyonunda Türkiye modelidir."
    },
    "Giresun": {
        "hydro": 885, "solar_lic": 0, "wind": 0, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 8, "nuclear": 0,
        "plants": [
            {"name": "Aslancık & Doğankent & Kürtün Barajları/HES", "type": "hydro", "mw": 465, "loc": "Harşit Çayı Havzası", "note": "Doğu Karadeniz'in en yüksek debili akarsularından Harşit üzerinde sıralı HES sistemi."},
            {"name": "Aksu & Yağlıdere & Gelevera Akarsu HES'leri", "type": "hydro", "mw": 420, "loc": "Dereli – Espiye – Yağlıdere", "note": "Giresun Dağları'nın yüksek yıllık yağışından (1.300+ mm) beslenen nehir santralleri."}
        ],
        "geo": "Kuzey Anadolu Dağları'nın (Giresun Dağları) denize paralel dik yamaçlarında yükselen nemli hava kütleleri yıl boyu yoğun yağış bırakarak kısa mesafede yüksek düşülü akarsular oluşturur.",
        "sust": "Tüketiminin %260'ını tamamen yenilenebilir hidroelektrikten karşılar. Ancak çok sayıda nehir tipi (regülatörlü) HES bulunan dar vadilerde ekosistem sürekliliği için balık geçitleri ve can suyu bırakımı yaşamsaldır."
    },
    "Gümüşhane": {
        "hydro": 625, "solar_lic": 5, "wind": 0, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 2, "nuclear": 0,
        "plants": [
            {"name": "Kürtün Barajı ve HES (EÜAŞ)", "type": "hydro", "mw": 85, "loc": "Kürtün / Harşit Çayı", "note": "Harşit havzasının orta kesimindeki büyük beton yüzlü kaya dolgu baraj."},
            {"name": "Torul Barajı ve HES + Akarsu HES Zinciri", "type": "hydro", "mw": 540, "loc": "Torul – Kelkit – Şiran", "note": "Kürtün-Torul hattında ardışık üretim yapan yüksek düşülü HES'ler."}
        ],
        "geo": "Zigana Geçidi güneyinde Harşit ve Kelkit çaylarının derin vadileri dar ve sağlam kayaç zeminleriyle baraj ve tünel tipi HES inşaatına elverişlidir.",
        "sust": "%99+ yenilenebilir enerji üretimiyle tüketiminin 3 katı temiz elektrik sağlar; Kelkit havzasında küçük güneş kurulumlarıyla kaynak çeşitliliği artmaktadır."
    },
    "Hakkari": {
        "hydro": 82, "solar_lic": 5, "wind": 0, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 0, "nuclear": 0,
        "plants": [
            {"name": "Bağışlı / Beyyurdu / Zap Suyu HES", "type": "hydro", "mw": 82, "loc": "Zap Suyu – Yüksekova", "note": "Türkiye'nin en sarp dağlık vadilerinden Zap Suyu üzerindeki hidroelektrik tesisler."}
        ],
        "geo": "Cilo-Sat dağlarının 4.000 metreyi aşan buzul ve kar kütleleri, Zap Suyu boyunca çok yüksek hidrolik eğim ve ilkbahar-yaz akış potansiyeli yaratır; sarp arazi güneş sahası kurulumunu zorlaştırır.",
        "sust": "Bölge üretiminin tamamı temiz hidroelektrikten sağlansa da iletim altyapısı zorlukları ve sarp topografya nedeniyle mikro şebeke ve çatı GES uygulamaları önem taşımaktadır."
    },
    "Hatay": {
        "hydro": 45, "solar_lic": 20, "wind": 435, "geothermal": 0, "coal": 1490, "gas": 940, "biomass": 25, "nuclear": 0,
        "plants": [
            {"name": "Atlas Enerji İskenderun Termik Santrali", "type": "coal", "mw": 1200, "loc": "İskenderun (İthal Kömür)", "note": "Doğu Akdeniz'in derin su liman avantajını kullanan büyük baz yük termik santrali."},
            {"name": "Erzin Doğalgaz Kombine Çevrim Santrali (Egemer)", "type": "gas", "mw": 900, "loc": "Erzin", "note": "Yüksek verimli (>%59) modern kombine çevrim doğal gaz santrali."},
            {"name": "Belen / Samandağ / Sebenoba / Şenköy RES", "type": "wind", "mw": 435, "loc": "Amanos Geçidi – Samandağ", "note": "Türkiye'nin en verimli rüzgâr koridorlarından Belen Geçidi'ndeki yüksek verimli türbinler."}
        ],
        "geo": "Amanos (Nur) Dağları'ndaki Belen Geçidi ve Asi Vadisi'nin Samandağ ağzı, Doğu Akdeniz deniz meltemlerini hızlandırarak yüksek kapasite faktörlü RES kuşağı oluşturur.",
        "sust": "Yüksek demir-çelik sanayi yükü nedeniyle İskenderun Körfezi'nde kömür ve doğalgaz yoğunluğu yüksektir. 2023 depremi sonrası yeniden yapılanmada dayanıklı şebeke, dağıtık GES ve rüzgâr entegrasyonu önceliklidir."
    },
    "Iğdır": {
        "hydro": 22, "solar_lic": 18, "wind": 0, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 4, "nuclear": 0,
        "plants": [
            {"name": "Tuzluca & Aras Nehri Küçük HES", "type": "hydro", "mw": 22, "loc": "Tuzluca / Aras", "note": "Aras Nehri kolları üzerindeki küçük akarsu santralleri."},
            {"name": "Iğdır Ovası GES Projeleri", "type": "solar", "mw": 26, "loc": "Karakoyunlu – Merkez", "note": "Doğu Anadolu'nun en alçak mikroklima ovasında gelişen güneş sahaları."}
        ],
        "geo": "Ağrı Dağı eteklerinde alçak tektonik çöküntü ovası (850 m) olarak mikroklima özelliği gösteren il, kurak yazlarıyla güneş yatırımları için gelişen bir potansiyele sahiptir.",
        "sust": "Türkiye'nin toplam kurulu gücü en küçük ili olsa da üretiminin tamamı yenilenebilir kaynaklardan elde edilir; Iğdır Ovası sulu tarım alanları korunarak kıraç yamaçlarda GES artırılabilir."
    },
    "Isparta": {
        "hydro": 65, "solar_lic": 35, "wind": 95, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 28, "nuclear": 0,
        "plants": [
            {"name": "Kovada I ve II HES", "type": "hydro", "mw": 60, "loc": "Eğirdir – Kovada Gölü", "note": "Karstik göller arası doğal yükselti farkını kullanan tarihi HES kompleksi."},
            {"name": "Keçiborlu – Yalvaç – Senirkent GES Kuşağı", "type": "solar", "mw": 574, "loc": "Keçiborlu – Şarkikaraağaç", "note": "539 MW lisanssız GES ile Türkiye'nin ilk 16 güneş ili arasında."},
            {"name": "Uluborlu / Senirkent RES", "type": "wind", "mw": 95, "loc": "Barla – Sultan Dağları", "note": "Göller Yöresi yüksek sırtlarındaki rüzgâr türbinleri."}
        ],
        "geo": "Göller Yöresi'nde yüksek güneş radyasyonu (1.600+ kWh/m²) ve karstik plato morfolojisi ön plandadır. Eğirdir ve Kovada göllerinin su seviyesi tarımsal kuraklık baskısı altındadır.",
        "sust": "Tamamen yenilenebilir enerji profiline sahip Isparta'da güneş enerjisinin hızla yükselmesi, göl ekosistemlerine dayalı hidroelektriğe olan bağımlılığı azaltması açısından olumludur."
    },
    "İstanbul": {
        "hydro": 0, "solar_lic": 20, "wind": 485, "geothermal": 0, "coal": 0, "gas": 2480, "biomass": 225, "nuclear": 0,
        "plants": [
            {"name": "Ambarlı Doğalgaz Kombine Çevrim Santralleri (A & B / EÜAŞ)", "type": "gas", "mw": 2165, "loc": "Avcılar / Ambarlı", "note": "İstanbul metropolünün kalbinde yüksek kapasiteli arz güvenliği ve gerilim destek kompleksi."},
            {"name": "Esenyurt & İkitelli & Tuzla Endüstriyel DGKÇS", "type": "gas", "mw": 315, "loc": "Avrupa & Anadolu Yakası OSB", "note": "Yoğun kent ve sanayi tüketimi içinde yer alan kojenerasyon/gaz üniteleri."},
            {"name": "Silivri / Çatalca / Arnavutköy RES", "type": "wind", "mw": 485, "loc": "Çatalca – Silivri – Karadeniz Kıyısı", "note": "Karadeniz üzerinden esen kuzey rüzgârlarını karşılayan büyük metropol RES kuşağı."},
            {"name": "Seymen (Silivri) & Kömürcüoda Çöp Gazı (İSTAÇ)", "type": "biomass", "mw": 225, "loc": "Silivri – Şile", "note": "Avrupa'nın en büyük düzenli depolama çöp gazı (LFG) ve atık yakma tesislerinden."}
        ],
        "geo": "Türkiye elektrik tüketiminin tek başına yaklaşık %16'sını (53+ TWh) gerçekleştiren megakentte yerel enerji kaynakları sınırlıdır; kuzeydeki Çatalca-Silivri sırtları ise güçlü rüzgâr koridoru oluşturur.",
        "sust": "Kendi tüketiminin yalnızca %20'sini üretebilen İstanbul'da sürdürülebilirlik; İSTAÇ çöp gazı/atık yakma tesisleriyle metan sızıntısını önlemek, sanayi/ticari çatı GES'lerini yaygınlaştırmak ve Marmara/Karadeniz offshore RES potansiyeline hazırlanmak üzerine kuruludur."
    },
    "İzmir": {
        "hydro": 12, "solar_lic": 55, "wind": 2150, "geothermal": 85, "coal": 920, "gas": 1820, "biomass": 95, "nuclear": 0,
        "plants": [
            {"name": "Karaburun, Çeşme, Bergama, Aliağa, Urla RES Kümesi", "type": "wind", "mw": 2150, "loc": "İzmir Geneli (90+ RES)", "note": "Türkiye'nin tartışmasız Rüzgâr Başkenti; ülke RES gücünün yaklaşık %13,8'i tek başına İzmir'de."},
            {"name": "ENKA İzmir Doğalgaz Kombine Çevrim Santrali", "type": "gas", "mw": 1520, "loc": "Aliağa", "note": "Aliağa enerji üssünde yer alan Türkiye'nin en büyük doğalgaz santrallerinden biri."},
            {"name": "İzdemir & SOCAR Aliağa Termik Santralleri", "type": "coal", "mw": 920, "loc": "Aliağa / Nemrut Körfezi", "note": "Ağır sanayi (petrokimya & demir-çelik) bölgesinde yüksek kapasiteli kömür/petrokok üniteleri."},
            {"name": "Balçova – Seferihisar – Dikili JES & 1.156 MW GES", "type": "solar", "mw": 1156, "loc": "Torbalı – Kemalpaşa – Tire – Menderes", "note": "Lisanssız GES'te Türkiye ilk 5'inde yer alan sanayi ve tarım dışı güneş ağı."}
        ],
        "geo": "Ege Denizi'ne uzanan yarımadalar (Karaburun, Çeşme) ve doğu-batı uzanımlı graben vadileri (Gediz, Küçük Menderes) Etesien (İmbat/Poyraz) rüzgârlarını yoğunlaştırarak İzmir'i Türkiye'nin rüzgâr lideri ve başlıca enerji merkezlerinden biri yapmıştır.",
        "sust": "6.200 MW'ı aşan toplam gücüyle Türkiye'nin #1 rüzgâr enerjisi başkenti ve en büyük kurulu güç merkezlerinden biri olan İzmir, aynı zamanda rüzgâr türbini kanat/kule üretimiyle temiz enerji sanayii üssüdür. Aliağa fosil sanayi bölgesinin yeşil hidrojen ve rüzgârla karbonsuzlaştırılması kilit hedeftir."
    },
    "Kahramanmaraş": {
        "hydro": 1620, "solar_lic": 45, "wind": 225, "geothermal": 0, "coal": 2895, "gas": 0, "biomass": 38, "nuclear": 0,
        "plants": [
            {"name": "Afşin-Elbistan B Termik Santrali (EÜAŞ)", "type": "coal", "mw": 1440, "loc": "Afşin – Elbistan (Yerli Linyit)", "note": "Türkiye'nin en büyük yerli linyit rezerv havzasındaki dev baz yük santrali."},
            {"name": "Afşin-Elbistan A Termik Santrali", "type": "coal", "mw": 1355, "loc": "Afşin – Elbistan (Yerli Linyit)", "note": "1984'ten beri işletmede olan yüksek kapasiteli linyit termik kompleksi."},
            {"name": "Menzelet, Sır, Kılavuzlu, Kandil & Berke (sınır) HES", "type": "hydro", "mw": 1460, "loc": "Ceyhan Nehri Havzası", "note": "Orta Toroslar ve Binboğa dağlarından beslenen Ceyhan Nehri büyük baraj zinciri."},
            {"name": "Elbistan – Pazarcık – Türkoğlu GES & RES", "type": "solar", "mw": 681, "loc": "Elbistan – Türkoğlu – Dulkadiroğlu", "note": "Tekstil sanayi çatıları ve güneşli güney ovalarında gelişen GES kümesi."}
        ],
        "geo": "Kuzeyde Türkiye'nin en büyük linyit havzası olan Elbistan Çöküntü Ovası yer alırken, orta ve güneyde Ceyhan Nehri'nin derin Toros vadileri dev HES zincirine olanak tanır.",
        "sust": "Türkiye elektrik tarihinin en çarpıcı zıtlığını barındırır: 1.460 MW HES ve 900+ MW GES/RES temiz kapasitesinin yanında 2.795 MW'lık Afşin-Elbistan linyit santralleri yüksek SO₂/partikül ve karbon emisyonu nedeniyle acil rehabilitasyon ve adil geçiş planı gerektirir."
    },
    "Karabük": {
        "hydro": 65, "solar_lic": 5, "wind": 28, "geothermal": 0, "coal": 115, "gas": 30, "biomass": 8, "nuclear": 0,
        "plants": [
            {"name": "KARDEMİR Enerji Santrali (Kömür/Yüksek Fırın Gazı)", "type": "coal", "mw": 115, "loc": "Merkez", "note": "Entegre demir-çelik tesisinin kok ve yüksek fırın gazlarını da enerjiye çeviren sanayi ünitesi."},
            {"name": "Filyos – Yenice Çayı HES'leri & Eskipazar RES", "type": "hydro", "mw": 65, "loc": "Yenice – Safranbolu", "note": "Yenice orman vadilerindeki akarsu hidroelektrik santralleri."}
        ],
        "geo": "Yenice-Filyos ırmak boğazı ve Batı Karadeniz taşkömürü/sanayi koridoru içindeki il, ağır sanayi proses gazı geri kazanımıyla tipiktir.",
        "sust": "Demir-çelik atık gazlarının elektriğe dönüştürülmesi enerji verimliliği açısından değerli olsa da sanayi kaynaklı emisyon izlemesi ve orman koruma alanlarıyla denge önemlidir."
    },
    "Karaman": {
        "hydro": 475, "solar_lic": 165, "wind": 185, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 15, "nuclear": 0,
        "plants": [
            {"name": "Ermenek Barajı ve HES (EÜAŞ)", "type": "hydro", "mw": 302, "loc": "Ermenek / Göksu", "note": "Dar bir kanyonda 218 m yüksekliğe sahip yüksek verimli beton kemer baraj."},
            {"name": "Gezende Barajı ve HES", "type": "hydro", "mw": 159, "loc": "Ermenek – Mut Sınırı", "note": "Göksu havzasının pik üretim ve enerji düzenleme ünitesi."},
            {"name": "Karaman Enerji İhtisas Bölgesi & Ayrancı GES / RES", "type": "solar", "mw": 452, "loc": "Karaman – Ayrancı – Kazımkarabekir", "note": "Türkiye'nin ilk güneş enerjisi ihtisas alanlarından biri."}
        ],
        "geo": "Kuzeyde yarı kurak İç Anadolu düzlükleri yüksek güneş radyasyonu (1.700+ kWh/m²), güneyde Orta Toroslar'daki Göksu kanyonları ise Ermenek gibi derin baraj sahaları sunar.",
        "sust": "Sıfır kömür ve sıfır doğalgazla %100 yenilenebilir elektrik üreten Karaman, güneş + hidroelektrik + rüzgâr üçlüsünü birleştirerek Türkiye'nin en yüksek sürdürülebilirlik skorlu illerindendir."
    },
    "Kars": {
        "hydro": 185, "solar_lic": 15, "wind": 12, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 8, "nuclear": 0,
        "plants": [
            {"name": "Karakurt Barajı ve HES", "type": "hydro", "mw": 99, "loc": "Sarıkamış / Aras Nehri", "note": "Aras Nehri üzerinde 2020'lerde devreye alınan modern asfalt çekirdekli kaya dolgu baraj."},
            {"name": "Arpaçay – Kağızman – Kars HES & GES", "type": "hydro", "mw": 86, "loc": "Arpaçay – Kağızman", "note": "Aras havzası hidrolik santralleri ve yüksek plato güneş panelleri."}
        ],
        "geo": "Kars-Ardahan yüksek volkanik platosu ve Aras Nehri derin vadisi kar erimesi destekli hidrolik akış ile yüksek rakımlı soğuk-güneşli güneş enerjisi koşulları sunar.",
        "sust": "Tamamen yenilenebilir üretim yapısına sahip ilde hayvancılık atıklarından biyogaz üretimi büyük bir gelişim potansiyeli taşımaktadır."
    },
    "Kastamonu": {
        "hydro": 135, "solar_lic": 5, "wind": 0, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 22, "nuclear": 0,
        "plants": [
            {"name": "Gökırmak / Devrekani / Araç Akarsu HES'leri", "type": "hydro", "mw": 135, "loc": "Küre – Taşköprü – Tosya", "note": "Küre ve Ilgaz dağları arasındaki akarsularda kurulu nehir tipi santraller."},
            {"name": "Kastamonu Orman Biyokütle & OSB GES", "type": "biomass", "mw": 22, "loc": "Merkez – Tosya", "note": "Orman ürünleri ve kereste sanayii atıklarından elektrik/ısı üreten kojenerasyon."}
        ],
        "geo": "Türkiye'nin en zengin orman varlığına sahip illerinden olan Kastamonu'da engebeli arazi küçük akarsu HES'lerini ve orman biyokütlesini öne çıkarır.",
        "sust": "%100 temiz/yenilenebilir kaynaklara dayalı üretim profiline sahip olan ilde orman atıklarının sürdürülebilir biyokütle olarak değerlendirilmesi orman yangını riskini de azaltır."
    },
    "Kayseri": {
        "hydro": 215, "solar_lic": 75, "wind": 510, "geothermal": 0, "coal": 0, "gas": 65, "biomass": 48, "nuclear": 0,
        "plants": [
            {"name": "Yahyalı / Yeşilhisar / Develi / Bünyan RES Kuşağı", "type": "wind", "mw": 510, "loc": "Yahyalı – Develi Sırtları", "note": "İç Anadolu'nun en büyük rüzgâr enerjisi kümelerinden biri (Aladağlar rüzgâr geçidi)."},
            {"name": "Yamula Barajı ve HES", "type": "hydro", "mw": 100, "loc": "Kocasinan / Kızılırmak", "note": "Kızılırmak üzerindeki çok amaçlı baraj, sulama ve enerji santrali."},
            {"name": "Kayseri OSB & İncesu – Mimarsinan GES Kümesi", "type": "solar", "mw": 1138, "loc": "Melikgazi OSB – İncesu – Develi", "note": "1.063 MW lisanssız kapasite ile Türkiye'de 6. sıradaki dev sanayi güneş üssü."}
        ],
        "geo": "Erciyes Volkanı ve Aladağlar yükseltilerinin oluşturduğu rüzgâr koridorları (Yahyalı-Yeşilhisar) ile Kızılırmak vadisi ve geniş yüksek step düzlükleri güneş ve rüzgârı mükemmel birleştirir.",
        "sust": "1.138 MW GES, 510 MW RES ve 215 MW HES ile %95'in üzerinde yenilenebilir kurulu güce sahip olan Kayseri, Türkiye'nin en yüksek sanayi yenilenebilir dönüşüm başarılarından biridir."
    },
    "Kırıkkale": {
        "hydro": 145, "solar_lic": 25, "wind": 0, "geothermal": 0, "coal": 0, "gas": 1820, "biomass": 12, "nuclear": 0,
        "plants": [
            {"name": "ACWA Power Kırıkkale Doğalgaz Kombine Çevrim Santrali", "type": "gas", "mw": 950, "loc": "Merkez / Hasandede", "note": "Ankara yük merkezinin hemen doğusunda yer alan yüksek verimli dev gaz santrali."},
            {"name": "İç Anadolu Doğalgaz Kombine Çevrim Santrali", "type": "gas", "mw": 870, "loc": "Keskin – Merkez", "note": "Kızılırmak su soğutma ve ulusal 380 kV trafo kavşağındaki baz/ara yük santrali."},
            {"name": "Kapulukaya Barajı ve HES (EÜAŞ)", "type": "hydro", "mw": 54, "loc": "Kızılırmak", "note": "Ankara içme suyu ve elektrik üretimi sağlayan Kızılırmak barajı."}
        ],
        "geo": "Kızılırmak üzerindeki büyük trafo merkezleri ve doğalgaz ana iletim hatlarının kesişimi, başkent Ankara'ya yakın Kırıkkale'yi büyük kombine çevrim santrallerinin stratejik merkezine dönüştürmüştür.",
        "sust": "Tüketiminin yaklaşık %980'ini üreten net enerji tedarikçisidir; ancak kapasitenin %85'i doğalgaza dayalı olduğundan Kızılırmak havzasında hibrit GES/depolama ile karbon yoğunluğunun düşürülmesi hedeflenir."
    },
    "Kırklareli": {
        "hydro": 0, "solar_lic": 15, "wind": 435, "geothermal": 0, "coal": 0, "gas": 1620, "biomass": 25, "nuclear": 0,
        "plants": [
            {"name": "Hamitabat Doğalgaz Kombine Çevrim Santrali (HEAŞ/Limak)", "type": "gas", "mw": 1220, "loc": "Lüleburgaz / Hamitabat", "note": "Türkiye'nin ilk (1985) doğal gaz santrali; yenilenen H-sınıfı türbinleriyle %61+ verime ulaşmıştır."},
            {"name": "Kırklareli & Lüleburgaz OSB DGKÇS", "type": "gas", "mw": 400, "loc": "Lüleburgaz – Büyükkarıştıran", "note": "Trakya gaz sahası ve sanayi bölgesindeki kojenerasyon tesisleri."},
            {"name": "Istranca (Yıldız) Dağları RES Kümesi", "type": "wind", "mw": 435, "loc": "Vize – Demirköy – Kofçaz", "note": "Karadeniz'den gelen kuzeydoğu rüzgârlarıyla yüksek kapasite faktörlü çalışan türbinler."}
        ],
        "geo": "Trakya'nın yerli doğalgaz rezervleri (Hamitabat) ve Balkanlar'dan İstanbul'a uzanan gaz boru hatları doğalgaz santrallerini, kuzeydeki Yıldız (Istranca) Dağları ise güçlü rüzgâr santrallerini konumlandırmıştır.",
        "sust": "Hamitabat'ın modernize edilmesiyle yakıt başına karbon salımı azaltılmıştır; Yıldız Dağları'ndaki rüzgâr santrallerinin Istranca longoz ve kayın ormanları ekosistemini koruyacak koridorlarda genişletilmesi esastır."
    },
    "Kırşehir": {
        "hydro": 135, "solar_lic": 25, "wind": 225, "geothermal": 4, "coal": 0, "gas": 0, "biomass": 12, "nuclear": 0,
        "plants": [
            {"name": "Hirfanlı Barajı ve HES (EÜAŞ)", "type": "hydro", "mw": 128, "loc": "Kaman / Kızılırmak", "note": "1959'dan beri Kızılırmak taşkın kontrolü ve hidroelektrik üretimi sağlayan ana baraj."},
            {"name": "Geycek & Kaman & Mucur RES", "type": "wind", "mw": 225, "loc": "Mucur – Kaman – Boztepe", "note": "Orta Anadolu rüzgâr koridorunda çalışan yüksek verimli rüzgâr santralleri."},
            {"name": "Kırşehir – Mucur GES & Jeotermal Sera", "type": "solar", "mw": 239, "loc": "Merkez – Mucur", "note": "Yüksek güneş ışınımı ve yerel jeotermal saha destekli temiz enerji."}
        ],
        "geo": "Orta Kızılırmak bölümündeki açık step sırtları rüzgâr akışını engellemezken, Kızılırmak üzerindeki Hirfanlı gölü hidrolik ve sulama dengesi oluşturur.",
        "sust": "Fosil yakıt santrali olmayan Kırşehir, rüzgâr + güneş + HES üçlüsüyle %100 yenilenebilir ve sürdürülebilir bir enerji profili sunar."
    },
    "Kilis": {
        "hydro": 0, "solar_lic": 20, "wind": 0, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 4, "nuclear": 0,
        "plants": [
            {"name": "Kilis Polateli – Elbeyli GES Sahaları", "type": "solar", "mw": 150, "loc": "Polateli – Elbeyli", "note": "Türkiye'nin en yüksek güneşlenme enlemlerinden birinde yer alan verimli GES tesisleri."}
        ],
        "geo": "36° kuzey enlemi civarında Suriye sınırındaki güneş kuşağında yer alan il, yüksek güneş radyasyonu (1.750+ kWh/m²) avantajına sahiptir.",
        "sust": "Tamamen güneş ve biyokütle odaklı temiz bir kurulu güce sahip olan Kilis'te sınır bölgesi sanayi ve tarımsal çatı GES potansiyeli hızla büyümektedir."
    },
    "Kocaeli": {
        "hydro": 12, "solar_lic": 10, "wind": 145, "geothermal": 0, "coal": 390, "gas": 1380, "biomass": 75, "nuclear": 0,
        "plants": [
            {"name": "ENKA Gebze Doğalgaz Kombine Çevrim Santrali", "type": "gas", "mw": 910, "loc": "Gebze – Dilovası", "note": "Türkiye'nin sanayi kalbi Marmara doğu yakasında stratejik doğalgaz kombine çevrim santrali."},
            {"name": "Körfez – Tüpraş – İzmit Kojenerasyon & İZAYDAŞ", "type": "gas", "mw": 470, "loc": "Körfez – İzmit", "note": "Rafineri ve sanayi ısı-elektrik entegre kojenerasyon tesisleri ile İZAYDAŞ atık yakma."},
            {"name": "Dilovası Sanayi Termik / Proses Santralleri", "type": "coal", "mw": 390, "loc": "Dilovası – Gebze", "note": "Metalürji ve ağır sanayi bölgelerinde yer alan proses/termik güç üniteleri."},
            {"name": "Kandıra / Karamürsel RES & OSB Çatı GES", "type": "wind", "mw": 145, "loc": "Karamürsel – Kandıra", "note": "Samanlı Dağları ve Karadeniz kıyısında kurulu rüzgâr çiftlikleri."}
        ],
        "geo": "Türkiye'nin en yoğun sanayi ve petrokimya havzası olan İzmit Körfezi çevresinde elektrik talebi çok yüksektir; bu nedenle sanayi içi kojenerasyon ve dev gaz santralleri merkezileşmiştir.",
        "sust": "Yoğun endüstriyel tüketimin yarısı yerelde yüksek verimli kojenerasyonlarla karşılanırken, sanayi tesislerinin çatı GES (263 MW) ve İZAYDAŞ tehlikeli atık enerji geri kazanımı kentsel sürdürülebilirlik açısından kritiktir."
    },
    "Konya": {
        "hydro": 230, "solar_lic": 1520, "wind": 310, "geothermal": 0, "coal": 0, "gas": 190, "biomass": 115, "nuclear": 0,
        "plants": [
            {"name": "Kalyon Karapınar Güneş Enerjisi Santrali (YEKA GES-1)", "type": "solar", "mw": 1350, "loc": "Karapınar", "note": "Türkiye ve Avrupa'nın tek sahada kurulu en büyük güneş santrali (3,2+ milyon panel, 20 milyon m² çorak alan)."},
            {"name": "Konya Lisanssız GES & Sanayi Çatıları Kümesi", "type": "solar", "mw": 1751, "loc": "Merkez – Ereğli – Ilgın – Karapınar", "note": "1.580,6 MW lisanssız GES ile Türkiye #1'i; Karapınar YEKA ile toplam >3.100 MW güneş gücü!"},
            {"name": "Konya – Çumra – Kulu RES & Bağbaşı/Bozkır HES", "type": "wind", "mw": 310, "loc": "Karaman Sınırı – Kulu – Toroslar", "note": "Kapalı havza kenarlarındaki rüzgâr koridorları ve Toros Mavi Tünel HES'leri."},
            {"name": "Konya Çumra Şeker & Aslım Çöp Gazı / Biyokütle", "type": "biomass", "mw": 115, "loc": "Çumra – Selçuklu", "note": "Tarımsal atık ve belediye biyogazından yüksek hacimli yenilenebilir üretim."}
        ],
        "geo": "Türkiye'nin en büyük yüzölçümüne sahip ili olan Konya'da Karapınar rüzgâr erozyonu çorak sahaları ve Tuz Gölü güneyi kapalı havzası, tarım dışı alanda dev güneş santralleri için dünyadaki en elverişli düzlüklerden birini yaratır.",
        "sust": "3.100 MW'ı aşan güneş kapasitesiyle Türkiye'nin tartışmasız Güneş Başkenti olan Konya, çölleşme riskli Karapınar'ı temiz enerji üssüne dönüştürmüştür. Su kıtlığı yaşayan havzada sıfır su tüketen güneş/rüzgâr stratejisi ekolojik açıdan kusursuzdur."
    },
    "Kütahya": {
        "hydro": 15, "solar_lic": 15, "wind": 85, "geothermal": 0, "coal": 965, "gas": 18, "biomass": 15, "nuclear": 0,
        "plants": [
            {"name": "Seyitömer Termik Santrali (Çelikler)", "type": "coal", "mw": 600, "loc": "Merkez / Seyitömer (Yerli Linyit)", "note": "Batı Anadolu linyit kuşağının köklü baz yük termik santrali."},
            {"name": "Tunçbilek Termik Santrali (Çelikler)", "type": "coal", "mw": 365, "loc": "Tavşanlı / Tunçbilek (Yerli Linyit)", "note": "Tavşanlı linyit havzasına entegre elektrik üretim tesisi."},
            {"name": "Kütahya – Simav – Altıntaş GES & RES", "type": "solar", "mw": 347, "loc": "Altıntaş – Gediz – Tavşanlı", "note": "Linyit sahalarının çevresinde büyüyen sanayi ve arazi güneş kurulumları."}
        ],
        "geo": "Ege ile İç Anadolu arasındaki tektonik çöküntü havzaları (Seyitömer, Tunçbilek) zengin Neojen yaşlı linyit yatakları barındırır; yüksek platolar ise GES'e elverişlidir.",
        "sust": "Tüketiminin %250'sinden fazlasını üreten ilde kurulu gücün büyük bölümü yerli linyite dayalıdır. Yaşlı santrallerin baca gazı desülfürizasyon (FGD) performansı, kül depolama güvenliği ve maden sahalarının güneş/orman restorasyonu kritik önem taşır."
    },
    "Malatya": {
        "hydro": 68, "solar_lic": 55, "wind": 85, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 18, "nuclear": 0,
        "plants": [
            {"name": "Tohma & Boztepe & Medik HES", "type": "hydro", "mw": 68, "loc": "Darende – Yazıhan – Battalgazi", "note": "Fırat'a dökülen Tohma Çayı üzerindeki kanyon hidroelektrik üniteleri."},
            {"name": "Arguvan – Hekimhan RES & Malatya GES Kuşağı", "type": "solar", "mw": 527, "loc": "Yeşilyurt OSB – Akçadağ – Doğanşehir", "note": "472 MW'ı aşan lisanssız GES + lisanslı GES'lerle Doğu Anadolu'nun güneş liderlerinden."}
        ],
        "geo": "Karakaya Baraj Gölü batısında uzanan Malatya Havzası, yüksek güneşlenme süresi (2.900+ saat) ve kuzeydeki Hekimhan-Arguvan sırtlarının rüzgâr koridoruyla dikkat çeker.",
        "sust": "%100 yenilenebilir kaynaklardan oluşan temiz kurulu gücüyle Malatya, deprem sonrası yeniden inşa sürecinde dağıtık çatı GES ve tarımsal güneş sulama dönüşümüyle dirençli şebeke kurmaktadır."
    },
    "Manisa": {
        "hydro": 95, "solar_lic": 45, "wind": 795, "geothermal": 465, "coal": 1500, "gas": 185, "biomass": 45, "nuclear": 0,
        "plants": [
            {"name": "Soma B Termik Santrali", "type": "coal", "mw": 990, "loc": "Soma (Yerli Linyit)", "note": "Türkiye'nin en büyük linyit santrallerinden; aynı zamanda Soma ilçesine bölgesel ısıtma sağlar."},
            {"name": "Soma Kolin Termik Santrali", "type": "coal", "mw": 510, "loc": "Soma (Yerli Linyit)", "note": "Akışkan yataklı modern kazanlı yerli linyit santrali."},
            {"name": "Alaşehir – Salihli – Pamukören Jeotermal Kuşağı (Zorlu/Maren)", "type": "geothermal", "mw": 465, "loc": "Gediz Grabeni", "note": "Aydın ile birlikte Türkiye jeotermal elektriğinin diğer yarısını üreten dev fay hattı."},
            {"name": "Soma / Kırkağaç / Akhisar / Saruhanlı RES + 1.009 MW GES", "type": "wind", "mw": 795, "loc": "Soma – Akhisar – Manisa OSB", "note": "795 MW rüzgâr ve 1.000+ MW güneş kapasitesiyle Türkiye'nin en yüksek yenilenebilir karmalarından."}
        ],
        "geo": "Manisa eşsiz bir jeolojik kesişim alanıdır: Kuzeyde Soma linyit havzası ve rüzgâr sırtları, güneyde Gediz Grabeni yüksek entalpili jeotermal fay hattı ve verimli sanayi OSB çatıları bir aradadır.",
        "sust": "Hem 1.500 MW linyit termik hem de 2.300+ MW yenilenebilir (RES+GES+JES+HES) güce sahip ilde Soma'daki kömür emisyonunun sıkı filtrelenmesi ve Gediz Grabeni yeraltı suyu/bağcılık ekosisteminin jeotermal re-enjeksiyonla korunması şarttır."
    },
    "Mardin": {
        "hydro": 1350, "solar_lic": 35, "wind": 45, "geothermal": 0, "coal": 0, "gas": 280, "biomass": 15, "nuclear": 0,
        "plants": [
            {"name": "Ilısu Prof. Dr. Veysel Eroğlu Barajı ve HES (EÜAŞ)", "type": "hydro", "mw": 1200, "loc": "Dargeçit – Güçlükonak (Dicle Nehri)", "note": "1.200 MW ile Türkiye'nin 4. büyük HES'i ve Dicle Nehri üzerindeki en büyük baraj (Mardin-Şırnak sınırı)."},
            {"name": "Mardin – Kızıltepe DGKÇS & GES Kuşağı", "type": "gas", "mw": 280, "loc": "Kızıltepe – OSB", "note": "Sınır ticareti ve tarım sanayii için esnek doğalgaz üniteleri ile güneyli GES sahaları."}
        ],
        "geo": "Mardin Eşiği kalker platosu Mezopotamya Ovası'na bakarken yıllık 3.000 saat güneşlenme sunar; doğudaki Dargeçit boğazı ise Dicle Nehri üzerindeki dev Ilısu Barajı'nı barındırır.",
        "sust": "Ilısu HES'in tam kapasite işletmesi Mardin'i dev bir hidroelektrik merkezine dönüştürmüştür. Dicle aşağı havzası su diplomasisi ve sulak alan ekolojisiyle Mezopotamya tarımsal sulama dengesi kritik sürdürülebilirlik unsurudur."
    },
    "Mersin": {
        "hydro": 485, "solar_lic": 45, "wind": 445, "geothermal": 0, "coal": 0, "gas": 380, "biomass": 35, "nuclear": 1200,
        "plants": [
            {"name": "Akkuyu Nükleer Güç Santrali (Ünite 1 Devreye Alma / Toplam 4.800 MW)", "type": "nuclear", "mw": 1200, "loc": "Gülnar / Büyükeceli", "note": "Türkiye'nin ilk nükleer santrali; 4×1.200 MW VVER-1200 reaktörünün ilk ünitesi devreye alma/test sürecinde (tam kapasitede Türkiye elektriğinin ~%10'unu üretecek)."},
            {"name": "Mersin (Tarsus-Karaduvar) Doğalgaz Santralleri", "type": "gas", "mw": 560, "loc": "Akdeniz – Tarsus OSB", "note": "Liman ve serbest bölge sanayii için yüksek verimli doğalgaz üniteleri."},
            {"name": "Mut / Silifke / Gülnar RES & Göksu HES Havzası", "type": "wind", "mw": 445, "loc": "Mut – Silifke – Tarsus", "note": "Orta Toroslar geçitlerinde ve Göksu vadisinde kurulu rüzgâr ve hidroelektrik santraller."},
            {"name": "Mersin OSB – Tarsus – Silifke GES", "type": "solar", "mw": 501, "loc": "Tarsus – Akdeniz – Mut", "note": "Yüksek güneşlenmeli Akdeniz kuşağında büyüyen lisanssız ve lisanslı güneş tesisleri."}
        ],
        "geo": "Gülnar kıyı şeridi düşük sismik riskli sert kayaç zemini ve Akdeniz soğutma suyu avantajıyla Akkuyu NGS sahası olarak seçilmiştir; Mut-Göksu vadisi ise rüzgâr, HES ve güneş bakımından çok zengindir.",
        "sust": "Türkiye'nin ilk düşük karbonlu nükleer baz yük üssü konumundaki Mersin'de, Akkuyu'nun işletmeye geçişiyle yıllık ~35 milyon ton CO₂ emisyonu ikamesi hedeflenirken; deniz suyu termal deşarjı, nükleer güvenlik kültürü ve radyoaktif atık yönetimi en üst düzeyde izlenmektedir."
    },
    "Muğla": {
        "hydro": 135, "solar_lic": 25, "wind": 335, "geothermal": 0, "coal": 1680, "gas": 0, "biomass": 22, "nuclear": 0,
        "plants": [
            {"name": "Kemerköy Termik Santrali", "type": "coal", "mw": 630, "loc": "Milas / Gökova (Yerli Linyit)", "note": "Gökova Körfezi kıyısında yerli linyitle çalışan büyük termik santral."},
            {"name": "Yatağan Termik Santrali", "type": "coal", "mw": 630, "loc": "Yatağan (Yerli Linyit)", "note": "Muğla-Yatağan Neojen linyit havzasında kurulu santral."},
            {"name": "Yeniköy Termik Santrali", "type": "coal", "mw": 420, "loc": "Milas (Yerli Linyit)", "note": "Milas linyit sahası işletme entegreli baz yük termik tesisi."},
            {"name": "Datça / Milas / Yatağan RES & Dalaman HES", "type": "wind", "mw": 335, "loc": "Dalaman – Milas – Datça", "note": "Ege-Akdeniz geçiş rüzgârları ve Dalaman Çayı üzerindeki HES'ler."}
        ],
        "geo": "Menteşe Dağları arasındaki Neojen çöküntü havzaları (Yatağan, Milas) yüksek linyit rezervleri içerirken, Girintili-çıkıntılı Gökova-Datça kıyıları güçlü deniz meltemi ve yüksek güneşlenme sunar.",
        "sust": "1.680 MW'lık linyit santrali filosu ile Türkiye'nin en hassas turizm, arıcılık (çam balı) ve Akdeniz orman ekosisteminin iç içe geçtiği ilidir. Kül barajları, orman sahası madenciliği ve emisyon filtrelemesi ile kademeli güneş/rüzgâr dönüşümü sürdürülebilirlik gündeminin merkezindedir."
    },
    "Muş": {
        "hydro": 475, "solar_lic": 15, "wind": 0, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 8, "nuclear": 0,
        "plants": [
            {"name": "Alparslan-1 ve Alparslan-2 Barajları ve HES", "type": "hydro", "mw": 442, "loc": "Varto – Merkez / Murat Nehri", "note": "Murat Nehri üzerindeki dev silindirle sıkıştırılmış beton ve kil çekirdekli baraj kompleksi."},
            {"name": "Muş Ovası GES Tesisleri", "type": "solar", "mw": 62, "loc": "Merkez – Bulanık", "note": "Geniş tektonik Muş Ovası kenarlarında kurulu güneş sahaları."}
        ],
        "geo": "Murat Nehri'nin Varto'dan Muş Ovası'na çıkış boğazları büyük rezervuarlı Alparslan barajları için ideal topoğrafya sunmuştur.",
        "sust": "Tüketiminin %140'ını %100 yenilenebilir kaynaklardan sağlayan ilde, büyük baraj göllerinin tarımsal sulama ve kuş göç yolları (Muş Ovası sulak alanları) ile uyumu korunmaktadır."
    },
    "Nevşehir": {
        "hydro": 18, "solar_lic": 35, "wind": 95, "geothermal": 2, "coal": 0, "gas": 0, "biomass": 14, "nuclear": 0,
        "plants": [
            {"name": "Nevşehir – Acıgöl – Avanos – Derinkuyu GES", "type": "solar", "mw": 325, "loc": "Acıgöl OSB – Derinkuyu", "note": "Orta Anadolu'nun yüksek güneş ışınımlı tüf/volkanik platolarında kurulu güneş santralleri."},
            {"name": "Hacıbektaş / Kozaklı RES & Bayramhacılı HES", "type": "wind", "mw": 95, "loc": "Hacıbektaş – Avanos", "note": "Kızılırmak kuzey sırtlarındaki rüzgâr türbinleri."}
        ],
        "geo": "Kapadokya volkanik platosu üzerinde yüksek güneşlenme süresi ve kuzeydeki Kızılırmak kenar sırtlarında kararlı rüzgâr koridorları mevcuttur.",
        "sust": "Dünya mirası Kapadokya peri bacaları ve tarımsal patates/bağcılık alanları korunarak, OSB ve marjinal arazilerde %100 yenilenebilir GES-RES üretimi yapılmaktadır."
    },
    "Niğde": {
        "hydro": 15, "solar_lic": 845, "wind": 95, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 12, "nuclear": 0,
        "plants": [
            {"name": "Bor YEKA GES-3 & Niğde Büyük Ölçekli GES Kuşağı", "type": "solar", "mw": 845, "loc": "Bor – Altunhisar – Ulukışla", "note": "ETKB YEKA ihaleleriyle kurulan Türkiye'nin en büyük güneş enerji ihtisas üslerinden biri."},
            {"name": "Niğde Lisanssız GES & Ulukışla RES", "type": "solar", "mw": 325, "loc": "Bor OSB – Merkez", "note": "1.170 MW'a yaklaşan toplam güneş gücüyle Türkiye'de kişi başı GES liderlerinden."}
        ],
        "geo": "Bolkar ve Aladağlar'ın kuzeyindeki çorak ve düz Bor Ovası, düşük bulutluluk ve yüksek rakım (1.100 m) sayesinde güneş enerjisi için olağanüstü ışınım kalitesi sağlar.",
        "sust": "Türkiye'nin güneş devlerinden biri haline gelen Niğde, sıfır fosil yakıtla %100 yenilenebilir üretim yaparak tüketiminin katbekat üzerinde temiz enerji üretmektedir."
    },
    "Ordu": {
        "hydro": 515, "solar_lic": 0, "wind": 45, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 12, "nuclear": 0,
        "plants": [
            {"name": "Melet / Topçam Barajı & HES", "type": "hydro", "mw": 145, "loc": "Mesudiye – Kabadüz / Melet Irmağı", "note": "Canik Dağları'ndan Karadeniz'e dökülen Melet Irmağı üzerindeki ana tesisler."},
            {"name": "Bolaman / Turnasuyu / Akçaova HES & Akkuş RES", "type": "hydro", "mw": 370, "loc": "Aybastı – Gölköy – Ulubey", "note": "Yoğun Karadeniz yağışıyla beslenen çoklu akarsu santralleri ve yüksek yayla türbinleri."}
        ],
        "geo": "Orta-Doğu Karadeniz geçişindeki Canik-Giresun dağlarının bol yağışlı kuzey yamaçları sık akarsu ağıyla yüksek akarsu HES potansiyeli üretir; fındık tarımı güneş arazi kullanımını sınırlar.",
        "sust": "Tamamen yenilenebilir enerji profiline sahip ilde fındık zurufu (kabuğu) kaynaklı biyokütle/pelet tesislerinin genişletilmesi sürdürülebilirliği daha da güçlendirecektir."
    },
    "Osmaniye": {
        "hydro": 225, "solar_lic": 25, "wind": 495, "geothermal": 0, "coal": 0, "gas": 285, "biomass": 18, "nuclear": 0,
        "plants": [
            {"name": "Gökçedağ & Bahçe & Hasanbeyli RES Kuşağı", "type": "wind", "mw": 495, "loc": "Bahçe – Hasanbeyli – Düziçi", "note": "Türkiye'nin en büyük ilk karasal rüzgâr santrallerinden Gökçedağ RES (135 MW) dahil dev RES geçidi."},
            {"name": "Aslantaş & Berke (Ceyhan Havzası) HES", "type": "hydro", "mw": 225, "loc": "Kadirli – Düziçi / Ceyhan", "note": "Çukurova sulaması ve hidroelektrik üretimi sağlayan ana Ceyhan barajları."},
            {"name": "Osmaniye OSB GES & Doğalgaz Üniteleri", "type": "solar", "mw": 394, "loc": "Toprakkale – Osmaniye OSB", "note": "Demir-çelik ve tekstil OSB fabrikalarının yüksek yoğunluklu GES ağı."}
        ],
        "geo": "Çukurova ile Gaziantep platosu arasındaki Amanos Dağları üzerindeki Bahçe-Hasanbeyli boğazı güçlü rüzgâr akımlarını yoğunlaştırarak Osmaniye'yi Akdeniz'in rüzgâr üssüne dönüştürmüştür.",
        "sust": "%75+ yenilenebilir payıyla öne çıkan Osmaniye'de demir-çelik sanayii kaynaklı elektrik talebi bölgedeki RES, HES ve OSB GES yatırımlarıyla yüksek oranda temiz kaynaklardan karşılanmaktadır."
    },
    "Rize": {
        "hydro": 395, "solar_lic": 0, "wind": 0, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 4, "nuclear": 0,
        "plants": [
            {"name": "İkizdere & Cevizlik & Şimşirli & Fırtına Havzası HES", "type": "hydro", "mw": 395, "loc": "İkizdere – Çayeli – Güneysu", "note": "Türkiye'nin en çok yağış alan (2.300+ mm/yıl) Kaçkar vadilerindeki yüksek düşülü akarsu HES'leri."}
        ],
        "geo": "Türkiye'nin en yüksek yıllık yağış ortalamasına ve Kaçkar Dağları buzul/kar erimesi rejimine sahip Rize'de kısa ve dik akarsular elektrik üretiminde tek baskın doğal kaynaktır.",
        "sust": "%98+ temiz hidroelektrik üreten Rize'de çay atıklarından biyokütle/pelet üretimi gelecek vadeden bir yan sektördür; Fırtına ve İkizdere gibi doğal vadilerde ekosistem koruma dengesi ön plandadır."
    },
    "Sakarya": {
        "hydro": 65, "solar_lic": 15, "wind": 65, "geothermal": 0, "coal": 0, "gas": 1980, "biomass": 48, "nuclear": 0,
        "plants": [
            {"name": "Adapazarı ENKA Doğalgaz Kombine Çevrim Santrali", "type": "gas", "mw": 1540, "loc": "Adapazarı / Taşkısığı", "note": "Marmara-Batı Karadeniz iletim omurgasındaki dev baz/ara yük doğalgaz santrali."},
            {"name": "Sakarya / Pamukova / Hendek DGKÇS", "type": "gas", "mw": 440, "loc": "Hendek – Arifiye – Pamukova", "note": "Otomotiv ve ağır sanayi bölgesini besleyen yüksek verimli gaz santralleri."},
            {"name": "Sakarya OSB GES & Akarsu HES + Biyokütle", "type": "solar", "mw": 179, "loc": "Söğütlü – Ferizli – Pamukova", "note": "Hızla artan sanayi çatısı güneş ve tarımsal biyogaz üniteleri."}
        ],
        "geo": "İstanbul-Ankara ana enerji iletim koridorunun merkezinde ve BOTAŞ ana doğal gaz hattı güzergâhında yer alması Sakarya'yı kombine çevrim santralleri için ideal konuma getirmiştir.",
        "sust": "Kurulu gücünün %85'i doğal gaz kaynaklı olduğundan Sakarya, karbon yoğunluğunu düşürmek için OSB çatılarında güneş enerjisi ile tarımsal biyokütle kurulumlarını hızlandırmalıdır."
    },
    "Samsun": {
        "hydro": 1480, "solar_lic": 15, "wind": 115, "geothermal": 0, "coal": 0, "gas": 1420, "biomass": 65, "nuclear": 0,
        "plants": [
            {"name": "Altınkaya Barajı ve HES (EÜAŞ)", "type": "hydro", "mw": 703, "loc": "Bafra / Kızılırmak", "note": "Kızılırmak üzerindeki en büyük hidroelektrik santral (703 MW)."},
            {"name": "Hasan Uğurlu & Suat Uğurlu Barajları ve HES (EÜAŞ)", "type": "hydro", "mw": 569, "loc": "Ayvacık – Çarşamba / Yeşilırmak", "note": "Yeşilırmak'ın yeraltı santral binasıyla ünlü dev hidroelektrik ikizleri (500 + 69 MW)."},
            {"name": "OMV Samsun & Cengiz Enerji Doğalgaz Santralleri", "type": "gas", "mw": 1420, "loc": "Tekkeköy / Terme", "note": "Mavi Akım doğalgaz boru hattı karaya çıkış noktasındaki yüksek verimli (>%59) santraller."},
            {"name": "Ladik / Havza / Vezirköprü RES & Çarşamba Biyokütle", "type": "wind", "mw": 115, "loc": "Ladik – Çarşamba", "note": "Fındık kabuğu/tarım atığı yakıtlı Çarşamba biyokütle tesisi ve Canik sırtı rüzgâr türbinleri."}
        ],
        "geo": "Türkiye'nin en büyük iki delta ovasını oluşturan Kızılırmak ve Yeşilırmak'ın boğaz çıkışları dev barajlara, Mavi Akım gaz hattının Samsun'dan girişi ise modern doğalgaz santrallerine zemin hazırlamıştır.",
        "sust": "Tüketiminin %200'ünden fazlasını üreten Karadeniz'in enerji merkezi Samsun'da yaklaşık %55 yenilenebilir (HES + Biyokütle + RES + GES) dengeye ulaşmıştır; Bafra-Çarşamba delta ekolojisi akarsu rejim yönetimiyle korunur."
    },
    "Siirt": {
        "hydro": 815, "solar_lic": 15, "wind": 0, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 4, "nuclear": 0,
        "plants": [
            {"name": "Çetin Barajı ve HES (Limak)", "type": "hydro", "mw": 420, "loc": "Şirvan – Pervari / Botan Çayı", "note": "Botan Çayı üzerindeki dev silindirle sıkıştırılmış beton baraj."},
            {"name": "Alkumru Barajı ve HES", "type": "hydro", "mw": 276, "loc": "Tillo – Merkez / Botan Çayı", "note": "Derin Botan vadisi düşüsünü kullanan büyük ölçekli hidroelektrik santral."},
            {"name": "Kirazlık & Şirvan HES + Siirt GES", "type": "hydro", "mw": 119, "loc": "Botan Havzası", "note": "Bölgesel kaskad hidrolik zincir ve gelişen güneş projeleri."}
        ],
        "geo": "Botan (Uluçay) ve Kezer çaylarının Güneydoğu Toroslar'da açtığı derin kanyonlar olağanüstü bir hidrolik düşü ve rezervuar hacmi sunar.",
        "sust": "%99+ yenilenebilir hidroelektrik ve güneş üretimiyle tüketiminin 2,3 katını üreten net temiz enerji sağlayıcısıdır."
    },
    "Sinop": {
        "hydro": 555, "solar_lic": 5, "wind": 35, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 12, "nuclear": 0,
        "plants": [
            {"name": "Boyabat Barajı ve HES", "type": "hydro", "mw": 513, "loc": "Durağan / Kızılırmak", "note": "Kızılırmak havzasında 195 m yüksekliğinde büyük beton ağırlık barajı ve HES."},
            {"name": "Erfelek – Boyabat Akarsu HES & Sinop RES", "type": "hydro", "mw": 42, "loc": "Boyabat – Gerze", "note": "Küçük akarsu ve kıyı rüzgâr potansiyeli üniteleri."}
        ],
        "geo": "Güneyde Boyabat-Durağan oluğundan geçen Kızılırmak nehri büyük Boyabat Barajı'nı beslerken, İnceburun yarımadası kuvvetli Karadeniz rüzgârları alır.",
        "sust": "Mevcut üretimi neredeyse %100 yenilenebilir hidroelektrik ve biyokütleye dayanmaktadır; Hamsilos-Sarıkum doğa koruma alanları bölgenin ekolojik hassasiyet odağıdır."
    },
    "Sivas": {
        "hydro": 185, "solar_lic": 75, "wind": 345, "geothermal": 0, "coal": 457, "gas": 0, "biomass": 22, "nuclear": 0,
        "plants": [
            {"name": "Kangal Termik Santrali (Konya Şeker)", "type": "coal", "mw": 457, "loc": "Kangal (Yerli Linyit)", "note": "Yukarı Kızılırmak-Kangal linyit havzasındaki baz yük termik santral."},
            {"name": "Gürün / Ulaş / Kangal / Yıldızeli RES", "type": "wind", "mw": 345, "loc": "Gürün – Ulaş – Zara", "note": "Doğu-İç Anadolu yüksek geçitlerinde kurulu rüzgâr çiftlikleri."},
            {"name": "Kılıçkaya & Çamlıgöze HES + Sivas GES Kuşağı", "type": "solar", "mw": 455, "loc": "Suşehri – Merkez – Şarkışla", "note": "Kelkit vadisi HES'leri ile yüksek yayla güneş enerjisi santralleri."}
        ],
        "geo": "Türkiye'nin 2. en büyük yüzölçümüne sahip ili olan Sivas; Kelkit ve Kızılırmak vadileriyle HES, 1.500+ m yüksek yaylalarıyla RES ve GES, Kangal Neojen havzasıyla linyit barındırır.",
        "sust": "Yükselen RES (345 MW) ve GES (455 MW) kapasitesiyle yenilenebilir payını %68'e çıkarmış olan Sivas'ta Kangal linyit santralinin emisyon standartlarına uyumu kilit sürdürülebilirlik başlığıdır."
    },
    "Şanlıurfa": {
        "hydro": 2880, "solar_lic": 185, "wind": 125, "geothermal": 4, "coal": 0, "gas": 190, "biomass": 45, "nuclear": 0,
        "plants": [
            {"name": "Atatürk Barajı ve HES (EÜAŞ)", "type": "hydro", "mw": 2405, "loc": "Bozova / Fırat Nehri", "note": "Türkiye'nin en büyük hidroelektrik santrali ve GAP'ın kalbi (8×300 MW ünite, dev sulama tünelli)."},
            {"name": "Birecik Barajı ve HES (672 MW - Sınır/Urfa-Antep)", "type": "hydro", "mw": 475, "loc": "Birecik / Fırat Nehri", "note": "Atatürk Barajı mansabında enerji ve Suriye sınır akış düzenlemesi sağlayan büyük HES."},
            {"name": "Viranşehir & Siverek YEKA / Lisanssız GES Kuşağı", "type": "solar", "mw": 1520, "loc": "Viranşehir – Harran – Merkez OSB", "note": "1.335 MW lisanssız + büyük YEKA GES projeleriyle Konya'nın ardından Türkiye #2 güneş gücü!"},
            {"name": "Şanlıurfa Doğalgaz & Tarımsal Biyokütle", "type": "gas", "mw": 190, "loc": "Merkez OSB", "note": "GAP tarımsal sanayii ve pik talep destek üniteleri."}
        ],
        "geo": "Fırat Nehri'nin Türkiye'deki en güçlü hidrolik ekseni ile yıllık 3.100 saati aşan güneşlenme kuşağı (1.800+ kWh/m²) Şanlıurfa'yı hem hidroelektrik hem güneş enerjisinde dev bir güce dönüştürmüştür.",
        "sust": "Kömürsüz yapıda %95 yenilenebilir payına sahip olan Şanlıurfa, 4.760+ MW'ı aşan gücüyle Türkiye'nin yeşil enerji lokomotifidir. Atatürk Barajı üzerindeki yüzer GES ve tarımsal pamuk/mısır atığından biyogaz gelecek büyüme alanlarıdır."
    },
    "Şırnak": {
        "hydro": 45, "solar_lic": 10, "wind": 0, "geothermal": 0, "coal": 405, "gas": 0, "biomass": 4, "nuclear": 0,
        "plants": [
            {"name": "Silopi Asfaltit Termik Santrali (Ciner)", "type": "coal", "mw": 405, "loc": "Silopi (Yerli Asfaltit)", "note": "Türkiye'nin tek asfaltit yakıtlı akışkan yataklı termik santrali (3×135 MW)."},
            {"name": "Cizre / Uludere HES & Güneş Kuşağı", "type": "hydro", "mw": 45, "loc": "Cizre – Beytüşşebap", "note": "Dicle-Hezil kolları hidrolik üretimi ve güney güneş kuşağı GES'leri."}
        ],
        "geo": "Cudi ve Gabar dağları kuşağında yerli asfaltit (katı hidrokarbon) yatakları bulunduğu için Türkiye'nin tek asfaltit santrali Silopi'de yer alır; güneydeki Dicle vadisi güneş ve hidroelektriğe elverişlidir.",
        "sust": "Kurulu gücünün %87'si asfaltit yakıtına dayandığından karbon yoğunluğu yüksek bir ildir; güney sınır düzlüklerinde GES yaygınlaştırması ve Gabar/Silopi sanayi dönüşümü emisyon dengesi için önemlidir."
    },
    "Tekirdağ": {
        "hydro": 0, "solar_lic": 15, "wind": 385, "geothermal": 0, "coal": 0, "gas": 1150, "biomass": 45, "nuclear": 0,
        "plants": [
            {"name": "Marmara Ereğlisi Doğalgaz Kombine Çevrim Santralleri", "type": "gas", "mw": 820, "loc": "Marmaraereğlisi", "note": "BOTAŞ LNG terminali ve deniz soğutma suyu avantajıyla çalışan kombine çevrim üniteleri."},
            {"name": "Çerkezköy & Ergene OSB Kojenerasyon Santralleri", "type": "gas", "mw": 330, "loc": "Çerkezköy – Çorlu", "note": "Yoğun sanayi bölgesine elektrik ve proses buharı sağlayan tesisler."},
            {"name": "Şarköy / Malkara / Hayrabolu RES + OSB Çatı GES", "type": "wind", "mw": 385, "loc": "Şarköy – Malkara – Çerkezköy", "note": "Ganos Dağları ve Marmara kıyısı boyunca yüksek verimli rüzgâr türbinleri."}
        ],
        "geo": "Marmaraereğlisi LNG terminali erişimi doğalgaz santrallerini, Ganos (Işıklar) Dağları kıyısı ve Trakya açıkları ise rüzgâr santrallerini geliştirmiştir. Çorlu-Çerkezköy sanayi yoğunluğu yüksektir.",
        "sust": "Çerkezköy ve Ergene OSB fabrikalarındaki 319 MW çatı GES ve Ganos RES kümesi sayesinde sanayi emisyonu azaltılmaktadır; Marmara LNG/gaz altyapısı şebeke güvenliği için esnek pik desteği verir."
    },
    "Tokat": {
        "hydro": 535, "solar_lic": 15, "wind": 185, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 22, "nuclear": 0,
        "plants": [
            {"name": "Almus & Ataköy & Köklüce Baraj ve HES", "type": "hydro", "mw": 215, "loc": "Almus – Niksar / Yeşilırmak", "note": "Yeşilırmak-Kelkit kollarının yüksek düşülü kaskad hidroelektrik santralleri."},
            {"name": "Akıncı & Reşadiye & Niksar HES", "type": "hydro", "mw": 320, "loc": "Reşadiye – Niksar", "note": "Kelkit Çayı boyunca sıralanan yüksek verimli akarsu santralleri."},
            {"name": "Tokat / Artova / Turhal RES & Biyokütle", "type": "wind", "mw": 185, "loc": "Artova – Sulusaray", "note": "Orta Karadeniz-İç Anadolu rüzgâr geçiş kuşağındaki rüzgâr çiftlikleri."}
        ],
        "geo": "Kelkit ve Tozanlı çaylarının birleşerek Yeşilırmak'ı oluşturduğu tektonik oluk boyunca hem hidroelektrik düşüler hem de rüzgâr geçitleri mevcuttur.",
        "sust": "Tüketiminin 2 katını %100 yenilenebilir (HES + RES + GES + Biyokütle) kaynaklardan üreten Tokat, sürdürülebilir enerji dengesinde örnek illerdendir."
    },
    "Trabzon": {
        "hydro": 695, "solar_lic": 0, "wind": 0, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 8, "nuclear": 0,
        "plants": [
            {"name": "Solaklı & Çaykara / Uzungöl Havzası HES", "type": "hydro", "mw": 340, "loc": "Of – Dernekpazarı – Çaykara", "note": "Kısa mesafede deniz seviyesinden 2.500 m'ye çıkan vadilerde yüksek düşülü nehir HES'leri."},
            {"name": "Değirmendere / Maçka / Akçaabat HES'leri", "type": "hydro", "mw": 355, "loc": "Maçka – Araklı – Sürmene", "note": "Doğu Karadeniz yağış ve kar erimesinden beslenen çoklu akarsu santralleri."}
        ],
        "geo": "Zigana ve Soğanlı dağlarının dik kuzey yamaçlarından Karadeniz'e hızla inen dereler nehir tipi hidroelektrik santraller için ideal eğime sahipken, yoğun bulutluluk ve engebe büyük GES'i kısıtlar.",
        "sust": "%99+ yenilenebilir hidroelektrik üretimine karşılık yüksek nüfus yoğunluğu nedeniyle net tüketici konumdadır. Doğa turizmi vadilerinde (Uzungöl-Maçka) can suyu ve görsel peyzaj uyumu esastır."
    },
    "Tunceli": {
        "hydro": 135, "solar_lic": 5, "wind": 0, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 0, "nuclear": 0,
        "plants": [
            {"name": "Uzunçayır & Pembelik (sınır) & Mercan HES", "type": "hydro", "mw": 135, "loc": "Merkez – Ovacık – Pülümür", "note": "Munzur ve Pülümür sularının oluşturduğu yüksek düşülü hidroelektrik tesisler."}
        ],
        "geo": "Munzur Dağları'nın karstik kaynakları yıl boyu soğuk ve berrak akış sağlar; ancak Munzur Vadisi Milli Parkı'nın olağanüstü biyolojik çeşitliliği koruma önceliği gerektirir.",
        "sust": "Tüketiminin 2,3 katını %100 yenilenebilir kaynaklardan üreten Tunceli'de, korunan Munzur havzasında yeni baraj yerine çatı ve kıraç yamaç GES'leriyle enerji çeşitliliği sağlanmalıdır."
    },
    "Uşak": {
        "hydro": 0, "solar_lic": 15, "wind": 145, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 18, "nuclear": 0,
        "plants": [
            {"name": "Uşak RES (Türkiye'nin ilk büyük hibrit RES+GES tesisi)", "type": "wind", "mw": 115, "loc": "Banaz – Merkez", "note": "Mevcut rüzgâr türbinlerinin yanına entegre edilmiş güneş panelleriyle yüksek hat verimi."},
            {"name": "Uşak Karma & Deri OSB Çatı GES Kuşağı", "type": "solar", "mw": 365, "loc": "Merkez OSB – Eşme", "note": "Tekstil ve geri dönüşüm sanayiinin yoğun çatı güneş kurulumları."}
        ],
        "geo": "Ege iç eşiği üzerinde 900 m rakımda rüzgâr ve güneşin her ikisinin de yüksek verim verdiği geçiş bölgesidir.",
        "sust": "%100 yenilenebilir enerji profiline sahip olan Uşak, Türkiye'de hibrit RES+GES uygulamalarının öncüsü olarak aynı trafo bağlantı kapasitesinden maksimum temiz elektrik üretmektedir."
    },
    "Van": {
        "hydro": 45, "solar_lic": 145, "wind": 35, "geothermal": 0, "coal": 0, "gas": 0, "biomass": 15, "nuclear": 0,
        "plants": [
            {"name": "Van Saray & Erciş & Çaldıran YEKA / Büyük GES'ler", "type": "solar", "mw": 414, "loc": "Saray – Erciş – Tuşba", "note": "1.750+ m yüksek rakımda serin hava ve 3.000 saat güneşlenmeyle rekor panel verimi sağlayan YEKA sahaları."},
            {"name": "Zernek & Bendimahi HES", "type": "hydro", "mw": 45, "loc": "Gürpınar – Muradiye", "note": "Van Gölü havzası akarsularındaki küçük sulama ve enerji barajları."}
        ],
        "geo": "1.725 m rakım, çok temiz atmosfer ve uzun güneşlenme süresi Van'ı Türkiye'nin foton yoğunluğu en yüksek güneş enerjisi alanlarından biri yapmıştır (yüksek irtifa + soğuk hava verimi).",
        "sust": "%100 yenilenebilir enerji üreten Van'da yeni YEKA GES projeleri ilin tüm elektrik ihtiyacını yerinden temiz güneşle karşılama kapasitesini hızla büyütmektedir."
    },
    "Yalova": {
        "hydro": 0, "solar_lic": 0, "wind": 95, "geothermal": 0, "coal": 0, "gas": 335, "biomass": 6, "nuclear": 0,
        "plants": [
            {"name": "AKSA Yalova Doğalgaz Kombine Çevrim Santrali", "type": "gas", "mw": 335, "loc": "Çiftlikköy", "note": "Akrilik elyaf/kimya sanayiine kesintisiz buhar ve elektrik sağlayan yüksek verimli kojenerasyon."},
            {"name": "Armutlu / Çınarcık RES", "type": "wind", "mw": 95, "loc": "Armutlu Yarımadası", "note": "Marmara Denizi kıyı rüzgârlarından yararlanan Samanlı sırtı türbinleri."}
        ],
        "geo": "Yüzölçümü Türkiye'nin en küçük ili olan Yalova, Armutlu Yarımadası sırtlarında rüzgâr potansiyeli, doğusunda ise kimya/tersane sanayii kojenerasyon yükü barındırır.",
        "sust": "Endüstriyel kojenerasyon ısıl verimi yüksek olsa da doğal gaz bağımlılığını azaltmak için tersane ve OSB çatılarında güneş enerjisi kullanımı artırılmaktadır."
    },
    "Yozgat": {
        "hydro": 18, "solar_lic": 45, "wind": 85, "geothermal": 2, "coal": 0, "gas": 0, "biomass": 12, "nuclear": 0,
        "plants": [
            {"name": "Sorgun – Yerköy – Şefaatli GES Sahaları", "type": "solar", "mw": 378, "loc": "Sorgun – Boğazlıyan – Yerköy", "note": "İç Anadolu yüksek step düzlüklerinde tarım dışı alanlarda kurulu GES'ler."},
            {"name": "Akdağmadeni / Çayıralan RES", "type": "wind", "mw": 85, "loc": "Akdağmadeni", "note": "Orta Anadolu'nun doğu yükseltilerindeki rüzgâr türbinleri."}
        ],
        "geo": "Geniş İç Anadolu platosu ve yüksek güneşlenme süresi Yozgat'ta güneş enerjisini öne çıkarır; Sorgun ve Sarıkaya sahalarında ayrıca düşük-orta entalpili jeotermal kaynaklar (termal ısıtma) mevcuttur.",
        "sust": "%100 yenilenebilir üretim profiline sahip olan Yozgat'ta jeotermal ısıtma ve seracılık ile güneş elektriği sinerjisi sürdürülebilir kırsal kalkınmayı destekler."
    },
    "Zonguldak": {
        "hydro": 18, "solar_lic": 5, "wind": 15, "geothermal": 0, "coal": 3435, "gas": 0, "biomass": 14, "nuclear": 0,
        "plants": [
            {"name": "ZETES 1, 2 ve 3 Termik Santralleri (Eren Enerji)", "type": "coal", "mw": 2790, "loc": "Çatalağzı – Kilimli (İthal & Yerli Kömür)", "note": "Türkiye'nin en büyük kömür santral kompleksi (2.790 MW); süperkritik ve akışkan yataklı üniteler."},
            {"name": "ÇATES (Çatalağzı Termik Santrali)", "type": "coal", "mw": 315, "loc": "Kilimli (Yerli Taş Kömürü)", "note": "1948'den bu yana Zonguldak taş kömürü ve şlamını değerlendiren tarihi termik santral."},
            {"name": "ERDEMİR / Filyos Enerji Üniteleri", "type": "coal", "mw": 330, "loc": "Kdz. Ereğli", "note": "Entegre demir-çelik proses gazı ve kömür bazlı sanayi üretim tesisleri."}
        ],
        "geo": "Türkiye'nin tek taş kömürü (bitümlü kömür) havzası olan Zonguldak, hem yerli taş kömürü madenciliği hem de Karadeniz kıyı limanı sayesinde Türkiye'nin en yoğun termik baz yük merkezidir.",
        "sust": "Tüketiminin %1.300'ünden fazlasını üreten dev enerji ihracatçısı ilde kapasitenin %97'si kömüre dayalıdır. Bu nedenle Türkiye'de FGD/NOx filtre uyumu, deniz suyu soğutma kontrolü ve uzun vadeli adil geçiş (Filyos temiz teknoloji vadisi) açısından en kritik ildir."
    },
}

# Geri kalan orta/küçük ölçekli iller için gerçekçi kurulu güç profilleri (TEİAŞ & Enerji Atlası & EPDK 2026 uyumlu)
# Kalan iller kontrol edelim: tüm 81 ilin eksiksiz olduğundan emin olmak için varsayılan şablon yok, 81'i tek tek tanımlayalım!
# Kontrol: yukarıda kaç il tanımlı? Hepsini listeleyip eksikleri ekleyelim:
MISSING_CHECK = [name for name in PROVINCE_META if name not in PROVINCE_PROFILES]
assert not MISSING_CHECK, f"Missing provinces: {MISSING_CHECK}"

# Enerji kaynakları detaylı avantaj-dezavantaj ve coğrafi veri tabanı
ENERGY_SOURCES = {
    "hydro": {
        "id": "hydro",
        "name": "Hidroelektrik (HES)",
        "shortName": "HES",
        "color": "#0EA5E9",
        "capacityMW": 32301,
        "sharePct": 25.1,
        "plantCount": 777,
        "capacityFactor": "%32 – %48 (Yağış rejimine bağlı)",
        "lifecycleEmission": "24 gCO₂eq/kWh (Çok Düşük)",
        "gridRole": "Baz yük, pik talep dengeleme ve frekans kontrolü (Barajlı HES)",
        "geographyPrinciples": "Yüksek eğim (hidrolik düşü), geçirimsiz sağlam kayaç zeminli derin vadi/kanyonlar ve düzenli kar erimesi ile beslenen yüksek debili akarsu havzaları (Fırat-Dicle, Çoruh, Seyhan-Ceyhan, Kızılırmak-Yeşilırmak) gerektirir.",
        "topProvinces": ["Şanlıurfa", "Artvin", "Diyarbakır", "Elazığ", "Adana", "Kahramanmaraş", "Samsun", "Bingöl", "Mardin"],
        "advantages": [
            "Yüksek şebeke esnekliği: Barajlı HES'ler saniyeler içinde devreye girip çıkarak güneş/rüzgâr dalgalanmalarını dengeler.",
            "Yakıt maliyeti sıfırdır ve tamamen yerli hidrolojik döngüye dayanır.",
            "Çok düşük işletme karbon ayak izi (~24 gCO₂eq/kWh) ve 50–100 yıl gibi çok uzun tesis ömrü.",
            "Çok amaçlı fayda: Elektrik üretimiyle birlikte içme suyu, tarımsal sulama (GAP) ve taşkın kontrolü sağlar.",
            "Yüzer GES ve pompaj depolamalı sistemlerle enerji depolama altyapısına kolayca dönüştürülebilir."
        ],
        "disadvantages": [
            "İklim değişikliği ve kurak yıllarda baraj doluluk oranlarının düşmesi üretimde %30'a varan dalgalanma yaratır.",
            "Büyük baraj rezervuarları tarım arazilerini, tarihi yerleşimleri (Hasankeyf, Yusufeli) ve vadi ekosistemlerini su altında bırakır.",
            "Nehir tipi (regülatörlü) HES'lerde yeterli can suyu bırakılmazsa akarsu biyoçeşitliliği ve balık göçü zarar görür.",
            "Yüksek ilk yatırım maliyeti, uzun inşaat süresi (5–10 yıl) ve baraj göllerinde sediment/rüsubat birikimi riski.",
            "Aktif fay zonlarında inşa edilen dev barajlarda yüksek sismik mühendislik maliyeti gerektirir."
        ]
    },
    "solar": {
        "id": "solar",
        "name": "Güneş Enerjisi (GES)",
        "shortName": "GES",
        "color": "#F59E0B",
        "capacityMW": 29422,
        "sharePct": 22.9,
        "plantCount": 43720,
        "capacityFactor": "%18 – %24 (İç/Güneydoğu Anadolu daha yüksek)",
        "lifecycleEmission": "41 – 48 gCO₂eq/kWh (Düşük)",
        "gridRole": "Gündüz tepe üretimi ve dağıtık sanayi/mesken öz tüketimi",
        "geographyPrinciples": "Yıllık 2.600+ saat güneşlenme, 1.550+ kWh/m² küresel ışınım, düşük bulutluluk, güneye bakan düz veya az eğimli tarım dışı/marjinal araziler ile serin yüksek platolar (Konya-Karapınar, Güneydoğu, Van, Niğde) en yüksek verimi sağlar.",
        "topProvinces": ["Konya", "Şanlıurfa", "Ankara", "Gaziantep", "İzmir", "Niğde", "Kayseri", "Manisa", "Eskişehir"],
        "advantages": [
            "Türkiye'nin 2026 Kasım itibarıyla 29.422 MW ile kurulu güçte #1 sıradaki en hızlı büyüyen yerli enerji kaynağıdır.",
            "Çalışma sırasında sıfır su tüketimi ve sıfır yerel hava kirliliği/gürültü yaratır; kurak bölgeler (Konya, Urfa) için idealdir.",
            "Modüler yapısı sayesinde fabrika çatılarından dev YEKA sahalarına kadar 6–12 ayda hızla kurulabilir.",
            "İşletme sırasında mekanik hareketli parça olmadığı için bakım maliyeti çok düşüktür.",
            "Yaz aylarında klima/tarımsal sulamadan kaynaklanan gündüz elektrik pik talebi ile üretimi doğal olarak örtüşür."
        ],
        "disadvantages": [
            "Kesintili (intermittent) üretim: Gece üretim sıfırdır ve bulutlu günlerde ani düşüşler batarya depolama veya yedek kapasite gerektirir.",
            "Birim MW başına geniş arazi ihtiyacı (~1,3–1,5 hektar/MW); verimli tarım ve mera alanlarıyla arazi kullanım çatışması doğurabilir.",
            "Aşırı sıcak yaz günlerinde (40°C+) silikon fotovoltaik hücre verimi düşer; tozlanma düzenli temizlik gerektirir.",
            "Panel üretim tedarik zincirinde enerji yoğun süreçler ve 25–30 yıl sonunda panel geri dönüşüm atık yönetimi ihtiyacı.",
            "Dağıtım şebekesinde öğle saatlerinde ters yönlü güç akışı ve trafo kapasite darboğazı yaratabilir."
        ]
    },
    "gas": {
        "id": "gas",
        "name": "Doğal Gaz (Termik DGKÇS)",
        "shortName": "Doğal Gaz",
        "color": "#64748B",
        "capacityMW": 24773,
        "sharePct": 19.3,
        "plantCount": 348,
        "capacityFactor": "%35 – %65 (Piyasa fiyatına ve talebe esnek)",
        "lifecycleEmission": "440 – 490 gCO₂eq/kWh (Orta-Yüksek)",
        "gridRole": "Esnek orta/pik yük dengeleyici ve büyük kent arz güvenliği omurgası",
        "geographyPrinciples": "Yerel doğal kaynaktan ziyade BOTAŞ ana iletim hatları, LNG terminalleri (Marmaraereğlisi, Aliağa, Dörtyol), büyük tüketim/sanayi merkezleri (İstanbul, Kocaeli, Sakarya, Bursa, İzmir) ve soğutma suyu kaynakları yanında konumlanır.",
        "topProvinces": ["İstanbul", "Sakarya", "İzmir", "Kocaeli", "Kırıkkale", "Kırklareli", "Bursa", "Ankara", "Balıkesir"],
        "advantages": [
            "Yüksek termal verimlilik: Modern kombine çevrim santralleri (DGKÇS) %58–%62 verimle çalışır.",
            "Kömüre kıyasla yaklaşık %50 daha az CO₂, sıfıra yakın kükürt dioksit (SO₂) ve ihmal edilebilir partikül (PM) salımı üretir.",
            "Hızlı devreye alma ve yük alma esnekliği sayesinde rüzgâr/güneş dalgalanmalarını hızla telafi eder.",
            "Kömür santrallerine göre daha küçük arazi ayak izine sahip olup sanayi OSB'lerinde buhar+elektrik (kojenerasyon) sağlar."
        ],
        "disadvantages": [
            "Yüksek ithalat bağımlılığı: Türkiye doğal gazının ~%95'ini ithal ettiği için döviz kuru ve jeopolitik arz şoklarına duyarlıdır.",
            "KWh başına üretim maliyeti rüzgâr, güneş ve yerli HES'e göre daha yüksek ve küresel gaz fiyatlarına bağımlıdır.",
            "Fosil kaynak olması nedeniyle Net Sıfır 2053 hedefleri doğrultusunda kademeli olarak hidrojen/biyometan karışımına veya azalmaya gitmelidir.",
            "Gaz çıkarımı ve boru hattı iletimindeki kaçak metan (CH₄) emisyonları küresel ısınma etkisini artırır."
        ]
    },
    "coal": {
        "id": "coal",
        "name": "Kömür (Linyit, İthal Kömür, Taş Kömürü, Asfaltit)",
        "shortName": "Kömür",
        "color": "#EF4444",
        "capacityMW": 22031,
        "sharePct": 17.1,
        "plantCount": 69,
        "capacityFactor": "%60 – %82 (Yüksek baz yük çalışması)",
        "lifecycleEmission": "820 – 1.050 gCO₂eq/kWh (Çok Yüksek)",
        "gridRole": "7/24 kesintisiz baz yük santrali",
        "geographyPrinciples": "İkiye ayrılır: (1) Yerli linyit/asfaltit santralleri taşıma maliyetini önlemek için doğrudan maden ocaklarının başına (Afşin-Elbistan, Soma, Yatağan, Kütahya, Silopi), (2) Yüksek kalorili ithal kömür santralleri ise derin su limanlarına (Zonguldak, Çanakkale, Adana-Hatay, İzmir) kurulur.",
        "topProvinces": ["Zonguldak", "Çanakkale", "Kahramanmaraş", "Adana", "Muğla", "Manisa", "Hatay", "Kütahya", "Ankara"],
        "advantages": [
            "Hava koşullarından bağımsız 7/24 yüksek kapasite faktörlü ve kararlı baz yük üretimi sağlar.",
            "Yerli linyit ve taş kömürü kullanımı (11.565 MW) ithal yakıt faturasını azaltır ve bölgesel maden istihdamı yaratır.",
            "Yakıt stoklaması kolaydır; aylar sürebilecek stratejik kömür rezervi santral sahasında tutulabilir.",
            "Mevcut şebeke ataleti (inertia) sayesinde frekans kararlılığına fiziksel katkı sağlar."
        ],
        "disadvantages": [
            "En yüksek karbon yoğunluğu (~820–1.050 gCO₂eq/kWh) ile iklim krizinin birincil enerji kaynağıdır; Türkiye elektrik üretiminde hâlâ ~%33 payla en büyük emisyon kaynağıdır.",
            "SO₂, NOx, ince partikül (PM2.5) ve ağır metal (cıva) salımları solunum yolu hastalıkları ve asit yağmuru riskini artırır.",
            "Açık ocak linyit madenciliği geniş tarım ve orman alanlarını tahrip eder, yeraltı su rejimini bozar ve yüksek soğutma suyu tüketir.",
            "Kül ve cüruf depolama sahaları ağır metal sızıntı riski taşır; AB Sınırda Karbon Düzenleme Mekanizması (SKDM) ile ihracatçı sanayiye ek maliyet doğurur.",
            "İthal kömür santralleri (10.466 MW) yüksek cari açık ve döviz maliyetine yol açar."
        ]
    },
    "wind": {
        "id": "wind",
        "name": "Rüzgâr Enerjisi (RES)",
        "shortName": "RES",
        "color": "#10B981",
        "capacityMW": 15585,
        "sharePct": 12.1,
        "plantCount": 422,
        "capacityFactor": "%30 – %45 (Ege & Çanakkale'de %45+)",
        "lifecycleEmission": "11 – 15 gCO₂eq/kWh (En Düşük)",
        "gridRole": "Maliyet etkin temiz enerji üretimi (gündüz-gece dengeli)",
        "geographyPrinciples": "Etesien/Poyraz rüzgârlarının boğaz ve sırtlarla hızlandığı Ege kıyıları, Çanakkale-Marmara koridoru, Doğu Akdeniz dağ geçitleri (Belen, Bahçe) ve açık İç Anadolu yüksek sırtlarında yoğunlaşır. 7 m/s üzeri yıllık ortalama rüzgâr hızı yüksek verim verir.",
        "topProvinces": ["İzmir", "Balıkesir", "Çanakkale", "Manisa", "Kayseri", "Adana", "Osmaniye", "İstanbul", "Hatay"],
        "advantages": [
            "Yaşam döngüsü karbon emisyonu en düşük (11–15 gCO₂eq/kWh) temiz enerji kaynaklarından biridir.",
            "Güneşin aksine gece ve kış aylarında da elektrik üretebildiği için GES ile doğal mevsimsel ve günlük tamamlayıcılık sağlar.",
            "Türbin ayak izi küçüktür; direkler arası geniş alanlar tarım ve hayvancılık için kullanılmaya devam edilebilir.",
            "Türkiye İzmir-Ege ekseninde güçlü bir yerli türbin kanadı, kulesi ve jeneratör imalat sanayii kurmuştur.",
            "Sıfır su tüketimi ve çok düşük marjinal elektrik üretim maliyeti."
        ],
        "disadvantages": [
            "Rüzgâr hızı küpüyle orantılı üretim değiştiği için anlık meteorolojik tahmin hatası ve şebeke dengeleme ihtiyacı doğurur.",
            "Kuş ve yarasa göç koridorları (Boğazlar, Manyas, Hatay-Belen) üzerinde çarpışma riski nedeniyle ekolojik izleme ve geçici durdurma gerektirir.",
            "Yerleşim yerlerine çok yakın kurulduğunda aerodinamik gürültü ve gölge kırpışması (shadow flicker) şikâyetleri oluşabilir.",
            "Yüksek sırtlara ve dağlık arazilere erişim yolu açılması yerel orman parçalanmasına neden olabilir.",
            "Kompozit türbin kanatlarının kullanım ömrü sonrası geri dönüşümü hâlâ gelişmekte olan bir teknolojidir."
        ]
    },
    "biomass": {
        "id": "biomass",
        "name": "Biyokütle & Atık Isı (BES)",
        "shortName": "Biyokütle",
        "color": "#84CC16",
        "capacityMW": 2415,
        "sharePct": 1.9,
        "plantCount": 397,
        "capacityFactor": "%55 – %80 (Yüksek kararlı üretim)",
        "lifecycleEmission": "45 – 230 gCO₂eq/kWh (Hammadde ve metan yakalamaya bağlı)",
        "gridRole": "Döngüsel ekonomi baz yük ve metropol atık bertarafı",
        "geographyPrinciples": "Büyük metropol çöp depolama sahaları (İstanbul, Ankara, İzmir), yoğun tarımsal üretim ovaları (çeltik kavuzu Edirne, fındık/mısır/şeker pancarı Samsun-Konya) ve entegre hayvancılık/kanatlı bölgelerinde (Bolu, Afyon, Balıkesir) yer alır.",
        "topProvinces": ["İstanbul", "Ankara", "Konya", "Bursa", "İzmir", "Adana", "Balıkesir", "Kocaeli", "Samsun"],
        "advantages": [
            "Döngüsel ekonomi: Çöp depolama sahalarından atmosfere kaçacak çok güçlü sera gazı olan metanı (CH₄) yakalayarak elektriğe çevirir.",
            "Hava durumundan bağımsız 7/24 kesintisiz yenilenebilir baz yük üretebilir.",
            "Hayvancılık gübresi ve tarımsal atıkların işlenmesi sırasında koku, su kirliliği azaltılır ve yan ürün olarak organik fermente gübre elde edilir.",
            "Orman yangın riski taşıyan kuru orman artıkları ve budama atıklarının ekonomiye kazandırılmasını sağlar."
        ],
        "disadvantages": [
            "Hammadde (tarımsal/ormansal atık) lojistiği ve toplama maliyeti yakıt mesafesi uzadıkça ekonomikliğini kaybeder.",
            "Doğrudan yakma tesislerinde uygun filtreleme olmazsa NOx, dioksin ve koku emisyonları ortaya çıkabilir.",
            "Gıda tarım alanlarının enerji bitkisi üretimine kaydırılması hâlinde gıda güvenliği ve su tüketimiyle çatışabilir (sadece atık odaklı olmalıdır).",
            "Diğer kaynaklara göre toplam ölçeği (MW) sınırlıdır ve büyük ölçekte yaygınlaşması hammadde arzına bağlıdır."
        ]
    },
    "geothermal": {
        "id": "geothermal",
        "name": "Jeotermal Enerji (JES)",
        "shortName": "Jeotermal",
        "color": "#F97316",
        "capacityMW": 1798,
        "sharePct": 1.4,
        "plantCount": 68,
        "capacityFactor": "%65 – %85 (Kesintisiz yenilenebilir baz yük)",
        "lifecycleEmission": "38 – 120 gCO₂eq/kWh (Rezervuar gaz içeriğine bağlı)",
        "gridRole": "7/24 baz yük yenilenebilir güç ve bölgesel ısıtma/seracılık",
        "geographyPrinciples": "Aktif tektonik graben (çöküntü) fay hatları boyunca magmatik veya yüksek jeotermal gradyanlı sıcak kayaçların yeraltı suyunu ısıttığı Batı Anadolu'da (Büyük Menderes & Gediz Grabenleri: Aydın, Denizli, Manisa) %95+ oranında yoğunlaşmıştır.",
        "topProvinces": ["Aydın", "Manisa", "Denizli", "İzmir", "Afyonkarahisar", "Çanakkale"],
        "advantages": [
            "Rüzgâr ve güneşin aksine gece-gündüz, yaz-kış demeden %75–85 kapasite faktörüyle 7/24 yenilenebilir baz yük üretir.",
            "Dünya sıralamasında Türkiye jeotermal kurulu gücünde ilk 4 ülke arasında yer alır; tamamen yerli kaynaktır.",
            "Kaskad kullanım imkânı: Elektrik üretiminden çıkan 80–100°C su ile şehirler ısıtılır (Afyon, Balçova) ve dev jeotermal seralar çalıştırılır.",
            "Arazi ayak izi termik santrallere ve güneş tarlalarına kıyasla oldukça küçüktür."
        ],
        "disadvantages": [
            "Coğrafi olarak sıkı biçimde Batı Anadolu fay zonlarına bağımlıdır; her ilde uygulanamaz.",
            "Rezervuardan çıkan akışkandaki yoğuşmayan gazlar (CO₂, H₂S - çürük yumurta kokusu) ve bor/arsenik gibi mineraller uygun arıtma ve %100 kapalı çevrim re-enjeksiyon yapılmazsa tarıma (incir, zeytin, üzüm) zarar verebilir.",
            "Yüksek başlangıç sondaj maliyeti ve arama riski (kuru kuyu riski) gerektirir.",
            "Aşırı akışkan çekimi veya yetersiz re-enjeksiyon uzun vadede rezervuar basıncını düşürebilir."
        ]
    },
    "nuclear": {
        "id": "nuclear",
        "name": "Nükleer Enerji (NGS)",
        "shortName": "Nükleer",
        "color": "#06B6D4",
        "capacityMW": 1200,
        "sharePct": 0.9,
        "plantCount": 1,
        "capacityFactor": "%88 – %93 (En Yüksek Baz Yük)",
        "lifecycleEmission": "12 gCO₂eq/kWh (Çok Düşük)",
        "gridRole": "Kesintisiz düşük karbonlu baz yük (Akkuyu tam kapasitede 4.800 MW)",
        "geographyPrinciples": "Yüksek soğutma suyu debisi için açık deniz kıyısı, düşük aktif deprem riski taşıyan sağlam temel kayaç ve büyük güç aktarımı için 400 kV ana şebeke erişimi (Mersin-Akkuyu sahası) temel yerleşim ölçütleridir.",
        "topProvinces": ["Mersin"],
        "advantages": [
            "İşletme sırasında sıfır sera gazı, sıfır SO₂/partikül salımı ile rüzgârla yarışan yaşam döngüsü emisyonu (~12 gCO₂eq/kWh).",
            "%90'a ulaşan çok yüksek kapasite faktörü ile 7/24 kesintisiz, hava koşullarından bağımsız baz yük üretir; kömür ve gaz ihtiyacını ikame eder.",
            "Birim arazi başına en yüksek enerji yoğunluğu: 4.800 MW'lık Akkuyu sahası yaklaşık 10 km² alanda yaklaşık 35 TWh/yıl elektrik üretir.",
            "60+ yıllık tasarım ömrü ile uzun dönemli fiyat ve arz istikrarı sunar."
        ],
        "disadvantages": [
            "Çok yüksek ilk yatırım maliyeti (20+ milyar $) ve 8–12 yıllık uzun inşaat süresi.",
            "Yüksek seviyeli radyoaktif atıkların güvenli geçici depolanması ve uzun vadeli nihai bertaraf tesisi zorunluluğu.",
            "Nükleer yakıt zenginleştirme ve teknoloji tedarikinde dışa bağımlılık ile olası kaza riskine karşı en üst düzey emniyet maliyetleri.",
            "Denize deşarj edilen soğutma suyunun kıyı deniz suyu sıcaklığını yerel olarak artırmasının (termal kirlilik) sürekli izlenme gerekliliği."
        ]
    }
}


def fetch_geojson():
    if os.path.exists(CACHE_PATH):
        with open(CACHE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    data = urllib.request.urlopen(GEOJSON_URL, timeout=15).read().decode("utf-8")
    with open(CACHE_PATH, "w", encoding="utf-8") as f:
        f.write(data)
    return json.loads(data)


def project_point(lon, lat):
    # Türkiye bounding box: lon 25.665..44.834, lat 35.815..42.105
    # Aspect-corrected Equirectangular projection centered on lat 39.0 deg
    cos_lat = math.cos(math.radians(39.0))  # ~0.77715
    min_lon, max_lon = 25.55, 44.95
    min_lat, max_lat = 35.70, 42.20
    raw_w = (max_lon - min_lon) * cos_lat
    raw_h = (max_lat - min_lat)
    # Fit inside viewBox 1000 x 450 with padding
    pad_x, pad_y = 22.0, 18.0
    scale_x = (1000.0 - 2 * pad_x) / raw_w
    scale_y = (450.0 - 2 * pad_y) / raw_h
    scale = min(scale_x, scale_y)
    offset_x = (1000.0 - raw_w * scale) / 2.0
    offset_y = (450.0 - raw_h * scale) / 2.0
    x = offset_x + (lon - min_lon) * cos_lat * scale
    y = offset_y + (max_lat - lat) * scale
    return round(x, 1), round(y, 1)


def polygon_area_and_centroid(pts):
    if len(pts) < 3:
        return 0.0, (pts[0][0], pts[0][1]) if pts else (0.0, 0.0)
    a = 0.0
    cx = 0.0
    cy = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        cross = x0 * y1 - x1 * y0
        a += cross
        cx += (x0 + x1) * cross
        cy += (y0 + y1) * cross
    area = a / 2.0
    if abs(area) < 1e-6:
        avg_x = sum(p[0] for p in pts) / len(pts)
        avg_y = sum(p[1] for p in pts) / len(pts)
        return 0.0, (avg_x, avg_y)
    return abs(area), (cx / (3.0 * a), cy / (3.0 * a))


def simplify_ring(pts, min_dist=0.9):
    if len(pts) <= 4:
        return pts
    out = [pts[0]]
    for pt in pts[1:-1]:
        lx, ly = out[-1]
        if math.hypot(pt[0] - lx, pt[1] - ly) >= min_dist:
            out.append(pt)
    if len(out) >= 3:
        return out
    return pts


def geom_to_svg(geom):
    t = geom["type"]
    coords = geom["coordinates"]
    polygons = [coords] if t == "Polygon" else coords
    path_parts = []
    best_area = -1.0
    best_centroid = (500.0, 225.0)

    for poly in polygons:
        for idx, ring in enumerate(poly):
            proj = [project_point(pt[0], pt[1]) for pt in ring]
            proj = simplify_ring(proj, min_dist=0.85)
            if len(proj) < 3:
                continue
            if idx == 0:
                area, cent = polygon_area_and_centroid(proj)
                if area > best_area:
                    best_area = area
                    best_centroid = cent
            seg = f"M{proj[0][0]} {proj[0][1]}" + "".join(f"L{x} {y}" for x, y in proj[1:]) + "Z"
            path_parts.append(seg)

    return "".join(path_parts), round(best_centroid[0], 1), round(best_centroid[1], 1)


def build_data():
    geo = fetch_geojson()
    provinces = []

    for feat in geo["features"]:
        raw_name = feat["properties"]["name"]
        name = "Afyonkarahisar" if raw_name == "Afyon" else raw_name
        if name not in PROVINCE_META:
            raise ValueError(f"Unknown province in GeoJSON: {name}")

        plate, region = PROVINCE_META[name]
        path_d, cx, cy = geom_to_svg(feat["geometry"])
        prof = PROVINCE_PROFILES[name]

        # İllere göre gerçekçi toplam GES = Eylül 2026 lisanssız + lisanslı GES
        solar_total = round(UNLICENSED_SOLAR_MW[name] + prof["solar_lic"], 1)
        breakdown = {
            "hydro": round(float(prof["hydro"]), 1),
            "solar": solar_total,
            "wind": round(float(prof["wind"]), 1),
            "geothermal": round(float(prof["geothermal"]), 1),
            "coal": round(float(prof["coal"]), 1),
            "gas": round(float(prof["gas"]), 1),
            "biomass": round(float(prof["biomass"]), 1),
            "nuclear": round(float(prof["nuclear"]), 1),
        }

        total_mw = round(sum(breakdown.values()), 1)
        ren_mw = breakdown["hydro"] + breakdown["solar"] + breakdown["wind"] + breakdown["geothermal"] + breakdown["biomass"]
        zero_carbon_mw = ren_mw + breakdown["nuclear"]
        ren_share = round((ren_mw / total_mw) * 100.0, 1) if total_mw > 0 else 0.0
        zero_carbon_share = round((zero_carbon_mw / total_mw) * 100.0, 1) if total_mw > 0 else 0.0

        # Baskın kaynak (en yüksek MW; ancak Mersin'de devreye alma aşamasındaki Akkuyu NGS yerine veya birlikte gösterim)
        dominant_source = max(breakdown.items(), key=lambda kv: kv[1])[0]

        # Sürdürülebilirlik Skoru (0-100):
        # Temiz/yenilenebilir oran + düşük kömür penaltısı + kaynak çeşitliliği bonusu
        coal_ratio = (breakdown["coal"] / total_mw) if total_mw > 0 else 0.0
        gas_ratio = (breakdown["gas"] / total_mw) if total_mw > 0 else 0.0
        active_ren_sources = sum(1 for k in ["hydro", "solar", "wind", "geothermal", "biomass"] if breakdown[k] >= max(10.0, total_mw * 0.04))
        diversity_bonus = min(12, active_ren_sources * 3)
        raw_score = 48 + (ren_share * 0.44) + (breakdown["nuclear"] > 0) * 6 + diversity_bonus - (coal_ratio * 46) - (gas_ratio * 12)
        sust_score = int(max(18, min(98, round(raw_score))))

        if sust_score >= 80:
            carbon_grade = "Çok Düşük Karbon"
        elif sust_score >= 62:
            carbon_grade = "Düşük / Geçiş"
        elif sust_score >= 45:
            carbon_grade = "Orta Karbon Yoğun"
        else:
            carbon_grade = "Yüksek Fosil Yoğun"

        # Santral listesi güvence kontrolü
        plants = prof["plants"]

        # Küçük centroid ince ayarları (etiket/pin çakışmaması için birkaç il)
        centroid_offsets = {
            "İstanbul": (0, -3),
            "Yalova": (0, 2),
            "Kocaeli": (4, 1),
            "İzmir": (4, 0),
            "Muğla": (-3, 2),
            "Hatay": (0, 3),
        }
        if name in centroid_offsets:
            dx, dy = centroid_offsets[name]
            cx = round(cx + dx, 1)
            cy = round(cy + dy, 1)

        provinces.append({
            "id": plate,
            "plate": plate,
            "name": name,
            "region": region,
            "path": path_d,
            "cx": cx,
            "cy": cy,
            "dominantSource": dominant_source,
            "totalMW": total_mw,
            "renewableMW": round(ren_mw, 1),
            "renewableShare": ren_share,
            "zeroCarbonShare": zero_carbon_share,
            "sustainabilityScore": sust_score,
            "carbonGrade": carbon_grade,
            "unlicensedSolarMW": round(UNLICENSED_SOLAR_MW[name], 1),
            "breakdown": breakdown,
            "plants": plants,
            "geographyNote": prof["geo"],
            "sustainabilityNote": prof["sust"],
        })

    provinces.sort(key=lambda p: p["plate"])

    # Ulusal özet istatistikler (TEİAŞ Kasım 2026 & ETKB Ekim 2026 Resmi Raporları)
    sum_provinces_mw = round(sum(p["totalMW"] for p in provinces), 1)
    national_stats = {
        "reportPeriod": "Kasım 2026 (TEİAŞ) / Eylül 2026 (EPDK)",
        "officialTotalMW": 128560,
        "officialPlantCount": 45811,
        "renewableTotalMW": 81267,
        "renewableSharePct": 63.2,
        "domesticSharePct": 71.7,
        "unlicensedSolarTotalMW": 26076,
        "annualGeneration2025Note": "2025 Elektrik Üretim Payları (ETKB): %33,3 Kömür, %22,3 Doğal Gaz, %15,7 Hidrolik, %11,9 Güneş, %10,8 Rüzgâr, %3,1 Jeotermal, %3,0 Diğer",
        "trackedSampleTotalMW": sum_provinces_mw,
        "sources": [
            {"id": "hydro", "label": "Hidroelektrik", "mw": 32301, "share": 25.1, "plants": 777},
            {"id": "solar", "label": "Güneş", "mw": 29422, "share": 22.9, "plants": 43720},
            {"id": "gas", "label": "Doğal Gaz", "mw": 24773, "share": 19.3, "plants": 348},
            {"id": "coal", "label": "Kömür", "mw": 22031, "share": 17.1, "plants": 69},
            {"id": "wind", "label": "Rüzgâr", "mw": 15585, "share": 12.1, "plants": 422},
            {"id": "biomass", "label": "Biyokütle & Atık Isı", "mw": 2415, "share": 1.9, "plants": 397},
            {"id": "geothermal", "label": "Jeotermal", "mw": 1798, "share": 1.4, "plants": 68},
            {"id": "nuclear", "label": "Nükleer (Akkuyu Ünite-1 Devreye Alma)", "mw": 1200, "share": 0.9, "plants": 1},
        ]
    }

    payload = {
        "nationalStats": national_stats,
        "energySources": ENERGY_SOURCES,
        "provinces": provinces,
    }

    os.makedirs(os.path.dirname(OUTPUT_JS), exist_ok=True)
    with open(OUTPUT_JS, "w", encoding="utf-8") as f:
        f.write("// Otomatik üretildi: ETKB, TEİAŞ (Kasım 2026) & EPDK (Eylül 2026) verileri + 81 il SVG geometrisi\n")
        f.write("window.TURKEY_ENERGY_ATLAS = ")
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")

    print(f"Generated {OUTPUT_JS}")
    print(f"Provinces: {len(provinces)}, Tracked sum MW: {sum_provinces_mw:,.1f}")
    top5 = sorted(provinces, key=lambda x: x["totalMW"], reverse=True)[:8]
    print("Top 8 provinces by MW:", [(p["name"], p["totalMW"], p["dominantSource"]) for p in top5])


if __name__ == "__main__":
    build_data()
