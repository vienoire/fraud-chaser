"""Tool Calling: modelin çağırabildiği link analiz aracı.

Linki AÇMAZ, internete çıkmaz. Yalnızca adresin yazılışını kurallarla inceler.
Böylece zararlı bir siteye istek gönderilmez ve sonuç her zaman aynıdır.
"""
import re
from urllib.parse import urlsplit

# Kurum adı -> resmi alan adları. Kapsamlı bir liste değildir, örnekleme amaçlıdır.
RESMI_ALANLAR = {
    "ptt": ["ptt.gov.tr", "turkiye.gov.tr"],
    "edevlet": ["turkiye.gov.tr"],
    "turkiye": ["turkiye.gov.tr"],
    "ziraat": ["ziraatbank.com.tr"],
    "garanti": ["garantibbva.com.tr"],
    "akbank": ["akbank.com"],
    "isbank": ["isbank.com.tr"],
    "yapikredi": ["yapikredi.com.tr"],
    "trendyol": ["trendyol.com"],
    "hepsiburada": ["hepsiburada.com"],
    "netflix": ["netflix.com"],
    "gib": ["gib.gov.tr"],
    "aras": ["araskargo.com.tr"],
    "yurtici": ["yurticikargo.com"],
}
KISALTICILAR = {"bit.ly", "tinyurl.com", "t.co", "cutt.ly", "is.gd", "goo.su", "rb.gy"}
RISKLI_UZANTILAR = {"top", "xyz", "icu", "click", "online", "site", "shop", "live", "vip", "cc", "info"}


def _resmi_mi(alan: str, resmi: str) -> bool:
    return alan == resmi or alan.endswith("." + resmi)


def link_analiz_et(url: str) -> dict:
    """Bir linkin alan adını inceler ve bulguları döndürür."""
    temiz = url.strip().strip(".,;:!?()<>\"'")
    try:
        alan = (urlsplit(temiz if "://" in temiz else "http://" + temiz).hostname or "").lower()
    except ValueError:
        alan = ""
    if alan.startswith("www."):
        alan = alan[4:]
    if "." not in alan:
        return {"url": url, "hata": "Geçerli bir alan adı bulunamadı"}

    bulgular = []
    tum_resmi = [r for liste in RESMI_ALANLAR.values() for r in liste]
    resmi = any(_resmi_mi(alan, r) for r in tum_resmi) or alan.endswith((".gov.tr", ".edu.tr"))

    if resmi:
        bulgular.append("Bilinen resmi alan adı")
    else:
        parcalar = [p for p in re.split(r"[.\-]", alan) if p]
        for marka in RESMI_ALANLAR:
            # Kısa adlarda (ptt, gib, aras) yalnızca tam parça eşleşmesi aranır.
            eslesti = marka in parcalar if len(marka) <= 4 else marka in alan.replace("-", "")
            if eslesti:
                bulgular.append(f"'{marka}' adını taşıyor ama resmi alan adı değil")
        if alan in KISALTICILAR:
            bulgular.append("Kısaltılmış link, gerçek adres gizli")
        if alan.rsplit(".", 1)[-1] in RISKLI_UZANTILAR:
            bulgular.append("Dolandırıcılıkta sık görülen alan adı uzantısı")
        if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", alan):
            bulgular.append("Alan adı yerine IP adresi kullanılmış")
        if "xn--" in alan or not alan.isascii():
            bulgular.append("Benzer görünümlü özel karakter içeriyor olabilir")
        if alan.count("-") >= 2:
            bulgular.append("Alan adında çok sayıda tire var")
        if not bulgular:
            bulgular.append("Belirgin bir risk işareti yok, resmi listede de değil")

    return {"url": url, "alan_adi": alan, "resmi": resmi, "bulgular": bulgular}
