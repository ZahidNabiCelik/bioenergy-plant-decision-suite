# Ürün Gereksinimleri Dokümanı (PRD) - BioEnergy Plant Decision Suite

> **Ürün Adı:** `BioEnergy Plant Decision Suite`  
> **Alt Başlık (TR):** *Biyogaz Tesisi Rasyon Optimizasyonu ve Erken Uyarı Platformu*  
> **Alt Başlık (EN):** *Biogas Feedstock Optimization & Digester Early Warning Platform*  
> **Belge Sahibi:** Technical Product Owner / Endüstri & Yöneylem Araştırması Mühendisi  
> **Hedef Ölçek:** Jenerik `1,5 MWe` CHP / `3.000 m³` Aktif Mezofilik Reaktör / `120 ton/gün` Maksimum Yaş Besleme

---

## 1. Problem Tanımı, Ürün Vizyonu ve İş Hedefi

### 1.1 Operasyonel Problem
Orta-büyük ölçekli biyometanizasyon tesislerinde günlük kârlılık ve proses kararlılığı aynı anda iki büyük tehdit altındadır:
1. **Sub-optimal Hammadde Karışımı:** Mevsimsel silaj fiyatları, gıda/hal atığı kabul ücreti (gate fee) fırsatları ve hayvansal gübre arzı sürekli değişmesine rağmen birçok tesiste statik, alışkanlığa dayalı besleme reçeteleri uygulanmaktadır. Kısıtları (`C/N`, Kuru Madde %, Organik Yükleme Hızı `OLR`) elle dengelemeye çalışmak ya düşük enerji verimine ya da yüksek hammadde maliyetine yol açar.
2. **Geç Fark Edilen Biyolojik Arızalar ve Alarm Yorgunluğu:** Aşırı organik yüklemeye bağlı asidoz veya ısı eşanjörü arızası, yalnızca pH veya metan yüzdesinin son aşamadaki çöküşüne bakıldığında geç fark edilir. Öte yandan izole bir pH probu kalibrasyon kayması (`ph_sensor_drift`), operatörlere sahte kritik alarm vererek gereksiz besleme kesintilerine ve kâr kaybına neden olur.

### 1.2 Ürün Vizyonu ve İş Hedefi
`BioEnergy Plant Decision Suite`, fiziksel sensör veya tesis SCADA erişimi gerektirmeyen açık kaynaklı bir **dijital karar destek laboratuvarı** sunar. Ürünün temel hedefi:
- Doğrusal olmayan biyolojik etkileri modelleyen Makine Öğrenmesi Dijital İkizi ile çapraz çarpımla doğrusallaştırılmış `PuLP` optimizasyonunu birleştirerek kısıt ihlali olmadan günlük brüt hammadde kâr marjını maksimize etmek,
- Çok değişkenli anomali tespiti (`IsolationForest`) ve çapraz sensör tutarlılığı kurallarıyla gerçek asidoz ile sensör kalibrasyon sapmasını birbirinden net ayırarak **alarm yorgunluğunu ve yanlış tesis duruşlarını ortadan kaldırmak**.

---

## 2. Kapsam İçi / Kapsam Dışı (In-Scope / Out-of-Scope)

| Boyut | Kapsam İçi (In-Scope - Faz 1 MVP) | Kapsam Dışı (Out-of-Scope - Faz 1 MVP) |
|---|---|---|
| **Veri Kaynağı** | Literatür tabanlı (KTBL, FNR, Weiland 2010) deterministik (`RANDOM_SEED = 42`) `730` günlük besleme ve `168` saatlik 4 senaryolu IoT telemetri simülasyonu | Canlı PLC/SCADA OPC-UA/Modbus TCP yazma veya gerçek tesis veri tabanı bağlantısı |
| **Optimizasyon** | `GradientBoostingRegressor` sıcaklık düzeltme katsayısı $\alpha(T)$ + doğrusallaştırılmış `PuLP (CBC)` günlük rasyon optimizasyonu + ML Dijital İkiz denetimi | Kapalı döngü (closed-loop) otomatik besleme pompası kontrolü |
| **Erken Uyarı** | `10` normal çalıştırma (`1.680 saat`) üzerinde eğitilmiş `IsolationForest` + çapraz sensör kurallarıyla kök neden ve öncelikli operatör eylem kodları | SMS / WhatsApp / SCADA siren donanım tetikleme entegrasyonu |
| **Finansal Kapsam** | Sabit O&M, işçilik, digestat lojistiği ve amortisman öncesi **brüt hammadde kâr marjı** (`Elektrik Geliri - Net Hammadde Maliyeti`), Aralık 2026 varsayılan `1 EUR = 55,50 TL` (arayüzden canlı ayarlanabilir) ve sunum katmanı `TL \| EUR` dönüşümü | Tam tesis bilançosu, kredi geri ödeme veya garanti edilmiş net yatırım geri dönüşü (ROI) iddiası |
| **Arayüz & Dil** | Yan menüsüz ISA-101 High-Performance HMI, Endüstriyel Petrol (`#0E7490`) vurgu, varsayılan İngilizce (`EN \| TR`) ve `₺ \| €` tek tık geçişler, 3 parçalı `?` ipuçları | Çoklu tesis yetki/kullanıcı yönetimi (RBAC) ve mobil yerel uygulama |

---

## 3. Kullanıcı Personaları ve ISA-101 HMI Tasarım Kararları

### 3.1 Hedef Kullanıcı Personaları

1. **Vardiya Operatörü (Ahmet, Saha Kontrol Odası)**
   - **Sıkıntı Noktası:** Ekranda çok sayıda kırmızı grafik ve teknik jargon olduğunda gerçek arızayı gözden kaçırıyor; pH düştüğünde bunun asidoz mu yoksa prob kirlenmesi mi olduğunu anlamak için laboratuvar sonucu gelene kadar beslemeyi kesip üretim kaybedebiliyor.
   - **İhtiyacı:** Tek bakışta `NORMAL / UYARI / KRİTİK` durumu, kök neden kanıtı (`pH`, `FOS/TAC`, `CH4%` karşılaştırması) ve numaralandırılmış somut müdahale adımları.

2. **Tesis Müdürü / Planlama Mühendisi (Zeynep, Operasyon & Tedarik)**
   - **Sıkıntı Noktası:** Mısır silajı fiyatı yükseldiğinde veya belediye/hal kaynaklı gıda atığı kabul ücreti (gate fee) fırsatı doğduğunda yeni rasyonun `C/N`, `KM%` ve `OLR` dengesini bozup bozmayacağını hızlıca hesaplayamıyor.
   - **İhtiyacı:** Hazır senaryo ön ayarları, form korumalı fiyat/stok/reaktör ayar popover'ları, finansal şelale grafiği ve baz rasyona kıyasla şeffaf brüt marj artışı.

### 3.2 ISA-101 High-Performance HMI Tasarım Gerekçesi
Kullanıcı testleri ve endüstriyel kontrol odası standartları doğrultusunda arayüzde şu ürün kararları uygulanmıştır:
- **Sakin Kontrol Odası Zemini:** Yan menü tamamen kaldırılarak tam genişlikli `#F4F5F7` kırık beyaz zemin ve `#FFFFFF` kartlar kullanılmıştır; bu sayede göz yorgunluğu azalır.
- **Alarm Odaklı Renk Disiplini:** Dekoratif çok renklilik yasaklanmıştır. Tek etkileşim rengi Endüstriyel Petrol (`#0E7490`) olup, kırmızı (`#DC2626`) yalnızca gerçek `critical` arıza ve `infeasible` hata durumlarına ayrılmıştır. Hiçbir durum yalnızca renkle ifade edilmez; her zaman ok (`▲ / ▼`), simge (`✓ / ■`) ve metin etiketi birlikte sunulur.
- **Üst Komut Şeridi ve Form Stabilitesi:** Modül 1'deki parametre kontrolleri popover içindeki `st.form` bloklarına alınarak sürükleme sırasında anlık sıçrama önlenmiştir.
- **Her Kart ve Kontrolde 3 Parçalı `?` İpucu:** Her KPI, sensör ve kısıt göstergesinde basit tanım + hesaplama + referans aralığı içeren anında açılır ipucu yer alır.
- **Uluslararası Portfolyo ve Saha Uyumu (`EN | TR` & `₺ | €`):** Varsayılan açılış dili İngilizce (`en`) ve para birimi TL (`₺`) olup üst sağdan tek tıkla Türkçe (`tr`) ve Euro (`€`) görünümüne geçilir; modeller önbellekte tutulduğu ve para birimi dönüşümü yalnızca sunum katmanında yapıldığı için sıfır gecikme ve tam determinizm sağlanır.

---

## 4. North Star KPI Sözlüğü

| KPI Adı | Tanım ve Hesaplama Formülü | Doğrulanan MVP Referansı (Varsayılan Senaryo) |
|---|---|---|
| **Spesifik Metan Verimi** | $\frac{\text{Günlük ML Metan Üretimi (Nm}^3\text{ CH}_4\text{)}}{\text{Günlük Toplam OKM Yükü (ton OKM)}}$ | Optimize reçetede `3.951,7 Nm³/gün` / `13,50 ton OKM` = `292,7 Nm³ CH4/t OKM` |
| **Brüt Hammadde Kâr Marjı Artışı (%)** | $\frac{\text{Optimize ML Brüt Marj} - \text{Baz ML Brüt Marj}}{|\text{Baz ML Brüt Marj}|} \times 100$ | Baz `45.694,41 ₺/gün` $\rightarrow$ Optimize `54.449,53 ₺/gün` (**`+%19,16`**) |
| **Erken Uyarı Öncü Süresi (Saat)** | $\text{İlk Kritik Saat} - \text{İlk Uyarı Saati}$ | `acidosis_onset`: **`32 saat`** (`76.` $\rightarrow$ `108.` saat); `heater_failure`: **`17 saat`** (`75.` $\rightarrow$ `92.` saat) |
| **Yanlış Kritik Alarm Oranı (%)** | Biyolojik olmayan `ph_sensor_drift` senaryosunda üretilen `critical` alarm yüzdesi | **`%0`** (tüm `168` saatte sıfır `critical` alarm; `do_not_halt_feeding` eylemi döner) |
| **ML Dijital İkiz Doğruluğu ($R^2$ / MAE)** | `730` günlük sentetik veride %20 test seti performansı | **`R² = 0,9816`**, **`MAE = 89,16 Nm³/gün`**, `RMSE = 118,38 Nm³/gün` |

---

## 5. Fonksiyonel ve Teknik Gereksinimler

### 5.1 Fonksiyonel Gereksinimler
- **FR-01 (Modül 1 - Predict-then-Optimize):** Sistem, `GradientBoostingRegressor` üzerinden hedef sıcaklığa göre $\alpha(T) \in [0{,}50, 1{,}10]$ düzeltmesi hesaplamalı ve `PuLP (CBC)` ile günlük brüt marjı maksimize eden optimum reçeteyi çözmelidir.
- **FR-02 (Doğrusallaştırılmış Biyokimyasal Kısıtlar):** $C/N \in [20, 30]$, $\text{KM}\% \le \text{KM}_{\max}$ ve $\text{OLR} \le \text{OLR}_{\max}$ kısıtları kesirli ortalama yerine çapraz çarpım formuyla kesin doğrusal kısıtlar olarak uygulanmalıdır.
- **FR-03 (Negatif Maliyet / Kabul Ücreti Desteği):** `food_waste` birimi `-700` ile `+900 ₺/ton` aralığında negatif kabul ücreti alabilmeli ve net gelire pozitif katkı yapmalıdır.
- **FR-04 (Fizibilite Dışı Teşhis):** Çözücü `Optimal` döndürmediğinde `bounds_conflict`, `olr_infeasible`, `dm_infeasible`, `cn_infeasible` veya `combined_constraints_infeasible` ham kodlarından birini üretmeli ve arayüzde gevşetme önerisi sunmalıdır.
- **FR-05 (Modül 2 - Hibrit Anomali Motoru):** `10` normal çalıştırma (`1.680 saat`) üzerinde eğitilen `IsolationForest`, `ph_delta_6h`, `temp_slope_6h`, `fostac_rolling_12h` ve `ch4_drop_rate_6h` özniteliklerini çapraz sensör kurallarıyla birleştirerek `normal`, `warning`, `critical` risk düzeylerini ve köke özel `action_codes` listesini döndürmelidir.
- **FR-06 (Dil Bağımsız İş Mantığı & i18n):** `src/data/` ve `src/models/` hiçbir kullanıcı metni içermemeli; tüm etiketler, hata mesajları ve 3 parçalı tooltip metinleri `src/ui/i18n.py` üzerinden `EN | TR` birebir anahtar eşitliğiyle yönetilmelidir.

### 5.2 Teknik Gereksinimler ve Kalite Kapıları
- **NFR-01 (Determinizm):** Global `RANDOM_SEED = 42` ile her çalıştırmada birebir aynı veri, model ve optimizasyon sonuçları elde edilmelidir.
- **NFR-02 (Performans & Önbellekleme):** Veri üretimi `@st.cache_data`, ML modelleri `@st.cache_resource` ile önbelleklenmeli; slider değişimi veya dil geçişinde yeniden eğitim yapılmamalıdır.
- **NFR-03 (Test Kapsamı):** Veri, optimizasyon, anomali ayrımı, sunum katmanı para birimi dönüşümü ve i18n tutarlılığı dahil `28` otomatik `pytest` birim testi hatasız geçmelidir.

---

## 6. Sentetik Veri ve Finansal Şeffaflık Beyanı

1. **Sentetik Veri Sınırları:** Platformdaki tüm tarihsel besleme kayıtları (`730` gün) ve saatlik telemetri verileri (`168` saat), literatür aralıklarından deterministik olarak türetilmiştir. Gerçek tesis devreye alımında yerel laboratuvar BMP analizleri ve saha sensör kalibrasyonu zorunludur.
2. **Brüt Hammadde Marjı Beyanı:** Finansal çıktılar, sabit tesis işletme giderleri (bakım-onarım, vardiya personeli, digestat taşıma/bertaraf ve CAPEX amortismanı) **öncesindeki brüt hammadde kâr marjını** yansıtır. Hem baz hem optimize rasyon aynı ML Dijital İkiz modeli üzerinden değerlendirilerek abartılı veya yanlı ROI iddialarından kaçınılır.
