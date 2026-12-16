# Türkiye Çok Sektörlü Coğrafya, Enerji ve Sürdürülebilirlik Atlası

Türkiye'nin **81 ilini** kapsayan etkileşimli çok katmanlı coğrafi bilgi ve analiz web uygulamasıdır. Enerji kaynakları ve santraller modülünü eksiksiz koruyarak; **Nüfus & Demografi**, **Tarım & Hayvancılık**, **Sanayi & Ekonomi** ve **Turizm & Kültür** modüllerini tek harita ve il detay paneli altında birleştirir.

## Özellikler ve Tematik Modüller

1. **⚡ Enerji & Santraller (`ETKB · TEİAŞ · EPDK`)**
   - 81 il SVG haritasında pan/zoom, 4 enerji katmanı (*Baskın Kaynak*, *Kurulu Güç Yoğunluğu*, *Yenilenebilir Payı*, *Sürdürülebilirlik Skoru*), 8 kaynak filtresi, 7 bölge filtresi ve **Mega Santral İşaretçileri**.
   - Kademeli (`stagger`) animasyonlu `countUp` sayaçlar, SVG Donut grafiği, il bazlı santral kartları, coğrafya/sürdürülebilirlik notları ve **Kaynaklar (Artı/Eksi)** matrisi.
2. **👥 Nüfus & Demografi (`TÜİK ADNKS 2025 · NVİGM · Bölgesel Veri Platformu`)**
   - Nüfus yoğunluğu, toplam nüfus, yıllık artış hızı (`‰`), net göç hızı, ortanca yaş, ortalama hanehalkı büyüklüğü ve yoğun kent / orta yoğun kent / kır yerleşim dağılımı.
3. **🌾 Tarım & Hayvancılık (`TÜİK · Tarım ve Orman Bakanlığı · Bölgesel Veri Platformu`)**
   - Tarımsal uzmanlaşma kuşakları (*Tahıl, Meyve/Bağ, Örtü Altı/Turunçgil, Fındık/Çay, Mera/Hayvancılık*), işlenen tarım alanı (hektar), buğday/bitkisel üretim (ton), büyükbaş, küçükbaş ve arıcılık işletmeleri.
4. **🏭 Sanayi & Ekonomi (`STB · TÜİK 2025 İl GSYH · OSBÜK · TİM · Bölgesel Veri Platformu`)**
   - SEGE-2025 gelişmişlik sıralaması ve kademesi, kişi başına GSYH (TL ve USD), OSB sayısı/istihdamı, KSS istihdamı, yıllık il ihracatı, yüksek/orta-yüksek teknoloji istihdam payı ve GSYH sektörel dağılımı.
5. **🏛️ Turizm & Kültür (`KTB YİGM 2025 · TÜİK · Bölgesel Veri Platformu`)**
   - Turizm tipolojisi (*Kıyı, Kültür/UNESCO, Termal, Doğa/Kış, Gastronomi*), toplam konaklama gecelemesi, yabancı/yerli ziyaretçi payı, Bakanlık belgeli yatak kapasitesi, doluluk oranı ve destinasyon rehberi.
- **İl Detay İçi 5'li Sekme Geçişi & Birleşik Arama:** Seçili il kartı içinden anında 5 alan arasında geçiş yapabilir; il, plaka, santral, tarım ürünü, sanayi kolu veya turizm noktasına göre arama yapabilirsiniz.
- **Çok Sektörlü İl Karşılaştırma & Veri Kaynakları Sekmesi:** İki ili `Tümü (Özet)` veya tekil sektörlerde yan yana kıyaslayın; her kategoriye ait güncel kurum ve dönem bilgilerini `Veri Kaynakları` sekmesinde inceleyin.

## Güncel Resmî Veri Kaynakları ve Dönem Açıklaması (Aralık 2026 İtibarıyla)

Uygulamadaki bazı göstergelerde **2025** tarihinin görünmesinin sebebi, ilgili resmî kurumların il bazlı tam yıl kesin istatistiklerini bir yıl gecikmeli yayımlamasıdır (2026 yılı tam verileri 2027 içinde açıklanacaktır):

| Kategori | Kullanılan Resmî Veri & Dönem | Yayım / Güncellik Açıklaması |
| :--- | :--- | :--- |
| **⚡ Enerji & Santraller** | **TEİAŞ Kasım 2026** (`128.560 MW`, `45.811` santral, `%63,2` yenilenebilir), **EPDK Eylül 2026** (lisanssız GES), **ETKB 2025** yıllık üretim payları | Kurulu güç aylık yayımlandığı için **Kasım 2026** esas alınmıştır; yıllık üretim dağılımında ise 2026 henüz tamamlanmadığından **2025 tam yıl kesin** payları yer alır. |
| **👥 Nüfus & Demografi** | **TÜİK ADNKS 2025** (Bülten No: 53899 — `86.092.168` kişi, ortanca yaş `34,9`), **NVİGM** & **Bölgesel Veri Platformu (`dakaveri.tr`)** | TÜİK, 31 Aralık referanslı il nüfuslarını her yılın Şubat ayında açıklar. **9 Şubat 2026**'da yayımlanan bu seri mevcut en güncel kesin veridir (2026 nüfusu Şubat 2027'de yayımlanacaktır). |
| **🏭 Sanayi & Ekonomi** | **TÜİK 2025 İl Bazında GSYH** (Bülten No: 58162 — `714.682 TL` / `18.103 $`), **STB SEGE-2025**, **OSBÜK** (`371 OSB`), **Ticaret Bak. / TİM 2025** (`273,4 Milyar $`) & **`dakaveri.tr`** | İl Bazında GSYH her yıl Aralık ayında bir önceki yıl için yayımlanır (**9 Aralık 2026** tarihli en son bültendir). İhracatta tam yıl il kıyası için 2025 kesin serisi kullanılmıştır. |
| **🌾 Tarım & Hayvancılık** | **TÜİK & TOB 2025 Yıllık Kesin** (Bülten No: 58015 — `23,18 M ha` işlenen alan, `17,71 M` büyükbaş, `57,87 M` küçükbaş) & **`dakaveri.tr`** | 2026 yılı için yayımlanan *Bitkisel Üretim 2. Tahmini* (23 Ekim 2026) ulusal tahmindir; il bazlı tam seri 2025'tir. Hayvancılıkta ise **Haziran 2026** ara dönem bülteni (17 Eylül 2026) yayımlanmış olmakla birlikte yıllık kesin seri 2025'tir (bir sonraki yıllık bülten Şubat 2027). |
| **🏛️ Turizm & Kültür** | **KTB YİGM 2025 Yıllık Kesin** (`252,3 M` geceleme) + **2026 Kapasite** (`~1,94 M` belgeli yatak), **TÜİK** & **`dakaveri.tr`** (`arrivals2024`) | 2026 için yalnızca aylık ara bültenler (Ağustos/Eylül 2026) mevcuttur; 81 ilin tam yıl geceleme kıyası 2025 kesin bülteniyle yapılmıştır. *Konaklama Tesisi Girişi* (`arrivals2024`) alanı `dakaveri.tr` serisindeki son tam yıl olan 2024'e aittir. |

## Yerel Çalıştırma ve Veri Güncelleme

Uygulama sıfır harici çalışma zamanı bağımlılığıyla çalışır:

```bash
# Yerel sunucu ile çalıştırma
python3 -m http.server 8080

# İsteğe bağlı: Veri dosyalarını yeniden üretmek için
python3 scripts/generate_atlas_data.py
python3 scripts/generate_sectoral_data.py
```

---

**Hazırlayan:** Ömer Ercevahir