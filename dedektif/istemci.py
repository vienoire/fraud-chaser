"""Gemini API ile konuşan ince katman: hız sınırı ve yeniden deneme."""
import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


class ApiHatasi(Exception):
    """Kullanıcıya gösterilebilecek, anlaşılır hata."""


class Istemci:
    def __init__(self, dakikada_istek: int | None = None):
        anahtar = os.getenv("GEMINI_API_KEY", "").strip()
        if not anahtar or anahtar.startswith("buraya"):
            raise ApiHatasi("GEMINI_API_KEY bulunamadı. .env dosyasına anahtarını ekle.")
        self._client = genai.Client(api_key=anahtar)
        self._aralik = 60 / dakikada_istek if dakikada_istek else 0
        self._son = 0.0
        self.istek_sayisi = 0

    def uret(self, contents, config=None):
        for deneme in range(5):
            bekle = self._aralik - (time.monotonic() - self._son)
            if bekle > 0:
                time.sleep(bekle)
            self._son = time.monotonic()
            try:
                self.istek_sayisi += 1
                return self._client.models.generate_content(
                    model=MODEL, contents=contents, config=config
                )
            except errors.APIError as e:
                metin = str(e)
                if e.code == 429 and "PerDay" in metin:
                    raise ApiHatasi("Günlük ücretsiz kota doldu.") from e
                if e.code in (429, 500, 503) and deneme < 4:
                    time.sleep(5 * 2**deneme)
                    continue
                if e.code in (400, 401, 403) and "API key" in metin:
                    raise ApiHatasi("API anahtarı geçersiz. .env dosyasını kontrol et.") from e
                raise ApiHatasi(f"Gemini hatası ({e.code}): {metin[:200]}") from e
