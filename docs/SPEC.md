# BioEnergy Plant Decision Suite - Teknik Spesifikasyon ve Tasarım Dokümanı (`docs/SPEC.md`)

> **Proje Kimliği:** `BioEnergy Plant Decision Suite`  
> **Alt Başlık (TR):** *Biyogaz Tesisi Rasyon Optimizasyonu ve Erken Uyarı Platformu*  
> **Alt Başlık (EN):** *Biogas Feedstock Optimization & Digester Early Warning Platform*  
> **Depo Adı:** `bioenergy-plant-decision-suite`  
> **Durum:** Faz 0 - Tasarım ve Spesifikasyon (Uygulama Öncesi Kapı Dokümanı)

---

## 1. Proje Kimliği, Referans Tesis Ölçeği ve Sentetik Veri Şeffaflık Beyanı

### 1.1 Ürün Amacı ve Konumlandırma
`BioEnergy Plant Decision Suite`, fiziksel SCADA/PLC veya saha sensör erişimi gerektirmeyen, orta-büyük ölçekli bir mezofilik biyometanizasyon tesisini dijital laboratuvar olarak modelleyen açık kaynaklı bir karar destek platformudur. Sistem; deterministik IoT telemetri simülasyonu, makine öğrenmesi, doğrusallaştırılmış yöneylem araştırması (`PuLP`) ve ürün yönetimi (PRD / Agile Yol Haritası) katmanlarını tek bir modüler mimaride birleştirir.

> **Tarafsızlık İlkesi:** Kod tabanında, arayüzde ve tüm dokümanlarda hiçbir gerçek şirket, belediye veya tesis adı geçmez. Tüm parametreler literatür tabanlı jenerik bir referans tesis üzerinden tanımlanır.

### 1.2 Jenerik Referans Tesis Ölçeği ve Rejim Kısıtları

| Parametre | Sembol / Kod | Değer | Birim / Not |
|---|---|---:|---|
| Kurulu CHP elektriksel güç | `chp_capacity_kwe` | `1.500` (`1,5 MWe`) | Maksimum teorik günlük üretim tavanı: `36.000 kWh_el/gün` |
| Aktif mezofilik reaktör hacmi | `digester_volume_m3` ($V$) | `3.000` | $\text{m}^3$ |
| Maksimum yaş besleme kapasitesi | `max_daily_feed_tons` ($F_{\max}$) | `120` | $\text{ton/gün}$ |
| Minimum biyolojik taban besleme | `min_daily_feed_tons` ($F_{\min}$) | `30` | $\text{ton/gün}$ (kararlı hidrolik bekleme süresi için varsayılan taban) |
| Mezofilik sıcaklık aralığı | `temperature_c` ($T$) | `37,0 – 40,0` | $^\circ\text{C}$ (nominal optimum: `38,5 °C`) |
| Kararlı pH aralığı | `ph` | `6,8 – 7,4` | Boyutsuz |
| Karbon / Azot oranı aralığı | `cn_ratio` ($C/N$) | `20,0 – 30,0` | Kütle oranı ($\text{kg C} / \text{kg N}$) |
| Tank içi toplam Kuru Madde limiti | `max_dm_pct` ($\text{KM}_{\max}$) | `≤ %12,0 – %15,0` | Varsayılan üst sınır: `%14,0` (`0,14`) |
| Organik Yükleme Hızı tavanı | `max_olr` ($\text{OLR}_{\max}$) | `≤ 4,5` | $\text{kg OKM} / (\text{m}^3 \cdot \text{gün})$ |
| Kararlı FOS/TAC oranı | `fos_tac` | `0,20 – 0,40` | Uçucu yağ asitleri / toplam inorganik karbon oranı |

**Ölçek Şeffaflık Notu:** $V = 3\,000\text{ m}^3$ birincil reaktör hacmi ve $\text{OLR} \le 4{,}5\text{ kg OKM}/(\text{m}^3\cdot\text{gün})$ kısıtı altında günlük maksimum organik madde yükü $13{,}5\text{ ton OKM/gün}$ ile sınırlıdır. Bu yükleme düzeyi tipik karma tarımsal-atık rasyonunda sürekli ortalama **~0,6 – 0,9 MWe** elektriksel üretime karşılık gelir; `1,5 MWe` kurulu CHP gücü pik gaz kullanımı, gazometre/balon depolama tamponu ve motor yedekliliği (ör. çift 750 kWe kojenerasyon ünitesi) mimarisini temsil eder.

### 1.3 Sentetik Veri ve Finansal Dürüstlük Beyanı
1. **Sentetik Veri Sınırları:** Platformda kullanılan tüm tarihsel besleme kayıtları (`N = 730` gün) ve saatlik telemetri akışları (`168` saat), KTBL, FNR Biogas Guide ve Weiland (2010) gibi standart anaerobik çürütme literatür aralıklarından deterministik olarak (`RANDOM_SEED = 42`) üretilmiştir. Gerçek saha kalibrasyonu olmadan birebir fiziksel tesis çıktısının yerini almaz.
2. **Abartısız Finansal Raporlama:** Modül 1'de hesaplanan kâr ve yüzde artış metrikleri; sabit tesis bakım/onarım (O&M), işçilik, finansman, digestat bertaraf/lojistik ve amortisman giderleri **öncesindeki brüt hammadde kâr marjını** ($\text{Elektrik Satış Geliri} - \text{Net Hammadde Maliyeti}$) ifade eder. Gerçekçi olmayan "yatırım geri dönüşü (ROI)" veya garanti edilmiş net kâr iddialarından bilinçli olarak kaçınılır.

---

## 2. Hammadde Havuzu (5 Kalem), Ekonomik Varsayımlar ve Baz Rasyon

### 2.1 Tablo A - 5 Hammadde Literatür Parametreleri
Tüm iş mantığında yalnızca İngilizce ham kodlar (`code`) kullanılır. Uluslararası okuyucular için yaklaşık Euro ölçeği varsayılan **`1 EUR (€) = 55,50 TL (₺)`** (**Aralık 2026 referans ölçek varsayımı**) ile verilmiştir; arayüzde bu referans kur canlı olarak (`20,0 - 150,0`) ayarlanabilir ve `TL | EUR` gösterim dönüşümü optimizasyon determinizmini bozmamak için yalnızca sunum katmanında (`src/ui/currency.py`) yapılır (tüm LP ve ML hesaplamaları **TL (`₺`)** üzerinden yürütülür).

| Ham Kod (`code`) | TR / EN Adı | KM (`ts_pct`) | OKM/KM (`vs_of_ts_pct`) | Yaş OKM (`vs_wet_pct`, kg/t) | Toplam C ($C_i$, kg/t yaş) | Toplam N ($N_i$, kg/t yaş) | İçsel $C/N$ | BMP ($\text{Nm}^3\text{ CH}_4/\text{t OKM}$) | Yaş $\text{CH}_4$ ($y_i^{\text{lit}}$, $\text{Nm}^3/\text{t yaş}$) | Varsayılan Maliyet (₺/t) | Yaklaşık Ölçek (€/t) | Varsayılan Min–Max Stok (t/gün) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `cow_manure` | İnek Gübresi / Cattle Manure | %8,5 | %80,0 | %6,80 (68,0) | 34,0 | 2,00 | 17,0 | 210 | 14,28 | 175 ₺ | ~3,15 € | 50 – 80 |
| `corn_silage` | Mısır Silajı / Corn Silage | %32,0 | %95,0 | %30,40 (304,0) | 144,0 | 3,80 | 37,9 | 340 | 103,36 | 1.950 ₺ | ~35,14 € | 0 – 20 |
| `food_waste` | Gıda / Hal Atığı / Food & Market Waste | %20,0 | %90,0 | %18,00 (180,0) | 90,0 | 5,00 | 18,0 | 450 | 81,00 | -75 ₺ *(kabul ücreti)* | ~-1,35 € | 0 – 15 |
| `poultry_manure` | Tavuk Gübresi / Poultry Manure | %26,0 | %75,0 | %19,50 (195,0) | 88,0 | 11,00 | 8,0 | 260 | 50,70 | 260 ₺ | ~4,68 € | 0 – 12 |
| `agri_residue` | Bitkisel / Tarımsal Posa / Agricultural Residue | %18,0 | %88,0 | %15,84 (158,4) | 78,0 | 1,95 | 40,0 | 280 | 44,35 | 465 ₺ | ~8,38 € | 0 – 20 |

**Hammadde Rolleri ve Risk Profilleri:**
- `cow_manure`: Düşük maliyetli baz taşıyıcı; yüksek alkalinite/tamponlama kapasitesiyle reaktör pH kararlılığını korur, orta-düşük metan verimi sunar.
- `corn_silage`: Yüksek Kuru Madde ve yüksek enerji yoğunluğu sağlar; ancak tedarik maliyeti yüksektir ve kâr marjını baskılar.
- `food_waste`: En yüksek spesifik BMP değerine sahiptir; yüksek uçucu yağ asidi (VFA) oluşum hızı nedeniyle aşırı oranda beslendiğinde **asidoz riski** taşır. Negatif birim maliyet (örn. `-75 ₺/ton`, arayüzde `-700` ile `+900 ₺/ton` aralığında ayarlanabilir) tesisin atık üreticisinden/belediyeden **kabul ücreti (gate fee)** aldığı durumu modeller ve amaç fonksiyonunda `- c_i * x_i` pozitif gelir katkısı yaratır.
- `poultry_manure`: Ucuz ve enerji açısından verimli olmakla birlikte düşük $C/N$ oranı (`8,0`) nedeniyle kontrolsüz dozajda **amonyak ($\text{NH}_3$) inhibisyonu** riski doğurur.
- `agri_residue`: Yüksek karbon ($C/N = 40,0$) yapısıyla $C/N$ dengesini yukarı çekerek tavuk gübresi ve gıda atığının azot yükünü dengeler.

### 2.2 Tablo B - Enerji Dönüşümü, Tarife Varsayımları ve Baz Rasyon

| Parametre | Sembol / Kod | Varsayılan Değer | Açıklama / Yaklaşık EUR Ölçeği |
|---|---|---:|---|
| Metan alt ısıl değeri | `CH4_THERMAL_KWH_PER_NM3` ($E_{\text{CH4}}$) | `9,97 kWh_th / Nm³ CH4` | Standart koşullar ($0^\circ\text{C}, 1{,}013\text{ bar}$) |
| CHP elektriksel verimi | `CHP_ELECTRICAL_EFFICIENCY` ($\eta_{\text{el}}$) | `%39,0` (`0,39`) | Literatür aralığı %38–40; $1\text{ Nm}^3\text{ CH}_4 = 3{,}8883\text{ kWh}_{\text{el}}$ |
| Elektrik satış tarifesi | `electricity_price_tl_per_kwh` ($P_{\text{el}}$) | `5,80 ₺/kWh` | ~`0,105 €/kWh` (`1 € = 55,50 ₺`, Aralık 2026 referans kuru; arayüzde `3,50 – 9,00 ₺/kWh` aralığında ayarlanabilir) |
| Metan gelir çarpanı | $E_{\text{CH4}} \cdot \eta_{\text{el}} \cdot P_{\text{el}}$ | `22,5521 ₺ / Nm³ CH4` | Varsayılan tarifede 1 $\text{Nm}^3\text{ CH}_4$ brüt elektrik geliri (`~0,406 €/Nm³`) |

**Sabit Baz Rasyon (`BASELINE_RATION`):**  
Karşılaştırma referansı olarak kullanılan sabit günlük besleme reçetesi:
- `cow_manure`: `64,0 ton/gün`
- `corn_silage`: `10,0 ton/gün`
- `food_waste`: `10,0 ton/gün`
- `poultry_manure`: `4,0 ton/gün`
- `agri_residue`: `12,0 ton/gün`
- **Toplam Yaş Besleme:** `100,0 ton/gün`
- **Biyokimyasal Profil (Doğrulama):**
  - Toplam KM: `%13,84` ($\le \%14,0$)
  - Toplam OKM: `11.872,8 kg OKM/gün` $\rightarrow$ **OLR:** `3,96 kg OKM/(m³·gün)` ($\le 4,5$)
  - Toplam C / Toplam N: `5.804,0 kg C` / `283,4 kg N` $\rightarrow$ **$C/N$:** `20,48` ($\in [20, 30]$)
  - Baz rasyon tüm biyokimyasal ve stok kısıtlarını sağlayan fizibil bir işletme noktasıdır.

---

## 3. Modül 1 - Matematiksel Formülasyon (ML + PuLP Optimizatörü)

Modül 1, **"Predict-then-Optimize + Non-Linear Digital Twin Denetimi"** mimarisini uygular.

### 3.1 Sentetik Tarihsel Veri Üreteci (`src/data/feedstock_generator.py`)
- `N = 730` günlük (2 yıllık) deterministik veri seti (`RANDOM_SEED = 42`).
- Her gün için fizibilite çevresinde çeşitlendirilmiş rasyon miktarları ($x_1 \dots x_5$) ve reaktör sıcaklığı ($T \in [33{,}0, 42{,}0]^\circ\text{C}$) örneklenir; türetilmiş özellikler (`cn_ratio`, `dm_pct`, `olr`) hesaplanır.
- Doğrusal olmayan biyolojik metan tepki yüzeyi:
  $$Y_{\text{CH4}}^{\text{true}} = \left(\sum_{i=1}^{5} y_i^{\text{lit}} x_i\right) \cdot f_{\text{temp}}(T) \cdot f_{\text{CN}}(C/N) \cdot f_{\text{OLR}}(\text{OLR}) \cdot f_{\text{synergy}}(\mathbf{x}) + \varepsilon$$
  - $f_{\text{temp}}(T)$: $38{,}5^\circ\text{C}$'de tepe yapan (`1,00`), düşük sıcaklıkta ($33^\circ\text{C}$ civarı ~`0,72`–`0,78`) ve aşırı sıcaklıkta ($42^\circ\text{C}$ civarı ~`0,88`) düşen asimetrik mezofilik tepki eğrisi.
  - $f_{\text{CN}}(C/N)$: $[20, 30]$ bandında `1,00`, $C/N < 20$ (amonyak inhibisyonu) ve $C/N > 30$ (azot kısıtı) durumlarında kademeli verim cezası.
  - $f_{\text{OLR}}(\text{OLR})$: $\text{OLR} > 4{,}5$ bölgesinde uçucu yağ asidi birikimi kaynaklı aşırı yükleme cezası.
  - $f_{\text{synergy}}(\mathbf{x})$: İnek gübresi + gıda atığı/tarımsal posa ko-dijesyon sinerji katsayısı (`1,00 – 1,04`).
  - $\varepsilon \sim \mathcal{N}(0, \sigma^2)$: Ölçüm ve biyolojik süreç gürültüsü.

### 3.2 ML Verim Tahmin Katmanı (`src/models/yield_predictor.py`)
- **Model:** `GradientBoostingRegressor(random_state=42)` (80/20 kronolojik veya sabit tohumlu train/test bölünmesi; `R²`, `MAE` ve `RMSE` metrikleri döner).
- **Öznitelik Vektörü (9 öznitelik):**
  `["cow_manure", "corn_silage", "food_waste", "poultry_manure", "agri_residue", "temperature_c", "cn_ratio", "dm_pct", "olr"]`
- **Hedef Değişken:** `methane_nm3_day` ($\text{Nm}^3\text{ CH}_4/\text{gün}$).
- **Sıcaklık Düzeltme Katsayısı ($\alpha(T)$):** Seçili hedef sıcaklık $T_{\text{target}}$ için ML modeli baz rasyon üzerinde nominal sıcaklıkla ($38{,}5^\circ\text{C}$) karşılaştırılır:
  $$\alpha(T_{\text{target}}) = \text{clip}\left(\frac{\hat{f}_{\text{ML}}(\mathbf{x}_{\text{base}}, T_{\text{target}})}{\hat{f}_{\text{ML}}(\mathbf{x}_{\text{base}}, 38{,}5)}, \; 0{,}50, \; 1{,}10\right)$$
  Efektif hammadde metan verimi:
  $$y_i^{\text{eff}}(T_{\text{target}}) = \alpha(T_{\text{target}}) \cdot y_i^{\text{lit}}$$

### 3.3 PuLP Doğrusal Programlama (LP) Formülasyonu (`src/models/optimizer.py`)
- **Karar Değişkenleri:**  
  $x_i \ge 0$ (ton/gün), $i \in \{\mathrm{cow\_manure}, \mathrm{corn\_silage}, \mathrm{food\_waste}, \mathrm{poultry\_manure}, \mathrm{agri\_residue}\}$.
- **Amaç Fonksiyonu (`LpMaximize`, çözücü: `PULP_CBC_CMD`):**
  $$\max_{\mathbf{x}} Z = \sum_{i=1}^{5} \left( y_i^{\text{eff}}(T_{\text{target}}) \cdot E_{\text{CH4}} \cdot \eta_{\text{el}} \cdot P_{\text{el}} - c_i \right) x_i$$
  *(Not: `food_waste` için $c_i < 0$ olduğunda $-c_i x_i > 0$ olarak net gelire eklenir.)*
- **Zorunlu Doğrusallaştırılmış Kısıtlar:**
  1. **$C/N$ Alt Sınır Kısıtı ($C/N \ge 20$ - çapraz çarpım ile doğrusallaştırılmış):**
     $$\sum_{i=1}^{5} (C_i - 20 \cdot N_i)\, x_i \ge 0$$
  2. **$C/N$ Üst Sınır Kısıtı ($C/N \le 30$ - çapraz çarpım ile doğrusallaştırılmış):**
     $$\sum_{i=1}^{5} (C_i - 30 \cdot N_i)\, x_i \le 0$$
  3. **Tank İçi Toplam KM% Kısıtı ($\text{KM} \le \text{KM}_{\max}$ - çapraz çarpım ile doğrusallaştırılmış):**
     $$\sum_{i=1}^{5} (\text{KM}_i - \text{KM}_{\max})\, x_i \le 0$$
     *(Burada $\text{KM}_i$ ve $\text{KM}_{\max}$ `0–1` ondalık kesir cinsindendir; ör. `%14,0 = 0,14`.)*
  4. **Organik Yükleme Hızı Kısıtı ($\text{OLR} \le \text{OLR}_{\max}$):**
     $$\frac{\sum_{i=1}^{5} (\text{OKM}_{\text{yaş},i} \cdot 1000 \cdot x_i)}{V} \le \text{OLR}_{\max}$$
     *(Burada $\text{OKM}_{\text{yaş},i} = \text{KM}_i \cdot (\text{OKM/KM}_i)$ kesir cinsindedir; $1000$ faktörü tonu kilograma çevirir, $V = 3\,000\text{ m}^3$.)*
  5. **Günlük Toplam Yaş Besleme Kapasitesi:**
     $$F_{\min} \le \sum_{i=1}^{5} x_i \le F_{\max}$$
  6. **CHP Elektriksel Güç Tavanı (`1,5 MWe = 36.000 kWh/gün`):**
     $$\sum_{i=1}^{5} y_i^{\text{eff}}(T_{\text{target}}) \cdot E_{\text{CH4}} \cdot \eta_{\text{el}} \cdot x_i \le 36\,000$$
  7. **Hammadde Bazlı Alt ve Üst Stok Limitleri:**
     $$L_i \le x_i \le U_i \quad \forall i$$

### 3.4 Non-Linear Digital Twin Denetimi, Kâr Kıyaslama Bazı ve Çıktı Sözleşmesi
LP çözümü $\mathbf{x}^*$ bulunduktan sonra, hem baz rasyon $\mathbf{x}_{\text{base}}$ hem de optimize rasyon $\mathbf{x}^*$ eğitilmiş `GradientBoostingRegressor` üzerinden geçirilir. Baz ve optimize rasyon arasında adil ve tutarlı bir ekonomik kıyaslama sağlamak için **`net_daily_profit_tl`, `net_annual_profit_tl` ve `profit_uplift_pct` KPI'ları her iki rasyonda da ML Dijital İkiz metan tahmini (`ml_methane_nm3`) üzerinden hesaplanır**; doğrusal LP modelinin hesapladığı brüt kâr ise şeffaflık için ayrı bir alan (`lp_net_daily_profit_tl`) olarak döndürülür:
- `lp_methane_nm3`: Doğrusal model tahmini ($\text{Nm}^3/\text{gün}$)
- `ml_methane_nm3`: Doğrusal olmayan dijital ikiz metan tahmini ($\text{Nm}^3/\text{gün}$)
- `lp_vs_ml_delta_pct`: $(\mathrm{ml\_methane} - \mathrm{lp\_methane}) / \mathrm{lp\_methane} \times 100$
- `lp_net_daily_profit_tl`: Doğrusal LP amaç fonksiyonunun öngördüğü brüt kâr (`₺/gün`)
- `net_daily_profit_tl`, `net_annual_profit_tl`, `profit_uplift_pct`, `methane_uplift_pct` (tümü ML Dijital İkiz bazlı tutarlı kıyaslama)
- Tedarik edilen karışım metrikleri (`cn_ratio`, `dm_pct`, `olr`) şeffaf biçimde raporlanır.

### 3.5 Fizibilite Dışı (`infeasible`) Durum Yönetimi
Çözücü `Optimal` döndürmediğinde sistem çökmez; `status = "infeasible"` ile birlikte teşhis kodu (`infeasibility_reason_code`) döner:
- `bounds_conflict`: Herhangi bir hammaddede $L_i > U_i$ veya $\sum L_i > F_{\max}$ veya $\sum U_i < F_{\min}$.
- `cn_infeasible`: Mevcut stok sınırları içinde $C/N \in [20, 30]$ aralığına ulaşan hiçbir kombinasyon yok (ör. yalnızca düşük $C/N$'li gübrelere izin verilmesi).
- `dm_infeasible`: Minimum stoklarla dahi $\text{KM}\% \le \text{KM}_{\max}$ sağlanamıyor.
- `olr_infeasible`: Minimum stoklarla dahi $\text{OLR} \le \text{OLR}_{\max}$ sağlanamıyor.
- `combined_constraints_infeasible`: Tekil sınırlar uyumlu olsa da kısıtların kesişimi boş küme oluşturuyor.

Arayüz, bu ham kodları `i18n` üzerinden operatöre uygulanabilir gevşetme önerileriyle gösterir.

---

## 4. Modül 2 - Telemetri Veri Şeması, 4 Senaryo ve Hibrit Erken Uyarı Motoru

### 4.1 Saatlik Telemetri Şeması (`src/data/telemetry_simulator.py`)
Deterministik (`RANDOM_SEED = 42`) saatlik simülatör `168` saatlik (7 gün) veri üretir.

**Ham Sütunlar (6 sütun):**
- `timestamp` (`datetime64[ns]`): Saatlik zaman damgası
- `temperature_c` (`float`): Reaktör sıcaklığı ($^\circ\text{C}$)
- `ph` (`float`): Reaktör pH değeri
- `pressure_mbar` (`float`): Gaz başlığı basıncı ($\text{mbar}$)
- `ch4_pct` (`float`): Biyogaz metan yüzdesi ($\%$)
- `fos_tac` (`float`): Uçucu yağ asitleri / toplam inorganik karbon oranı

**Türetilmiş Kayan Pencere ve Değişim Hızı Öznitelikleri (4 sütun):**
- `ph_delta_6h`: $\text{pH}(t) - \text{pH}(t-6)$ (ilk saatlerde başlangıç farkı / `bfill` korumalı)
- `temp_slope_6h`: $(T(t) - T(t-6)) / 6$ ($^\circ\text{C/saat}$)
- `fostac_rolling_12h`: Son 12 saatin kayan ortalaması (`min_periods=1`)
- `ch4_drop_rate_6h`: $(\text{CH}_4\%(t-6) - \text{CH}_4\%(t)) / 6$ ($\text{puan/saat}$, pozitif değer düşüşü gösterir)

### 4.2 4 Saha Senaryosu (Ham İngilizce Kodlar)

| Senaryo Ham Kodu | Açıklama | Başlangıç (0–72s) | Olay / Arıza Fazı (72–168s) |
|---|---|---|---|
| `normal_operation` | Normal Stabil Çalışma | $T \approx 38{,}5^\circ\text{C}$, $\text{pH} \approx 7{,}12$, $P \approx 28\text{ mbar}$, $\text{CH}_4 \approx 56{,}5\%$, $\text{FOS/TAC} \approx 0{,}28$ | Tüm değişkenler düşük Gaussian gürültü ile kararlı bantta kalır. |
| `heater_failure` | Isıtıcı / Eşanjör Arızası | Stabil mezofilik rejim | $T$: $38{,}5 \to 33{,}2^\circ\text{C}$'ye soğur; ikincil biyolojik yavaşlamayla $\text{CH}_4$: $56{,}5 \to 51{,}5\%$, $\text{FOS/TAC}$: $0{,}28 \to 0{,}37$, pH hafif düşüş ($7{,}12 \to 6{,}92$). |
| `acidosis_onset` | Aşırı Organik Yükleme - Asidoz | Stabil mezofilik rejim | **Öncü:** $\text{FOS/TAC}$ $0{,}28 \to 0{,}58$'e fırlar; ardından $\text{CH}_4\%$ $56{,}5 \to 46{,}5\%$'e düşer; tampon kapasitesi kırılınca **pH** $7{,}12 \to 6{,}45$'e çöker. $T \approx 38{,}5^\circ\text{C}$ sabit kalır. |
| `ph_sensor_drift` | pH Sensör Sapması (Kalibrasyon Kayması) | Stabil mezofilik rejim | **Yalnızca `ph`** elektrokimyasal kayma nedeniyle $7{,}12 \to 6{,}40$ seviyesine iner. **`fos_tac` ($\approx 0{,}28$), `ch4_pct` ($\approx 56{,}5\%$) ve `temperature_c` ($\approx 38{,}5^\circ\text{C}$) tamamen stabil kalır.** |

### 4.3 Hibrit Erken Uyarı Motoru (`src/models/anomaly_detector.py`)

#### Katman 1 - Çok Değişkenli ML Anomali Skoru (`IsolationForest`)
- `StandardScaler` + `IsolationForest(n_estimators=150, contamination=0.02, random_state=42)` modeli, tek bir 168 saatlik normal seride aşırı öğrenmeyi (overfitting) önlemek amacıyla deterministik tohumlarla (`RANDOM_SEED = 42` türevleri) üretilen **10 farklı normal çalıştırma (`10 × 168 = 1.680 saat`)** üzerinde 9 öznitelikle (`temperature_c`, `ph`, `pressure_mbar`, `ch4_pct`, `fos_tac`, `ph_delta_6h`, `temp_slope_6h`, `fostac_rolling_12h`, `ch4_drop_rate_6h`) eğitilir.
- Her saatlik kayıt için `anomaly_score` (`decision_function`) ve `is_ml_anomaly` (`predict == -1`) üretilir.

#### Katman 2 - Çapraz Sensör Tutarlılığı ve Kök Neden Kuralları
Son değerlendirme penceresi (son 6 saat özeti ve anlık son nokta) üzerinden belirleyici kök neden ayrımı yapılır:

1. **Asidoz (`acidosis_onset`) vs. pH Sensör Sapması (`ph_sensor_drift`) Ayrımı:**
   - **Asidoz Tespiti (`acidosis_onset`):**
     - `critical`: `fos_tac >= 0.50` (veya `fostac_rolling_12h >= 0.48`) **VE** `ch4_pct <= 51.0` **VE** `ph <= 6.75`
     - `warning`: `fostac_rolling_12h >= 0.40` (veya `fos_tac >= 0.42`) **VE** (`ch4_pct <= 53.0` veya `ch4_drop_rate_6h >= 0.12` veya `ph <= 6.85`)
   - **Sensör Sapması Tespiti (`ph_sensor_drift`):**
     - `warning`: (`ph <= 6.80` veya (`ph_delta_6h <= -0.15` ve `ph <= 6.85`)) **VE** `fostac_rolling_12h < 0.36` **VE** `ch4_pct >= 54.0` **VE** `temperature_c >= 37.0`
     - **Kritik Değer:** Bu kural sayesinde pH sensörü `6,40`'a düşse bile FOS/TAC ve $\text{CH}_4\%$ kararlı olduğundan tesis **yanlışlıkla `critical` duruşa sokulmaz** (`risk_level = "warning"` kalır ve besleme kesilmez).
2. **Isıtıcı Arızası (`heater_failure`):**
   - `critical`: `temperature_c < 35.5`
   - `warning`: `temperature_c < 37.0` veya (`temp_slope_6h <= -0.12` ve `temperature_c < 37.5`)
3. **Normal Durum (`normal_operation`):**
   - Hiçbir fiziksel kural tetiklenmez ve son 6 saatlik pencerede `IsolationForest` anomali oranı `< 0.50` ise `risk_level = "normal"`.
4. **Sınıflandırılmamış Çok Değişkenli Sapma (`unclassified_anomaly`):**
   - Belirgin tekil kural tetiklenmeden son 6 saatlik pencerede `IsolationForest` anomali oranı `>= 0.50` ise `risk_level = "warning"`.

### 4.4 Ham Risk Seviyeleri ve Operatör Eylem Kodları
İş mantığı katmanı kullanıcı metni içermez; yalnızca aşağıdaki ham kodları döndürür (`src/ui/i18n.py` arayüzde TR/EN eylem kartlarına dönüştürür):

- **Risk Seviyeleri (`risk_level`):** `normal`, `warning`, `critical`
- **Tanı Kodları (`diagnosis_code`):** `normal_operation`, `acidosis_onset`, `ph_sensor_drift`, `heater_failure`, `unclassified_anomaly`
- **Eylem Kodları (`action_codes`):**
  - `acidosis_onset` için: `["reduce_feeding_rate_30pct", "pause_high_acid_feedstocks", "add_alkalinity_buffer", "verify_fos_tac_lab_sample"]`
  - `ph_sensor_drift` için: `["do_not_halt_feeding", "calibrate_ph_probe", "inspect_probe_biofouling", "cross_check_handheld_ph"]`
  - `heater_failure` için: `["inspect_chp_heat_exchanger", "check_circulation_pumps", "activate_backup_boiler", "reduce_olr_during_thermal_recovery"]`
  - `normal_operation` için: `["maintain_current_ration", "continue_routine_monitoring"]`
  - `unclassified_anomaly` için: `["inspect_scada_telemetry", "perform_manual_lab_check"]`

---

## 5. Uluslararasılaştırma (`i18n`), Determinizm ve Önbellekleme Mimarisi

### 5.1 `i18n` Tasarımı (`src/ui/i18n.py`)
- **Varsayılan Dil:** `DEFAULT_LANGUAGE = "en"`, desteklenen diller: `("en", "tr")`.
- **Çeviri Fonksiyonu:** `t(key: str, lang: str = "en", **kwargs) -> str`. Bilinmeyen dil kodunda güvenli olarak `"en"`ye, eksik anahtarda okunabilir anahtar fallback'ine düşer.
- **Anahtar İsimlendirme Uzayları:**
  - `app.*` (alt başlık, şeffaflık notu, sentetik veri uyarısı)
  - `nav.*` (üst navigasyon, `₺ | €` para birimi seçici, `EN | TR` dil seçici, Modül 1 & Modül 2 başlıkları)
  - `feedstock.*` (`cow_manure`, `corn_silage`, `food_waste`, `poultry_manure`, `agri_residue` etiketleri)
  - `module1.*` (kaydırıcılar, KPI kartları, Baz vs. Optimize tablo ve grafik başlıkları)
  - `module2.*` (senaryo seçici, sensör kartları, anomali zaman çizelgesi, eylem kartı başlıkları)
  - `tooltip.*` (tüm kutu, KPI, sensör ve kontroller için 3 parçalı basit tanım + hesaplama + referans aralığı ipuçları)
  - `scenario.*`, `risk.*`, `diagnosis.*`, `action.*`, `infeasible.*`, `methodology.*`
- **Otomatik Doğrulama (`tests/test_i18n.py`):** `set(TRANSLATIONS["en"].keys()) == set(TRANSLATIONS["tr"].keys())` eşitliği ve tüm değerlerin boş olmayan metin (`str`) olduğu birim testleriyle garanti altına alınır.

### 5.2 Streamlit Cloud ve Tekrarlanabilirlik Standartları
- `app.py` kök dizinde konumlanır; sayfa başlığı sabit `BioEnergy Plant Decision Suite`, alt başlık seçili dile göre dinamik render edilir. Arayüz varsayılan olarak **İngilizce (`EN`)** ve **TL (`₺`)** ile açılır; üst sağdaki `₺ | €` ve `EN | TR` geçişleriyle tek tıkta Euro görünümüne veya Türkçe'ye geçilir (`eur_tl_rate` varsayılan `55,50` olup arayüzden canlı değiştirilebilir).
- Global `RANDOM_SEED = 42` (`src/data/constants.py`) tüm veri üreticileri ve scikit-learn tahminleyicileri tarafından paylaşılır.
- `@st.cache_data` yalnızca deterministik veri setleri (`load_historical_data`, `load_telemetry_scenario`) için; `@st.cache_resource` eğitilmiş ML modelleri (`get_yield_predictor`, `get_anomaly_detector`) için zorunlu olarak kullanılır. Böylece slider değişimlerinde veya TR/EN geçişinde model yeniden eğitimi yapılmaz.

---

## 6. Klasör Ağacı ve Faz Kapılı Geliştirme Planı

### 6.1 Hedef Klasör Ağacı
```text
bioenergy-plant-decision-suite/
├── app.py                          # Streamlit ana giriş noktası (kök dizin)
├── requirements.txt                # Python 3.11+ sabitlenmiş bağımlılıklar
├── README.md                       # Ana portfolyo dokümanı (EN + üstte TR özet)
├── README.tr.md                    # Türkçe detaylı dokümantasyon
├── LICENSE                         # MIT Lisansı
├── .gitignore
├── docs/
│   ├── SPEC.md                     # Faz 0 teknik spesifikasyon (bu dosya)
│   ├── PRD.md                      # Ürün Gereksinimleri Dokümanı (TR)
│   └── AGILE_ROADMAP.md            # Gherkin User Story'ler, 3 fazlı yol haritası, Mermaid mimari (TR)
├── src/
│   ├── __init__.py
│   ├── data/
│   │   ├── __init__.py
│   │   ├── constants.py            # RANDOM_SEED, tesis parametreleri, 5 hammadde sözlüğü, baz rasyon
│   │   ├── feedstock_generator.py  # 730 günlük deterministik sentetik besleme ve CH4 üreteci
│   │   └── telemetry_simulator.py  # 4 senaryolu 168 saatlik deterministik telemetri simülatörü
│   ├── models/
│   │   ├── __init__.py
│   │   ├── yield_predictor.py      # GradientBoostingRegressor eğitimi, metrikler, sıcaklık düzeltme
│   │   ├── optimizer.py            # PuLP LP çözücü, doğrusallaştırılmış kısıtlar, ML denetimi
│   │   └── anomaly_detector.py     # Rolling features + IsolationForest + çapraz sensör eylem motoru
│   └── ui/
│       ├── __init__.py
│       ├── styles.py               # ISA-101 tasarım sistemi, Plotly teması, sparkline ve ipuçları
│       ├── currency.py             # Sunum katmanı TL / EUR dönüşüm ve rozet biçimlendirme yardımcıları
│       ├── i18n.py                 # TR/EN tam sözlük ve t(key, lang) yardımcısı
│       ├── module1_view.py         # Modül 1 UI (rasyon optimizatörü, Plotly, metodoloji kutusu)
│       └── module2_view.py         # Modül 2 UI (telemetri, anomali paneli, operatör eylem kartları)
└── tests/
    ├── __init__.py
    ├── test_data.py                # Faz 1: Veri sabitleri, determinizm ve telemetri şema testleri
    ├── test_optimizer.py           # Faz 2: C/N, KM%, OLR, infeasible, gate fee ve ML denetim testleri
    ├── test_anomaly.py             # Faz 3: 4 senaryo, drift vs. asidoz ayrımı, ham kod testleri
    ├── test_currency.py            # Sunum katmanı TL / EUR dönüşüm ve format testleri
    └── test_i18n.py                # Faz 4: TR/EN anahtar eşitliği ve boş değer kontrolü
```

### 6.2 Faz Kapılı Yürütme Planı

| Faz | Kapsam | Çıktılar | DoD Doğrulama Kapısı |
|---|---|---|---|
| **Faz 0** | Tasarım & Spesifikasyon | `docs/SPEC.md` | Spesifikasyon onayı |
| **Faz 1** | Veri & Telemetri Çekirdeği | `src/data/*`, `tests/test_data.py` | `pytest tests/test_data.py -v` |
| **Faz 2** | Modül 1 (ML + PuLP Optimizatörü) | `src/models/yield_predictor.py`, `src/models/optimizer.py`, `tests/test_optimizer.py` | `pytest tests/test_optimizer.py -v` |
| **Faz 3** | Modül 2 (Erken Uyarı Motoru) | `src/models/anomaly_detector.py`, `tests/test_anomaly.py` | `pytest -v` |
| **Faz 4** | Streamlit Arayüzü & i18n | `src/ui/*`, `app.py`, `tests/test_i18n.py` | `pytest -v` + `python -c "import app"` |
| **Faz 5** | PO Dokümantasyonu & Yayın | `docs/PRD.md`, `docs/AGILE_ROADMAP.md`, `README.md`, `README.tr.md`, `requirements.txt` | `pytest -v` + tam dosya ağacı raporu |
