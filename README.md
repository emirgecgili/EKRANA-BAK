# 👁 EKRANA BAK

Ekrandan baktığın sürece kamera tam ekran görünür. Gözünü ayırınca ekran ikiye bölünür — sol tarafta küçülmüş kamera, sağ tarafta otomatik video oynatılır. Geri bakınca video durur ve kamera tekrar tam ekrana döner.

macOS menu bar'ına entegre çalışır.

---

## Özellikler

- Gerçek zamanlı göz tespiti (OpenCV)
- Göz teması kesilince otomatik video oynatma
- Göz teması kurulunca video durma
- Kamera tam ekran → bölünmüş ekran animasyonu
- macOS menu bar entegrasyonu
- Geri sayım overlay
- afplay ile sesli video oynatma

---

## Gereksinimler

- macOS 12 veya üzeri
- Python 3.10 veya üzeri

Python yüklü değilse → [python.org](https://www.python.org/downloads/) adresinden indir.

---

## Kurulum

### 1. Projeyi İndir
Sağ üstte yeşil **Code** butonuna tıkla → **Download ZIP** → ZIP'i çıkart.

Ya da terminalde:
```bash
git clone https://github.com/emirgecgili/EKRANA-BAK.git
cd EKRANA-BAK
```

### 2. Terminali Aç
Mac'te **Spotlight** (⌘ + Boşluk) → `Terminal` yaz → Enter.

### 3. Klasöre Gir
```bash
cd ~/Downloads/EKRANA-BAK-main
```
> ZIP ile indirdiysen klasör adı `EKRANA-BAK-main` olur. Git ile klonladıysan `EKRANA-BAK` olur.

### 4. Sanal Ortam Oluştur
```bash
python3 -m venv venv
source venv/bin/activate
```
> Terminalde satırın başında `(venv)` yazısı görünüyorsa doğru yoldasın.

### 5. Gerekli Kütüphaneleri Yükle
```bash
pip install -r requirements.txt
```

### 6. Çalıştır
```bash
python3 main.py
```

---

## Kullanım

1. Menu bar'da **👁** ikonuna tıkla
2. **▶ Takibi Başlat**'a bas
3. `~/Movies/GozTakip` klasörüne video dosyalarını ekle
4. **📂 Video Klasörünü Aç** ile klasörü Finder'da açabilirsin

> Her yeni terminalde `source venv/bin/activate` komutunu çalıştırmayı unutma!

---

## Kamera İzni

İlk çalıştırmada macOS kamera izni isteyecektir.

**Sistem Ayarları → Gizlilik ve Güvenlik → Kamera → Terminal ✓**

---

## Desteklenen Video Formatları

`.mp4` `.mov` `.avi` `.mkv` `.m4v`

---

## Ayarlar

`config/settings.json` dosyasından özelleştirilebilir:

| Ayar | Varsayılan | Açıklama |
|---|---|---|
| `video_folder` | `~/Movies/GozTakip` | Video klasörü |
| `face_missing_threshold` | `3.0` | Kaç saniye sonra video başlasın |
| `shuffle_videos` | `false` | Karışık sıra |

---

## Sorun mu Yaşıyorsun?

**"No module named cv2"** hatası → `source venv/bin/activate` komutunu çalıştırdın mı?

**Kamera açılmıyor** → Sistem Ayarları → Gizlilik → Kamera → Terminal'e izin ver.

**Video sesi gelmiyor** → Video dosyasının `.mp4` veya `.mov` formatında olduğundan emin ol.

---

## Lisans

MIT — Dilediğin gibi kullanabilirsin.

---

*15 yaşında bir bilişim öğrencisi tarafından yapıldı 👨‍💻*
