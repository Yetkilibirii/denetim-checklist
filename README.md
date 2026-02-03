# Stok Sayim Denetim Dashboard

Excel dosyasindan (2021-2025 stok sayimlari) veri okuyup analiz yapan ve HTML dashboard ureten proje.

## Kurulum

```bash
pip install -r requirements.txt
```

## Kullanim

1. `tum_sayim_sonucu.xlsx` dosyasini proje dizinine koyun.
2. Dashboard'u uretin:

```bash
python3 dashboard.py
```

3. `index.html` dosyasini tarayicida acin.

### Ornek Veri Uretimi

Gercek Excel dosyaniz yoksa test verisi uretebilirsiniz:

```bash
python3 generate_sample_data.py
python3 dashboard.py
```

## Zorunlu Excel Kolonlari

| Kolon | Tip |
|---|---|
| Sayilan Magaza | Metin |
| Sayim Tarihi | Tarih |
| Envanter | Sayi |
| Eksik Adet | Sayi |
| Fazla Adet | Sayi |
| Eksik Tutar | Sayi |
| Fazla Tutar | Sayi |

## Dashboard Icerigi

- **KPI Kartlari**: Toplam sayim, magaza sayisi, hata orani degisimi, duzeltme toplamlari
- **Grafik 1**: Yillara gore ortalama stok hata orani (Line)
- **Grafik 2**: Yillara gore toplam stok duzeltme tutari (Bar)
- **Tablo**: 2021'in en kotu 10 magazasinin 2025 performansi
