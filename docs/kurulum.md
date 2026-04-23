# 👁 Göz Takip Video Sistemi — Kurulum

## Gereksinimler
- macOS 12+
- Python 3.10+

## Kurulum

```bash
# 1. Bağımlılıkları yükle
pip3 install -r requirements.txt

# 2. Uygulamayı başlat (menu bar'a oturur)
python3 main.py
```

## İlk çalıştırmada
1. macOS **kamera izni** isteyecek → izin ver
2. Menu bar'da **👁** ikonu görünür
3. **▶ Takibi Başlat** seçeneğine tıkla
4. **Video Klasörünü Aç** ile `~/Movies/GozTakip` klasörüne videolarını ekle

## Menu Bar menüsü

| Seçenek | Açıklama |
|---|---|
| ▶ Takibi Başlat | Kamerayı ve takibi aktif eder |
| 📂 Video Klasörünü Aç | Video klasörünü Finder'da açar |
| 🔄 Listeyi Yenile | Klasörü yeniden tarar |
| ⏱ Gecikme Süresini Ayarla | Kaç saniye sonra video başlasın |
| 🔀 Karışık Sıra | Videoları rastgele oynat |
| 📷 Kamera Önizleme | Küçük kamera penceresi göster |
| 🚀 Başlangıçta Otomatik Aç | Mac açılınca otomatik başlat |

## Testleri çalıştır

```bash
python3 -m pytest tests/ -v
```