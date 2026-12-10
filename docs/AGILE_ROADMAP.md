# Agile Yol Haritası ve Kabul Kriterleri - BioEnergy Plant Decision Suite

Bu doküman, `BioEnergy Plant Decision Suite` ürününün Gherkin (`Given / When / Then`) formatındaki kullanıcı hikayelerini (User Stories), 3 fazlı Agile teslimat yol haritasını, saha risk kayıt defterini ve uçtan uca sistem mimarisini tanımlar.

---

## 1. User Story'ler ve Gherkin Kabul Kriterleri

### US-01: Doğrusallaştırılmış Kısıtlarla Günlük Rasyon Optimizasyonu (Modül 1)
> **Bir** tesis planlama mühendisi **olarak**,  
> **reaktör biyokimyasını koruyarak net günlük kârı maksimize eden hammadde karışımını görmek istiyorum**,  
> **böylece** sabit reçete kaynaklı gelir kaybını azaltabilirim.

```gherkin
Feature: Linearized Feedstock Ration Optimization with ML Audit
  Scenario: Optimize daily ration under standard mesophilic operating constraints
    Given the reference 3,000 m3 digester operates at 38.5 C with an electricity tariff of 5.80 TL/kWh
    And the five feedstocks have default December 2026 costs and stock bounds
    When the PuLP (CBC) optimizer solves the daily gross margin maximization problem
    Then the solver returns status "optimal"
    And the optimized ration satisfies C/N between 20.0 and 30.0, DM <= 14.0%, OLR <= 4.5, and total feed in [30, 120] t/day
    And the ML Digital Twin gross daily margin exceeds the 100 t/day baseline ration margin
```

### US-02: Gıda Atığı Kabul Ücreti (Negatif Maliyet / Gate Fee) Fırsatı
> **Bir** tesis müdürü **olarak**,  
> **belediye veya hal kaynaklı gıda atıklarından alınan kabul ücretini negatif maliyet olarak modellemek istiyorum**,  
> **böylece** atık bertaraf gelirinin optimum rasyona etkisini ölçebilirim.

```gherkin
Feature: Food Waste Gate-Fee Modeling
  Scenario: Negative food_waste unit cost increases allocation and gross margin
    Given the default baseline parameters at 38.5 C
    When food_waste unit cost is set to a gate fee of -450 TL/ton instead of +850 TL/ton
    Then the optimizer allocates greater or equal food_waste tonnage within stock bounds
    And net feedstock cost decreases while ML-audited daily gross margin increases
```

### US-03: Fizibilite Dışı (`infeasible`) Durumlarda Operatör Dostu Teşhis
> **Bir** planlama mühendisi **olarak**,  
> **kısıtlar çeliştiğinde sistemin çökmeden hangi kısıtın çözümsüzlüğe yol açtığını göstermesini istiyorum**,  
> **böylece** hangi stok veya proses limitini gevşetmem gerektiğini hemen görebilirim.

```gherkin
Feature: Infeasible Constraint Diagnostics
  Scenario: Tightening OLR or C/N bounds yields actionable raw diagnosis code
    Given the user sets min/max stock bounds allowing only cow_manure (C/N = 17.0)
    When the optimizer runs
    Then the solver does not crash and returns status "infeasible" with reason code "cn_infeasible"
    And the UI displays a localized error banner explaining how to widen carbon-rich feedstock limits
```

### US-04: Gerçek Asidoz Başlangıcında Erken Uyarı (Modül 2)
> **Bir** vardiya operatörü **olarak**,  
> **organik aşırı yükleme kaynaklı asidozu pH tamamen çökmeden önce yakalamak istiyorum**,  
> **böylece** beslemeyi zamanında azaltıp tam reaktör duruşunu önleyebilirim.

```gherkin
Feature: Biochemical Acidosis Early Warning
  Scenario: Rising FOS/TAC and falling CH4% trigger warning hours before critical collapse
    Given the hourly telemetry stream follows the "acidosis_onset" scenario
    When the DigesterEarlyWarningEngine evaluates the 168-hour stream
    Then the engine classifies the latest state as diagnosis_code "acidosis_onset" and risk_level "critical"
    And first_warning_hour (hour 76) occurs 32 hours ahead of first_critical_hour (hour 108)
    And the action card includes "reduce_feeding_rate_30pct" and "pause_high_acid_feedstocks"
```

### US-05: pH Sensör Sapmasında Yanlış Tesis Duruşunun Önlenmesi
> **Bir** vardiya operatörü **olarak**,  
> **yalnızca pH probunun kalibrasyonu kaydığında sistemin bunu biyolojik asidozdan ayırmasını istiyorum**,  
> **böylece** gereksiz yere beslemeyi durdurup enerji üretimi kaybetmem.

```gherkin
Feature: Cross-Sensor Drift vs. Acidosis Separation
  Scenario: Isolated pH probe drift triggers calibration warning without critical shutdown
    Given the hourly telemetry stream follows the "ph_sensor_drift" scenario where pH drops while FOS/TAC and CH4% stay stable
    When the DigesterEarlyWarningEngine evaluates the stream
    Then the engine returns diagnosis_code "ph_sensor_drift" and risk_level "warning"
    And zero hours in the 168-hour window are flagged as "critical"
    And the operator action card prioritizes "do_not_halt_feeding" and "calibrate_ph_probe"
```

### US-06: Yeniden Eğitim Olmadan `EN | TR` Dil Geçişi ve ISA-101 Erişilebilirlik
> **Bir** uluslararası portfolyo inceleyicisi veya saha kullanıcısı **olarak**,  
> **varsayılan İngilizce açılan arayüzü tek tıkla Türkçe'ye çevirmek ve her metriğin anlamını tooltip üzerinden görmek istiyorum**,  
> **böylece** ek bekleme süresi olmadan tüm hesaplamaları şeffafça inceleyebilirim.

```gherkin
Feature: Cached Bilingual EN/TR Switch and ISA-101 Tooltips
  Scenario: Switching between EN and TR preserves model cache and updates all UI controls
    Given the app starts in default English ("en") with cached ML models
    When the user switches the top-right segmented control to "tr"
    Then all module headers, selectbox options, Plotly axis titles, and 3-part tooltips render in Turkish
    And neither GradientBoostingRegressor nor IsolationForest is retrained
```

---

## 2. 3 Fazlı Agile Ürün Yol Haritası

| Yol Haritası Fazı | Sprint Kapsamı | Temel Teslimatlar | Çıkış Kriteri (DoD) |
|---|---|---|---|
| **Faz 1: Dijital Laboratuvar & MVP** *(Tamamlandı)* | Sprint 1 - 3 | Literatür veri çekirdeği (`730g` + `168s`), ML + doğrusallaştırılmış PuLP optimizatörü, 10 çalıştırmalı (`1.680s`) `IsolationForest` + çapraz sensör motoru, yan menüsüz ISA-101 Streamlit arayüzü, `EN \| TR` i18n, sunum katmanı `TL \| EUR` dönüşümü ve PO doküman paketi | `28/28` pytest yeşil, `import app` duman testi ve headless `AppTest` akışı hatasız |
| **Faz 2: Saha Pilotu & Salt-Okunur SCADA Entegrasyonu** | Sprint 4 - 6 | OPC-UA / Modbus TCP salt-okunur telemetri bağlayıcısı, tesisin kendi laboratuvar BMP ve KOİ/AKM analizleriyle `MethaneYieldPredictor` yeniden kalibrasyonu, gölge modda (shadow mode) 60 günlük operatör karar doğrulama günlüğü | Gölge modda yanlış kritik alarm oranı `< %2`, gerçek saha R² `>= 0,88` |
| **Faz 3: Ölçekleme & Çoklu Tesis Portföyü** | Sprint 7 - 9 | Birden fazla reaktör ve çoklu tesis karşılaştırma görünümü, saatlik PTF/YEKDEM elektrik fiyat eğrisine göre gaz depolama (balon) optimizasyonu, digestat katı/sıvı gübre değerleme modülü, RBAC yetkilendirme | Çoklu tesis bulut dağıtımı ve otomatik haftalık performans raporu |

---

## 3. Saha Risk Kayıt Defteri (Risk Register)

| Risk ID | Risk Tanımı | Olasılık | Etki | Erken Tespit Sinyali | Azaltım Stratejisi (Mitigation) |
|---|---|---|---|---|---|
| **R-01** | Biyogazdaki $H_2S$ ve yüksek nem kaynaklı gaz/basınç sensörü korozyonu | Yüksek | Yüksek | Ani sıfır okuma, donmuş sensör varyansı veya basınç sapması | Eksik/donmuş sinyal kontrolü eklenmesi, $H_2S$ filtresi sonrası ölçüm ve periyodik bakım uyarısı |
| **R-02** | Online pH probunda biyofilm kirlenmesi ve elektrokimyasal kalibrasyon kayması | Yüksek | Orta-Yüksek | pH düşerken `FOS/TAC` ve `CH4%` kararlı kalması | Modül 2 çapraz sensör kuralıyla `ph_sensor_drift` ayrımı ve `do_not_halt_feeding` eylem kartı |
| **R-03** | Vardiya operatörü adaptasyon direnci ve alarm yorgunluğu | Orta | Yüksek | Uyarıların operatörlerce görmezden gelinmesi | ISA-101 sakin tasarım, yalnızca durum/istisna için renk kullanımı ve kısa numaralı eylem adımları |
| **R-04** | Mevsimsel hammadde KM% ve BMP değişkenliği (ör. silaj nem değişimi) | Yüksek | Orta | `lp_vs_ml_delta_pct` sapmasının sürekli `±%8` dışına çıkması | Periyodik laboratuvar KM/OKM girişi ile `FEEDSTOCKS` katsayılarının güncellenmesi |
| **R-05** | SCADA ağ kesintisi veya eksik saatlik zaman damgası | Orta | Orta | `timestamp` boşlukları ve `NaN` telemetri satırları | Öznitelik mühendisliğinde ileri/geri doldurma limitleri ve kopuk hat uyarı kodu eklenmesi (Faz 2) |

---

## 4. Sistem Mimarisi Diyagramı

```mermaid
flowchart TD
    A["Sentetik Veri & Telemetri Cekirdegi<br/>src/data/ (constants, feedstock_generator, telemetry_simulator)"] --> B["@st.cache_data<br/>730 Gun Besleme + 168 Saat Senaryo Akisi"]
    B --> C["Modul 1 ML Katmani<br/>GradientBoostingRegressor (R2 = 0.9816)"]
    C --> D["Sicaklik Duzeltme Katsayisi alpha(T)"]
    D --> E["PuLP (CBC) LP Optimizatoru<br/>Dogrusallastirilmis C/N, KM%, OLR, Stok & CHP"]
    E --> F["Non-Linear Digital Twin Denetimi<br/>ML Bazli Brut Marj & LP-ML Sapma Raporu"]
    B --> G["Modul 2 Anomali Motoru<br/>10 Normal Seri (1.680s) IsolationForest + Kayan Oznitelikler"]
    G --> H["Capraz Sensor Tutarlilik Kurallari<br/>acidosis_onset vs. ph_sensor_drift vs. heater_failure"]
    F --> I["ISA-101 High-Performance HMI<br/>app.py + src/ui/ (styles, currency, module1_view, module2_view)"]
    H --> I
    J["Merkezi Sozluk Katmani<br/>src/ui/i18n.py (EN Varsayilan | TR Gecis + 3-Parcali Tooltip)"] --> I
```
