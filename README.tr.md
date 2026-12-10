# BioEnergy Plant Decision Suite - Biyogaz Tesisi Rasyon Optimizasyonu ve Erken Uyarı Platformu

[![Canlı Demo](https://img.shields.io/badge/Canl%C4%B1_Demo-Streamlit_Cloud-0E7490?style=flat-square&logo=streamlit&logoColor=white)](https://bioenergy-plant-decision-suite.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.11%2B-334155?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![UI Standardı](https://img.shields.io/badge/UI-ISA--101_HMI-0E7490?style=flat-square)](docs/SPEC.md)
[![i18n](https://img.shields.io/badge/i18n-EN_%7C_TR-475569?style=flat-square)](src/ui/i18n.py)
[![Lisans: MIT](https://img.shields.io/badge/Lisans-MIT-059669?style=flat-square)](LICENSE)

> **Canlı Demo:** [**BioEnergy Plant Decision Suite Uygulamasını Başlat (Streamlit Cloud)**](https://bioenergy-plant-decision-suite.streamlit.app/) (`https://bioenergy-plant-decision-suite.streamlit.app/`)  
> **Dokümantasyon:** [English Documentation (README.md)](README.md) | [Teknik Spesifikasyon (SPEC.md)](docs/SPEC.md) | [Ürün Gereksinimleri (PRD.md)](docs/PRD.md) | [Agile Yol Haritası (AGILE_ROADMAP.md)](docs/AGILE_ROADMAP.md)

---

## 1. Yönetici Özeti ve Ürün Değer Önerisi

`BioEnergy Plant Decision Suite`, fiziksel sensör veya tesis SCADA erişimi gerektirmeden orta-büyük ölçekli bir mezofilik biyometanizasyon tesisini (`1,5 MWe` CHP, `3.000 m³` aktif reaktör, `120 ton/gün` kapasite) dijital laboratuvar olarak modelleyen açık kaynaklı bir karar destek platformudur.

Proje; **Technical Product Owner**, **Endüstri / Yöneylem Araştırması Mühendisi** ve **Veri Bilimcisi** disiplinlerini tek bir deterministik (`RANDOM_SEED = 42`) ve modüler kod tabanında birleştirir:
- **Sıfır Saha Bağımlılığı:** Literatür aralıklarından üretilmiş `730` günlük sentetik tarihsel besleme ve `168` saatlik 4 senaryolu SCADA telemetri verileriyle çalışır; sentetik veri sınırlarını ve sabit gider öncesi brüt marj kapsamını şeffafça beyan eder.
- **Jenerik Referans Tesis:** Kod tabanında ve dokümanlarda hiçbir gerçek şirket, belediye veya tesis adı geçmez.
- **ISA-101 High-Performance HMI:** Yan menüsüz sakin kontrol odası zemini (`#F4F5F7`), tek etkileşim rengi Endüstriyel Petrol (`#0E7490`), form korumalı popover kontrolleri, inline SVG kıvılcım çizgileri (sparkline), her kutu ve kontrolde 3 parçalı `?` ipuçları, model yeniden eğitimi olmadan çalışan **`EN | TR`** dil geçişi (varsayılan `EN`) ve ayarlanabilir referans kurlu tek tık **`TL | EUR` (`₺ | €`) anlık gösterim geçişi** sunar.

---

## 2. Canlı Demo ve Arayüz Önizleme

- **Canlı Uygulama URL'i:** [`https://bioenergy-plant-decision-suite.streamlit.app/`](https://bioenergy-plant-decision-suite.streamlit.app/)
- **Kullanım Notu:** Uygulama varsayılan olarak İngilizce (`EN`) ve Türk Lirası (`₺`) ile açılır; sağ üstteki **`EN | TR`** ve **`₺ | €`** düğmeleriyle anında Türkçe arayüze ve Euro görünümüne geçilebilir, `Fiyat & Tarife` popover'ından `EUR/TL` kuru canlı ayarlanabilir ve **`ⓘ Metodoloji`** penceresinden tüm varsayımlar incelenebilir.

### Modül 1 - Atık Rasyonu Optimizatörü
![Modül 1 - Atık Rasyonu Optimizatörü](docs/images/01_feedstock_optimizer.png)
*Modül 1 (Rasyon Optimizatörü - sağ üstteki ₺ | € geçişiyle EUR görünümünde): ML Dijital İkiz denetimli +%19,2 günlük brüt marj artışını (€981/gün, ≈ 54.450 ₺/gün), Güvenli Bant içindeki biyokimyasal dengeyi (C/N 20,0, KM %14,0, OLR 4,50), Baz vs. Optimize reçete kıyasını ve Finansal Şelale grafiğini tek ekranda sunar.*

### Modül 2 - Asidoz Erken Uyarısı (32 Saat Öncü Süre)
![Modül 2 - Asidoz Erken Uyarısı](docs/images/02_early_warning_acidosis.png)
*Modül 2 (Erken Uyarı & Telemetri - Asidoz Başlangıcı): 76. saatte uyarıdan 108. saatte kritik düzeye geçerek 32 saatlik erken uyarı öncü süresi sağlar; sensör durum kartlarını ve ikili eksenli pH / FOS-TAC akışını gösterir.*

### Modül 2 - İzole pH Sensör Sapması Kanıtı (Sıfır Yanlış Kritik Alarm)
![Modül 2 - İzole pH Sensör Sapması Kanıtı](docs/images/03_ph_drift_proof.png)
*Modül 2 (Çapraz Sensör Asidoz vs. Sapma Kanıtı): İzole pH probu kalibrasyon sapmasında FOS/TAC (0,276) ve CH4% (%56,50) kararlı kaldığından yanlış kritik duruş üretmez ve "Beslemeyi Kesme - Kalibrasyon Gerekli" uyarısı verir.*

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

Tüm optimizasyonlar kesin olarak **TL (₺)** üzerinden yürütülür. **Aralık 2026 referans kur varsayımı (`1 EUR = 55,50 TL`)** başlangıç değeridir; kur arayüzden canlı değiştirilebilir (`20,0 - 150,0`) ve para birimi dönüşümü optimizasyon determinizmini bozmamak için yalnızca sunum katmanında (`src/ui/currency.py`) gerçekleştirilir.

| Ham Kod          | Hammadde                 | KM (%) | OKM/KM (%) | Yaş OKM (%) | İçsel C/N | BMP (Nm³/t OKM) | Yaş CH4 (Nm³/t) | Varsayılan Maliyet (₺/t) | Yaklaşık Ölçek (€/t) | Varsayılan Stok (t/gün) |
| ---------------- | ------------------------ | -----: | ---------: | ----------: | --------: | --------------: | --------------: | ------------------------ | -------------------: | ----------------------: |
| `cow_manure`     | İnek Gübresi             |   %8,5 |      %80,0 |       %6,80 |      17,0 |             210 |           14,28 | `175 ₺`                  | ~3,15 €              |                 50 - 80 |
| `corn_silage`    | Mısır Silajı             |  %32,0 |      %95,0 |      %30,40 |      37,9 |             340 |          103,36 | `1.950 ₺`                | ~35,14 €             |                  0 - 20 |
| `food_waste`     | Gıda / Hal Atığı         |  %20,0 |      %90,0 |      %18,00 |      18,0 |             450 |           81,00 | `-75 ₺` *(kabul ücreti)* | ~-1,35 €             |                  0 - 15 |
| `poultry_manure` | Tavuk Gübresi            |  %26,0 |      %75,0 |      %19,50 |       8,0 |             260 |           50,70 | `260 ₺`                  | ~4,68 €              |                  0 - 12 |
| `agri_residue`   | Bitkisel / Tarımsal Posa |  %18,0 |      %88,0 |      %15,84 |      40,0 |             280 |           44,35 | `465 ₺`                  | ~8,38 €              |                  0 - 20 |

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

# 4. Tüm birim testlerini çalıştırın (28 test)
pytest -v

# 5. Streamlit uygulamasını başlatın
streamlit run app.py
```

---

## 7. Proje Klasör Yapısı

```text
bioenergy-plant-decision-suite/
├── .streamlit/
│   └── config.toml                 # Endüstriyel Petrol (#0E7490) ISA-101 açık tema
├── app.py                          # Kök Streamlit giriş noktası (@st.cache_data & tembel @st.cache_resource)
├── requirements.txt                # Streamlit Community Cloud uyumlu doğrulanmış bağımlılıklar
├── README.md                       # Ana portfolyo dokümantasyonu (EN + TR özet)
├── README.tr.md                    # Tam Türkçe dokümantasyon
├── LICENSE                         # MIT Lisansı
├── docs/
│   ├── images/
│   │   ├── 01_feedstock_optimizer.png    # Modül 1 ISA-101 kontrol odası ekran görüntüsü (EUR görünümü)
│   │   ├── 02_early_warning_acidosis.png # Modül 2 asidoz kritik uyarı ekran görüntüsü
│   │   └── 03_ph_drift_proof.png         # Modül 2 pH sapması çapraz kanıt ekran görüntüsü
│   ├── SPEC.md                     # Teknik spesifikasyon ve matematiksel formülasyonlar
│   ├── PRD.md                      # Ürün Gereksinimleri Dokümanı (TR)
│   └── AGILE_ROADMAP.md            # Gherkin User Story'ler, 3 fazlı yol haritası ve Mermaid diyagramı
├── src/
│   ├── data/
│   │   ├── constants.py            # RANDOM_SEED=42, PlantConfig, 5 hammadde parametresi, BASELINE_RATION
│   │   ├── feedstock_generator.py  # 730 günlük deterministik doğrusal olmayan verim üreteci
│   │   └── telemetry_simulator.py  # 4 senaryolu 168s saatlik telemetri simülatörü ve 10 normal seri
│   ├── models/
│   │   ├── yield_predictor.py      # GradientBoostingRegressor Dijital İkiz ve alpha(T) düzeltmesi
│   │   ├── optimizer.py            # PuLP (CBC) doğrusallaştırılmış LP optimizatörü + ML denetimi
│   │   └── anomaly_detector.py     # IsolationForest (1.680s) + çapraz sensör kök neden motoru
│   └── ui/
│       ├── styles.py               # ISA-101 CSS tokenları, Plotly tema yardımcısı, SVG sparkline, ipuçları
│       ├── currency.py             # Sunum katmanı TL / EUR dönüşüm ve karşıt rozet biçimlendiricisi
│       ├── i18n.py                 # Merkezi EN/TR sözlük ve 3 parçalı ipucu çevirileri
│       ├── module1_view.py         # Modül 1 komut şeridi, KPI kartları, şelale ve kısıt çubukları
│       └── module2_view.py         # Modül 2 alarm öncelikli şerit, sparkline kartlar ve 4 sekmeli tanı
└── tests/
    ├── test_data.py                # Sabitler, baz fizibilite ve telemetri fiziksel imza testleri
    ├── test_optimizer.py           # Doğrusallaştırılmış C/N, KM%, OLR, kabul ücreti ve infeasible testleri
    ├── test_anomaly.py             # 4 senaryo sınıflandırma ve asidoz vs. pH drift ayrım testleri
    ├── test_currency.py            # TL/EUR dönüşüm, negatif kabul ücreti ve ikincil rozet testleri
    └── test_i18n.py                # EN/TR anahtar eşitliği, format parametreleri ve sıfır em-dash testleri
```

---

## Lisans

[MIT Lisansı](LICENSE) altında yayınlanmıştır.
