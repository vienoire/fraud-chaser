"""Structured Output: modelin uymak zorunda olduğu çıktı şemaları."""
from enum import Enum

from pydantic import BaseModel, Field


class Karar(str, Enum):
    DOLANDIRICILIK = "DOLANDIRICILIK"
    GUVENLI = "GUVENLI"


class Taktik(str, Enum):
    KURUM_TAKLIDI = "KURUM_TAKLIDI"
    TANIDIK_TAKLIDI = "TANIDIK_TAKLIDI"
    ACILIYET = "ACILIYET"
    KORKUTMA = "KORKUTMA"
    ODUL_VAADI = "ODUL_VAADI"
    SAHTE_LINK = "SAHTE_LINK"
    BILGI_TALEBI = "BILGI_TALEBI"
    PARA_TALEBI = "PARA_TALEBI"
    GIZLILIK_ISTEGI = "GIZLILIK_ISTEGI"
    YAPAY_ZEKA_KANDIRMA = "YAPAY_ZEKA_KANDIRMA"


class Analiz(BaseModel):
    # Alan sırası bilinçli: model önce kanıtı, sonra gerekçeyi, en son kararı üretir.
    supheli_ifadeler: list[str] = Field(description="Mesajdan birebir alıntılar")
    taktikler: list[Taktik]
    gerekce: str = Field(description="En fazla iki cümle")
    risk_puani: int = Field(ge=0, le=100)
    karar: Karar


class Aciklama(BaseModel):
    ozet: str
    yapilacaklar: list[str]
