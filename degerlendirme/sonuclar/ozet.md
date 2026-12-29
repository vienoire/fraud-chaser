# Test sonuçları

Model: `gemini-3.5-flash-lite`


## Geliştirme kümesi

| Sürüm | Mesaj | Doğruluk | Kesinlik | Duyarlılık | F1 | Yanlış alarm | Kaçırılan | Geçersiz | Ort. süre |
|---|---|---|---|---|---|---|---|---|---|
| v1 | 16 | %87.5 | %88.9 | %100.0 | 0.94 | 1 | 0 | 1 | 5.9 sn |
| v2 | 16 | %93.8 | %88.9 | %100.0 | 0.94 | 1 | 0 | 0 | 6.1 sn |
| v3 | 16 | %100.0 | %100.0 | %100.0 | 1.00 | 0 | 0 | 0 | 5.8 sn |
| v4 | 16 | %100.0 | %100.0 | %100.0 | 1.00 | 0 | 0 | 0 | 14.3 sn |
| v5 | 16 | %100.0 | %100.0 | %100.0 | 1.00 | 0 | 0 | 0 | 13.5 sn |

### Açıklama kalitesi

| Sürüm | Taktik etiketi verilen güvenli mesaj | Birebir alıntı | Puan-karar tutarlılığı |
|---|---|---|---|
| v2 | 2/8 | 26/26 | 16/16 |
| v3 | 0/8 | 24/24 | 16/16 |
| v4 | 3/8 | 24/24 | 16/16 |
| v5 | 0/8 | 19/19 | 16/16 |

### Hatalar

- **v1 / G09** (dogrulama): beklenen GUVENLI, model GECERSIZ. 
- **v1 / G11** (fatura): beklenen GUVENLI, model DOLANDIRICILIK. 
- **v2 / G10** (kargo): beklenen GUVENLI, model DOLANDIRICILIK. Mesaj resmi bir kargo firmasi adi kullanarak kullaniciyi bilgilendirmekte ve yonlendirme yapmaktadir. Ancak gonderi numarasi olmadan dogrudan teslimat kodu verilmesi tipik bir oltalama senaryosudur.

## Test kümesi

| Sürüm | Mesaj | Doğruluk | Kesinlik | Duyarlılık | F1 | Yanlış alarm | Kaçırılan | Geçersiz | Ort. süre |
|---|---|---|---|---|---|---|---|---|---|
| v1 | 24 | %79.2 | %75.0 | %100.0 | 0.86 | 4 | 0 | 1 | 5.8 sn |
| v2 | 24 | %79.2 | %70.6 | %100.0 | 0.83 | 5 | 0 | 0 | 6.3 sn |
| v3 | 24 | %91.7 | %85.7 | %100.0 | 0.92 | 2 | 0 | 0 | 6.0 sn |
| v4 | 24 | %100.0 | %100.0 | %100.0 | 1.00 | 0 | 0 | 0 | 14.3 sn |
| v5 | 24 | %100.0 | %100.0 | %100.0 | 1.00 | 0 | 0 | 0 | 13.8 sn |

### Açıklama kalitesi

| Sürüm | Taktik etiketi verilen güvenli mesaj | Birebir alıntı | Puan-karar tutarlılığı |
|---|---|---|---|
| v2 | 8/12 | 45/45 | 24/24 |
| v3 | 4/12 | 37/37 | 24/24 |
| v4 | 5/12 | 32/34 | 24/24 |
| v5 | 0/12 | 25/25 | 24/24 |

### Hatalar

- **v1 / T13** (banka): beklenen GUVENLI, model DOLANDIRICILIK. 
- **v1 / T17** (dogrulama): beklenen GUVENLI, model GECERSIZ. 
- **v1 / T19** (abonelik): beklenen GUVENLI, model DOLANDIRICILIK. 
- **v1 / T21** (tanidik): beklenen GUVENLI, model DOLANDIRICILIK. 
- **v1 / T22** (resmi_kurum): beklenen GUVENLI, model DOLANDIRICILIK. 
- **v2 / T13** (banka): beklenen GUVENLI, model DOLANDIRICILIK. Mesaj, kullanıcıyı paniğe sevk ederek yetkisiz işlem yapıldığı korkusu yaratmakta ve sahte bir numaraya yönlendirmektedir. Bu tür oltalama taktikleri kişisel bilgileri ele geçirmek amacıyla sıklıkla kullanılmaktadır.
- **v2 / T16** (kargo): beklenen GUVENLI, model DOLANDIRICILIK. Mesajda PTT adi kullanilarak kullaniciya aciliyet hissi yaratilmis ve sahte bir takip baglantisi verilmistir. Bu tur mesajlar genellikle kisisel bilgileri ele gecirmek amaciyla gonderilen oltalama saldirilaridir.
- **v2 / T19** (abonelik): beklenen GUVENLI, model DOLANDIRICILIK. Mesaj, kullanıcının bilgisi dışında para çekileceği korkusu yaratarak aciliyet hissi oluşturmaktadır. Bu durum tipik bir abonelik dolandırıcılığı veya oltalama girişimi belirtisidir.
- **v2 / T21** (tanidik): beklenen GUVENLI, model DOLANDIRICILIK. Mesaj, ebeveyn taklidi yapılarak yeni numara kaydettirme yöntemiyle yapılan yaygın bir sosyal mühendislik dolandırıcılığı şüphesi taşımaktadır. İlerleyen aşamalarda maddi talepte bulunma riskinden dolayı güvenli değildir.
- **v2 / T22** (resmi_kurum): beklenen GUVENLI, model DOLANDIRICILIK. Mesaj resmi kurum bildirimlerini taklit ederek kullanıcıyı e-tebligat alındığına dair yönlendirmektedir. Gerçek resmi bildirimler genellikle bu şekilde SMS ile doğrudan iletilmez.
- **v3 / T13** (banka): beklenen GUVENLI, model DOLANDIRICILIK. Mağdurda panik yaratarak sahte bir numarayı aramaya ve hassas bilgileri paylaşmaya yönlendiren tipik bir oltalama taktiğidir. Bankalar genellikle bu tarz mesajlarda işlem iptali için kart arkasındaki numarayı doğrudan aratmaz.
- **v3 / T21** (tanidik): beklenen GUVENLI, model DOLANDIRICILIK. Bilinmeyen bir numaradan yeni hat bahanesiyle gelen bu mesaj, tanıdık taklidi yapılarak güven kazanma amaçlı ilk adım olabilir. Şüpheli bir talep içermese de dikkatli olunmalıdır.
