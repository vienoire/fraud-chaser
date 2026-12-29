"""Beş prompt sürümü. Her sürüm bir öncekine teknik ekler.

v1: Zero-shot
v2: Role Prompting + Structured Output
v3: v2 + Few-shot
v4: v3 + Prompt Chaining + Tool Calling
v5: v4'ün test sonuçlarına göre iyileştirilmiş karar promptu (uygulamanın kullandığı sürüm)
"""
from pathlib import Path

from google.genai import types
from pydantic import ValidationError

from .istemci import ApiHatasi
from .link_araci import link_analiz_et
from .sema import Aciklama, Analiz

PROMPTLAR = Path(__file__).resolve().parent.parent / "prompts"
AZAMI_ARAC_TURU = 3

LINK_ARACI = types.Tool(
    function_declarations=[
        types.FunctionDeclaration(
            name="link_analiz_et",
            description="Bir linkin alan adını inceler: resmi mi, bir kurumu taklit ediyor mu, "
            "kısaltılmış mı. Linki açmaz.",
            parameters_json_schema={
                "type": "object",
                "properties": {"url": {"type": "string", "description": "Mesajda geçen link"}},
                "required": ["url"],
            },
        )
    ]
)


def prompt_oku(ad: str) -> str:
    return (PROMPTLAR / f"{ad}.md").read_text(encoding="utf-8")


def etiketle(etiket: str, metin: str) -> str:
    """Kullanıcı metnini etiket içine alır; metin etiketi kapatıp dışarı çıkamaz."""
    guvenli = metin.replace("<", "‹").replace(">", "›")
    return f"<{etiket}>{guvenli}</{etiket}>"


def _yapili_uret(istemci, sistem: str, icerik: str, sema):
    config = types.GenerateContentConfig(
        system_instruction=sistem,
        response_mime_type="application/json",
        response_schema=sema,
    )
    for _ in range(2):
        yanit = istemci.uret(icerik, config)
        try:
            return sema.model_validate_json(yanit.text or "")
        except ValidationError:
            continue
    raise ApiHatasi("Model geçerli bir JSON üretemedi.")


def v1(istemci, mesaj: str) -> dict:
    yanit = istemci.uret(prompt_oku("v1_zero_shot").replace("{mesaj}", mesaj))
    ham = (yanit.text or "").strip()
    karar = ham.strip(" .*\n").upper().replace("Ü", "U").replace("İ", "I")
    return {"karar": karar if karar in ("DOLANDIRICILIK", "GUVENLI") else "GECERSIZ", "ham": ham}


def v2(istemci, mesaj: str) -> dict:
    return _yapili_uret(
        istemci, prompt_oku("v2_rol_yapi"), etiketle("mesaj", mesaj), Analiz
    ).model_dump(mode="json")


def v3(istemci, mesaj: str) -> dict:
    return _yapili_uret(
        istemci, prompt_oku("v3_few_shot"), etiketle("mesaj", mesaj), Analiz
    ).model_dump(mode="json")


def kanit_topla(istemci, mesaj: str) -> tuple[str, list[dict]]:
    """Zincirin 1. adımı. Model gerekli görürse link aracını çağırır."""
    contents = [types.Content(role="user", parts=[types.Part(text=etiketle("mesaj", mesaj))])]
    sistem = prompt_oku("v4_1_kanit")
    arac_sonuclari = []
    for tur in range(AZAMI_ARAC_TURU + 1):
        mod = "NONE" if tur == AZAMI_ARAC_TURU else "AUTO"
        yanit = istemci.uret(
            contents,
            types.GenerateContentConfig(
                system_instruction=sistem,
                tools=[LINK_ARACI],
                tool_config=types.ToolConfig(
                    function_calling_config=types.FunctionCallingConfig(mode=mod)
                ),
                automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
            ),
        )
        cagrilar = yanit.function_calls or []
        if not cagrilar:
            return (yanit.text or "").strip(), arac_sonuclari

        # Model aracı kendisi çalıştırmaz: adı ve argümanı söyler, fonksiyonu biz çalıştırırız.
        contents.append(yanit.candidates[0].content)
        parcalar = []
        for c in cagrilar:
            if c.name == "link_analiz_et":
                sonuc = link_analiz_et(str((c.args or {}).get("url", "")))
                arac_sonuclari.append(sonuc)
            else:
                sonuc = {"hata": "Bilinmeyen araç"}
            parcalar.append(
                types.Part(
                    function_response=types.FunctionResponse(id=c.id, name=c.name, response=sonuc)
                )
            )
        contents.append(types.Content(role="user", parts=parcalar))
    return "", arac_sonuclari


def karar_ver(istemci, mesaj: str, kanitlar: str, prompt: str = "v5_2_karar") -> dict:
    """Zincirin 2. adımı."""
    icerik = etiketle("mesaj", mesaj) + "\n" + etiketle("kanitlar", kanitlar or "Kanıt toplanamadı")
    return _yapili_uret(istemci, prompt_oku(prompt), icerik, Analiz).model_dump(mode="json")


def acikla(istemci, analiz: dict) -> dict:
    """Zincirin 3. adımı. Kararı değiştirmez, sade dile çevirir."""
    icerik = Analiz.model_validate(analiz).model_dump_json()
    return _yapili_uret(istemci, prompt_oku("v4_3_aciklama"), icerik, Aciklama).model_dump()


def _zincir(istemci, mesaj: str, karar_promptu: str) -> dict:
    kanitlar, linkler = kanit_topla(istemci, mesaj)
    analiz = karar_ver(istemci, mesaj, kanitlar, karar_promptu)
    return {**analiz, "kanitlar": kanitlar, "linkler": linkler}


def v4(istemci, mesaj: str) -> dict:
    return _zincir(istemci, mesaj, "v4_2_karar")


def v5(istemci, mesaj: str) -> dict:
    return _zincir(istemci, mesaj, "v5_2_karar")


SURUMLER = {"v1": v1, "v2": v2, "v3": v3, "v4": v4, "v5": v5}
