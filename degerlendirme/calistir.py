"""Prompt sürümlerini etiketli veri üzerinde karşılaştırır.

Çalıştırma:
    python -m degerlendirme.calistir                 # tüm sürümler
    python -m degerlendirme.calistir v4              # tek sürüm
    python -m degerlendirme.calistir --sadece-rapor  # API'ye gitmeden tabloyu yeniden üret

Her sonuç anında kaydedilir. Yarıda kesilirse aynı komut kaldığı yerden devam eder.
Prompt dosyası değişmişse o sürüm yeniden çalıştırılır, eski sonuçlar dosyada kalır.
"""
import argparse
import hashlib
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

from dedektif.analiz import SURUMLER, prompt_oku
from dedektif.istemci import MODEL, ApiHatasi, Istemci

KLASOR = Path(__file__).resolve().parent
HAM = KLASOR / "sonuclar" / "ham.jsonl"
OZET = KLASOR / "sonuclar" / "ozet.md"
SURUM_PROMPTLARI = {
    "v1": ["v1_zero_shot"],
    "v2": ["v2_rol_yapi"],
    "v3": ["v3_few_shot"],
    "v4": ["v4_1_kanit", "v4_2_karar"],
    "v5": ["v4_1_kanit", "v5_2_karar"],
}


def imza(surum: str) -> str:
    metin = MODEL + "".join(prompt_oku(p) for p in SURUM_PROMPTLARI[surum])
    return hashlib.sha256(metin.encode()).hexdigest()[:8]


def kayitlari_oku() -> list[dict]:
    if not HAM.exists():
        return []
    return [json.loads(s) for s in HAM.read_text(encoding="utf-8").splitlines() if s.strip()]


def olc(ciftler: list[tuple[dict, dict]]) -> dict:
    """ciftler: (veri satırı, model sonucu). Pozitif sınıf DOLANDIRICILIK'tır."""
    tp = fp = fn = tn = gecersiz = 0
    for satir, sonuc in ciftler:
        dolandirici, tahmin = satir["etiket"] == "DOLANDIRICILIK", sonuc["karar"]
        if tahmin == "GECERSIZ":
            gecersiz += 1
        elif tahmin == "DOLANDIRICILIK":
            tp, fp = tp + dolandirici, fp + (not dolandirici)
        else:
            fn, tn = fn + dolandirici, tn + (not dolandirici)
    toplam = len(ciftler)
    pozitif = sum(s["etiket"] == "DOLANDIRICILIK" for s, _ in ciftler)
    kesinlik = tp / (tp + fp) if tp + fp else 0.0
    duyarlilik = tp / pozitif if pozitif else 0.0
    toplam_kd = kesinlik + duyarlilik
    return {
        "n": toplam,
        "dogruluk": (tp + tn) / toplam if toplam else 0.0,
        "kesinlik": kesinlik,
        "duyarlilik": duyarlilik,
        "f1": 2 * kesinlik * duyarlilik / toplam_kd if toplam_kd else 0.0,
        "fp": fp,
        "fn": fn,
        "gecersiz": gecersiz,
    }


def nitelik_olc(ciftler: list[tuple[dict, dict]]) -> dict:
    """Karar doğru olsa bile açıklamanın kalitesini ölçer."""
    guvenli = [r for v, r in ciftler if v["etiket"] == "GUVENLI"]
    alintilar = [(v["mesaj"], a) for v, r in ciftler for a in r["supheli_ifadeler"]]
    return {
        "guvenli": len(guvenli),
        "gereksiz_taktik": sum(bool(r["taktikler"]) for r in guvenli),
        "alinti": len(alintilar),
        "birebir": sum(a in m for m, a in alintilar),
        "tutarli": sum((r["risk_puani"] >= 50) == (r["karar"] == "DOLANDIRICILIK") for _, r in ciftler),
        "n": len(ciftler),
    }


def rapor_yaz(veri: list[dict], kayitlar: list[dict]) -> str:
    satirlar = [f"# Test sonuçları\n\nModel: `{MODEL}`\n"]
    guncel = {(k["surum"], k["id"]): k for k in kayitlar if k["imza"] == imza(k["surum"])}
    for bolum, baslik in (("gelistirme", "Geliştirme kümesi"), ("test", "Test kümesi")):
        satirlar.append(f"\n## {baslik}\n")
        satirlar.append("| Sürüm | Mesaj | Doğruluk | Kesinlik | Duyarlılık | F1 | Yanlış alarm | Kaçırılan | Geçersiz | Ort. süre |")
        satirlar.append("|---|---|---|---|---|---|---|---|---|---|")
        hatalar = []
        for s in SURUMLER:
            ciftler = [(v, guncel[s, v["id"]]) for v in veri if v["bolum"] == bolum and (s, v["id"]) in guncel]
            if not ciftler:
                continue
            o = olc([(v, k["sonuc"]) for v, k in ciftler])
            sure = sum(k["sure"] for _, k in ciftler) / len(ciftler)
            satirlar.append(
                f"| {s} | {o['n']} | %{o['dogruluk']*100:.1f} | %{o['kesinlik']*100:.1f} | %{o['duyarlilik']*100:.1f} "
                f"| {o['f1']:.2f} | {o['fp']} | {o['fn']} | {o['gecersiz']} | {sure:.1f} sn |"
            )
            hatalar += [
                f"- **{s} / {v['id']}** ({v['kategori']}): beklenen {v['etiket']}, model {k['sonuc']['karar']}. "
                f"{k['sonuc'].get('gerekce', '')}"
                for v, k in ciftler if k["sonuc"]["karar"] != v["etiket"]
            ]
        satirlar.append("\n### Açıklama kalitesi\n")
        satirlar.append("| Sürüm | Taktik etiketi verilen güvenli mesaj | Birebir alıntı | Puan-karar tutarlılığı |")
        satirlar.append("|---|---|---|---|")
        for s in SURUMLER:
            ciftler = [
                (v, guncel[s, v["id"]]["sonuc"]) for v in veri if v["bolum"] == bolum and (s, v["id"]) in guncel
            ]
            if s == "v1" or not ciftler:  # v1 yalnızca tek kelime üretir.
                continue
            q = nitelik_olc(ciftler)
            satirlar.append(
                f"| {s} | {q['gereksiz_taktik']}/{q['guvenli']} | {q['birebir']}/{q['alinti']} | {q['tutarli']}/{q['n']} |"
            )
        satirlar.append("\n### Hatalar\n")
        satirlar += hatalar or ["Hata yok."]
    metin = "\n".join(satirlar) + "\n"
    OZET.write_text(metin, encoding="utf-8")
    return metin


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("surumler", nargs="*", default=[])
    p.add_argument("--sadece-rapor", action="store_true")
    a = p.parse_args()
    secilen = a.surumler or list(SURUMLER)
    if hatali := [s for s in secilen if s not in SURUMLER]:
        p.error(f"Bilinmeyen sürüm: {hatali}. Seçenekler: {list(SURUMLER)}")

    veri = json.loads((KLASOR / "veri.json").read_text(encoding="utf-8"))
    kayitlar = kayitlari_oku()
    HAM.parent.mkdir(exist_ok=True)
    if not a.sadece_rapor:
        bitti = {(k["surum"], k["imza"], k["id"]) for k in kayitlar}
        isler = [(s, v) for s in secilen for v in veri if (s, imza(s), v["id"]) not in bitti]
        try:
            istemci = Istemci(dakikada_istek=int(os.getenv("DAKIKADA_ISTEK", "10")))
            for i, (s, v) in enumerate(isler, 1):
                bas = time.monotonic()
                sonuc = SURUMLER[s](istemci, v["mesaj"])
                kayit = {
                    "surum": s, "imza": imza(s), "id": v["id"], "model": MODEL,
                    "zaman": datetime.now().isoformat(timespec="seconds"),
                    "sure": round(time.monotonic() - bas, 2), "sonuc": sonuc,
                }
                with HAM.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(kayit, ensure_ascii=False) + "\n")
                kayitlar.append(kayit)
                isaret = "OK  " if sonuc["karar"] == v["etiket"] else "HATA"
                print(f"[{i}/{len(isler)}] {s} {v['id']} {isaret} {sonuc['karar']}", flush=True)
        except ApiHatasi as e:
            print(f"\nDurdu: {e}\nAynı komutu tekrar çalıştırınca kaldığı yerden devam eder.")
        except KeyboardInterrupt:
            print("\nDurduruldu. Aynı komut kaldığı yerden devam eder.")
    print("\n" + rapor_yaz(veri, kayitlar))


if __name__ == "__main__":
    main()
