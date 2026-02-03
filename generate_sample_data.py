"""
tum_sayim_sonucu.xlsx dosyasini olusturan ornek veri uretici.
Gercek veri mevcut degilse bu script ile test verisi uretilir.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

random.seed(42)
np.random.seed(42)

MAGAZALAR = [
    "Istanbul Kadikoy", "Istanbul Besiktas", "Istanbul Uskudar",
    "Istanbul Bakirkoy", "Istanbul Sisli", "Istanbul Maltepe",
    "Istanbul Kartal", "Istanbul Pendik", "Istanbul Beylikduzu",
    "Istanbul Sariyer", "Istanbul Fatih", "Istanbul Eyupsultan",
    "Ankara Kizilay", "Ankara Cankaya", "Ankara Kecioren",
    "Ankara Etimesgut", "Ankara Mamak", "Ankara Sincan",
    "Izmir Karsiyaka", "Izmir Bornova", "Izmir Konak",
    "Izmir Buca", "Izmir Bayrakli", "Izmir Alsancak",
    "Bursa Osmangazi", "Bursa Nilufer", "Bursa Yildirim",
    "Antalya Muratpasa", "Antalya Konyaalti", "Antalya Kepez",
    "Adana Seyhan", "Adana Cukurova",
    "Gaziantep Sahinbey", "Gaziantep Sehitkamil",
    "Konya Selcuklu", "Konya Meram",
    "Mersin Yenisehir", "Mersin Toroslar",
    "Kayseri Melikgazi", "Kayseri Kocasinan",
    "Eskisehir Odunpazari", "Eskisehir Tepebasi",
    "Trabzon Ortahisar", "Samsun Ilkadim",
    "Denizli Pamukkale", "Mugla Bodrum",
    "Diyarbakir Baglar", "Malatya Battalgazi",
    "Sakarya Serdivan", "Kocaeli Gebze",
]

YILLAR = [2021, 2022, 2023, 2024, 2025]

rows = []

for yil in YILLAR:
    for mag in MAGAZALAR:
        envanter = np.random.randint(5000, 50000)

        if yil == 2021:
            eksik_oran = np.random.uniform(0.01, 0.08)
            fazla_oran = np.random.uniform(0.005, 0.04)
        elif yil == 2022:
            eksik_oran = np.random.uniform(0.008, 0.06)
            fazla_oran = np.random.uniform(0.004, 0.035)
        elif yil == 2023:
            eksik_oran = np.random.uniform(0.006, 0.05)
            fazla_oran = np.random.uniform(0.003, 0.03)
        elif yil == 2024:
            eksik_oran = np.random.uniform(0.004, 0.04)
            fazla_oran = np.random.uniform(0.002, 0.025)
        else:
            eksik_oran = np.random.uniform(0.002, 0.03)
            fazla_oran = np.random.uniform(0.001, 0.02)

        eksik_adet = int(envanter * eksik_oran)
        fazla_adet = int(envanter * fazla_oran)

        birim_fiyat = np.random.uniform(20, 500)
        eksik_tutar = round(eksik_adet * birim_fiyat, 2)
        fazla_tutar = round(fazla_adet * birim_fiyat, 2)

        ay = np.random.choice([3, 6, 9, 12])
        gun = np.random.randint(1, 28)
        tarih = datetime(yil, ay, gun)

        rows.append({
            "Sayılan Mağaza": mag,
            "Sayım Tarihi": tarih,
            "Envanter": envanter,
            "Eksik Adet": eksik_adet,
            "Fazla Adet": fazla_adet,
            "Eksik Tutar": eksik_tutar,
            "Fazla Tutar": fazla_tutar,
        })

df = pd.DataFrame(rows)
df.to_excel("tum_sayim_sonucu.xlsx", index=False)
print(f"Dosya olusturuldu: tum_sayim_sonucu.xlsx ({len(df)} satir, {df['Sayılan Mağaza'].nunique()} magaza, {len(YILLAR)} yil)")
