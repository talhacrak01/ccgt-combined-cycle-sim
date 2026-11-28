# Combined Cycle Gas Turbine (CCGT) Thermodynamic & Exergy Simulator (Devlog #11)

Doğalgaz kombine çevrim santrallerinin (**Brayton + HRSG + Rankine**) yüzde 100 yakıt enerjisi denkliğini, basit çevrimle yakıt/emisyon kıyasını, saha ortam sıcaklığı ve kısmi yük hassasiyetini ve kondenser atık ısısının 2. Yasa (Carnot Exergy) sınırını inceleyen açık kaynaklı **Python** simülasyon modeli.

---

## Fiziksel Model ve Doğrulanan Sonuçlar (`ISO 15 °C`, `%100` Yük, `1.000 MWh_e` Başına)

Ortak kombine çevrim denkliği (`f_loss_gt = %1,5` mekanik/radyasyon kaybı ile tam `%100,00` enerji kapanışı):

$$\eta_{\text{CC}} = \eta_{\text{GT}} + \left(1 - \eta_{\text{GT}} - f_{\text{loss,GT}}\right)\cdot \eta_{\text{HRSG}} \cdot \eta_{\text{ST}}$$

| Referans Ünite | Egzoz (`°C`) | Basit Çevrim (`LHV`) | Kombine Çevrim (`LHV`) | Kombine (`HHV`) | Yakıt Tasarrufu | Kurtarılan Gaz (`1.000 MWh`) | Azalan Emisyon (`CO2`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **F-Sınıfı Filo** | `605` | `%39,00` | `%59,23` | `%53,37` | `-%34,15` | `91.273 Sm3` | `176,9 ton` |
| **GE Vernova 9HA.02** | `630` | `%43,00` | `%63,05` | `%56,81` | `-%31,80` | `77.066 Sm3` | `149,4 ton` |
| **Siemens SGT5-9000HL** | `670` | `%43,50` | `%63,98` | `%57,66` | `-%32,01` | `76.692 Sm3` | `148,6 ton` |

### Türkiye & Saha Hassasiyet Bulguları
- **ETKB Eylül 2026 Kurulu Güç:** Türkiye toplam **`127.355 MW`** kurulu gücünün **`25.009 MW`**'ı (**`%19,6`**) doğalgaz santralleridir. Yağışlı yıl ve yenilenebilir artışı nedeniyle Ocak–Eylül 2026 geçici elektrik üretim payı **`%11,1–12,25`** bandına inerken (2025 kesin: `%22,3`), büyük filonun esnekliği kombine çevrimle sağlanır.
- **Kısmi Yük & Yaz Sıcağı:** GE `9HA.02` bazında ortam sıcaklığı `15 °C -> 45 °C` çıktığında net verim **`%63,05 -> %60,35`** bandına; santral yükü `%100 -> %50` düştüğünde ise **`%53,45`** bandına iner (saha ortalamasındaki `%52–58` bandını açıklar).
- **Kalan Isının Neden Her Yerde Kullanılamadığı (2. Yasa Exergy):** `15 °C` ortama göre `40 °C` kondenser suyunun Carnot exergy kalitesi yalnızca **`%7,98`** iken klasik şehir ısıtması (`100 °C`) için **`%22,78`** gerekir.

---

## Simülasyon Grafikleri

### 1. Basit Çevrim vs. Kombine Çevrim Verim & Yakıt Tasarrufu
![CCGT Efficiency and Fuel Savings](docs/ccgt_efficiency_and_savings.png)

### 2. Kısmi Yük Hassasiyeti & Kondenser Atık Isı Exergy Kalitesi
![CCGT Part-Load and Condenser Exergy](docs/ccgt_partload_and_exergy.png)

---

## Kurulum ve Çalıştırma

```bash
pip install -r requirements.txt
python simulate.py
```

---

### English Summary

Open-source Python thermodynamic and exergy simulator benchmarking simple-cycle Brayton gas turbines against Combined Cycle Gas Turbine (CCGT: Brayton + HRSG + Rankine) units across F-Class fleets, GE Vernova `9HA.02`, and Siemens Energy `SGT5-9000HL`. Adding the steam bottoming cycle boosts net LHV efficiency from `39.0-43.5%` to `59.23-63.98%`, saving `31.8-34.2%` fuel (`76.7k-91.3k Sm3` natural gas per `1,000 MWh_e`), while quantifying ambient (`45 C`), part-load (`50%`), and Second-Law condenser exergy (`7.98%` at `40 C` vs `22.78%` at `100 C` district heating) limits.
