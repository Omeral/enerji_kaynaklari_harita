#!/usr/bin/env python3
"""
Türkiye Çok Katmanlı Coğrafya, Enerji ve Sosyo-Ekonomik Atlası
81 İl Nüfus, Tarım, Sanayi/Ekonomi ve Turizm Veri Üreticisi.

Birincil Kaynaklar:
1. T.C. Sanayi ve Teknoloji Bakanlığı — Kalkınma Ajansları GM Bölgesel Veri Platformu (dakaveri.tr)
2. TÜİK (ADNKS 2025, Bitkisel & Hayvansal Üretim 2025, İl Bazında GSYH 2025, Dış Ticaret 2025)
3. T.C. Tarım ve Orman Bakanlığı (TOB), Sanayi ve Teknoloji Bakanlığı (OSBÜK), Kültür ve Turizm Bakanlığı (YİGM 2025-2026)
"""

import csv
import gzip
import html as htmllib
import io
import json
import os
import re
import urllib.request

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ATLAS_JS = os.path.join(ROOT_DIR, "js", "atlas-data.js")
OUTPUT_JS = os.path.join(ROOT_DIR, "js", "sectoral-data.js")

CACHE_FILES = {
    "dakaveri": ("https://dakaveri.tr/assets/data/infografik.csv.gz", "/tmp/dakaveri_infografik.csv.gz"),
    "turizm": ("https://turkiyede.net/turizm", "/tmp/turkiyede_turizm.html"),
    "tarim": ("https://turkiyede.net/tarim", "/tmp/turkiyede_tarim.html"),
    "sanayi": ("https://turkiyede.net/sanayi", "/tmp/turkiyede_sanayi.html"),
    "nufus": ("https://turkiyede.net/nufus-hareketi", "/tmp/turkiyede_nufus.html"),
}

# 81 İl Uzman Coğrafyacı Nitel Profili (Tarım ürünleri, Sanayi dalları, Turizm değerleri ve Coğrafi Bağlam)
PROVINCE_QUALITATIVE = {
    "Adana": {
        "agriSpec": "greenhouse",
        "keyCrops": ["Narenciye (Portakal/Mandalina/Limon)", "Kütlü Pamuk", "Dane Mısır", "Soya & Yerfıstığı"],
        "keyIndustries": ["Tekstil & İplik", "Gıda & İçecek", "Kimya & Plastik", "Enerji & Makine"],
        "tourismType": "gastro",
        "tourismHighlights": ["Taşköprü & Sabancı Merkez Camii", "Varda (Alman) Köprüsü & Kapıkaya Kanyonu", "Anavarza Antik Kenti", "Adana Lezzet Rotası"],
        "geoContext": "Çukurova alüvyal deltası ve Seyhan–Ceyhan sulama sistemleri yıl boyu çoklu ürün deseni sunar; Doğu Akdeniz lojistik konumu tarıma dayalı sanayiyi güçlendirir."
    },
    "Adıyaman": {
        "agriSpec": "grain",
        "keyCrops": ["Tütün", "Badem (#1 Sıralama)", "Antep Fıstığı", "Durum Buğdayı & Pamuk"],
        "keyIndustries": ["Tekstil & Konfeksiyon", "Mermer & Doğal Taş", "Gıda İşleme", "İnşaat Malzemeleri"],
        "tourismType": "culture",
        "tourismHighlights": ["Nemrut Dağı Tümülüsü (UNESCO)", "Cendere Köprüsü & Arsameia", "Perre Antik Kenti", "Atatürk Baraj Gölü Kıyısı"],
        "geoContext": "Güneydoğu Torosları eteklerinden Fırat havzasına inen eğimli araziler badem ve tütünde uzmanlaşırken, Nemrut Dağı UNESCO mirası ilin küresel kültür turizmi simgesidir."
    },
    "Afyonkarahisar": {
        "agriSpec": "livestock",
        "keyCrops": ["Haşhaş", "Vişne", "Patates", "Büyükbaş Süt & Yumurta Tavukçuluğu"],
        "keyIndustries": ["Mermer & Doğal Taş İhracatı", "Et & Sucuk / Gıda İşleme", "Seramik & Yapı Malzemeleri", "Termal Turizm Ekonomisi"],
        "tourismType": "thermal",
        "tourismHighlights": ["Gazlıgöl, Ömer-Gecek & Sandıklı Termal Merkezleri", "Afyonkarahisar Kalesi & Ulu Camii", "Frig Vadisi & Ayazini Kaya Yerleşimleri", "Büyük Taarruz Kocatepe Anıtı"],
        "geoContext": "Ege, Akdeniz ve İç Anadolu kara/demiryolu kavşağındaki konumu gıda ve mermer lojistiğini beslerken, kırıklı tektonik fay hatları Türkiye'nin başkent düzeyinde termal turizm altyapısını oluşturmuştur."
    },
    "Ağrı": {
        "agriSpec": "livestock",
        "keyCrops": ["Şeker Pancarı", "Yem Bitkileri & Arpa", "Mera Hayvancılığı (Büyükbaş/Küçükbaş)", "Geven Balı"],
        "keyIndustries": ["Gıda & Süt İşleme", "Hayvancılık Ürünleri", "Sınır Ticareti & Lojistik (Gürbulak)", "Yapı Malzemeleri"],
        "tourismType": "nature",
        "tourismHighlights": ["İshak Paşa Sarayı (Doğubayazıt)", "Ağrı Dağı Milli Parkı (5.137 m)", "Diyadin Kaplıcaları & Kanyonu", "Meteor Çukuru & Nuh'un Gemisi İzi"],
        "geoContext": "Geniş yüksek yayla meraları (1.600+ m) hayvancılığı temel geçim kaynağı yapar; İshak Paşa Sarayı ve Ağrı Dağı dağcılık/kültür rotasının doğu zirvesidir."
    },
    "Aksaray": {
        "agriSpec": "grain",
        "keyCrops": ["Buğday & Arpa", "Şeker Pancarı", "Dane Mısır & Yonca", "Süt Sığırcılığı"],
        "keyIndustries": ["Otomotiv Yan Sanayi (Ağır Ticari Araç)", "Süt Ürünleri & Gıda", "Tekstil", "Tarım Makineleri"],
        "tourismType": "culture",
        "tourismHighlights": ["Ihlara Vadisi", "Sultanhanı Kervansarayı", "Hasan Dağı & Helvadere", "Aşıklı Höyük & Güzelyurt"],
        "geoContext": "Konya Ovası'nın doğu uzantısında geniş tarım ve hayvancılık potansiyeli sunan il, sanayide kamyon üretimi ve OSB yatırımlarıyla Kapadokya giriş kapısı olarak büyümektedir."
    },
    "Amasya": {
        "agriSpec": "orchard",
        "keyCrops": ["Misket Elması", "Kiraz & Şeftali", "Soğan", "Şeker Pancarı & Besi Hayvancılığı"],
        "keyIndustries": ["Gıda & Et Entegre (Suluova)", "Mermer & Madencilik", "Mobilya & Orman Ürünleri", "Tekstil"],
        "tourismType": "culture",
        "tourismHighlights": ["Yalıboyu Evleri & Kral Kaya Mezarları", "Ferhat ile Şirin Su Kanalı", "Borabay Gölü Tabiat Parkı", "Bayezid Külliyesi"],
        "geoContext": "Yeşilırmak vadisinin korunaklı mikrokliması kaliteli meyveciliği, Suluova ovası ise besi hayvancılığını geliştirmiş; derin vadi yamacı tarihi kent dokusunu korumuştur."
    },
    "Ankara": {
        "agriSpec": "grain",
        "keyCrops": ["Ekmeklik Buğday", "Arpa & Nohut", "Havuç (Beypazarı) & Kavun", "Kuru Soğan & Tiftik Keçisi"],
        "keyIndustries": ["Savunma & Havacılık Sanayii", "Makine & İmalat (OSTİM/İvedik)", "Yazılım, Ar-Ge & Teknoparklar", "Medikal & Elektrik Elektronik"],
        "tourismType": "culture",
        "tourismHighlights": ["Anıtkabir & Kurtuluş Savaşı Müzesi", "Anadolu Medeniyetleri Müzesi & Ankara Kalesi", "Gordion Antik Kenti (UNESCO)", "Beypazarı Tarihi Konakları & Kızılcahamam Termal"],
        "geoContext": "Başkent Ankara, yüksek teknoloji ve savunma sanayiindeki Ar-Ge kümelenmesiyle Türkiye büyümesine en yüksek katkıyı veren illerden biridir; Polatlı–Haymana platoları ise geniş tahıl ambarıdır."
    },
    "Antalya": {
        "agriSpec": "greenhouse",
        "keyCrops": ["Örtü Altı Domates & Biber (#1)", "Avokado, Muz & Tropikal Meyveler", "Narenciye & Nar", "Kesme Çiçekçilik"],
        "keyIndustries": ["Tarım & Seracılık Teknolojileri", "Gıda & İçecek", "Turizm Tedarik & Mobilya", "Yat İmalatı (Serbest Bölge)"],
        "tourismType": "coastal",
        "tourismHighlights": ["Kaleiçi, Aspendos, Perge & Patara Antik Kentleri", "Konyaaltı, Lara, Kemer, Belek, Side & Alanya Kıyıları", "Düden–Kurşunlu–Manavgat Şelaleleri", "Likya Yolu & Tahtalı Teleferik"],
        "geoContext": "Toroslar'ın kuzey rüzgârlarını kesen kalkan etkisi ile Akdeniz güneşi, Antalya'yı hem Türkiye'nin açık ara #1 turizm başkenti hem de örtü altı tarımın merkezi yapmıştır."
    },
    "Ardahan": {
        "agriSpec": "livestock",
        "keyCrops": ["Kafkas Arı Irkı Balı", "Çayır & Mera Otu", "Büyükbaş Et/Süt Hayvancılığı", "Kaşar Peyniri Hammaddesi"],
        "keyIndustries": ["Mandıra & Süt Ürünleri", "Bal Paketleme", "Küçük Ölçekli Gıda", "Sınır Lojistiği (Türkgözü)"],
        "tourismType": "nature",
        "tourismHighlights": ["Çıldır Gölü (Kışın Kızak & Buzda Balık)", "Ardahan Kalesi & Kura Vadisi", "Yalnızçam Kayak Merkezi", "Şeytan Kalesi (Çıldır)"],
        "geoContext": "2.000 m rakımlı yaz yağışlı yüksek plato çayırları kimyasal gübresiz doğal hayvancılık ve coğrafi işaretli Kafkas arı balı için eşsiz bir ekoloji oluşturur."
    },
    "Artvin": {
        "agriSpec": "hazelnut_tea",
        "keyCrops": ["Yaş Çay (Hopa/Arhavi/Borçka)", "Fındık", "Zeytin (Yusufeli Mikroklima)", "Kestane & Kafkas Balı"],
        "keyIndustries": ["Çay İşleme Fabrikaları", "Orman & Kereste Ürünleri", "Madencilik (Bakır)", "Hidroelektrik Altyapı"],
        "tourismType": "nature",
        "tourismHighlights": ["Karagöl (Borçka & Şavşat) Tabiat Parkları", "Maçahel (Camili) Biyosfer Rezerv Alanı (UNESCO)", "Mençuna Şelalesi & Hatila Cam Teras", "Çoruh Rafting & Yaylalar"],
        "geoContext": "Çok dik vadi yamaçları tarla tarımını sınırlarken kıyı kuşağında çay/fındık, iç vadilerde mikroiklim zeytini ve Türkiye'nin ilk UNESCO Biyosfer Rezervi olan Maçahel doğa turizmi öne çıkar."
    },
    "Aydın": {
        "agriSpec": "orchard",
        "keyCrops": ["Kuru & Taze İncir (#1 Dünya Lideri)", "Sofralık & Yağlık Zeytin", "Kestane (#1)", "Kütlü Pamuk & Çilek"],
        "keyIndustries": ["Zeytinyağı & İncir İşleme", "Tarım Makineleri", "Seramik & Maden (Kuvars/Feldspat)", "Tekstil"],
        "tourismType": "coastal",
        "tourismHighlights": ["Kuşadası & Didim Kıyı Turizmi", "Afrodisias Antik Kenti (UNESCO)", "Milet, Priene & Didyma Apollon Tapınağı", "Dilek Yarımadası Milli Parkı"],
        "geoContext": "Büyük Menderes Grabeni'nin verimli alüvyal ovası ve ılıman Ege iklimi incir, kestane ve zeytinde dünya standartlarında kalite yaratırken; kıyı şeridi kruvaziyer ve antik tarih turizmini besler."
    },
    "Balıkesir": {
        "agriSpec": "orchard",
        "keyCrops": ["Zeytin & Zeytinyağı (Ayvalık/Edremit)", "Çeltik (Gönen/Manyas)", "Büyükbaş Süt & Kırmızı Et", "Kanatlı Hayvancılık"],
        "keyIndustries": ["Gıda, Süt & Et Entegre", "Tarım & Hayvancılık Makineleri", "Madencilik (Bor/Bigadiç)", "Kâğıt & Kimya"],
        "tourismType": "coastal",
        "tourismHighlights": ["Ayvalık, Cunda & Şeytan Sofrası", "Kazdağları (İda) Milli Parkı & Güre Termal", "Avşa, Marmara & Erdek Kıyıları", "Kuşcenneti Milli Parkı (Manyas)"],
        "geoContext": "Hem Marmara'ya hem Ege'ye kıyısı olan nadir illerden Balıkesir; Edremit Körfezi zeytinciliği, Güney Marmara hayvancılığı ve Bandırma sanayi limanıyla çok yönlü bir üretim merkezidir."
    },
    "Bartın": {
        "agriSpec": "hazelnut_tea",
        "keyCrops": ["Fındık", "Mısır", "Seracılık & Çilek", "Orman Ürünleri"],
        "keyIndustries": ["Tekstil & Konfeksiyon", "Demir-Çelik & Yapı Malzemeleri", "Kereste & Mobilya", "Gemi/Tekne İmalatı (Kurucaşile)"],
        "tourismType": "nature",
        "tourismHighlights": ["Amasra Kalesi & Tavşan Adası (UNESCO Geçici)", "İnkumu & Güzelcehisar Lav Sütunları", "Küre Dağları Milli Parkı", "Bartın Irmağı & Ahşap Tekne Tersaneleri"],
        "geoContext": "Küre Dağları'nın gür ormanları ahşap tekne ustalığını ve orman ürünleri sanayiini yaşatırken, Amasra yarımadası Batı Karadeniz'in en yoğun kıyı-tarih turizmi odağını oluşturur."
    },
    "Batman": {
        "agriSpec": "grain",
        "keyCrops": ["Buğday & Arpa", "Kırmızı Mercimek", "Antep Fıstığı & Çilek (Sason)", "Mısır & Pamuk"],
        "keyIndustries": ["Petrol Rafinerisi & Petrokimya (TÜPRAŞ)", "Tekstil & Hazır Giyim", "Gıda & Un", "Mermer & Yapı Malzemeleri"],
        "tourismType": "culture",
        "tourismHighlights": ["Hasankeyf Tarihi Kenti & Dicle Vadisi", "Malabadi Köprüsü (Sınır/Silvan hattı)", "Mor Kiryakus Manastırı", "Sason Mereto Dağı & Yaylaları"],
        "geoContext": "Genç ve dinamik nüfus yapısına sahip Batman, Türkiye'nin ilk petrol rafinerisi çevresinde gelişen sanayisi ve tekstil OSB yatırımlarıyla Güneydoğu'nun hızla kentleşen merkezlerindendir."
    },
    "Bayburt": {
        "agriSpec": "livestock",
        "keyCrops": ["Arpa & Buğday", "Yem Bitkileri (Korunga/Fiğ)", "Büyükbaş & Küçükbaş Hayvancılık", "Bal"],
        "keyIndustries": ["Doğal Taş (Bayburt Taşı)", "Süt & Mandıra İşleme", "Un & Yem Sanayii", "Küçük Ölçekli İmalat"],
        "tourismType": "culture",
        "tourismHighlights": ["Baksı Müzesi (Avrupa Konseyi Ödüllü)", "Bayburt Kalesi & Saat Kulesi", "Aydıntepe Yeraltı Şehri", "Kop Dağı Şehitliği & Çoruh Kıyısı"],
        "geoContext": "Türkiye'nin en az nüfuslu ili olan Bayburt, Yukarı Çoruh havzasında yüksek mera hayvancılığına ve dünyaca tanınan Baksı Müzesi etrafında gelişen kültür turizmine sahiptir."
    },
    "Bilecik": {
        "agriSpec": "orchard",
        "keyCrops": ["Şerbetçiotu (#1 Türkiye Tekeli - Pazaryeri)", "Kiraz & Nar", "Domates & Salatalık", "Ayçiçeği"],
        "keyIndustries": ["Seramik & Vitrifiye", "Mermer & Traverten", "Makine & Otomotiv Yan Sanayi", "Gıda"],
        "tourismType": "culture",
        "tourismHighlights": ["Söğüt Ertuğrul Gazi Türbesi", "Şeyh Edebali Külliyesi & Osmanlı Kuruluş Rotası", "Harmankaya Kanyonu Tabiat Parkı", "Pelitözü Gölpark"],
        "geoContext": "Marmara-İç Anadolu geçiş koridorunda yer alan il, yüksek kil/kaolin ve mermer kaynakları sayesinde seramik ve mermer sanayiinde uzmanlaşmış; Osmanlı'nın kuruluş coğrafyası olarak kültür turizmi kazanmıştır."
    },
    "Bingöl": {
        "agriSpec": "livestock",
        "keyCrops": ["Coğrafi İşaretli Bingöl Balı", "Ceviz", "Yem Bitkileri", "Küçükbaş & Büyükbaş Hayvancılık"],
        "keyIndustries": ["Süt & Gıda İşleme", "Yem & Tekstil (SÜTAŞ Entegre)", "Arıcılık Ürünleri", "Yapı Malzemeleri"],
        "tourismType": "nature",
        "tourismHighlights": ["Yüzen Adalar (Solhan)", "Hesarek Kayak Merkezi", "Kös Kaplıcaları", "Buban Bacaları & Kiğı Yaylaları"],
        "geoContext": "Yüksek kar yağışı ve zengin endemik yayla florası Bingöl balını Türkiye'nin en kaliteli ballarından biri kılar; entegre süt yatırımları kırsal ekonomiyi güçlendirmektedir."
    },
    "Bitlis": {
        "agriSpec": "livestock",
        "keyCrops": ["Ahlat Kuru Fasulyesi & Patates", "Ceviz (Adilcevaz)", "Tütün", "Küçükbaş Hayvancılık & Karakovan Balı"],
        "keyIndustries": ["Gıda & Tütün İşleme", "Tekstil Atölyeleri", "Bims / Hafif Yapı Malzemeleri", "Bal & Süt"],
        "tourismType": "culture",
        "tourismHighlights": ["Ahlat Selçuklu Meydan Mezarlığı (UNESCO Geçici)", "Nemrut Krater Gölü & Kalderası", "Tatvan Van Gölü Sahili", "İhlasiye Medresesi & El Aman Hanı"],
        "geoContext": "Van Gölü batı kıyısındaki volkanik topraklar patates, ceviz ve bims madenciliğini desteklerken; Nemrut Kalderası ve Ahlat Selçuklu mirası eşsiz jeoturizm ve tarih turizmi potansiyeli sunar."
    },
    "Bolu": {
        "agriSpec": "livestock",
        "keyCrops": ["Kanatlı Hayvancılık (Etlik Piliç #1)", "Patates & Kuru Fasulye", "Fındık (Kuzey)", "Orman Ürünleri"],
        "keyIndustries": ["Beyaz Et & Gıda Entegre", "Orman Ürünleri & Mobilya", "Cam & Beyaz Eşya Yan Sanayi", "Tekstil"],
        "tourismType": "nature",
        "tourismHighlights": ["Abant Gölü & Gölcük Tabiat Parkı", "Yedigöller Milli Parkı", "Kartalkaya Kayak Merkezi", "Mudurnu & Göynük Tarihi Osmanlı Evleri (Cittaslow)"],
        "geoContext": "İstanbul ve Ankara metropolleri tam ortasındaki konumu, %65'i aşan orman örtüsü ve krater/heyelan gölleri Bolu'yu hem Türkiye'nin beyaz et üretim üssü hem dört mevsim doğa/kış turizmi merkezi yapmıştır."
    },
    "Burdur": {
        "agriSpec": "livestock",
        "keyCrops": ["Süt Sığırcılığı (Yüksek Verim)", "Ceviz & Badem", "Anason & Rezene", "Gül & Lavanta"],
        "keyIndustries": ["Mermer İşleme (Bej Mermer İhracatı)", "Süt & Yem Sanayii", "Silah & Savunma (Küçük Ölçek)", "Makine"],
        "tourismType": "culture",
        "tourismHighlights": ["Sagalassos Antik Kenti (UNESCO Geçici)", "Salda Gölü (Yeşilova)", "Kibyra Antik Kenti & İnsuyu Mağarası", "Lisinia Doğa Projesi"],
        "geoContext": "Göller Yöresi'ndeki kireçtaşı dağları bej mermer sanayiini, verimli polye ovaları yüksek verimli süt hayvancılığını; Salda Gölü ve Sagalassos ise küresel çapta doğa-kültür turizmini besler."
    },
    "Bursa": {
        "agriSpec": "orchard",
        "keyCrops": ["Siyah İncir & Şeftali", "Zeytin (Gemlik/Mudanya)", "Armut & Kestane", "Domates & Biber (Karacabey/Mustafakemalpaşa)"],
        "keyIndustries": ["Otomotiv Ana & Yan Sanayii", "Tekstil, İpek & Konfeksiyon", "Makine & Metal", "Gıda & Mobilya (İnegöl)"],
        "tourismType": "nature",
        "tourismHighlights": ["Uludağ Milli Parkı & Kayak Merkezi", "Bursa & Cumalıkızık (UNESCO)", "İznik Gölü, Ayasofya & Çini Mirası", "Gölyazı & Oylat/Çekirge Termal"],
        "geoContext": "Marmara'nın üretim devlerinden Bursa; otomotiv, tekstil ve İnegöl mobilya kümelenmesini Uludağ eteklerindeki tarımsal çeşitlilik ve UNESCO Osmanlı mirası ile birleştirir."
    },
    "Çanakkale": {
        "agriSpec": "orchard",
        "keyCrops": ["Domates & Salçalık Ürünler", "Şeftali & Elma (Bayramiç Beyazı)", "Zeytin (Ezine/Ayvacık)", "Ezine Peyniri (Süt Hayvancılığı)"],
        "keyIndustries": ["Gıda & Konserve (Dardanel/Salça)", "Seramik (Çan)", "Demir-Çelik (Biga)", "Çimento & Enerji"],
        "tourismType": "culture",
        "tourismHighlights": ["Gelibolu Yarımadası Tarihi Alanı", "Troya Antik Kenti & Müzesi (UNESCO)", "Bozcaada & Gökçeada", "Assos (Behramkale) & Kazdağları"],
        "geoContext": "Boğaz geçişindeki stratejik konumu ağır sanayiyi Biga kıyısına çekerken, rüzgârlı ada/yarımada iklimi kaliteli bağcılık, zeytincilik ve UNESCO mirası Troya–Gelibolu turizmini öne çıkarır."
    },
    "Çankırı": {
        "agriSpec": "grain",
        "keyCrops": ["Buğday & Arpa", "Çeltik (Kızılırmak)", "Kavun", "Kaya Tuzu & Hayvancılık"],
        "keyIndustries": ["Lastik İmalatı (Sumitomo)", "Tuz & Madencilik", "Makine & Metal", "Gıda & Yem"],
        "tourismType": "nature",
        "tourismHighlights": ["Tuz Mağarası (Yeraltı Tuz Şehri)", "Ilgaz Dağı Milli Parkı & Yıldıztepe", "Çankırı Kalesi & Taş Mescit", "Alpsarı Göleti & Yapraklı Yaylası"],
        "geoContext": "Ankara'ya yakın konumda gelişen Yakınkent OSB büyük lastik ve otomotiv yatırımları çekerken, milyon yıllık dev kaya tuzu mağaraları ilin özgün jeoturizm değerini oluşturur."
    },
    "Çorum": {
        "agriSpec": "grain",
        "keyCrops": ["Nohut (Leblebi)", "Buğday & Arpa", "Çeltik (Osmancık)", "Soğan & Ceviz"],
        "keyIndustries": ["Toprak & Tuğla/Kiremit Sanayii", "Değirmen & Gıda Makineleri İhracatı", "Un, Yem & Yumurta", "Metal & Tekstil"],
        "tourismType": "culture",
        "tourismHighlights": ["Hattuşa Hitit Başkenti (UNESCO)", "Yazılıkaya & Alacahöyük", "İncesu Kanyonu & Kargı Yaylaları", "Osmancık Koyunbaba Köprüsü"],
        "geoContext": "Anadolu'da 'Anadolu Kaplanları' sanayileşmesinin öncülerinden Çorum, makine ve toprak sanayii ile ihracat yaparken Hitit başkenti Hattuşa ile dünya tarih mirası taşır."
    },
    "Denizli": {
        "agriSpec": "orchard",
        "keyCrops": ["Çekirdeksiz & Sofralık Üzüm (#1/2)", "Nar & Kekik (#1 Dünya Lideri)", "Pamuk", "Elma & Tütün"],
        "keyIndustries": ["Ev Tekstili & Havlu/Bornoz İhracatı", "Kablo & Bakır İletkenler", "Mermer & Traverten", "Cam & Makine"],
        "tourismType": "thermal",
        "tourismHighlights": ["Pamukkale Travertenleri & Hierapolis (UNESCO)", "Laodikeia & Tripolis Antik Kentleri", "Karahayıt Kırmızı Su Termal", "Kaklık Mağarası & Honaz Dağı"],
        "geoContext": "Büyük Menderes ve Çürüksu vadileri hem dünyanın kekik/tekstilde önemli üretim merkezini hem de UNESCO Dünya Mirası Pamukkale travertenlerini oluşturmuştur."
    },
    "Diyarbakır": {
        "agriSpec": "grain",
        "keyCrops": ["Durum Buğdayı", "Kırmızı Mercimek (#1/2)", "Kütlü Pamuk", "Diyarbakır Karpuzu & Bağcılık"],
        "keyIndustries": ["Tekstil İhtisas & Hazır Giyim", "Mermer & Doğal Taş", "Gıda (Un, Bulgur, Pamuk Yağı)", "İnşaat Malzemeleri"],
        "tourismType": "culture",
        "tourismHighlights": ["Diyarbakır Surları & Hevsel Bahçeleri (UNESCO)", "Ulu Camii & Hasan Paşa Hanı", "On Gözlü Köprü & Zerzevan Kalesi", "Çayönü Neolitik Yerleşimi"],
        "geoContext": "Yukarı Dicle Havzası'nın bazaltik verimli toprakları tahıl, mercimek ve pamukta dev üretim sağlarken; binlerce yıllık Sur ve Hevsel Bahçeleri UNESCO kültürel peyzaj alanıdır."
    },
    "Düzce": {
        "agriSpec": "hazelnut_tea",
        "keyCrops": ["Fındık", "Mısır", "Kestane & Çilek", "Orman Ürünleri"],
        "keyIndustries": ["Otomotiv Yan Sanayi & Tekstil", "Ağaç & Mobilya Sanayii", "Silah & Metal", "Gıda (Fındık İşleme)"],
        "tourismType": "nature",
        "tourismHighlights": ["Akçakoca Kıyıları & Ceneviz Kalesi", "Samandere & Güzeldere Şelaleleri", "Konuralp Prusias ad Hypium Antik Kenti", "Efteni Gölü & Pürenli Yaylası"],
        "geoContext": "TEM Otoyolu üzerinde İstanbul-Ankara arasındaki hızlı ulaşım konumu Düzce OSB'lerini sanayi yatırımlarının cazibe merkezine dönüştürürken, şelaleler ve yaylalar hafta sonu ekoturizmini canlandırır."
    },
    "Edirne": {
        "agriSpec": "grain",
        "keyCrops": ["Çeltik (#1 Türkiye Üretiminin ~%42'si)", "Ayçiçeği", "Buğday", "Kanola & Beyaz Peynir (Süt)"],
        "keyIndustries": ["Çeltik & Yağ Sanayii", "Süt & Edirne Beyaz Peyniri", "Tekstil", "Tarım Makineleri & Lojistik (Kapıkule)"],
        "tourismType": "culture",
        "tourismHighlights": ["Selimiye Camii & Külliyesi (UNESCO)", "Meriç & Tunca Tarihi Köprüleri", "Saros Körfezi (Enez-Keşan)", "Kırkpınar Yağlı Güreşleri & Karaağaç"],
        "geoContext": "Meriç–Ergene nehir taşkın ovaları Türkiye'nin çeltik ve yağlık ayçiçeği ambarıdır; Osmanlı'nın eski başkenti Edirne, Mimar Sinan'ın şaheseri Selimiye ile kültür turizmi başkentlerindendir."
    },
    "Elazığ": {
        "agriSpec": "orchard",
        "keyCrops": ["Öküzgözü & Boğazkere Üzümü", "Kayısı & Badem", "Şeker Pancarı & Buğday", "Alabalık (Keban Barajı)"],
        "keyIndustries": ["Mermer (Elazığ Vişne)", "Ferrokrom & Madencilik", "Çimento & Yapı", "Gıda & Su Ürünleri İşleme"],
        "tourismType": "culture",
        "tourismHighlights": ["Harput Kalesi & Tarihi Kent (UNESCO Geçici)", "Hazar Gölü & Hazarbaba Kayak Merkezi", "Keban Baraj Gölü & Çırçır Şelalesi", "Buzluk Mağarası"],
        "geoContext": "Keban Baraj Gölü'nün yarattığı ılıman mikroklima bağcılık ve su ürünleri (alabalık) yetiştiriciliğini geliştirmiş, zengin maden yatakları ise vişne mermer ve metalürji sanayiini öne çıkarmıştır."
    },
    "Erzincan": {
        "agriSpec": "livestock",
        "keyCrops": ["Tulum Peyniri (Küçükbaş Süt)", "Şeker Pancarı & Buğday", "Cimin Üzümü", "Mera Arıcılığı"],
        "keyIndustries": ["Süt Ürünleri & Gıda", "Maden Suyu & İçecek", "Mermer & Madencilik", "Un & Yem"],
        "tourismType": "nature",
        "tourismHighlights": ["Kemaliye (Eğin) Tarihi Evleri & Karanlık Kanyon", "Girlevik Şelalesi", "Ergan Dağı Kayak Merkezi", "Otlukbeli Gölü (Traverten Set Gölü)"],
        "geoContext": "Fırat'ın ana kolu Karasu vadisi Kemaliye Karanlık Kanyonu ile macera/ekoturizmde dünya çapında ün kazanırken, yüksek yaylalar coğrafi işaretli Erzincan tulum peynirini üretir."
    },
    "Erzurum": {
        "agriSpec": "livestock",
        "keyCrops": ["Büyükbaş & Küçükbaş Mera Hayvancılığı", "Patates & Yem Bitkileri", "Buğday & Arpa", "Yayla Balı"],
        "keyIndustries": ["Et, Süt & Gıda İşleme", "Doğal Taş (Oltu Taşı) & İnşaat", "Tarım Makineleri", "Kış Turizmi Hizmet Ekonomisi"],
        "tourismType": "nature",
        "tourismHighlights": ["Palandöken Kayak Merkezi", "Çifte Minareli Medrese & Yakutiye", "Tortum Şelalesi & Narman Peribacaları", "Aziziye & Mecidiye Tabyaları"],
        "geoContext": "Doğu Anadolu'nun tarihi kültür, eğitim ve lojistik merkezi olan Erzurum, 3.100 m'ye uzanan Palandöken dağlarıyla Türkiye'nin en uzun sezonlu kış turizmi merkezidir."
    },
    "Eskişehir": {
        "agriSpec": "grain",
        "keyCrops": ["Buğday & Arpa", "Şeker Pancarı", "Ayçiçeği & Mısır", "Kiraz & Vişne"],
        "keyIndustries": ["Havacılık Motorları & Raylı Sistemler (TÜRASAŞ/TEI)", "Beyaz Eşya & Seramik", "Makine & Metal", "Gıda (Bisküvi/Şeker)"],
        "tourismType": "culture",
        "tourismHighlights": ["Odunpazarı Tarihi Evleri & OMM Müzesi", "Porsuk Çayı & Sazova Parkı", "Yazılıkaya Midas Anıtı (Frig Vadisi)", "Lületaşı Müzesi"],
        "geoContext": "Yüksek hızlı tren ağı, üniversite nüfusu ve havacılık-raylı sistemler gibi orta-yüksek teknolojili imalat sanayisiyle Eskişehir, İç Anadolu'nun gelişmişlik kademesi 1. seviye kentidir."
    },
    "Gaziantep": {
        "agriSpec": "orchard",
        "keyCrops": ["Antep Fıstığı (#1/2)", "Zeytin & Sumak", "Kırmızı Biber & Sarımsak", "Buğday & Mercimek"],
        "keyIndustries": ["Makine Halısı (#1 Dünya Lideri) & Tekstil", "Gıda (Makarna, Bulgur, Un, Çikolata)", "Plastik & Ambalaj", "Ayakkabı & Makine"],
        "tourismType": "gastro",
        "tourismHighlights": ["Zeugma Mozaik Müzesi", "UNESCO Yaratıcı Şehirler Ağı Gastronomi Rotası", "Gaziantep Kalesi & Bakırcılar Çarşısı", "Rumkale (Fırat Kıyısı)"],
        "geoContext": "Mezopotamya ile Akdeniz arasındaki tarihi İpek Yolu kavşağı bugün Ortadoğu'ya açılan dev bir sanayi-ihracat merkezidir; fıstık ve mutfak kültürü ise küresel gastronomi markası yaratmıştır."
    },
    "Giresun": {
        "agriSpec": "hazelnut_tea",
        "keyCrops": ["Giresun Kalite Fındık", "Çay (Doğu İlçeler)", "Kivi & Kiraz", "Balıkçılık & Arıcılık"],
        "keyIndustries": ["Fındık Kırma & Entegre İşleme", "Kâğıt & Orman Ürünleri", "Gıda & İçecek", "Tekstil"],
        "tourismType": "nature",
        "tourismHighlights": ["Kümbet, Kulakkaya & Bektaş Yaylaları", "Kuzalan Şelalesi & Mavi Göl (Traverten)", "Giresun Adası & Kalesi", "Şebinkarahisar Kalesi"],
        "geoContext": "Dünyanın en kaliteli tombul fındığının yetiştiği dik yamaçlı Karadeniz kıyıları tarımsal ekonomiyi belirlerken, Mavi Göl ve yaylalar doğa turizmini hızla büyütmektedir."
    },
    "Gümüşhane": {
        "agriSpec": "orchard",
        "keyCrops": ["Kuşburnu & Pestil-Köme (Dut/Ceviz)", "Elma & Ceviz", "Buğday & Yem Bitkileri", "Yayla Balı"],
        "keyIndustries": ["Pestil-Köme & Meyve İşleme", "Madencilik (Altın/Gümüş/Bakır)", "Mermer", "Gıda"],
        "tourismType": "nature",
        "tourismHighlights": ["Karaca Mağarası", "Torul Cam Seyir Terası & Kalesi", "Santa Harabeleri & Zigana", "Limni Gölü Tabiat Parkı"],
        "geoContext": "Harşit ve Kelkit vadileri boyunca sıralanan derin kanyonlar geleneksel pestil-köme gıda kültürünü ve madenciliği desteklerken, Karaca Mağarası ve Zigana doğa turizmini çeker."
    },
    "Hakkari": {
        "agriSpec": "livestock",
        "keyCrops": ["Yüksek Yayla Balı (Şemdinli/Yüksekova)", "Küçükbaş Hayvancılık", "Ceviz", "Yem Bitkileri"],
        "keyIndustries": ["Hayvancılık & Arıcılık Ürünleri", "Madencilik (Çinko/Kurşun)", "Sınır Ticareti", "Küçük Ölçekli Gıda"],
        "tourismType": "nature",
        "tourismHighlights": ["Cilo-Sat Buzulları & İki Yaka Dağları Milli Parkı", "Cennet-Cehennem Vadisi", "Zap Vadisi & Taş Köprüler", "Merga Bütan Kayak Merkezi"],
        "geoContext": "Türkiye'nin en yüksek dağ silsilelerinden Cilo-Sat (4.135 m) güncel dağ buzullarına ev sahipliği yapar; Yüksekova ovası ve dağ meraları hayvancılık ve arıcılıkta yüksek potansiyel taşır."
    },
    "Hatay": {
        "agriSpec": "greenhouse",
        "keyCrops": ["Narenciye (Mandalina/Portakal)", "Zeytin & Zeytinyağı", "Pamuk & Erkenci Patates", "Maydanoz, Havuç & Sebze"],
        "keyIndustries": ["Demir-Çelik & Metalürji (İskenderun/Payas)", "Filtre & Otomotiv Yan Sanayi", "Liman & Deniz Lojistiği", "Zeytinyağı & Gıda"],
        "tourismType": "gastro",
        "tourismHighlights": ["UNESCO Gastronomi Şehri Antakya Mutfağı", "St. Pierre Kilisesi & Titus Tüneli", "Hatay Arkeoloji Müzesi (Mozaikler)", "Arsuz & Samandağ Kıyıları"],
        "geoContext": "İskenderun Körfezi'nin derin limanları Türkiye'nin en büyük demir-çelik üretim üslerinden birini kurarken, Amik Ovası verimli sebze-narenciye üretimi ve çok kültürlü tarih mirası sunar."
    },
    "Iğdır": {
        "agriSpec": "orchard",
        "keyCrops": ["Iğdır Kayısısı", "Pamuk (Kuzey Mikroklima)", "Elma & Domates", "Küçükbaş & Büyükbaş Hayvancılık"],
        "keyIndustries": ["Gıda & Yem Sanayii", "Un & Tarım Ürünleri İşleme", "Sınır Lojistiği (Dilucu/Nahçıvan)", "Yapı Malzemeleri"],
        "tourismType": "nature",
        "tourismHighlights": ["Ağrı Dağı Kuzey Eteği & Korhan Yaylası", "Tuzluca Tuz Mağaraları", "Gökkuşağı Tepeleri (Tuzluca)", "Karakale & Kervansaray"],
        "geoContext": "Etrafındaki yüksek dağlara rağmen 850 m'lik çöküntü ovasında sıcak mikroklima özelliği göstermesi sayesinde Doğu Anadolu'da pamuk ve kayısı yetişebilen özel bir tarım vahasıdır."
    },
    "Isparta": {
        "agriSpec": "orchard",
        "keyCrops": ["Elma (#1 Türkiye Üretiminin ~%25'i)", "Yağlık Gül (#1 Dünya Lideri)", "Lavanta & Kiraz", "Tıbbi/Aromatik Bitkiler"],
        "keyIndustries": ["Gül Yağı & Kozmetik Sanayii", "Soğuk Hava Depoculuğu & Meyve Suyu", "Halı & Tekstil", "Orman Ürünleri & Mermer"],
        "tourismType": "nature",
        "tourismHighlights": ["Eğirdir Gölü & Kovada Gölü Milli Parkı", "Kuyucak Lavanta Vadisi & Gül Bahçeleri", "Davraz Kayak Merkezi", "Yazılı Kanyon & Pisidia Antiocheia"],
        "geoContext": "Göller Yöresi iklimi Isparta'yı Türkiye'nin elma ve gül yağı başkenti yapmıştır; gül/lavanta hasadı ve Eğirdir–Davraz rotası doğa/kırsal turizmi hızla büyütmektedir."
    },
    "İstanbul": {
        "agriSpec": "grain",
        "keyCrops": ["Ayçiçeği & Buğday (Silivri/Çatalca)", "Manda Yetiştiriciliği (Arnavutköy/Çatalca)", "Seracılık & Fidan", "Boğaz Su Ürünleri"],
        "keyIndustries": ["Finans, Yazılım & Hizmetler Merkezi", "Hazır Giyim & Tekstil", "İlaç, Kimya & Elektronik", "Makine, Otomotiv & Basım"],
        "tourismType": "culture",
        "tourismHighlights": ["İstanbul Tarihi Yarımada (UNESCO): Ayasofya, Topkapı, Sultanahmet", "İstanbul Boğazı, Galata & Beyoğlu", "Kapalıçarşı & Mısır Çarşısı", "Adalar & Şile/Polonezköy"],
        "geoContext": "Türkiye GSYH'sinin tek başına yaklaşık %29'unu, ihracatının ise büyük bölümünü üreten küresel metropol İstanbul; aynı zamanda dünyanın en çok ziyaret edilen kültür ve kongre destinasyonlarından biridir."
    },
    "İzmir": {
        "agriSpec": "orchard",
        "keyCrops": ["Zeytin & Çekirdeksiz Üzüm", "Süt & Peynir (Tire/Ödemiş/Bergama)", "Enginar & Patates", "Süs Bitkileri (#1/2)"],
        "keyIndustries": ["Petrokimya & Rafineri (Aliağa)", "Demir-Çelik, Makine & Rüzgâr Türbini Ekipmanı", "Otomotiv Yan Sanayi & Elektronik", "Gıda, Tütün & Liman Lojistiği"],
        "tourismType": "coastal",
        "tourismHighlights": ["Efes Antik Kenti (UNESCO) & Şirince", "Pergamon (Bergama) Çok Katmanlı Kültür Peyzajı (UNESCO)", "Çeşme, Alaçatı, Urla Bağ Yolu & Foça", "Kemeraltı & Saat Kulesi"],
        "geoContext": "İki UNESCO Dünya Mirası (Efes ve Bergama) barındıran İzmir; güçlü liman sanayisi, yenilenebilir enerji ekipman imalatı, yüksek katma değerli tarımı ve Ege kıyılarıyla Türkiye'nin 3. büyük ekonomisidir."
    },
    "Kahramanmaraş": {
        "agriSpec": "grain",
        "keyCrops": ["Maraş Kırmızı Biberi", "Ceviz & Kiraz", "Buğday, Mısır & Pamuk", "Keçi Sütü (Dondurma Hammaddesi)"],
        "keyIndustries": ["Tekstil, İplik & Boya (Türkiye Liderlerinden)", "Mutfak Eşyaları (Çelik/Alüminyum #1)", "Dondurma & Gıda Sanayii", "Kâğıt & Enerji"],
        "tourismType": "gastro",
        "tourismHighlights": ["Başkonuş Yaylası & Yedikuyular Kayak Merkezi", "Germenicia Antik Mozaikleri", "Eshab-ı Kehf Külliyesi (Afşin)", "Tarihi Kapalı Çarşı & Maraş Dondurması"],
        "geoContext": "Akdeniz ile Doğu Anadolu arasındaki geçiş kuşağında güçlü bir tekstil ve mutfak eşyaları sanayi üssü olan il, keçi sütü ve sahlep ile dünyaca ünlü Maraş dondurmasını üretmektedir."
    },
    "Karabük": {
        "agriSpec": "grain",
        "keyCrops": ["Safran (Safranbolu Coğrafi İşaret)", "Çavuş Üzümü", "Buğday & Mısır", "Orman Ürünleri"],
        "keyIndustries": ["Entegre Demir-Çelik (KARDEMİR)", "Haddehane & Metal Ürünleri", "Orman Ürünleri", "Tekstil"],
        "tourismType": "culture",
        "tourismHighlights": ["Safranbolu Şehri (UNESCO Dünya Mirası)", "Kristal Cam Teras & Tokatlı Kanyonu", "Yenice Ormanları (Doğal Müze)", "Bulak Mencilis Mağarası"],
        "geoContext": "Türkiye'nin ilk ağır sanayi tesisi KARDEMİR etrafında şekillenen demir-çelik ekonomisi ile UNESCO Dünya Mirası Safranbolu tarihi kent dokusu yan yana yer alır."
    },
    "Karaman": {
        "agriSpec": "orchard",
        "keyCrops": ["Elma (Türkiye 2./3. Sıra)", "Buğday & Arpa", "Mısır & Şeker Pancarı", "Küçükbaş Hayvancılık"],
        "keyIndustries": ["Bisküvi, Çikolata & Gofret Sanayii (Türkiye Üretim Merkezi)", "Un & Bulgur", "Tarım Makineleri", "Süt & Yem"],
        "tourismType": "culture",
        "tourismHighlights": ["Taşkale Tahıl Ambarları & Manazan Mağaraları", "Binbir Kilise (Karadağ) & Madenşehri", "İncesu Mağarası & Ermenek Turkuaz Gölü", "Karaman Kalesi & Yunus Emre Türbesi"],
        "geoContext": "Geniş tahıl ovaları ve elma bahçeleri, Karaman OSB'de Türkiye'nin dev bisküvi-unlu mamuller sanayii kümelenmesini doğurmuştur."
    },
    "Kars": {
        "agriSpec": "livestock",
        "keyCrops": ["Eski Kaşar & Gravyer (Büyükbaş Süt)", "Kaz Yetiştiriciliği (#1)", "Arpa & Yem Bitkileri", "Bal"],
        "keyIndustries": ["Süt, Kaşar & Mandıra İşleme", "Et Entegre", "Un & Yem", "Turizm Hizmetleri (Doğu Ekspresi)"],
        "tourismType": "culture",
        "tourismHighlights": ["Ani Arkeolojik Alanı (UNESCO)", "Sarıkamış Kayak Merkezi (Kristal Kar)", "Kars Kalesi & Baltık Mimarisi", "Boğatepe Peynir Müzesi"],
        "geoContext": "Doğu Anadolu yüksek platosundaki hayvancılık mirası gravyer/kaşar ekonomisini kurarken; UNESCO Dünya Mirası Ani ve Doğu Ekspresi kış/kültür turizmini canlandırmıştır."
    },
    "Kastamonu": {
        "agriSpec": "grain",
        "keyCrops": ["Taşköprü Sarımsağı (AB Coğrafi İşaret)", "Siyez Buğdayı (10.000 Yıllık Ata Tohum)", "Üryani Eriği & Kestane", "Orman Ürünleri"],
        "keyIndustries": ["Ağaç, Sunta/MDF & Orman Ürünleri", "Tekstil", "Madencilik (Bakır - Küre)", "Gıda"],
        "tourismType": "nature",
        "tourismHighlights": ["Valla & Horma Kanyonları (Küre Dağları)", "Ilgaz Dağı Milli Parkı & Kayak", "Nasrullah Meydanı & Kastamonu Konakları", "İnebolu & Cide Karadeniz Kıyıları"],
        "geoContext": "Türkiye'nin en zengin orman varlığı MDF/sunta sanayiini beslerken, Küre Dağları'ndaki Valla-Horma kanyonları ile Taşköprü sarımsağı ve Siyez buğdayı ilin marka değerleridir."
    },
    "Kayseri": {
        "agriSpec": "grain",
        "keyCrops": ["Ayçiçeği (Çerezlik)", "Şeker Pancarı & Buğday", "Patates & Elma (Yahyalı)", "Pastırma/Sucuk & Besi Hayvancılığı"],
        "keyIndustries": ["Mobilya & Yatak Sanayii (#1/2)", "Beyaz Eşya & Elektrikli Ev Aletleri", "Kablo, Metal & Çinko", "Tekstil (Denim) & Savunma"],
        "tourismType": "nature",
        "tourismHighlights": ["Erciyes Kayak Merkezi", "Kapuzbaşı Şelaleleri (Aladağlar)", "Kültepe Kaniş-Karum (UNESCO Geçici)", "Sultan Sazlığı Kuş Cenneti & Tarihi Hanlar"],
        "geoContext": "Tarihi ticaret kenti Kayseri, mobilya ve beyaz eşyada dev OSB ihracat gücüyle Anadolu sanayi merkezlerinden biri olurken; Erciyes Kayak Merkezi kış turizminde Türkiye'nin ilk 3'ündedir."
    },
    "Kırıkkale": {
        "agriSpec": "grain",
        "keyCrops": ["Buğday & Arpa", "Ayçiçeği", "Kavun & Üzüm", "Küçükbaş Hayvancılık"],
        "keyIndustries": ["Savunma & Mühimmat Sanayii (MKE)", "Petrol Rafinerisi (TÜPRAŞ Orta Anadolu)", "Silah İhtisas OSB & Metal", "Enerji Santralleri"],
        "tourismType": "culture",
        "tourismHighlights": ["Silah Sanayi Müzesi", "Çeşnigir Köprüsü & Kızılırmak Kanyonu", "Hasandede Camii & Türbesi", "Karaahmetli Tabiat Parkı"],
        "geoContext": "Kızılırmak kavsindeki güvenlikli iç konumuyla Cumhuriyet'in ilk yıllarından itibaren MKE savunma sanayii ve ardından Orta Anadolu Petrol Rafinerisi etrafında şekillenmiş bir sanayi kentidir."
    },
    "Kırklareli": {
        "agriSpec": "grain",
        "keyCrops": ["Buğday & Ayçiçeği", "Mısır & Kanola", "Süt Sığırcılığı & Peynir", "Meşe Balı"],
        "keyIndustries": ["Cam Sanayii (Şişecam Lüleburgaz)", "Tekstil & İplik", "Süt, Un & Yağ Sanayii", "Doğalgaz & Enerji"],
        "tourismType": "nature",
        "tourismHighlights": ["İğneada Longoz Ormanları Milli Parkı", "Dupnisa Mağarası", "Kıyıköy Tarihi Kıyı Kasabası", "Vize Antik Tiyatro & Istranca Yaylaları"],
        "geoContext": "Güneyde Ergene Havzası verimli tarım ve cam/tekstil sanayiini barındırırken, kuzeydeki Yıldız (Istranca) Dağları Avrupa'nın nadir subasar İğneada Longoz Ormanları'nı korur."
    },
    "Kırşehir": {
        "agriSpec": "grain",
        "keyCrops": ["Buğday & Arpa", "Nohut & Mercimek", "Şeker Pancarı & Ceviz (Kaman)", "Büyükbaş Besicilik"],
        "keyIndustries": ["Lastik Sanayii (PETLAS)", "Un, Yem & Şeker", "Süt & Et Ürünleri", "Mermer"],
        "tourismType": "thermal",
        "tourismHighlights": ["Cacabey Gökbilim Medresesi (UNESCO Geçici)", "Ahi Evran Külliyesi", "Terme & Bulamaçlı Termal Kaplıcaları", "Seyfe Gölü Kuş Cenneti & Japon Bahçesi"],
        "geoContext": "Orta Kızılırmak step platosunda PETLAS lastik fabrikası sanayi istihdamının belkemiğidir; Cacabey Medresesi ve Seyfe Gölü ise bilimsel-ekolojik miras noktalarıdır."
    },
    "Kilis": {
        "agriSpec": "orchard",
        "keyCrops": ["Zeytin (Kilis Yağlık)", "Üzüm (Horoz Karası)", "Antep Fıstığı", "Kırmızı Biber & Buğday"],
        "keyIndustries": ["Zeytinyağı & Sabun İşleme", "Un, Bulgur & Gıda", "Tekstil Atölyeleri", "Sınır Ticareti & Ambalaj"],
        "tourismType": "gastro",
        "tourismHighlights": ["Oylum Höyük (Tarihi Tunç Çağı Merkezi)", "Ravanda Kalesi", "Tarihi Kilis Konakları & Ulu Camii", "Kilis Tava & Katmer Gastronomisi"],
        "geoContext": "Suriye sınırındaki ılıman plato yamaçları yüksek polifenollü Kilis yağlık zeytini ve bağcılık için ideal koşullar sunar."
    },
    "Kocaeli": {
        "agriSpec": "grain",
        "keyCrops": ["Mısır & Buğday (Kandıra)", "Fındık & Kestane", "Kandıra Yoğurdu (Manda/Süt)", "Süs Bitkileri (Kartepe)"],
        "keyIndustries": ["Otomotiv (Ford Otosan/Hyundai)", "Petrokimya & Rafineri (TÜPRAŞ/Petkim)", "Kimya, Boya & Lastik", "Makine, Çelik & Liman Lojistiği"],
        "tourismType": "nature",
        "tourismHighlights": ["Kartepe Kayak Merkezi & Maşukiye", "Ormanya Doğal Yaşam Parkı", "Kerpe, Kefken & Pembe Kayalar", "Osman Hamdi Bey Müzesi & Gayret Gemi Müzesi"],
        "geoContext": "İstanbul'un doğusundaki derin İzmit Körfezi limanları ve 14 OSB'siyle Kocaeli, kişi başına GSYH'de Türkiye 2.'si ve imalat sanayiinin kalbidir."
    },
    "Konya": {
        "agriSpec": "grain",
        "keyCrops": ["Buğday (#1 Türkiye Tahıl Ambarı)", "Şeker Pancarı (#1)", "Dane Mısır (#1)", "Çiğ Süt & Büyükbaş/Küçükbaş (#1)"],
        "keyIndustries": ["Otomotiv Yedek Parça & Makine", "Tarım Makineleri (#1 İhracatçı)", "Gıda (Un, Şeker, Bisküvi, Süt)", "Döküm, Metal & Ayakkabı"],
        "tourismType": "culture",
        "tourismHighlights": ["Mevlana Müzesi & Türbesi", "Çatalhöyük Neolitik Kenti (UNESCO)", "Beyşehir Eşrefoğlu Camii (UNESCO) & Gölü", "Sille Tarihi Köyü & Tuz Gölü"],
        "geoContext": "18,8 milyon dekarı aşan tarım alanıyla Türkiye'nin tartışmasız tarım lideri olan Konya; aynı zamanda tarım makineleri, otomotiv yan sanayi ve güneş enerjisinde dev bir merkezdir."
    },
    "Kütahya": {
        "agriSpec": "grain",
        "keyCrops": ["Buğday & Arpa", "Şeker Pancarı & Haşhaş", "Kiraz & Vişne", "Kestane (Simav)"],
        "keyIndustries": ["Porselen & Çini Sanayii (#1)", "Seramik & Cam", "Bor Madenciliği (Emet) & Linyit", "Azot/Kimya & Gıda"],
        "tourismType": "thermal",
        "tourismHighlights": ["Aizanoi Antik Kenti (UNESCO Geçici)", "Kütahya Çini Müzesi & Kalesi", "Yoncalı, Simav Eynal & Gediz Murat Dağı Termal", "Dumlupınar Şehitliği"],
        "geoContext": "Zengin kaolin/kil ve bor yatakları Kütahya'yı Türkiye'nin porselen ve seramik başkenti yapmıştır; Aizanoi'deki dünyanın ilk borsa yapısı ve termal kaplıcalar turizmin temelidir."
    },
    "Malatya": {
        "agriSpec": "orchard",
        "keyCrops": ["Malatya Kayısısı (Dünya Kuru Kayısı Lideri - AB İşaret)", "Elma & Ceviz", "Buğday & Şeker Pancarı", "Büyükbaş Hayvancılık"],
        "keyIndustries": ["Kuru Kayısı İşleme & Paketleme", "Tekstil & İplik", "Gıda & Un", "Makine & İmalat"],
        "tourismType": "culture",
        "tourismHighlights": ["Arslantepe Höyüğü (UNESCO Dünya Mirası)", "Levent Vadisi Kanyonu & Cam Teras", "Darende Somuncu Baba & Günpınar Şelalesi", "Battalgazi Ulu Camii"],
        "geoContext": "Fırat Havzası batısında yer alan Malatya, dünya kuru kayısı üretiminin büyük kısmını karşılar; 7.000 yıllık devletleşme tarihine tanıklık eden Arslantepe Höyüğü UNESCO mirasıdır."
    },
    "Manisa": {
        "agriSpec": "orchard",
        "keyCrops": ["Sultani Çekirdeksiz Üzüm (#1 Dünya İhracatçısı)", "Zeytin (#1 Ağaç Sayısı)", "Tütün & Pamuk", "Yumurta Tavukçuluğu (#2)"],
        "keyIndustries": ["Beyaz Eşya & Elektronik (Vestel City)", "Otomotiv Yan Sanayi & Makine", "Gıda, Üzüm/Zeytin İşleme", "Seramik & Kimya"],
        "tourismType": "culture",
        "tourismHighlights": ["Sardes Antik Kenti (Salihli - UNESCO)", "Spil Dağı Milli Parkı", "Kula-Salihli Jeoparkı (UNESCO Küresel Jeoparkı)", "Aigai Antik Kenti & Muradiye Camii"],
        "geoContext": "Gediz Ovası'nın olağanüstü verimliliği Manisa'yı üzüm ve zeytinde dünya oyuncusu yaparken, Manisa OSB Türkiye'nin en büyük elektronik/beyaz eşya üretim üslerinden birini barındırır."
    },
    "Mardin": {
        "agriSpec": "grain",
        "keyCrops": ["Durum Buğdayı", "Kırmızı Mercimek", "Dane Mısır", "Midyat/Mazıdağı Üzümü & Badem"],
        "keyIndustries": ["Gıda (Un, Bulgur, Makarna İhracatı)", "Gübre & Fosfat (Mazıdağı)", "Çimento & İnşaat Malzemeleri", "Tekstil"],
        "tourismType": "culture",
        "tourismHighlights": ["Mardin Tarihi Taş Evleri & Ulu Camii (UNESCO Geçici)", "Deyrulzafaran & Mor Gabriel Manastırları", "Dara Antik Kenti & Midyat Konukevleri", "Kasımiye & Zinciriye Medreseleri"],
        "geoContext": "Mezopotamya Ovası'na bakan kalker eşiği üzerinde taş işçiliğiyle ünlü Mardin, kültür-inanç turizmiyle büyük sıçrama yaparken güney ovası GAP tarımıyla tahıl ve bulgur ihracatı üretir."
    },
    "Mersin": {
        "agriSpec": "greenhouse",
        "keyCrops": ["Limon & Narenciye (#1)", "Muz (#1 Türkiye İhtiyacının Yarısı+)", "Çilek (#1) & Domates", "Sert Çekirdekliler & Keçiboynuzu"],
        "keyIndustries": ["Uluslararası Liman & Serbest Bölge Lojistiği", "Gıda & Bakliyat Paketleme (#1)", "Cam & Soda Kimya (Şişecam)", "Makine & Nükleer Enerji Yatırımı"],
        "tourismType": "coastal",
        "tourismHighlights": ["Kızkalesi & Cennet-Cehennem Obrukları", "Tarsus St. Paul Kilisesi & Eshab-ı Kehf", "Soli Pompeiopolis & Kanlıdivane", "Anamur Mamure Kalesi & Mut Yerköprü Şelalesi"],
        "geoContext": "Doğu Akdeniz'in en işlek konteyner limanına sahip Mersin, hem Türkiye'nin bakliyat ve narenciye ticaret kapısı hem de muz ve çilek üretiminin başkentidir."
    },
    "Muğla": {
        "agriSpec": "orchard",
        "keyCrops": ["Çam Balı (Dünya Liderlerinden)", "Zeytin & Zeytinyağı", "Narenciye (Köyceğiz/Ortaca)", "Badem (Datça) & Kültür Balıkçılığı (#1)"],
        "keyIndustries": ["Su Ürünleri İşleme & İhracat (Çipura/Levrek)", "Mermer", "Yat İmalatı & Bakımı (Bodrum/Marmaris)", "Linyit Enerjisi"],
        "tourismType": "coastal",
        "tourismHighlights": ["Bodrum Kalesi & Halikarnas", "Fethiye Ölüdeniz, Kelebekler Vadisi & Kayaköy", "Marmaris, Datça, Gökova & Dalyan Kaunos", "Akyaka & Saklıkent Kanyonu"],
        "geoContext": "1.480 km'lik girintili çıkıntılı kıyı şeridi Muğla'yı Türkiye'nin Antalya'dan sonraki en büyük kıyı ve yat turizmi merkezi ile kültür balıkçılığı/çam balı lideri yapmıştır."
    },
    "Muş": {
        "agriSpec": "grain",
        "keyCrops": ["Şeker Pancarı", "Buğday & Arpa", "Tütün & Üzüm", "Mera Hayvancılığı (Küçükbaş/Büyükbaş)"],
        "keyIndustries": ["Şeker Fabrikası & Gıda", "Tekstil Atölyeleri", "Süt & Yem", "Yapı Malzemeleri"],
        "tourismType": "nature",
        "tourismHighlights": ["Muş Ovası & Lale Tarlaları", "Murat Köprüsü & Arak Manastırı", "Malazgirt Tarihi Alanı & Kalesi", "Güzeldağ Kayak Merkezi"],
        "geoContext": "Türkiye'nin en geniş tektonik ovalarından biri olan Muş Ovası, Alparslan barajları sulama desteğiyle şeker pancarı, tahıl ve büyükbaş-küçükbaş hayvancılıkta yüksek verim sağlar."
    },
    "Nevşehir": {
        "agriSpec": "grain",
        "keyCrops": ["Patates (Doğal Soğuk Hava Tüf Depoları)", "Kabak Çekirdeği (#1)", "Üzüm & Şarapçılık", "Buğday & Arpa"],
        "keyIndustries": ["Gıda & Patates İşleme", "Turizm & Otelcilik Ekonomisi", "Seramik & Çömlekçilik (Avanos)", "Tarım Makineleri"],
        "tourismType": "culture",
        "tourismHighlights": ["Göreme Milli Parkı & Kapadokya Kayalık Alanları (UNESCO)", "Derinkuyu & Kaymaklı Yeraltı Şehirleri", "Ürgüp, Uçhisar & Avanos Sıcak Hava Balonları", "Hacıbektaş Veli Külliyesi"],
        "geoContext": "Volkanik tüflerin aşınmasıyla oluşan Kapadokya peribacaları dünya turizminin gözbebeğiyken, aynı tüf kayalara oyulmuş doğal depolar Türkiye'nin patates ve narenciye depolama üssünü oluşturur."
    },
    "Niğde": {
        "agriSpec": "orchard",
        "keyCrops": ["Patates (#1)", "Elma (#2)", "Kuru Fasulye & Lahana (#1)", "Kiraz & Çavdar"],
        "keyIndustries": ["Kalsit & Mikronize Maden (#1)", "Gıda & Meyve Suyu Konsantresi", "Tekstil", "Güneş Enerjisi Ekipman/Üretimi"],
        "tourismType": "nature",
        "tourismHighlights": ["Aladağlar Milli Parkı (Demirkazık)", "Tyana Antik Kenti & Roma Havuzu", "Gümüşler Manastırı (Gülen Meryem)", "Narlıgöl Krater Gölü & Termal"],
        "geoContext": "Bolkar ve Aladağlar'ın verimli volkanik etekleri Niğde'yi patates ve elmada Türkiye liderliğine taşımış; beyaz kalsit yatakları ise madencilik ihracatını büyütmüştür."
    },
    "Ordu": {
        "agriSpec": "hazelnut_tea",
        "keyCrops": ["Fındık (#1 Türkiye Üretiminin ~%30'u)", "Bal (#1/2 Gezgin Arıcılık)", "Kivi", "Mısır & Karalahana"],
        "keyIndustries": ["Fındık Kırma, Kavurma & Çikolata Hammaddesi", "Ağaç & Mobilya", "Tekstil", "Gıda & Bal Paketleme"],
        "tourismType": "nature",
        "tourismHighlights": ["Boztepe Teleferik & Ordu Sahili", "Perşembe Yaylası Menderesleri", "Çambaşı Yaylası & Kayak Tesisi", "Yason Burnu & Ulugöl Tabiat Parkı"],
        "geoContext": "Eğimli arazisinin neredeyse tamamı fındık bahçeleriyle kaplı olan Ordu dünya fındık üretiminin merkezidir; Perşembe Yaylası menderesleri ve Çambaşı doğa turizminin yıldızlarıdır."
    },
    "Osmaniye": {
        "agriSpec": "grain",
        "keyCrops": ["Yerfıstığı (#1 Türkiye Başkenti)", "Mısır & Soya", "Zeytin & Turp (Kadirli)", "Narenciye"],
        "keyIndustries": ["Demir-Çelik & Metal (Tosyalı / İskenderun Koridoru)", "Tekstil & İplik", "Yerfıstığı İşleme & Gıda", "Yenilenebilir Enerji"],
        "tourismType": "culture",
        "tourismHighlights": ["Karatepe-Aslantaş Açık Hava Müzesi (Hitit)", "Kastabala (Hierapolis) Antik Kenti", "Zorkun Yaylası", "Toprakkale & Haruniye Kaplıcaları"],
        "geoContext": "Çukurova'nın doğu ucundaki alüvyal kumlu-tınlı topraklar Türkiye'nin yerfıstığı ve turp merkezini yaratırken, İskenderun Körfezi'ne yakın OSB dev demir-çelik yatırımlarını barındırır."
    },
    "Rize": {
        "agriSpec": "hazelnut_tea",
        "keyCrops": ["Yaş Çay (#1 Türkiye Üretiminin ~%66'sı)", "Kivi", "Anzer & Çiçek Balı", "Mandalina (Mikroklima)"],
        "keyIndustries": ["Çay İşleme Fabrikaları (ÇAYKUR & Özel)", "Ahşap & Orman Ürünleri", "Gıda & Doğal Kaynak Suyu", "Tekstil"],
        "tourismType": "nature",
        "tourismHighlights": ["Ayder Yaylası & Kaçkar Dağları Milli Parkı", "Zilkale & Fırtına Vadisi", "Pokut, Sal & Elevit Yaylaları", "Rize Çay Çarşısı & Ziraat Çay Bahçesi"],
        "geoContext": "Türkiye'nin en yağışlı kıyı eğimleri çay tarımını monokültür haline getirmiş, Kaçkar zirvelerine tırmanan Fırtına ve İkizdere vadileri ise Türkiye'nin en popüler yayla turizmi koridorunu yaratmıştır."
    },
    "Sakarya": {
        "agriSpec": "hazelnut_tea",
        "keyCrops": ["Fındık (#2)", "Dış Mekan Süs Bitkileri (#1/2)", "Mısır, Ayva (Pamukova) & Üzüm", "Tavukçuluk"],
        "keyIndustries": ["Otomotiv (Toyota Türkiye) & Savunma (BMC/TÜRASAŞ)", "Demir-Çelik & Makine", "Gıda & Tekstil", "Ağaç Ürünleri"],
        "tourismType": "nature",
        "tourismHighlights": ["Sapanca Gölü & Kırkpınar", "Acarlar Longozu (Subasar Orman)", "Taraklı Tarihi Osmanlı Evleri (Cittaslow)", "Karasu Kıyıları & Kuzuluk Termal"],
        "geoContext": "Marmara doğu aksında Toyota ve raylı sistem yatırımlarıyla güçlü bir otomotiv-ihracat sanayiine sahip olan Sakarya, verimli ovasıyla fındık ve süs bitkiciliğinde de liderler arasındadır."
    },
    "Samsun": {
        "agriSpec": "grain",
        "keyCrops": ["Çeltik (#2 Bafra/Terme)", "Fındık (Çarşamba/Terme)", "Sebze (Kışlık Lahana/Pırasa/Biber)", "Manda & Büyükbaş Hayvancılık"],
        "keyIndustries": ["Tıbbi Cihaz & Cerrahi Alet Kümelenmesi", "Gıda, Un & Yağ Sanayii", "Bakır & Gübre (Tekkeköy)", "Mobilya, Tekstil & Liman Lojistiği"],
        "tourismType": "nature",
        "tourismHighlights": ["Kızılırmak Deltası Kuş Cenneti (UNESCO Geçici)", "Bandırma Vapuru & Milli Mücadele Müzesi", "Şahinkaya Kanyonu (Vezirköprü)", "Ladik Akdağ Kayak & Kaplıcaları"],
        "geoContext": "Kızılırmak ve Yeşilırmak deltaları Karadeniz'in en büyük tarımsal ovasını oluştururken, Samsun Limanı ve tıbbi aletler OSB'si Karadeniz'in en büyük sanayi-ticaret metropolünü kurmuştur."
    },
    "Siirt": {
        "agriSpec": "orchard",
        "keyCrops": ["Siirt Fıstığı (Coğrafi İşaret)", "Zivzik Narı & Pervari Balı", "Küçükbaş Hayvancılık (Keçi/Koyun)", "Buğday & Mercimek"],
        "keyIndustries": ["Fıstık İşleme & Gıda", "Çimento & Madencilik (Bakır - Şirvan)", "Tiftik / Battaniye Dokumacılığı", "Tekstil"],
        "tourismType": "culture",
        "tourismHighlights": ["Tillo (Aydınlar) Tarihi & Astronomi Mirası (UNESCO Geçici)", "Botan Kanyonu Milli Parkı & Cam Teras", "Veysel Karani Türbesi", "Sağlarca (Billoris) Kaplıcaları"],
        "geoContext": "Botan Vadisi'nin güneşli ve sıcak yamaçları iri taneli Siirt fıstığı ve Zivzik narı için uygunken, yüksek Şirvan-Pervari meraları küçükbaş hayvancılığı ve Pervari balını öne çıkarır."
    },
    "Sinop": {
        "agriSpec": "grain",
        "keyCrops": ["Çeltik (Boyabat)", "Kestane & Fındık", "Deniz Balıkçılığı (Hamsi/Palamut)", "Mısır & Orman Ürünleri"],
        "keyIndustries": ["Su Ürünleri İşleme", "Tekstil & Konfeksiyon", "Ağaç & Kotra/Maket Tekne", "Cam & Gıda"],
        "tourismType": "nature",
        "tourismHighlights": ["Hamsilos Fiyordu (Tabiat Parkı)", "İnceburun Deniz Feneri (En Kuzey Nokta)", "Tarihi Sinop Cezaevi & Kalesi", "Erfelek Tatlıca Şelaleleri"],
        "geoContext": "Türkiye'nin en kuzey noktası İnceburun ve Hamsilos fiyordu benzersiz doğal kıyı morfolojisi sunarken, güneydeki Boyabat oluğunda çeltik tarımı ve orman ürünleri gelişmiştir."
    },
    "Sivas": {
        "agriSpec": "grain",
        "keyCrops": ["Buğday & Arpa (#4 Tahıl Alanı)", "Şeker Pancarı & Patates", "Kangal Koyunu & Büyükbaş", "Sivas Balı"],
        "keyIndustries": ["Raylı Sistemler & Vagon (TÜRASAŞ)", "Optik & Savunma Sanayii", "Demir-Çimento & Madencilik (Divriği)", "Mermer & Gıda"],
        "tourismType": "culture",
        "tourismHighlights": ["Divriği Ulu Camii ve Darüşşifası (UNESCO)", "Kangal Balıklı Kaplıca (Dünyaca Ünlü)", "Gök Medrese & Çifte Minareli Medrese", "Gökpınar Gölü (Gürün) & Yıldız Dağı Kayak"],
        "geoContext": "Türkiye'nin 2. en geniş topraklarında büyük tahıl ve hayvancılık potansiyeline sahip Sivas; vagon-optik sanayisi ve UNESCO Dünya Mirası Divriği Ulu Camii ile Anadolu'nun köklü merkezlerindendir."
    },
    "Şanlıurfa": {
        "agriSpec": "grain",
        "keyCrops": ["Kütlü Pamuk (#1 Türkiye Üretiminin ~%40'ı)", "Antep Fıstığı (#1/2)", "Kırmızı Mercimek (#1)", "Durum Buğdayı & Mısır"],
        "keyIndustries": ["Tekstil, İplik & Çırçır (Pamuk Değer Zinciri)", "Gıda (Un, Bulgur, Yağ)", "Ayakkabı & Plastik", "Tarım Makineleri"],
        "tourismType": "culture",
        "tourismHighlights": ["Göbeklitepe & Karahantepe Taş Tepeler (UNESCO)", "Balıklıgöl & Halil-ür Rahman Külliyesi", "Harran Kümbet Evleri & İlk İslam Üniversitesi", "Halfeti Sakin Şehir (Cittaslow) & Fırat"],
        "geoContext": "GAP sulamalarıyla Türkiye'nin pamuk ve mercimek devi haline gelen Şanlıurfa, insanlık tarihini değiştiren 12.000 yıllık Göbeklitepe/Taş Tepeler arkeolojik devrimiyle küresel kültür turizminin zirvesine çıkmıştır."
    },
    "Şırnak": {
        "agriSpec": "livestock",
        "keyCrops": ["Buğday & Mercimek", "Küçükbaş Hayvancılık & Göçer Peynir/Bal", "Nar & Fıstık (Cizre/İdil)", "Zeytin (Silopi)"],
        "keyIndustries": ["Petrol Üretimi (Gabar Sahası) & Enerji", "Asfaltit & Kömür Madenciliği", "Sınır Lojistiği (Habur Sınır Kapısı)", "Yapı Malzemeleri"],
        "tourismType": "culture",
        "tourismHighlights": ["Cudi Dağı & Nuh Peygamber Türbesi", "Cizre Kırmızı Medrese & Mem u Zin", "Kasrik Boğazı & Finik Kalesi", "Beytüşşebap Yaylaları & Kaplıca"],
        "geoContext": "Habur Sınır Kapısı uluslararası lojistiği ve Gabar'daki yeni petrol keşifleri ile stratejik ekonomik ivme kazanan il, Dicle vadisi boyunca güney tarımı ve yüksek dağ hayvancılığına dayanır."
    },
    "Tekirdağ": {
        "agriSpec": "grain",
        "keyCrops": ["Ayçiçeği (#1 Türkiye Üretiminin ~%20'si)", "Buğday", "Kanola & Şaraplık Üzüm (Şarköy)", "Büyükbaş Süt"],
        "keyIndustries": ["Tekstil & Hazır Giyim (Çerkezköy/Çorlu)", "İlaç, Kimya & Beyaz Eşya (Arçelik)", "Kağıt, Ambalaj & Makine", "Gıda & Yağ Sanayii"],
        "tourismType": "coastal",
        "tourismHighlights": ["Şarköy, Mürefte & Uçmakdere Yamaç Paraşütü", "Trakya Bağ Rotası", "Rakoczi Müzesi & Rüstem Paşa Camii", "Kumbağ & Marmara Kıyıları"],
        "geoContext": "Çerkezköy–Çorlu–Ergene sanayi aksı ile Tekirdağ kişi başına GSYH'de Türkiye ilk 4'ündedir; aynı zamanda Ergene Havzası ayçiçeği ve buğday üretiminin zirvesidir."
    },
    "Tokat": {
        "agriSpec": "orchard",
        "keyCrops": ["Narince Asma Yaprağı & Üzüm", "Domates (Kazova)", "Şeker Pancarı & Kiraz", "Büyükbaş Hayvancılık"],
        "keyIndustries": ["Gıda, Konserve & Salça", "Tekstil", "Mermer & Doğal Taş", "Un & Yem"],
        "tourismType": "culture",
        "tourismHighlights": ["Ballıca Mağarası (UNESCO Geçici)", "Sulusaray Sebastopolis & Mahperi Hatun Kervansarayı", "Tokat Kalesi, Taşhan & Yazmacılık", "Zinav Kanyonu & Niksar Kalesi"],
        "geoContext": "Kelkit ve Yeşilırmak boyunca uzanan Kazova, Erbaa ve Niksar alüvyal ovaları yüksek verimli sebze, bağ ve şeker pancarı tarımına olağanüstü imkân verir."
    },
    "Trabzon": {
        "agriSpec": "hazelnut_tea",
        "keyCrops": ["Fındık (#3)", "Yaş Çay", "Mısır & Karalahana", "Deniz Balıkçılığı (Hamsi) & Tereyağı"],
        "keyIndustries": ["Gıda (Fındık/Çay/Balık İşleme)", "Silah Sanayii (TİSAŞ)", "Tersane & Denizcilik", "Çimento, Tekstil & Mobilya"],
        "tourismType": "nature",
        "tourismHighlights": ["Sümela Manastırı (Maçka - UNESCO Geçici)", "Uzungöl Tabiat Parkı", "Ayasofya Müzesi & Atatürk Köşkü", "Hıdırnebi, Sultan Murat & Çal Mağarası"],
        "geoContext": "Doğu Karadeniz'in ticaret, eğitim ve liman merkezi olan Trabzon; Sümela ve Uzungöl sayesinde Türkiye'de körfez ve doğa turizminin en hızlı büyüyen destinasyonudur."
    },
    "Tunceli": {
        "agriSpec": "livestock",
        "keyCrops": ["Tunceli Sarımsağı & Dağ Sarımsağı", "Organik Bal", "Dut & Ceviz", "Küçükbaş Hayvancılık (Şavak Peyniri)"],
        "keyIndustries": ["Arıcılık & Organik Gıda", "Mandıra (Tulum Peyniri)", "Su Ürünleri", "Küçük Ölçekli İmalat"],
        "tourismType": "nature",
        "tourismHighlights": ["Munzur Vadisi Milli Parkı & Gözeler", "Pülümür Vadisi & Rafting", "Pertek Kalesi & Keban Gölü Feribot", "Ovacık Kayak Merkezi"],
        "geoContext": "Munzur ve Pülümür vadilerinin el değmemiş endemik bitki örtüsü organik arıcılık, Şavak peynirciliği ve doğa/ekoturizm için yüksek koruma değeri taşır."
    },
    "Uşak": {
        "agriSpec": "grain",
        "keyCrops": ["Nohut & Buğday", "Haşhaş & Tütün", "Üzüm & Badem", "Süt Sığırcılığı & Kanatlı"],
        "keyIndustries": ["Geri Dönüşümlü Tekstil & Battaniye (#1 Türkiye Merkezi)", "Deri İşleme (Karma OSB)", "Seramik & Vitrifiye", "Şeker & Gıda"],
        "tourismType": "culture",
        "tourismHighlights": ["Ulubey Kanyonu (Dünyanın 2. Büyük Kanyonu) & Cam Teras", "Karun Hazineleri (Uşak Arkeoloji Müzesi)", "Blaundus Antik Kenti", "Clandras Köprüsü & Taşyaran Vadisi"],
        "geoContext": "Türkiye'nin ilk şeker fabrikalarından birine ev sahipliği yapan Uşak, bugün tekstil geri dönüşümü ve battaniye üretiminde Avrupa çapında döngüsel sanayi merkezidir."
    },
    "Van": {
        "agriSpec": "livestock",
        "keyCrops": ["Küçükbaş Hayvancılık (#1 Koyun Varlığı)", "Van Otlu Peyniri", "İnci Kefali (Van Gölü Endemik)", "Gevaş Fasulyesi & Yonca"],
        "keyIndustries": ["Hayvansal Gıda & Et/Süt İşleme", "Tekstil", "İnşaat & Mermer", "Sınır Ticareti (Kapıköy)"],
        "tourismType": "culture",
        "tourismHighlights": ["Akdamar Adası & Kutsal Haç Kilisesi (UNESCO Geçici)", "Van Kalesi & Urartu Çavuştepe/Hoşap Kaleleri", "Muradiye Şelalesi & Vanadokya", "İnci Kefali Göçü & Van Kahvaltısı"],
        "geoContext": "Geniş otlaklarıyla Türkiye'nin küçükbaş hayvan lideri olan Van; 3.700 km²'lik sodalı Van Gölü kıyısında Urartu ve Akdamar mirasıyla Doğu Anadolu'nun turizm başkentidir."
    },
    "Yalova": {
        "agriSpec": "orchard",
        "keyCrops": ["Kivi (#1 Türkiye Lideri)", "Süs Bitkileri & Kesme Çiçek", "Trabzon Hurması", "Zeytin & Bağcılık"],
        "keyIndustries": ["Tersane & Gemi İnşa/Bakım (Altınova #1)", "Akrilik Elyaf & Kimya (AKSA)", "Kâğıt & Ambalaj", "Makine"],
        "tourismType": "thermal",
        "tourismHighlights": ["Termal Kaplıcaları & Atatürk Yürüyen Köşk", "Sudüşen Şelalesi & Erikli Yaylası", "Çınarcık & Armutlu Kıyıları", "Karaca Arboretumu"],
        "geoContext": "Türkiye'nin yüzölçümü en küçük ili olan Yalova, Osmangazi Köprüsü ile İstanbul'a bağlanarak hem kivi/süs bitkiciliğinde hem tersane-kimya sanayiinde yüksek katma değer üretir."
    },
    "Yozgat": {
        "agriSpec": "grain",
        "keyCrops": ["Buğday & Arpa", "Yeşil Mercimek (#1) & Nohut", "Şeker Pancarı", "Büyükbaş Besicilik"],
        "keyIndustries": ["Un, Bulgur & Gıda", "Tekstil & Savunma Yan Sanayi", "Çimento & Madencilik", "Tarım Makineleri"],
        "tourismType": "thermal",
        "tourismHighlights": ["Çamlık Milli Parkı (Türkiye'nin İlk Milli Parkı)", "Sorgun & Sarıkaya Roma Hamamı (Basilica Therma)", "Kazankaya Kanyonu", "Kerkenes Harabeleri (Pteria)"],
        "geoContext": "Orta Anadolu'nun geniş tahıl ve bakliyat (yeşil mercimek) havzalarından biri olan Yozgat, 2.000 yıllık Roma termal hamamıyla tarih ve sağlık turizmini birleştirir."
    },
    "Zonguldak": {
        "agriSpec": "hazelnut_tea",
        "keyCrops": ["Fındık", "Osmanlı Çileği (Ereğli)", "Kestane & Orman Ürünleri", "Deniz Balıkçılığı"],
        "keyIndustries": ["Entegre Demir-Çelik (ERDEMİR)", "Taş Kömürü Madenciliği (TTK)", "Termik Enerji & Limanlar (Filyos)", "Gemi İnşa & Makine"],
        "tourismType": "nature",
        "tourismHighlights": ["Gökgöl Mağarası & Cehennemağzı Mağaraları", "Filyos (Tios) Antik Kenti & Limanı", "Ereğli Sahili & Maden Müzesi", "Harmankaya Şelaleleri"],
        "geoContext": "Türkiye'nin tek taş kömürü havzası ve ERDEMİR demir-çelik kompleksiyle ağır sanayii tanımlanan il, Filyos Vadi Projesi ve Karadeniz gaz karaya çıkış tesisiyle yeni bir lojistik döneme girmiştir."
    },
}


def fetch_cached(url, cache_path):
    if os.path.exists(cache_path) and os.path.getsize(cache_path) > 1000:
        with open(cache_path, "rb") as f:
            return f.read()
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = urllib.request.urlopen(req, timeout=30).read()
    with open(cache_path, "wb") as f:
        f.write(data)
    return data


def parse_tr_float(val):
    if val is None:
        return 0.0
    s = str(val).strip()
    if not s or s in {"-", "—", "null", "None"}:
        return 0.0
    s = s.replace(".", "").replace(",", ".") if "," in s else s
    # If dakaveri uses thousand dots without comma (e.g. integers are plain digits)
    try:
        return float(s)
    except ValueError:
        return 0.0


def load_atlas_provinces():
    with open(ATLAS_JS, "r", encoding="utf-8") as f:
        raw = f.read().split("window.TURKEY_ENERGY_ATLAS = ", 1)[1].rstrip(";\n")
    data = json.loads(raw)
    return data["provinces"]


def load_dakaveri_csv():
    raw = fetch_cached(*CACHE_FILES["dakaveri"])
    text = gzip.decompress(raw).decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text), delimiter=";")

    # Desired (indicator, preferred_year)
    wanted = {
        "Sosyo-Ekonomik Gelişmişlik Sıralaması": ("segeRank", "2025"),
        "Sosyo-Ekonomik Gelişmişlik Kademesi": ("segeTier", "2025"),
        "Toplam Nüfus": ("population", "2025"),
        "Nüfus Yoğunluğu": ("popDensity", "2025"),
        "Yıllık Nüfus Artış Hızı (Binde)": ("popGrowthRate", "2025"),
        "Ortanca Yaş": ("medianAge", "2025"),
        "Ortalama Hanehalkı Büyüklüğü": ("avgHouseholdSize", "2025"),
        "Yoğun Kent Nüfus Oranı (%)": ("urbanDensePct", "2025"),
        "Orta Yoğun Kent Nüfus Oranı (%)": ("urbanMidPct", "2025"),
        "Kır Nüfus Oranı (%)": ("ruralPct", "2025"),
        "Çocuk Nüfus Oranı (%)": ("childPct", "2025"),
        "Genç Nüfus (15-24 Yaş) Oranı (%)": ("youthPct", "2025"),
        "Yaşlı Bağımlılık Oranı (%)": ("elderlyDepPct", "2025"),
        "OSB Sayısı": ("osbCount", "2025"),
        "OSB Büyüklüğü (Hektar)": ("osbAreaHa", "2025"),
        "Organize Sanayi Bölgesi Üretimdeki Parsel Sayısı": ("osbActiveParcels", "2025"),
        "OSB'lerde İstihdam Sayısı": ("osbEmployment", "2025"),
        "Sanayi Sitesi Sayısı": ("industrialSiteCount", "2025"),
        "Sanayi Sitesi İstihdam Sayısı": ("industrialSiteEmployment", "2025"),
        "İmalat Girişim Sayısı": ("mfgEnterprises", "2024"),
        "Faaliyet İline Göre İhracat (1000 $)": ("exportThousandUSD", "2025"),
        "Sanayi İşletmesi Elektrik Tüketimi (MWh)": ("industrialElecMWh", "2023"),
        "İmalat Sanayinde Teknoloji Düzeyine Göre İstihdam Oranı (%) (Yüksek Teknoloji)": ("highTechPct", "2024"),
        "İmalat Sanayinde Teknoloji Düzeyine Göre İstihdam Oranı (%) (Orta Yüksek Teknoloji)": ("midHighTechPct", "2024"),
        "Toplam İşlenen Tarım Alanı (Hektar)": ("dakaAgriHa", "2024"),
        "Örtü Altı Sebze ve Meyve Üretimi (Ton)": ("greenhouseTons", "2024"),
        "Tahıllar ve Diğer Bitkisel Ürünlerin Üretim Miktarı (Ton)": ("cropTotalTons", "2024"),
        "Turizm İşletme Belgeli Konaklama Tesisleri Yatak Sayısı": ("dakaBeds", "2025"),
        "Turizm İşletme Belgeli Konaklama Tesislerine Geliş Sayısı": ("tourArrivals", "2024"),
    }

    by_name = {}
    for row in reader:
        code = row["kod"].strip()
        if len(code) != 5:
            continue
        raw_name = row["isim"].strip()
        name = "Hakkari" if raw_name == "Hakkâri" else raw_name
        veri = row["veri"].strip()
        yil = row["yil"].strip()
        if veri in wanted:
            field, target_yr = wanted[veri]
            if yil == target_yr:
                by_name.setdefault(name, {})[field] = parse_tr_float(row["deger"])
    return by_name


def load_turkiyede_json(key):
    html_text = fetch_cached(*CACHE_FILES[key]).decode("utf-8", errors="ignore")
    m = re.search(r'data-il="([^"]+)"', html_text)
    if not m:
        raise RuntimeError(f"Could not find data-il in {key}")
    raw_dict = json.loads(htmllib.unescape(m.group(1)))
    return {str(k).zfill(2): v for k, v in raw_dict.items()}


def build_notes(p_name, p_region, pop, agri, ind, tour, qual):
    # Dinamik verilerle harmanlanmış coğrafyacı analiz metinleri
    pop_trend = "nüfus artışı ve çekim merkezi özelliği gösteren" if pop["popGrowthRate"] > 5 else (
        "durağan veya ılımlı nüfus seyrine sahip" if pop["popGrowthRate"] >= -2 else "dışa göç ve yaşlanma eğilimi sergileyen"
    )
    pop_note = (
        f"{p_name}, 2025 ADNKS verilerine göre {pop['totalPopulation']:,} nüfusu ve km² başına {pop['popDensity']:,} kişilik yoğunluğuyla "
        f"{pop_trend} bir ildir (yıllık artış: ‰{pop['popGrowthRate']:.1f}, net göç hızı: ‰{pop['netMigrationRate']:.1f}). "
        f"Ortanca yaş {pop['medianAge']:.1f} düzeyinde olup nüfusun %{pop['urbanDensePct']:.1f}'i yoğun kent, %{pop['ruralPct']:.1f}'i ise kırsal alanlarda yaşamaktadır."
    ).replace(",", ".")

    # Format Turkish thousands cleanly
    def tr_int(n):
        return f"{int(round(n)):,}".replace(",", ".")

    def tr_dec(n, d=1):
        return f"{n:,.{d}f}".replace(",", "_").replace(".", ",").replace("_", ".")

    pop_note = (
        f"{p_name}, TÜİK 2025 ADNKS verilerine göre {tr_int(pop['totalPopulation'])} nüfusu ve km² başına {tr_int(pop['popDensity'])} kişilik yoğunluğuyla "
        f"{pop_trend} bir yapıya sahiptir (yıllık artış: ‰{tr_dec(pop['popGrowthRate'])}, net göç hızı: ‰{tr_dec(pop['netMigrationRate'])}). "
        f"Ortanca yaşı {tr_dec(pop['medianAge'])} olan ilde nüfusun %{tr_dec(pop['urbanDensePct'])}'i yoğun kentlerde, %{tr_dec(pop['ruralPct'])}'i ise kırsal yerleşimlerde yaşamaktadır."
    )

    agri_note = (
        f"{tr_int(agri['totalAgriAreaHa'])} hektar işlenen tarım alanında öne çıkan ürünler {', '.join(qual['keyCrops'][:3])} olarak sıralanır. "
        f"2025 verilerine göre {tr_int(agri['cattleCount'])} büyükbaş ve {tr_int(agri['smallRuminantCount'])} küçükbaş hayvan varlığı ile "
        f"{tr_int(agri['beekeepingEnterprises'])} arıcılık işletmesi bulunmaktadır. {qual['geoContext']}"
    )

    ind_note = (
        f"2025 TÜİK İl GSYH verilerinde kişi başına {tr_int(ind['gdpPerCapitaTL'])} TL ({tr_int(ind['gdpPerCapitaUSD'])} $) gelir ve "
        f"SEGE-2025 sıralamasında {ind['segeRank']}. sıra ({ind['segeTier']}. kademe) kaydedilmiştir. "
        f"İldeki {ind['osbCount']} Organize Sanayi Bölgesi'nde {tr_int(ind['osbEmployment'])} kişi istihdam edilmekte olup 2025 ihracatı {tr_dec(ind['exportMillionUSD'], 1)} milyon $'dır; "
        f"sanayinin il GSYH payı %{tr_dec(ind['industrySharePct'])}, imalatın yüksek/orta-yüksek teknoloji istihdam oranı %{tr_dec(ind['highMedTechPct'])}'dir."
    )

    tour_note = (
        f"2025 yılında konaklama tesislerinde toplam {tr_int(tour['totalNights'])} geceleme gerçekleşmiş olup bunun %{tr_dec(tour['foreignSharePct'])}'ini yabancı ziyaretçiler oluşturmuştur. "
        f"Bakanlık belgeli {tr_int(tour['bedCapacity'])} yatak kapasitesi ve %{tr_dec(tour['occupancyPct'])} doluluk oranıyla "
        f"başlıca çekim merkezleri: {', '.join(qual['tourismHighlights'][:3])}."
    )

    return {
        "popNote": pop_note,
        "agriNote": agri_note,
        "indNote": ind_note,
        "tourNote": tour_note,
    }


def main():
    atlas_provs = load_atlas_provinces()
    assert len(atlas_provs) == 81, f"Expected 81 provinces in atlas-data.js, got {len(atlas_provs)}"
    assert len(PROVINCE_QUALITATIVE) == 81, f"Expected 81 qualitative profiles, got {len(PROVINCE_QUALITATIVE)}"

    daka = load_dakaveri_csv()
    t_tur = load_turkiyede_json("turizm")
    t_tar = load_turkiyede_json("tarim")
    t_san = load_turkiyede_json("sanayi")
    t_nuf = load_turkiyede_json("nufus")

    provinces_out = {}

    # Accumulators for national totals
    tot_pop = 0
    tot_agri_ha = 0
    tot_cattle = 0
    tot_small = 0
    tot_osb = 0
    tot_export_m = 0.0
    tot_nights = 0
    tot_beds = 0

    for ap in atlas_provs:
        name = ap["name"]
        plate = ap["plate"]
        region = ap["region"]

        dk = daka.get(name)
        if not dk:
            raise KeyError(f"Missing dakaveri entry for {name}")
        qual = PROVINCE_QUALITATIVE[name]

        jt = t_tur[plate]
        ja = t_tar[plate]
        js = t_san[plate]
        jn = t_nuf[plate]

        # 1. NÜFUS & DEMOGRAFİ
        pop_total = int(round(dk["population"]))
        dense_pct = round(dk["urbanDensePct"], 1)
        mid_pct = round(dk["urbanMidPct"], 1)
        rural_pct = round(dk["ruralPct"], 1)
        pop_obj = {
            "totalPopulation": pop_total,
            "popDensity": int(round(dk["popDensity"])),
            "popGrowthRate": round(dk["popGrowthRate"], 2),
            "netMigrationRate": round(float(jn.get("goc_hiz", 0)), 2),
            "birthRate": round(float(jn.get("dogum_h", 0)), 2),
            "naturalGrowthRate": round(float(jn.get("artis_h", 0)), 2),
            "medianAge": round(dk["medianAge"], 1),
            "avgHouseholdSize": round(dk["avgHouseholdSize"], 2),
            "urbanDensePct": dense_pct,
            "urbanMidPct": mid_pct,
            "ruralPct": rural_pct,
            "childPct": round(dk["childPct"], 1),
            "youthPct": round(dk["youthPct"], 1),
            "elderlyDepPct": round(dk["elderlyDepPct"], 1),
        }

        # 2. TARIM & HAYVANCILIK
        sown_ha = round(float(ja.get("ekili", 0)) * 100.0)
        orchard_ha = round(float(ja.get("meyve", 0)) * 100.0)
        veg_ha = round(float(ja.get("sebze", 0)) * 100.0)
        daka_ha = round(dk["dakaAgriHa"])
        total_agri_ha = max(sown_ha, daka_ha)
        fallow_ha = max(0, total_agri_ha - sown_ha)
        field_ha = max(0, sown_ha - orchard_ha - veg_ha)
        cattle = int(round(float(ja.get("buyuk", 0))))
        small_rum = int(round(float(ja.get("kucuk", 0))))
        agri_obj = {
            "specialization": qual["agriSpec"],
            "totalAgriAreaHa": total_agri_ha,
            "sownAreaHa": sown_ha,
            "fieldAreaHa": field_ha,
            "orchardAreaHa": orchard_ha,
            "vegetableAreaHa": veg_ha,
            "fallowAreaHa": fallow_ha,
            "wheatTons": int(round(float(ja.get("bugday", 0)))),
            "cropTotalTons": int(round(dk["cropTotalTons"])),
            "greenhouseTons": int(round(dk["greenhouseTons"])),
            "cattleCount": cattle,
            "smallRuminantCount": small_rum,
            "beekeepingEnterprises": int(round(float(ja.get("ari", 0)))),
            "keyCrops": qual["keyCrops"],
        }

        # 3. SANAYİ & EKONOMİ
        gdp_tl = int(round(float(js.get("kisi_basi", 0))))
        # 2025 TÜİK resmi ortalama kur (714.682 TL / 18.103 $ ≈ 39.4787)
        gdp_usd = int(round(gdp_tl / 39.4787)) if gdp_tl else 0
        export_m = round(dk["exportThousandUSD"] / 1000.0, 1)
        ind_obj = {
            "segeRank": int(round(dk["segeRank"])),
            "segeTier": int(round(dk["segeTier"])),
            "gdpPerCapitaTL": gdp_tl,
            "gdpPerCapitaUSD": gdp_usd,
            "industrySharePct": round(float(js.get("sanayi", 0)), 1),
            "manufacturingSharePct": round(float(js.get("imalat", 0)), 1),
            "agriGdpSharePct": round(float(js.get("tarim_pay", 0)), 1),
            "servicesSharePct": round(float(js.get("hizmet", 0)), 1),
            "osbCount": int(round(dk["osbCount"])),
            "osbAreaHa": round(dk["osbAreaHa"], 1),
            "osbActiveParcels": int(round(dk["osbActiveParcels"])),
            "osbEmployment": int(round(dk["osbEmployment"])),
            "industrialSiteCount": int(round(dk["industrialSiteCount"])),
            "industrialSiteEmployment": int(round(dk["industrialSiteEmployment"])),
            "mfgEnterprises": int(round(dk["mfgEnterprises"])),
            "exportMillionUSD": export_m,
            "industrialElecMWh": int(round(dk["industrialElecMWh"])),
            "highMedTechPct": round(dk["highTechPct"] + dk["midHighTechPct"], 1),
            "keyIndustries": qual["keyIndustries"],
        }

        # 4. TURİZM & KÜLTÜR
        nights = int(round(float(jt.get("geceleme", 0))))
        foreign_pct = round(float(jt.get("yabanci", 0)), 1)
        beds = int(max(round(float(jt.get("yatak", 0))), round(dk["dakaBeds"])))
        occupancy = round(float(jt.get("doluluk", 0)), 1)
        tour_obj = {
            "tourismType": qual["tourismType"],
            "totalNights": nights,
            "foreignSharePct": foreign_pct,
            "domesticSharePct": round(max(0.0, 100.0 - foreign_pct), 1),
            "bedCapacity": beds,
            "occupancyPct": occupancy,
            "arrivals2024": int(round(dk["tourArrivals"])),
            "highlights": qual["tourismHighlights"],
        }

        notes = build_notes(name, region, pop_obj, agri_obj, ind_obj, tour_obj, qual)

        provinces_out[name] = {
            "plate": plate,
            "name": name,
            "region": region,
            "population": pop_obj,
            "agriculture": agri_obj,
            "industry": ind_obj,
            "tourism": tour_obj,
            "notes": notes,
        }

        tot_pop += pop_total
        tot_agri_ha += total_agri_ha
        tot_cattle += cattle
        tot_small += small_rum
        tot_osb += ind_obj["osbCount"]
        tot_export_m += export_m
        tot_nights += nights
        tot_beds += beds

    data_sources = {
        "energy": {
            "title": "Enerji Kaynakları, Santraller & Sürdürülebilirlik",
            "period": "Kasım 2026 (TEİAŞ) · Eylül 2026 (EPDK)",
            "institutions": [
                "T.C. Enerji ve Tabii Kaynaklar Bakanlığı (ETKB)",
                "TEİAŞ (Kurulu Güç & Yük Tevzi Raporları)",
                "EPDK (Elektrik Piyasası Sektör Raporu)",
                "Sanayi ve Teknoloji Bakanlığı Bölgesel Veri Platformu (dakaveri.tr)"
            ],
            "summary": "Ekim–Kasım 2026 resmi kurulu güç tablosu (128.560 MW, 45.811 santral), EPDK Eylül 2026 il bazlı lisanssız GES dağılımı ve Bölgesel Veri Platformu sektörel elektrik tüketim serileri birleştirilmiştir."
        },
        "population": {
            "title": "Nüfus, Kentleşme & Demografik Hareketlilik",
            "period": "2025 Yıl Sonu (Yayım: 9 Şubat 2026)",
            "institutions": [
                "TÜİK — Adrese Dayalı Nüfus Kayıt Sistemi (ADNKS 2025, Bülten No: 53899)",
                "İçişleri Bakanlığı NVİGM (MERNİS)",
                "Sanayi ve Teknoloji Bakanlığı Bölgesel Veri Platformu (dakaveri.tr)"
            ],
            "summary": "31 Aralık 2025 tarihli kesin il nüfusları (86.092.168 kişi), DEGURBA yeni kent-kır sınıflaması, yıllık artış hızları, ortanca yaş ve iller arası net göç verileri esas alınmıştır."
        },
        "agriculture": {
            "title": "Tarım Alanları, Bitkisel Üretim & Hayvancılık",
            "period": "2025 Yıllık (Yayım: Şubat–Kasım 2026)",
            "institutions": [
                "TÜİK — Bitkisel & Hayvansal Üretim İstatistikleri (2025, Bülten No: 58015)",
                "T.C. Tarım ve Orman Bakanlığı (ÇKS & TÜRKVET Kayıtları)",
                "Sanayi ve Teknoloji Bakanlığı Bölgesel Veri Platformu (dakaveri.tr)"
            ],
            "summary": "TÜİK & TOB 2025 il bazında tarla/meyve/sebze alanları, buğday ve örtü altı üretimi, büyükbaş/küçükbaş hayvan varlığı ve arıcılık işletmesi kayıtları derlenmiştir."
        },
        "industry": {
            "title": "Sanayi Altyapısı, OSB, GSYH & İhracat",
            "period": "2025 Yıllık (GSYH Yayım: 9 Aralık 2026)",
            "institutions": [
                "TÜİK — İl Bazında Gayrisafi Yurt İçi Hasıla (GSYH 2025) & Dış Ticaret",
                "T.C. Sanayi ve Teknoloji Bakanlığı (SEGE-2025 & OSB Envanteri)",
                "OSBÜK & T.C. Ticaret Bakanlığı / TİM (Faaliyet İllerine Göre İhracat 2025)",
                "Sanayi ve Teknoloji Bakanlığı Bölgesel Veri Platformu (dakaveri.tr)"
            ],
            "summary": "9 Aralık 2026'da yayımlanan 2025 İl GSYH ve sektörel pay verileri, 2025 faaliyet illeri ihracat istatistikleri, OSB sayısı/istihdamı, SEGE-2025 kademeleri ve SGK imalat teknoloji düzeyleri bir araya getirilmiştir."
        },
        "tourism": {
            "title": "Turizm Konaklama, Kapasite & Kültür Mirası",
            "period": "2025 Kesin & 2026 Kapasite Bülteni",
            "institutions": [
                "T.C. Kültür ve Turizm Bakanlığı — Yatırım ve İşletmeler Genel Müdürlüğü (YİGM)",
                "TÜİK — Turizm ve Konaklama İstatistikleri",
                "Sanayi ve Teknoloji Bakanlığı Bölgesel Veri Platformu (dakaveri.tr)"
            ],
            "summary": "Kültür ve Turizm Bakanlığı 2025–2026 belgeli konaklama tesisleri yatak kapasitesi (~1,94 milyon belgeli yatak), toplam geceleme sayıları, yabancı ziyaretçi payı ve doluluk oranları kullanılmıştır."
        }
    }

    national_summaries = {
        "population": {
            "totalPopulation": tot_pop,
            "medianAge": 34.9,
            "annualGrowthPerThousand": 5.0,
            "urbanRatePct": 93.6,
            "workingAgePct": 68.5,
        },
        "agriculture": {
            "totalAgriAreaHa": tot_agri_ha,
            "totalCattle": tot_cattle,
            "totalSmallRuminant": tot_small,
        },
        "industry": {
            "gdpPerCapitaTL": 714682,
            "gdpPerCapitaUSD": 18103,
            "totalExportBillionUSD": 273.4,
            "totalOSBCount": tot_osb,
            "trackedExportMillionUSD": round(tot_export_m, 1),
        },
        "tourism": {
            "totalTrackedNights": tot_nights,
            "totalTrackedBeds": tot_beds,
            "officialLicensedBedsMillion": 1.94,
        },
    }

    taxonomies = {
        "agriSpec": {
            "grain": {"label": "Tahıl & Endüstri Bitkileri", "color": "#EAB308"},
            "orchard": {"label": "Meyve, Bağ & Zeytin", "color": "#22C55E"},
            "greenhouse": {"label": "Örtü Altı & Narenciye/Sebze", "color": "#14B8A6"},
            "hazelnut_tea": {"label": "Fındık & Çay Kuşağı", "color": "#10B981"},
            "livestock": {"label": "Mera & Hayvancılık Odaklı", "color": "#F97316"},
        },
        "tourismType": {
            "coastal": {"label": "Kıyı & Deniz Turizmi", "color": "#0EA5E9"},
            "culture": {"label": "Kültür, Tarih & UNESCO", "color": "#F59E0B"},
            "thermal": {"label": "Termal & Sağlık Turizmi", "color": "#EF4444"},
            "nature": {"label": "Doğa, Yayla & Kış Turizmi", "color": "#10B981"},
            "gastro": {"label": "Gastronomi & Kent Turizmi", "color": "#F97316"},
        },
    }

    payload = {
        "dataSources": data_sources,
        "nationalSummaries": national_summaries,
        "taxonomies": taxonomies,
        "provinces": provinces_out,
    }

    with open(OUTPUT_JS, "w", encoding="utf-8") as f:
        f.write("// Otomatik üretildi: Bölgesel Veri Platformu (dakaveri.tr), TÜİK, Sanayi ve Teknoloji Bak., Tarım ve Orman Bak., Kültür ve Turizm Bak. 2025-2026 verileri\n")
        f.write("window.TURKEY_SECTORAL_ATLAS = ")
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")

    print(f"Generated {OUTPUT_JS}")
    print(f"Provinces count: {len(provinces_out)}")
    print("National totals:", json.dumps(national_summaries, ensure_ascii=False))
    for check_name in ["İstanbul", "Konya", "Antalya", "Kocaeli", "Şanlıurfa", "Hakkari"]:
        p = provinces_out[check_name]
        print(f"  {check_name}: pop={p['population']['totalPopulation']:,}, agriHa={p['agriculture']['totalAgriAreaHa']:,}, gdpUSD={p['industry']['gdpPerCapitaUSD']:,}$, osb={p['industry']['osbCount']}, nights={p['tourism']['totalNights']:,}")


if __name__ == "__main__":
    main()
