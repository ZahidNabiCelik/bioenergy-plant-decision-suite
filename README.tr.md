# BioEnergy Plant Decision Suite - Biyogaz Tesisi Rasyon Optimizasyonu ve Erken Uyarı Platformu

> **[English Documentation (README.md)](README.md)** | **[Teknik Spesifikasyon (SPEC.md)](docs/SPEC.md)** | **[Ürün Gereksinimleri (PRD.md)](docs/PRD.md)** | **[Agile Yol Haritası (AGILE_ROADMAP.md)](docs/AGILE_ROADMAP.md)**

---

## 1. Yönetici Özeti ve Ürün Değer Önerisi

`BioEnergy Plant Decision Suite`, fiziksel sensör veya tesis SCADA erişimi gerektirmeden orta-büyük ölçekli bir mezofilik biyometanizasyon tesisini (`1,5 MWe` CHP, `3.000 m³` aktif reaktör, `120 ton/gün` kapasite) dijital laboratuvar olarak modelleyen açık kaynaklı bir karar destek platformudur.

Proje; **Technical Product Owner**, **Endüstri / Yöneylem Araştırması Mühendisi** ve **Veri Bilimcisi** disiplinlerini tek bir deterministik (`RANDOM_SEED = 42`) ve modüler kod tabanında birleştirir:
- **Sıfır Saha Bağımlılığı:** Literatür aralıklarından üretilmiş `730` günlük sentetik tarihsel besleme ve `168` saatlik 4 senaryolu SCADA telemetri verileriyle çalışır; sentetik veri sınırlarını ve sabit gider öncesi brüt marj kapsamını şeffafça beyan eder.
- **Jenerik Referans Tesis:** Kod tabanında ve dokümanlarda hiçbir gerçek şirket, belediye veya tesis adı geçmez.
- **ISA-101 High-Performance HMI:** Yan menüsüz sakin kontrol odası zemini (`#F4F5F7`), tek etkileşim rengi Endüstriyel Petrol (`#0E7490`), form korumalı popover kontrolleri, inline SVG kıvılcım çizgileri (sparkline), her kutu ve kontrolde 3 parçalı `?` ipuçları ve model yeniden eğitimi olmadan çalışan **`EN | TR`** dil geçişi (varsayılan `EN`) sunar.

---

## 2. Canlı Demo

- **Streamlit Community Cloud:** [`https://bioenergy-plant-decision-suite.streamlit.app`](https://bioenergy-plant-decision-suite.streamlit.app) *(yayın yer tutucusu - Streamlit Community Cloud bağlantısı sonrası güncel link eklenecektir)*
- **Kullanım Notu:** Uygulama varsayılan olarak İngilizce (`EN`) açılır; sağ üstteki **`EN | TR`** düğmesiyle anında Türkçe arayüze geçilebilir ve **`ⓘ Metodoloji`** açılır penceresinden tüm birim maliyet ile denklem varsayımları incelenebilir.

---

## 3. Mimari ve Temel Modüller

### Modül 1 - Atık Rasyonu Tahminleme ve Net Gelir Optimizatörü ("Predict-then-Optimize + Non-Linear Digital Twin")
- **ML Dijital İkiz (`src/models/yield_predictor.py`):** `730` günlük sentetik veri üzerinde eğitilmiş `GradientBoostingRegressor` (%20 test ayrımında **`R² = 0,9816`**, **`MAE = 89,16 Nm³/gün`**, **`RMSE = 118,38 Nm³/gün`**). Asimetrik mezofilik sıcaklık tepkisini, `C/N` inhibisyonunu, `OLR` aşırı yükleme cezasını ve ko-dijesyon sinerjisini modeller.
- **Doğrusallaştırılmış LP Optimizatörü (`src/models/optimizer.py`):** `PuLP` (`CBC`) çözücüsü, ML katmanından gelen sıcaklık düzeltme katsayısı $\alpha(T) \in [0{,}50, 1{,}10]$ ile günlük brüt hammadde kâr marjını (`Elektrik Satış Geliri - Net Hammadde Maliyeti`) maksimize eder:
  - Çapraz çarpımla doğrusallaştırılmış $C/N \in [20, 30]$ kısıtları: $\sum (C_i - 20 N_i)x_i \ge 0$ ve $\sum (C_i - 30 N_i)x_i \le 0$
  - Doğrusallaştırılmış Kuru Madde limiti (`KM% <= %14,0`): $\sum (\text{KM}_i - \text{KM}_{\max})x_i \le 0$
  - Yaş kütle bazlı Organik Yükleme Hızı (`OLR <= 4,5 kg OKM/(m³·gün)`): $\frac{\sum (\text{OKM}_{\text{yaş},i} \cdot 1000 \cdot x_i)}{3000} \le \text{OLR}_{\max}$
  - Toplam besleme (`30-120 ton/gün`), hammadde stok limitleri, `36.000 kWh/gün` CHP tavanı ve `food_waste` negatif maliyet (kabul ücreti) desteği.
- **Doğrulanmış Varsayılan Çıktı (`38,5 °C`, `5,80 ₺/kWh`, `seed=42`):**
  - Baz Rasyon (`100 ton/gün`): `3.647,7 Nm³ CH4/gün` | `45.694,41 ₺/gün` ML bazlı brüt marj
  - Optimize Rasyon (`112,9 ton/gün`, `C/N = 20,00`, `KM = %14,00`, `OLR = 4,50`): `3.951,7 Nm³ CH4/gün` (`+%8,33`) | **`54.449,53 ₺/gün`** ML bazlı brüt marj (**`+%19,16`** artış; şeffaflık için LP brüt marjı `56.293,06 ₺/gün` ayrıca raporlanır).
- **Fizibilite Dışı Teşhis:** Çelişen sınırlar uygulamayı çökertmez; `bounds_conflict`, `olr_infeasible`, `dm_infeasible`, `cn_infeasible` ve `combined_constraints_infeasible` kodları operatöre gevşetme önerisi olarak sunulur.

### Modül 2 - Dijital Tank Telemetrisi ve Asidoz Erken Uyarı Motoru
- **Çok Değişkenli Anomali Modeli (`src/models/anomaly_detector.py`):** Aşırı öğrenmeyi önlemek için **10 deterministik normal çalıştırma (`1.680 saat`)** üzerinde eğitilen `StandardScaler` + `IsolationForest(n_estimators=150, contamination=0.02, random_state=42)`; ham sinyallere ek olarak `ph_delta_6h`, `temp_slope_6h`, `fostac_rolling_12h` ve `ch4_drop_rate_6h` özniteliklerini işler.
- **Çapraz Sensör Tutarlılığı ve Alarm Yorgunluğu Önleme:**
  - `acidosis_onset`: Önce yükselen `FOS/TAC` ve gerileyen `CH4%`, ardından düşen `pH` -> `76.` saatte `warning`, `108.` saatte `critical` (**`32 saat` erken uyarı öncü süresi**); beslemeyi %30 azaltma ve alkalinite tamponu ekleme adımlarını önerir.
  - `heater_failure`: Reaktör sıcaklığının `37,0 °C` / `35,5 °C` altına inmesi -> `75.` saatte `warning`, `92.` saatte `critical` (**`17 saat` öncü süresi**).
  - `ph_sensor_drift`: `FOS/TAC`, `CH4%` ve sıcaklık normalken yalnızca `pH` okuması düşer -> **`warning` düzeyinde kalır (`0` yanlış kritik alarm)** ve operatöre **`do_not_halt_feeding`** (*beslemeyi kesme*) + **`calibrate_ph_probe`** talimatı verir.
  - `normal_operation`: Kararlı mezofilik rejim -> **`normal`** (`0` alarm).

### Modül 3 - Uçtan Uca Ürün Yönetimi Paketi (`docs/`)
- [docs/SPEC.md](docs/SPEC.md): Teknik spesifikasyon, matematiksel formülasyon ve `i18n` sözleşmesi.
- [docs/PRD.md](docs/PRD.md): Ürün vizyonu, personalar, ISA-101 gerekçesi, North Star KPI sözlüğü ve gereksinimler.
- [docs/AGILE_ROADMAP.md](docs/AGILE_ROADMAP.md): 6 adet Gherkin User Story, 3 fazlı Agile yol haritası, saha risk kayıt defteri ve Mermaid mimari diyagramı.

---

## 4. Şeffaf Ekonomik ve Biyokimyasal Varsayımlar (Aralık 2026 Ölçeği)

Tüm optimizasyonlar **TL (₺)** üzerinden yürütülür. Yaklaşık Euro (€) değerleri yalnızca uluslararası ölçek karşılaştırması için **Aralık 2026 referans kur varsayımı (`1 EUR = 55,50 TL`)** ile hesaplanmıştır.

| Ham Kod | Hammadde | KM (%) | OKM/KM (%) | Yaş OKM (%) | İçsel C/N | BMP (Nm³/t OKM) | Yaş CH4 (Nm³/t) | Varsayılan Maliyet (₺/t) | Yaklaşık Ölçek (€/t) | Varsayılan Stok (t/gün) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `cow_manure` | İnek Gübresi | %8,5 | %80,0 | %6,80 | 17,0 | 210 | 14,28 | 175 ₺ | ~3,15 € | 50 - 80 |
| `corn_silage` | Mısır Silajı | %32,0 | %95,0 | %30,40 | 37,9 | 340 | 103,36 | 1.950 ₺ | ~35,14 € | 0 - 20 |
| `food_waste` | Gıda / Hal Atığı | %20,0 | %90,0 | %18,00 | 18,0 | 450 | 81,00 | -75 ₺ *(kabul ücreti)* | ~-1,35 € | 0 - 15 |
| `poultry_manure` | Tavuk Gübresi | %26,0 | %75,0 | %19,50 | 8,0 | 260 | 50,70 | 260 ₺ | ~4,68 € | 0 - 12 |
| `agri_residue` | Bitkisel / Tarımsal Posa | %18,0 | %88,0 | %15,84 | 40,0 | 280 | 44,35 | 465 ₺ | ~8,38 € | 0 - 20 |

- **Enerji & Tarife Varsayımları:** $1\text{ Nm}^3\text{ CH}_4 \approx 9{,}97\text{ kWh}_{\text{th}}$, CHP elektriksel verimi $\eta_{\text{el}} = \%39{,}0$ ($3{,}8883\text{ kWh}_{\text{el}}/\text{Nm}^3$), varsayılan tarife `5,80 ₺/kWh` (~`0,105 €/kWh`, arayüz aralığı `3,50 - 9,00 ₺/kWh`) $\rightarrow$ **`22,5521 ₺/Nm³ CH4`** (~`0,406 €/Nm³`).
- **Finansal Kapsam Notu:** Raporlanan kârlar sabit tesis bakım-onarım (O&M), işçilik, digestat lojistiği ve amortisman giderleri **öncesindeki brüt hammadde kâr marjını** ifade eder. Baz ve optimize rasyon her iki tarafta da tutarlı olarak ML Dijital İkiz modeliyle değerlendirilir.

---

## 5. Sentetik Veri Şeffaflık Beyanı

Tarihsel besleme veri seti (`N = 730` gün) ve saatlik telemetri akışları (`168` saat), KTBL, FNR Biogas Guide ve Weiland (2010) literatür aralıklarından deterministik olarak (`RANDOM_SEED = 42`) üretilmiştir. Gerçek saha kurulumlarında laboratuvar BMP analizleri ve fiziksel SCADA sensör kalibrasyonu gereklidir.

---

## 6. Kurulum ve Test

```bash
# 1. Repoyu klonlayın
git clone https://github.com/ZahidNabiCelik/bioenergy-plant-decision-suite.git
cd bioenergy-plant-decision-suite

# 2. Sanal ortam oluşturun (Python 3.11+)
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS / Linux:      source .venv/bin/activate

# 3. Bağımlılıkları yükleyin
pip install -r requirements.txt

# 4. Tüm birim testlerini çalıştırın (25 test)
pytest -v

# 5. Streamlit uygulamasını başlatın
streamlit run app.py
```

---

## Lisans

[MIT Lisansı](LICENSE) altında yayınlanmıştır.
