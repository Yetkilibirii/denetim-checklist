"""
Stok Sayim Analiz Dashboard Uretici
====================================
tum_sayim_sonucu.xlsx dosyasini okur, analiz eder ve index.html uretir.

Kullanim:
    python3 dashboard.py
"""

import sys
import re
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from pathlib import Path

EXCEL_FILE = "tum_sayim_sonucu.xlsx"
OUTPUT_FILE = "index.html"

REQUIRED_COLUMNS = [
    "Sayılan Mağaza",
    "Sayım Tarihi",
    "Envanter",
    "Eksik Adet",
    "Fazla Adet",
    "Eksik Tutar",
    "Fazla Tutar",
]

NUMERIC_COLUMNS = ["Envanter", "Eksik Adet", "Fazla Adet", "Eksik Tutar", "Fazla Tutar"]


# ---------------------------------------------------------------------------
# STEP 1 — DATA LOADING & CLEANING
# ---------------------------------------------------------------------------
def load_and_clean(path: str) -> pd.DataFrame:
    """Excel dosyasini oku, kolon adlarini normalize et, tipleri duzelt."""
    df = pd.read_excel(path)

    # Kolon adlarindaki \n, fazla bosluk ve strip
    df.columns = [re.sub(r"\s+", " ", c.replace("\n", " ")).strip() for c in df.columns]

    # Zorunlu kolon kontrolu
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        sys.exit(f"HATA: Eksik kolonlar: {missing}")

    # Sayim Tarihi -> datetime
    df["Sayım Tarihi"] = pd.to_datetime(df["Sayım Tarihi"], errors="coerce")

    # YIL kolonu
    df["YIL"] = df["Sayım Tarihi"].dt.year

    # Sayisal kolonlari numeric'e cevir
    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    # Envanter 0 olan satirlari cikar (bolme hatasi onlemi)
    df = df[df["Envanter"] > 0].copy()

    return df


# ---------------------------------------------------------------------------
# STEP 2 — METRIC CALCULATIONS
# ---------------------------------------------------------------------------
def calculate_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """Her satir icin turetilmis metrikleri hesapla."""
    df["StokHataOrani"] = (df["Eksik Adet"] + df["Fazla Adet"]) / df["Envanter"]
    df["ToplamAdetFarki"] = df["Fazla Adet"] - df["Eksik Adet"]
    df["ToplamTutarFarki"] = df["Fazla Tutar"] - df["Eksik Tutar"]
    df["MutlakTutarDuzeltme"] = df["ToplamTutarFarki"].abs()
    df["MutlakAdetDuzeltme"] = df["ToplamAdetFarki"].abs()
    return df


# ---------------------------------------------------------------------------
# STEP 3 — YEARLY AGGREGATION
# ---------------------------------------------------------------------------
def yearly_aggregation(df: pd.DataFrame) -> pd.DataFrame:
    """Yillik ozet metrikler."""
    agg = df.groupby("YIL").agg(
        OrtStokHataOrani=("StokHataOrani", "mean"),
        TopMutlakAdetDuzeltme=("MutlakAdetDuzeltme", "sum"),
        TopMutlakTutarDuzeltme=("MutlakTutarDuzeltme", "sum"),
        SayimAdedi=("Sayılan Mağaza", "count"),
    ).reset_index()
    return agg


# ---------------------------------------------------------------------------
# STEP 4 — CRITICAL COMPARISON
# ---------------------------------------------------------------------------
def critical_comparison(df: pd.DataFrame) -> pd.DataFrame:
    """2021 en kotu 10 magazanin 2025 ile karsilastirmasi."""
    df_2021 = df[df["YIL"] == 2021].copy()
    df_2025 = df[df["YIL"] == 2025].copy()

    if df_2021.empty:
        return pd.DataFrame(columns=[
            "Mağaza", "2021 Sıra", "2021 Stok Hata %", "2025 Stok Hata %", "Durum"
        ])

    # 2021 magaza bazinda stok hata orani (ayni magaza birden fazla sayim olabilir)
    hata_2021 = (
        df_2021.groupby("Sayılan Mağaza")["StokHataOrani"]
        .mean()
        .reset_index()
        .sort_values("StokHataOrani", ascending=False)
    )
    top10 = hata_2021.head(10).reset_index(drop=True)
    top10["Sira"] = range(1, len(top10) + 1)

    # 2025 magaza bazinda stok hata orani
    hata_2025 = (
        df_2025.groupby("Sayılan Mağaza")["StokHataOrani"]
        .mean()
        .reset_index()
    )

    merged = top10.merge(hata_2025, on="Sayılan Mağaza", how="left", suffixes=("_2021", "_2025"))

    rows = []
    for _, r in merged.iterrows():
        magaza = r["Sayılan Mağaza"]
        sira = int(r["Sira"])
        hata21 = r["StokHataOrani_2021"]
        hata25 = r.get("StokHataOrani_2025", np.nan)

        if pd.isna(hata25):
            durum = "Veri Yok"
            hata25_val = None
        elif hata25 < hata21:
            durum = "İyileşti"
            hata25_val = hata25
        else:
            durum = "Kötüleşti"
            hata25_val = hata25

        rows.append({
            "Mağaza": magaza,
            "2021 Sıra": sira,
            "2021 Stok Hata %": round(hata21 * 100, 2),
            "2025 Stok Hata %": round(hata25_val * 100, 2) if hata25_val is not None else "Veri Yok",
            "Durum": durum,
        })

    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# STEP 5 — KPI CALCULATIONS
# ---------------------------------------------------------------------------
def calculate_kpis(df: pd.DataFrame, yearly: pd.DataFrame) -> dict:
    """Dashboard KPI degerleri."""
    toplam_sayim = len(df)
    toplam_magaza = df["Sayılan Mağaza"].nunique()

    # 2021 ve 2025 ortalama stok hata orani
    y2021 = yearly[yearly["YIL"] == 2021]
    y2025 = yearly[yearly["YIL"] == 2025]

    hata_2021 = y2021["OrtStokHataOrani"].values[0] * 100 if len(y2021) > 0 else None
    hata_2025 = y2025["OrtStokHataOrani"].values[0] * 100 if len(y2025) > 0 else None

    if hata_2021 is not None and hata_2025 is not None:
        hata_degisim = round(hata_2025 - hata_2021, 2)
    else:
        hata_degisim = None

    toplam_tutar_duzeltme = df["MutlakTutarDuzeltme"].sum()
    toplam_adet_duzeltme = df["MutlakAdetDuzeltme"].sum()

    return {
        "toplam_sayim": toplam_sayim,
        "toplam_magaza": toplam_magaza,
        "hata_2021": round(hata_2021, 2) if hata_2021 else "Veri Yok",
        "hata_2025": round(hata_2025, 2) if hata_2025 else "Veri Yok",
        "hata_degisim": hata_degisim,
        "toplam_tutar_duzeltme": round(toplam_tutar_duzeltme, 2),
        "toplam_adet_duzeltme": int(toplam_adet_duzeltme),
    }


# ---------------------------------------------------------------------------
# STEP 5 — HTML DASHBOARD
# ---------------------------------------------------------------------------
def build_line_chart(yearly: pd.DataFrame) -> str:
    """Yillara gore ortalama stok hata orani (line chart)."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=yearly["YIL"].astype(str),
        y=(yearly["OrtStokHataOrani"] * 100).round(2),
        mode="lines+markers+text",
        text=(yearly["OrtStokHataOrani"] * 100).round(2).astype(str) + "%",
        textposition="top center",
        line=dict(color="#3b82f6", width=3),
        marker=dict(size=10, color="#2563eb"),
        name="Stok Hata Oranı (%)",
    ))
    fig.update_layout(
        title=dict(text="Yıllara Göre Ortalama Stok Hata Oranı (%)", font=dict(size=16)),
        xaxis_title="Yıl",
        yaxis_title="Stok Hata Oranı (%)",
        template="plotly_white",
        height=400,
        margin=dict(l=40, r=40, t=60, b=40),
        yaxis=dict(rangemode="tozero"),
    )
    return fig.to_html(full_html=False, include_plotlyjs=False)


def build_bar_chart(yearly: pd.DataFrame) -> str:
    """Yillara gore toplam stok duzeltme tutari (bar chart)."""
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=yearly["YIL"].astype(str),
        y=yearly["TopMutlakTutarDuzeltme"].round(2),
        text=yearly["TopMutlakTutarDuzeltme"].apply(lambda v: f"₺{v:,.0f}"),
        textposition="outside",
        marker_color="#10b981",
        name="Toplam Düzeltme Tutarı (₺)",
    ))
    fig.update_layout(
        title=dict(text="Yıllara Göre Toplam Stok Düzeltme Tutarı (₺)", font=dict(size=16)),
        xaxis_title="Yıl",
        yaxis_title="Tutar (₺)",
        template="plotly_white",
        height=400,
        margin=dict(l=40, r=40, t=60, b=40),
        yaxis=dict(rangemode="tozero"),
    )
    return fig.to_html(full_html=False, include_plotlyjs=False)


def build_comparison_table(comp: pd.DataFrame) -> str:
    """2021 vs 2025 karsilastirma tablosu HTML."""
    if comp.empty:
        return '<p style="text-align:center;color:#9ca3af;">Karşılaştırma verisi bulunamadı.</p>'

    rows_html = ""
    for _, r in comp.iterrows():
        durum = r["Durum"]
        if durum == "İyileşti":
            badge = '<span class="badge badge-green">İyileşti</span>'
        elif durum == "Kötüleşti":
            badge = '<span class="badge badge-red">Kötüleşti</span>'
        else:
            badge = '<span class="badge badge-gray">Veri Yok</span>'

        hata25 = r["2025 Stok Hata %"]
        hata25_display = f"%{hata25}" if hata25 != "Veri Yok" else "Veri Yok"

        rows_html += f"""
        <tr>
            <td>{r['Mağaza']}</td>
            <td style="text-align:center;">{r['2021 Sıra']}</td>
            <td style="text-align:center;">%{r['2021 Stok Hata %']}</td>
            <td style="text-align:center;">{hata25_display}</td>
            <td style="text-align:center;">{badge}</td>
        </tr>"""

    return f"""
    <table>
        <thead>
            <tr>
                <th>Mağaza</th>
                <th style="text-align:center;">2021 Sıra</th>
                <th style="text-align:center;">2021 Stok Hata %</th>
                <th style="text-align:center;">2025 Stok Hata %</th>
                <th style="text-align:center;">Durum</th>
            </tr>
        </thead>
        <tbody>{rows_html}
        </tbody>
    </table>"""


def generate_html(kpis: dict, line_chart: str, bar_chart: str, table_html: str) -> str:
    """Tek dosya HTML dashboard uret."""

    hata_degisim = kpis["hata_degisim"]
    if hata_degisim is not None:
        if hata_degisim < 0:
            degisim_color = "#10b981"
            degisim_arrow = "↓"
        else:
            degisim_color = "#ef4444"
            degisim_arrow = "↑"
        degisim_display = f"{degisim_arrow} {abs(hata_degisim):.2f} pp"
        degisim_subtitle = f"%{kpis['hata_2021']} → %{kpis['hata_2025']}"
    else:
        degisim_color = "#6b7280"
        degisim_display = "Veri Yok"
        degisim_subtitle = ""

    html = f"""<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Stok Sayım Analiz Dashboard</title>
    <script src="https://cdn.plot.ly/plotly-2.35.0.min.js"></script>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #f1f5f9;
            color: #1e293b;
            line-height: 1.6;
        }}
        .header {{
            background: linear-gradient(135deg, #1e3a5f 0%, #2563eb 100%);
            color: white;
            padding: 2rem;
            text-align: center;
        }}
        .header h1 {{ font-size: 1.75rem; font-weight: 700; }}
        .header p {{ opacity: 0.85; margin-top: 0.25rem; font-size: 0.95rem; }}
        .container {{ max-width: 1200px; margin: 0 auto; padding: 1.5rem; }}

        /* KPI Cards */
        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
            gap: 1rem;
            margin-bottom: 2rem;
        }}
        .kpi-card {{
            background: white;
            border-radius: 12px;
            padding: 1.5rem;
            box-shadow: 0 1px 3px rgba(0,0,0,0.08);
            text-align: center;
        }}
        .kpi-card .label {{
            font-size: 0.8rem;
            color: #64748b;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            font-weight: 600;
        }}
        .kpi-card .value {{
            font-size: 2rem;
            font-weight: 800;
            margin: 0.5rem 0 0.25rem;
        }}
        .kpi-card .subtitle {{
            font-size: 0.8rem;
            color: #94a3b8;
        }}

        /* Chart cards */
        .chart-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
            gap: 1.5rem;
            margin-bottom: 2rem;
        }}
        .chart-card {{
            background: white;
            border-radius: 12px;
            padding: 1rem;
            box-shadow: 0 1px 3px rgba(0,0,0,0.08);
        }}

        /* Table */
        .table-section {{
            background: white;
            border-radius: 12px;
            padding: 1.5rem;
            box-shadow: 0 1px 3px rgba(0,0,0,0.08);
            margin-bottom: 2rem;
        }}
        .table-section h2 {{
            font-size: 1.1rem;
            margin-bottom: 1rem;
            color: #334155;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 0.9rem;
        }}
        thead th {{
            background: #f8fafc;
            padding: 0.75rem 1rem;
            border-bottom: 2px solid #e2e8f0;
            color: #475569;
            font-weight: 600;
            text-align: left;
        }}
        tbody td {{
            padding: 0.75rem 1rem;
            border-bottom: 1px solid #f1f5f9;
        }}
        tbody tr:hover {{ background: #f8fafc; }}

        .badge {{
            display: inline-block;
            padding: 0.2rem 0.6rem;
            border-radius: 9999px;
            font-size: 0.75rem;
            font-weight: 600;
        }}
        .badge-green {{ background: #dcfce7; color: #166534; }}
        .badge-red {{ background: #fee2e2; color: #991b1b; }}
        .badge-gray {{ background: #f1f5f9; color: #64748b; }}

        .footer {{
            text-align: center;
            padding: 1.5rem;
            color: #94a3b8;
            font-size: 0.8rem;
        }}

        @media (max-width: 640px) {{
            .chart-grid {{ grid-template-columns: 1fr; }}
            .kpi-grid {{ grid-template-columns: repeat(2, 1fr); }}
            .kpi-card .value {{ font-size: 1.4rem; }}
        }}
    </style>
</head>
<body>

<div class="header">
    <h1>Stok Sayim Denetim Dashboard</h1>
    <p>2021 – 2025 Magaza Stok Sayim Analizi</p>
</div>

<div class="container">

    <!-- KPI Cards -->
    <div class="kpi-grid">
        <div class="kpi-card">
            <div class="label">Toplam Sayim Adedi</div>
            <div class="value" style="color:#2563eb;">{kpis['toplam_sayim']:,}</div>
            <div class="subtitle">2021 – 2025</div>
        </div>
        <div class="kpi-card">
            <div class="label">Toplam Magaza</div>
            <div class="value" style="color:#7c3aed;">{kpis['toplam_magaza']}</div>
            <div class="subtitle">Benzersiz magaza sayisi</div>
        </div>
        <div class="kpi-card">
            <div class="label">Stok Hata Orani Degisimi</div>
            <div class="value" style="color:{degisim_color};">{degisim_display}</div>
            <div class="subtitle">{degisim_subtitle}</div>
        </div>
        <div class="kpi-card">
            <div class="label">Toplam Duzeltme</div>
            <div class="value" style="color:#059669;">₺{kpis['toplam_tutar_duzeltme']:,.0f}</div>
            <div class="subtitle">{kpis['toplam_adet_duzeltme']:,} adet</div>
        </div>
    </div>

    <!-- Charts -->
    <div class="chart-grid">
        <div class="chart-card">
            {line_chart}
        </div>
        <div class="chart-card">
            {bar_chart}
        </div>
    </div>

    <!-- Comparison Table -->
    <div class="table-section">
        <h2>2021 En Kotu 10 Magazanin 2025 Performansi</h2>
        {table_html}
    </div>

</div>

<div class="footer">
    Stok Sayim Denetim Dashboard &mdash; Veriler tum_sayim_sonucu.xlsx dosyasindan uretilmistir.
</div>

</body>
</html>"""
    return html


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------
def main():
    print("=" * 60)
    print("Stok Sayim Analiz Dashboard Uretici")
    print("=" * 60)

    # STEP 1
    print("\n[1/5] Veri yukleniyor ve temizleniyor...")
    df = load_and_clean(EXCEL_FILE)
    print(f"      {len(df)} satir, {df['Sayılan Mağaza'].nunique()} magaza, "
          f"yillar: {sorted(df['YIL'].dropna().unique().tolist())}")

    # STEP 2
    print("[2/5] Metrikler hesaplaniyor...")
    df = calculate_metrics(df)

    # STEP 3
    print("[3/5] Yillik agrega hesaplaniyor...")
    yearly = yearly_aggregation(df)
    for _, row in yearly.iterrows():
        print(f"      {int(row['YIL'])}: Ort. Hata %{row['OrtStokHataOrani']*100:.2f}, "
              f"Duzeltme: {int(row['TopMutlakAdetDuzeltme'])} adet / "
              f"₺{row['TopMutlakTutarDuzeltme']:,.0f}")

    # STEP 4
    print("[4/5] 2021 vs 2025 karsilastirma tablosu olusturuluyor...")
    comp = critical_comparison(df)
    if not comp.empty:
        for _, r in comp.iterrows():
            print(f"      {r['2021 Sıra']}. {r['Mağaza']}: "
                  f"2021=%{r['2021 Stok Hata %']} → 2025={r['2025 Stok Hata %']} [{r['Durum']}]")

    # STEP 5
    print("[5/5] HTML dashboard uretiliyor...")
    kpis = calculate_kpis(df, yearly)
    line_chart = build_line_chart(yearly)
    bar_chart = build_bar_chart(yearly)
    table_html = build_comparison_table(comp)
    html = generate_html(kpis, line_chart, bar_chart, table_html)

    Path(OUTPUT_FILE).write_text(html, encoding="utf-8")
    print(f"\n>>> Dashboard uretildi: {OUTPUT_FILE}")
    print("=" * 60)


if __name__ == "__main__":
    main()
