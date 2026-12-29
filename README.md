# Dolandırıcılık Dedektifi

<img width="1908" height="919" alt="Dolandırıcılık Dedektifi arayüzü" src="https://github.com/user-attachments/assets/cd0cf2b5-cf09-4ac0-908d-e815656898ee" />


Şüpheli SMS, WhatsApp mesajı ve e-postaları Gemini ile inceleyen web uygulaması. Mesajın dolandırıcılık olup olmadığını, hangi ifadelerin şüpheli olduğunu ve kullanıcının ne yapması gerektiğini sade Türkçe ile söyler.

**Hazırlayan:** Hayat Bilici, 1306220011
**Ders:** Prompt Engineering dönem projesi
**Model:** `gemini-3.5-flash-lite`

## Sonuçlar

24 mesajlık test kümesinde, pozitif sınıf "dolandırıcılık":

| Sürüm | Mesaj | Doğruluk | Kesinlik | Duyarlılık | F1 | Yanlış alarm | Kaçırılan | Geçersiz | Ort. süre |
|---|---|---|---|---|---|---|---|---|---|
| v1 | 24 | %79.2 | %75.0 | %100.0 | 0.86 | 4 | 0 | 1 | 5.8 sn |
| v2 | 24 | %79.2 | %70.6 | %100.0 | 0.83 | 5 | 0 | 0 | 6.3 sn |
| v3 | 24 | %91.7 | %85.7 | %100.0 | 0.92 | 2 | 0 | 0 | 6.0 sn |
| v4 | 24 | %100.0 | %100.0 | %100.0 | 1.00 | 0 | 0 | 0 | 14.3 sn |
| v5 | 24 | %100.0 | %100.0 | %100.0 | 1.00 | 0 | 0 | 0 | 13.8 sn |

Sürümlerin hiçbiri test kümesinde bir dolandırıcılığı kaçırmadı. Fark, güvenli mesajlara verilen yanlış alarmlarda ortaya çıktı. Ayrıntılar [RAPOR.md](RAPOR.md) dosyasında.

## Kurulum

Python 3.10 veya üstü gerekir.

```bash
git clone https://github.com/vienoire/fraud-chaser.git
cd fraud-chaser
python -m venv .venv
.venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env        # macOS/Linux: cp .env.example .env
```

[Google AI Studio](https://aistudio.google.com/apikey) üzerinden ücretsiz bir API anahtarı alıp `.env` dosyasına yazın.

## Çalıştırma

```bash
streamlit run app.py                             # web uygulaması
python -m degerlendirme.calistir                 # prompt sürümlerini karşılaştır
python -m degerlendirme.calistir --sadece-rapor  # API'ye gitmeden tabloyu üret
python -m pytest                                 # API gerektirmeyen birim testleri
```

Windows'ta `uygulamayi_ac.bat` ve `testi_calistir.bat` kurulumu kendileri yapar.

## Nasıl çalışır?

```mermaid
flowchart LR
    M[Mesaj] --> K[1. Kanıt topla]
    K <-->|tool calling| L[link_analiz_et]
    K --> D[2. Karar ver]
    M --> D
    D -->|JSON| A[3. Sade dille açıkla]
    A --> U[Web arayüzü]
```

## Prompt sürümleri

| Sürüm | Teknikler | Dosyalar (`prompts/`) |
|---|---|---|
| v1 | Zero-shot | `v1_zero_shot.md` |
| v2 | Role Prompting, Structured Output | `v2_rol_yapi.md` |
| v3 | v2 + Few-shot | `v3_few_shot.md` |
| v4 | v3 + Prompt Chaining, Tool Calling | `v4_1_kanit.md`, `v4_2_karar.md` |
| v5 | v4'ün iyileştirilmiş karar promptu | `v4_1_kanit.md`, `v5_2_karar.md` |

Uygulama v5'i kullanır. `v4_3_aciklama.md` yalnızca arayüzde çalışan üçüncü adımdır.

## Klasörler

```
app.py            Streamlit arayüzü
tema.py           Arayüzün renkleri, yazı tipleri ve çizimi
static/           Yazı tipi dosyaları (Barlow, Big Shoulders, Courier Prime; SIL Open Font License)
dedektif/         Gemini istemcisi, prompt zinciri, link aracı, JSON şemaları
prompts/          Bütün promptlar
degerlendirme/    Etiketli veri, karşılaştırma betiği ve sonuçlar
tests/            Birim testleri
RAPOR.md          Proje raporu
```

## Sınırlar

Sonuçlar bir yapay zeka tahminidir. Mesajlar Google Gemini API'ye gönderilir, bu yüzden şifre veya kart numarası içeren metinler yapıştırılmamalıdır. Resmi alan adı listesi yalnızca 14 anahtar içerir.
