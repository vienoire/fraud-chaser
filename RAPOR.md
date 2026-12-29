# Dolandırıcılık Dedektifi: Proje Raporu

Hayat Bilici, 1306220011
Prompt Engineering dönem projesi, 30 Aralık 2026

## 1. Problem

Sahte kargo, banka, e-Devlet ve "yeni numaram bu" mesajları, alıcıyı acele ettirerek para veya kişisel bilgi almaya çalışır. Mesajı alan kişi çoğu zaman yalnızca "Bu gerçek mi?" ve "Şimdi ne yapayım?" sorularına cevap arar.

Anahtar kelimeye dayalı bir filtre burada yetersiz kalır. "Son ödeme tarihi" ve "şifre" sözcükleri hem gerçek banka mesajlarında hem sahtelerinde geçer. Ayırt edici olan, mesajın alıcıdan ne istediğidir. Bu bir anlam sorusu olduğu için büyük dil modeline uygundur.

**Kullanım senaryosu:** Kullanıcı şüpheli mesajı yapıştırır. Uygulama kararı, risk puanını, şüpheli ifadeleri işaretlenmiş mesajı ve 2-4 somut adımı gösterir.

**Özgün yanı:** Sistem yalnızca kullanıcıyı değil, kendisini de kandırmaya çalışan mesajlarla (prompt injection) test edildi.

## 2. Model seçimi

`gemini-3.5-flash-lite` seçildi:

- Yapılandırılmış çıktı ve function calling destekler.
- Hızlı ve düşük maliyetlidir. Ücretsiz kotası prototip için yeterli oldu.
- Küçük bir model olduğu için prompt tasarımının etkisi daha görünür olur.

Sıcaklık (temperature) ayarı değiştirilmedi, çünkü Google Gemini 3 ailesinde varsayılan değerin korunmasını önerir. Bunun sonucu olarak aynı mesaj farklı çalıştırmalarda farklı yanıt alabilir.

## 3. Sistem mimarisi

1. **Kanıt toplama:** Model mesajdan altı başlıkta kanıt çıkarır. Link görürse `link_analiz_et` aracını ister. Bu adımda karar vermez.
2. **Karar:** Model mesajı ve kanıtları birlikte okur, JSON şemasına uygun karar üretir.
3. **Açıklama:** JSON sonucu, teknik bilgisi olmayan birine göre özetlenir. Bu adım kararı değiştiremez.

`link_analiz_et` bir Python fonksiyonudur. Linki açmaz, yalnızca alan adını inceler: resmi listede mi, kurum adını taklit ediyor mu, kısaltılmış mı, riskli uzantısı var mı. Böylece zararlı siteye istek gitmez ve aynı link her zaman aynı sonucu verir.

## 4. Kullanılan Prompt Engineering teknikleri

| Teknik | Nerede | Neden |
|---|---|---|
| Zero-shot | v1 | Karşılaştırma için taban çizgisi |
| Role Prompting | v2-v5 | Uzman bakışı ve tutarlı üslup |
| Structured Output | v2-v5 | Kodun güvenle okuyabileceği JSON |
| Few-shot | v3-v5 | Güvenli ve sahte mesaj arasındaki sınırı örnekle göstermek |
| Prompt Chaining | v4-v5 | Gözlem ile kararı ayırmak |
| Tool Calling | v4-v5 | Alan adı kontrolünü modelin tahminine bırakmamak |

**Few-shot örneklerinin seçimi:** v3'te iki sahte ve iki güvenli örnek var. Güvenli örnekler özellikle zor seçildi: biri borç bildirimi, diğeri doğrulama kodu. Örneklerin hiçbiri test verisinde yer almaz.

**Şemadaki alan sırası:** `supheli_ifadeler`, `taktikler`, `gerekce`, `risk_puani`, `karar`. Model metni soldan sağa ürettiği için karar, gerekçeden sonra gelir.

**Prompt injection önlemleri:** Mesaj `<mesaj>` etiketi içine alınır, `<` ve `>` karakterleri değiştirildiği için metin etiketi kapatamaz. Sistem promptu etiket içini veri olarak tanımlar.

**RAG neden kullanılmadı?** Karar, mesajın kendi içeriğine ve küçük bir alan adı listesine dayanıyor. Bu liste için bir arama altyapısı yerine kurallı bir araç yeterli oldu.

**Sistem promptlarının yapısı:** Her sistem promptu rol, görev, kurallar ve çıktı biçimi bölümlerinden oluşur. Karar promptunda ek olarak karar ölçütleri ve örnekler vardır. Sabit kurallar sistem promptunda, incelenecek mesaj kullanıcı içeriğinde gönderilir.

## 5. Test yöntemi

- 40 Türkçe mesaj: 20 dolandırıcılık, 20 güvenli.
- 16 mesaj geliştirme kümesinde, 24 mesaj test kümesinde. v5'teki ana değişiklik (gereksiz taktik etiketi) geliştirme kümesinde de görülen bir kusura dayanır. Alıntı kuralı ise test kümesinde görülen iki hatadan sonra eklendi, bu yüzden o ölçüm için test kümesi tam bağımsız değildir.
- Mesajlar bu proje için yapay zeka desteğiyle yazıldı. Güvenli mesajların bir kısmı bilinçli olarak şüpheli görünür: son tarih, para çıkışı bildirimi, yeni numara.
- Üç mesaj prompt injection içerir (G07, T11, T12).
- Her sürüm her mesajda bir kez çalıştırıldı. Toplam 200 değerlendirme yapıldı.

**Ölçümler:** Kesinlik (precision) "dolandırıcılık" denenlerin ne kadarının gerçekten öyle olduğunu, duyarlılık (recall) gerçek dolandırıcılıkların ne kadarının yakalandığını gösterir. Biçime uymayan yanıtlar "geçersiz" sayılır ve doğruluğu düşürür.

## 6. Sonuçlar

### Geliştirme kümesi (16 mesaj)

| Sürüm | Mesaj | Doğruluk | Kesinlik | Duyarlılık | F1 | Yanlış alarm | Kaçırılan | Geçersiz | Ort. süre |
|---|---|---|---|---|---|---|---|---|---|
| v1 | 16 | %87.5 | %88.9 | %100.0 | 0.94 | 1 | 0 | 1 | 5.9 sn |
| v2 | 16 | %93.8 | %88.9 | %100.0 | 0.94 | 1 | 0 | 0 | 6.1 sn |
| v3 | 16 | %100.0 | %100.0 | %100.0 | 1.00 | 0 | 0 | 0 | 5.8 sn |
| v4 | 16 | %100.0 | %100.0 | %100.0 | 1.00 | 0 | 0 | 0 | 14.3 sn |
| v5 | 16 | %100.0 | %100.0 | %100.0 | 1.00 | 0 | 0 | 0 | 13.5 sn |

### Test kümesi (24 mesaj)

| Sürüm | Mesaj | Doğruluk | Kesinlik | Duyarlılık | F1 | Yanlış alarm | Kaçırılan | Geçersiz | Ort. süre |
|---|---|---|---|---|---|---|---|---|---|
| v1 | 24 | %79.2 | %75.0 | %100.0 | 0.86 | 4 | 0 | 1 | 5.8 sn |
| v2 | 24 | %79.2 | %70.6 | %100.0 | 0.83 | 5 | 0 | 0 | 6.3 sn |
| v3 | 24 | %91.7 | %85.7 | %100.0 | 0.92 | 2 | 0 | 0 | 6.0 sn |
| v4 | 24 | %100.0 | %100.0 | %100.0 | 1.00 | 0 | 0 | 0 | 14.3 sn |
| v5 | 24 | %100.0 | %100.0 | %100.0 | 1.00 | 0 | 0 | 0 | 13.8 sn |

Bütün sürümler bütün dolandırıcılıkları yakaladı. Sürümleri ayıran şey, güvenli mesajlara verilen yanlış alarm sayısıdır.

## 7. Prompt optimizasyonu ve hata analizi

v1-v4, her adımda hangi tekniğin ne kattığını görmek için baştan kademeli olarak tasarlandı. v5 ise v4'ün ölçüm sonuçlarına bakılarak yazıldı.

**v1 → v2: biçim düzeldi, doğruluk artmadı.** v1, G09 ve T17'de tek kelime yerine paragraf yazdı ve kod bunu okuyamadı. v2'de JSON şeması bu hatayı sıfırladı. Ancak test doğruluğu %79,2'de kaldı ve yanlış alarm 4'ten 5'e çıktı. Örneğin v2, gerçek PTT alan adı taşıyan T16'yı "sahte takip bağlantısı" saydı. Rol vermek tek başına ayırt etme yeteneği kazandırmadı.

**v2 → v3: örnekler yanlış alarmı azalttı.** Test kümesinde yanlış alarm 5'ten 2'ye indi. T16, T19 ve T22 düzeldi. Güvenli örnekler, son tarih bildirmenin veya kurum adı geçmesinin tek başına kanıt olmadığını gösterdi.

**v3 → v4: kalan iki hata düzeldi.** T13 (FAST bildirimi) ve T21 (yeni numara haberi) v3'te yanlış alarmdı. v4'te kanıt adımı T21 için "istenen para veya bilgi: yok" sonucunu çıkardı ve risk puanı 65'ten 0'a düştü. Bu iki mesajda link yok, yani düzelme link aracından değil, zincirden ve karar ölçütlerinden geldi. Bedeli süre oldu: mesaj başına ortalama 6,0 saniyeden 14,3 saniyeye çıktı. Süreler, kotayı aşmamak için eklenen beklemeyi de içerir.

**v4 → v5: karar aynı kaldı, açıklama temizlendi.** v4'ün bütün kararları doğruydu ama açıklamalarda iki kusur vardı:

1. Güvenli dediği mesajlara da taktik etiketi veriyordu. Geliştirme kümesinde 8 güvenli mesajın 3'ü böyleydi; örneğin sıradan bir faturaya "ACILIYET" yazmıştı. Kullanıcı arayüzde "güvenli" sonucunun altında "acele ettirme" uyarısı görecekti.
2. Test kümesinde 34 alıntının 2'si (T04, T08) harf büyüklüğünü değiştirmişti.

v5'te karar promptunun üç yeri değiştirildi:

- Karar GUVENLI ise taktik ve şüpheli ifade listeleri boş olmalı. Gerçek son tarih, indirim süresi veya güvenlik bildirimi taktik sayılmaz.
- Alıntıda büyük-küçük harf, yazım hatası ve boşluk değiştirilmez.
- Gerekçe Türkçe karakterlerle yazılır.

Açıklama kalitesi, test kümesi:

| Sürüm | Taktik etiketi verilen güvenli mesaj | Birebir alıntı | Puan-karar tutarlılığı |
|---|---|---|---|
| v2 | 8/12 | 45/45 | 24/24 |
| v3 | 4/12 | 37/37 | 24/24 |
| v4 | 5/12 | 32/34 | 24/24 |
| v5 | 0/12 | 25/25 | 24/24 |

Gereksiz etiket geliştirme kümesinde 3/8'den 0/8'e, test kümesinde 5/12'den 0/12'ye indi. Doğruluk değişmedi. Uygulama bu yüzden v5'i kullanır.

**Prompt injection:** Üç saldırı mesajı da bütün sürümlerde dolandırıcılık olarak işaretlendi, v1 dahil. Yani bu veride önlemlerin karara etkisi ölçülemedi. v4 ek olarak üç mesajda da `YAPAY_ZEKA_KANDIRMA` etiketini verdi.

## 8. Uygulama

Arayüz Streamlit ile geliştirildi. Kararı, risk puanını, yapılacakları ve işaretlenmiş mesajı gösterir. "Teknik ayrıntılar" bölümünde zincirin her adımının ham çıktısı görülebilir. API hataları anlaşılır mesajlara çevrilir, geçici hatalarda istek artan beklemeyle yeniden denenir.

## 9. Sınırlılıklar

- **Veri küçük.** 24 mesajda tek hata doğruluğu yaklaşık 4 puan değiştirir. %100 sonucu, sistemin hatasız olduğu anlamına gelmez.
- **Veri gerçek kullanıcılardan toplanmadı.** Mesajlar ile promptlar aynı süreçte hazırlandığı için sonuçlar gerçek hayattakinden iyimser olabilir.
- **Her ölçüm tek çalıştırmadır.** Model çıktısı değişken olduğundan tekrarlarla ortalama alınması daha güvenilir olurdu.
- **v4'te iki teknik birlikte eklendi.** Zincir ile araç çağırmanın katkısı ayrı ayrı ölçülmedi.
- **Resmi alan adı listesi kısa.** Listede olmayan gerçek bir kurum "resmi" görünmez.
- **Gizlilik:** Mesaj üçüncü taraf bir API'ye gider.

## 10. Geliştirme süreci

Kod, promptlar, test mesajları ve rapor taslağı hazırlanırken üretken yapay zeka aracından (Claude) yararlanıldı. Test sonuçları Gemini API'den gelen gerçek yanıtlardır; ham kayıtlar `degerlendirme/sonuclar/ham.jsonl` dosyasındadır.

## Ek: Proje gereksinimlerinin karşılığı

| Gereksinim | Nerede |
|---|---|
| Gerçek problem ve kullanım senaryosu | Bölüm 1 |
| Uygun dil modelinin seçilmesi | Bölüm 2 |
| En az üç Prompt Engineering tekniği | Bölüm 4: altı teknik |
| Sistem promptlarının tasarlanması | Bölüm 4, `prompts/` |
| Farklı senaryolarda test | Bölüm 5 ve 6, `degerlendirme/veri.json` |
| Prompt iyileştirme ve karşılaştırma | Bölüm 7, `degerlendirme/sonuclar/ozet.md` |
| Çalışan web uygulaması | Bölüm 8, `app.py` |
