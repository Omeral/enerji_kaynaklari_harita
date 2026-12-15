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

## Güncel Resmî Veri Kaynakları

- **Enerji:** T.C. Enerji ve Tabii Kaynaklar Bakanlığı (ETKB), TEİAŞ Kurulu Güç Raporları (Kasım 2026: `128.560 MW`, `45.811` santral, `%63,2` yenilenebilir) ve EPDK Elektrik Piyasası Sektör Raporları (Eylül 2026).
- **Nüfus & Demografi:** TÜİK Adrese Dayalı Nüfus Kayıt Sistemi (2025 ADNKS — `86.092.168` kişi, ortanca yaş `34,9`), NVİGM ve T.C. Sanayi ve Teknoloji Bakanlığı Kalkınma Ajansları Genel Müdürlüğü Bölgesel Veri Platformu (`dakaveri.tr`).
- **Tarım & Hayvancılık:** TÜİK Bitkisel ve Hayvansal Üretim İstatistikleri (2025), T.C. Tarım ve Orman Bakanlığı (`23,18 M ha` işlenen tarım alanı, `17,71 M` büyükbaş, `57,87 M` küçükbaş) ve Bölgesel Veri Platformu (`dakaveri.tr`).
- **Sanayi & Ekonomi:** TÜİK 2025 İl Bazında GSYH (Aralık 2026 yayımı — `714.682 TL` / `18.103 $`), Sanayi ve Teknoloji Bakanlığı SEGE-2025, OSBÜK (`371 OSB`), Ticaret Bakanlığı / TİM (`273,4 Milyar $` ihracat) ve Bölgesel Veri Platformu (`dakaveri.tr`).
- **Turizm & Kültür:** T.C. Kültür ve Turizm Bakanlığı Yatırım ve İşletmeler Genel Müdürlüğü (YİGM 2025 Konaklama İstatistikleri — `252,3 M` izlenen geceleme, `1,94 M` Bakanlık belgeli yatak), TÜİK ve Bölgesel Veri Platformu (`dakaveri.tr`).

## Yerel Çalıştırma ve Veri Güncelleme

Uygulama sıfır harici çalışma zamanı bağımlılığıyla çalışır:

```bash
# Yerel sunucu ile çalıştırma
python3 -m http.server 8080

# İsteğe bağlı: Veri dosyalarını yeniden üretmek için
python3 scripts/generate_atlas_data.py
python3 scripts/generate_sectoral_data.py
```