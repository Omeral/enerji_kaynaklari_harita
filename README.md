# Türkiye Enerji Kaynakları, Santraller ve Sürdürülebilirlik Atlası

T.C. Enerji ve Tabii Kaynaklar Bakanlığı (ETKB), TEİAŞ (Kasım 2026 Kurulu Güç Raporu) ve EPDK (Eylül 2026 Lisanssız GES Raporu) verilerine dayalı olarak hazırlanmış; Türkiye'nin 81 ilini kapsayan etkileşimli enerji coğrafyası ve sürdürülebilirlik web uygulamasıdır.

## Özellikler

- **81 İl Etkileşimli SVG Haritası:**
  - Pan & zoom (yakınlaştırma/kaydırma) destekli vektörel harita.
  - 4 farklı harita renklendirme katmanı: *Baskın Enerji Kaynağı*, *Kurulu Güç Yoğunluğu (MW)*, *Yenilenebilir Enerji Payı (%)* ve *Sürdürülebilirlik Skoru (0–100)*.
  - 8 enerji kaynağına göre anlık filtreleme (*HES, GES, RES, JES, Termik-Kömür, Doğal Gaz, Biyokütle, Nükleer*) ve 7 coğrafi bölge filtresi.
  - Harita üzerinde tıklanabilir stratejik **Mega Santral İşaretçileri** (*Atatürk HES, Karakaya HES, Keban HES, Ilısu HES, Karapınar YEKA GES, Efeler JES, ZETES, Afşin-Elbistan, Akkuyu NGS* vb.).
- **Animatif İl Detay Paneli:**
  - Herhangi bir ile tıklandığında kademeli (`stagger`) animasyonla açılan il kartı.
  - Animasyonlu `countUp` sayaçlar, dinamik SVG Donut (halka) grafiği ve kaynak bazlı yatay oran çubukları.
  - İldeki öne çıkan gerçek santrallerin kapasite (MW), konum/havza ve teknik özet kartları.
  - Uzman coğrafyacı gözüyle **Fiziki Coğrafya & Kaynak Analizi** ve **Sürdürülebilirlik & Çevresel Etki Notları**.
- **Enerji Kaynakları Avantaj–Dezavantaj Rehberi:**
  - 8 enerji kaynağının coğrafi yerleşim ilkeleri, kapasite faktörleri, yaşam döngüsü emisyonları (`gCO₂eq/kWh`), avantajları, dezavantajları ve karşılaştırmalı teknik matris tablosu.
- **İki İli Karşılaştırma Modu:**
  - Herhangi iki ili yan yana getirerek kurulu güç, kaynak çeşitliliği, yenilenebilir oranı ve sürdürülebilirlik notlarını ortak ölçekte karşılaştırma.

## Güncel Ulusal Veriler (Kasım 2026 — ETKB / TEİAŞ)

- **Toplam Kurulu Güç:** `128.560 MW`
- **Toplam Santral Sayısı:** `45.811`
- **Yenilenebilir Enerji Kurulu Gücü:** `81.267 MW` (`%63,2`)
- **Kaynak Dağılımı:** Hidroelektrik (`32.301 MW` / `%25,1`), Güneş (`29.422 MW` / `%22,9`), Doğal Gaz (`24.773 MW` / `%19,3`), Kömür (`22.031 MW` / `%17,1`), Rüzgâr (`15.585 MW` / `%12,1`), Biyokütle & Atık Isı (`2.415 MW` / `%1,9`), Jeotermal (`1.798 MW` / `%1,4`).

## Yerel Çalıştırma ve Veri Güncelleme

Uygulama sıfır harici çalışma zamanı bağımlılığıyla çalışır:

```bash
# Yerel sunucu ile çalıştırma
python3 -m http.server 8080

# İsteğe bağlı: 81 il SVG ve veri dosyasını yeniden üretmek için
python3 scripts/generate_atlas_data.py
```