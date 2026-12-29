"""Arayüzün görünümü: yazı tipleri, renkler ve çizim. Analiz mantığı içermez."""
import base64

_LATIN = "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122"
_LATIN_EXT = "U+0100-0130,U+0132-0151,U+0154-02BA,U+02BD-02C5,U+1E00-1E9F,U+20A0-20AB,U+20AD-20C0"


def _font(ad: str, dosya: str, kalinlik: int) -> str:
    return "".join(
        f"@font-face{{font-family:'{ad}';font-weight:{kalinlik};font-display:swap;"
        f"src:url('app/static/{dosya}-{alt}.woff2') format('woff2');unicode-range:{aralik};}}"
        for alt, aralik in (("latin", _LATIN), ("latin-ext", _LATIN_EXT))
    )


_FONTLAR = (
    _font("Baslik", "baslik", 800)
    + _font("Daktilo", "daktilo", 400)
    + _font("Metin", "metin", 400)
    + _font("Metin", "metin-kalin", 600)
)

_CSS = """
:root {--gece:#131A2E; --panel:#1D2742; --cizgi:#3A476B; --serit:#FFD21F; --kagit:#F4F6FA;
  --murekkep:#1A2136; --soluk:#A9B4D0; --kirmizi:#D7263D; --yesil:#12805C;}
.stApp, .stApp p, .stApp li, .stApp label, .stApp button {font-family:'Metin',sans-serif;}
.stApp p, .stApp li {font-size:1.08rem; line-height:1.55;}
[data-testid="stHeader"] {background:transparent;}
.block-container {max-width:900px; padding-top:4.5rem; padding-bottom:4rem;}

.serit {position:absolute; left:50%; top:calc(-3.6rem - 28px); width:100vw; transform:translateX(-50%); overflow:hidden;
  white-space:nowrap; background:var(--serit); color:var(--gece); font:800 1.05rem/2.3rem 'Baslik',sans-serif;
  letter-spacing:.08em; border-block:5px solid; border-image:repeating-linear-gradient(135deg,#131A2E 0 14px,#FFD21F 14px 28px) 5;}
.kapak {margin:28px 0 20px; display:grid; grid-template-columns:1.25fr 1fr; gap:24px; align-items:center; position:relative;}
.kapak .ad {font:800 clamp(3.2rem,9vw,5.6rem)/.88 'Baslik',sans-serif; margin:0; color:#fff; letter-spacing:-.01em;}
.kapak .ad b {color:var(--serit); display:block; font-weight:800;}
.stApp .kapak p {margin:22px 0 0; color:var(--soluk); font-size:1.2rem; max-width:32ch;}
.kapak img {width:100%; max-width:340px; justify-self:center;}

h3 {font-family:'Baslik',sans-serif !important; font-weight:800 !important; font-size:2rem !important; letter-spacing:.01em;}
.stButton button {border-radius:4px; border:1px solid var(--cizgi); background:var(--panel); min-height:46px;}
.stButton button:hover {border-color:var(--serit); color:var(--serit);}
.stButton button:focus-visible {outline:3px solid var(--serit); outline-offset:3px;}
.stButton button[kind="primary"], .stButton button[kind="primary"]:hover {background:var(--serit); color:var(--gece); border:0; padding:0 34px; min-height:56px;}
.stButton button[kind="primary"] p {font:800 1.5rem/1 'Baslik',sans-serif; letter-spacing:.03em;}
.stButton button[kind="primary"]:hover {filter:brightness(1.08);}
.stTextArea [data-baseweb="textarea"], .stTextArea [data-baseweb="base-input"] {background:var(--kagit); border-radius:4px;}
.stTextArea textarea {font-family:'Daktilo',monospace; font-size:1.1rem; line-height:1.6; color:var(--murekkep) !important;
  -webkit-text-fill-color:var(--murekkep); caret-color:var(--murekkep); background:var(--kagit); padding:18px 20px;}
.stTextArea textarea::placeholder {color:#5C6680; -webkit-text-fill-color:#5C6680;}
[data-testid="stCaptionContainer"] {opacity:1; color:var(--soluk);} [data-testid="stCaptionContainer"] p {color:var(--soluk); font-size:.95rem;}

.kanit {position:relative; background:var(--kagit); color:var(--murekkep); border-radius:4px; padding:30px 30px 34px; margin-top:18px;}
.kanit .metin {font:400 1.15rem/1.85 'Daktilo',monospace; white-space:pre-wrap; overflow-wrap:anywhere; margin-top:22px;}
.kanit mark {background:linear-gradient(transparent 8%, #FFE05C 8% 92%, transparent 92%); color:inherit; padding:2px 3px;
  text-decoration:underline 3px var(--kirmizi); text-underline-offset:5px;}
.damga {display:inline-block; font:800 clamp(1.9rem,6vw,3.1rem)/1 'Baslik',sans-serif; letter-spacing:.03em;
  border:5px solid; border-radius:8px; padding:10px 18px 12px; transform:rotate(-3deg); animation:vur .28s ease-out;}
.damga.tehlike {color:var(--kirmizi);} .damga.guvenli {color:var(--yesil);}
@keyframes vur {from {transform:rotate(-9deg) scale(1.6); opacity:0;}}
@media (prefers-reduced-motion:reduce) {.damga {animation:none;}}

.stApp p.ozet {font-size:1.35rem; line-height:1.45; margin:28px 0 22px; color:#fff;}
.olcek {display:flex; gap:4px; margin:8px 0 26px;}
.olcek i {flex:1; height:16px; background:var(--panel); border-radius:2px;}
.olcek-baslik {display:flex; justify-content:space-between; align-items:baseline; color:var(--soluk);}
.olcek-baslik b {font:800 2.2rem/1 'Baslik',sans-serif; color:#fff;}
.adimlar {list-style:none; margin:4px 0 22px; padding:0;}
.adimlar li {margin:0; padding:14px 0 14px 40px; border-top:1px solid var(--cizgi); position:relative; font-size:1.15rem;}
.adimlar li::before {content:""; position:absolute; left:4px; top:20px; width:14px; height:14px; border:3px solid var(--serit); border-radius:2px;}
.etiketler {display:flex; flex-wrap:wrap; gap:8px; margin:6px 0 18px;}
.etiketler span {background:var(--serit); color:var(--gece); font-weight:600; padding:5px 12px; border-radius:3px;}
.link {font-family:'Daktilo',monospace; color:var(--serit); overflow-wrap:anywhere;}
@media (max-width:640px) {.kapak {grid-template-columns:1fr;} .kapak img {max-width:220px;} .kanit {padding:22px 18px 26px;}}
"""

STIL = f"<style>{_FONTLAR}{_CSS}</style>"

# Oltaya takılmış mesaj: "oltalama" saldırısının özgün çizimi.
_CIZIM = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 340 330">
<circle cx="170" cy="185" r="138" fill="#1D2742"/>
<path d="M170 0V84" stroke="#A9B4D0" stroke-width="3"/>
<circle cx="170" cy="92" r="9" fill="none" stroke="#EEF1F8" stroke-width="6"/>
<g transform="rotate(-7 170 190)">
<path d="M64 132h212a14 14 0 0 1 14 14v92a14 14 0 0 1-14 14H128l-34 32v-32H64a14 14 0 0 1-14-14v-92a14 14 0 0 1 14-14z" fill="#F4F6FA"/>
<rect x="74" y="158" width="70" height="11" rx="3" fill="#1A2136"/>
<rect x="74" y="182" width="58" height="11" rx="3" fill="#B4BDD3"/>
<rect x="206" y="182" width="58" height="11" rx="3" fill="#B4BDD3"/>
<rect x="74" y="208" width="62" height="20" rx="3" fill="#FFD21F"/>
<rect x="74" y="231" width="62" height="4" fill="#D7263D"/>
</g>
<path d="M170 101V214a29 29 0 0 0 58 0v-14" fill="none" stroke="#131A2E" stroke-width="19" stroke-linecap="round"/>
<path d="M170 101V214a29 29 0 0 0 58 0v-14" fill="none" stroke="#D7263D" stroke-width="10" stroke-linecap="round"/>
<path d="M228 180l-17 25 17-7 13 9z" fill="#D7263D" stroke="#131A2E" stroke-width="4" stroke-linejoin="round"/>
</svg>"""

KAPAK = f"""<div class="kapak">
<div class="serit" aria-hidden="true">{"TIKLAMADAN ÖNCE SOR &nbsp;///&nbsp; KODUNU PAYLAŞMA &nbsp;///&nbsp; ACELE ETTİRENE DİKKAT &nbsp;///&nbsp; " * 5}</div>
<div><div class="ad" role="heading" aria-level="1">Dolandırıcılık<b>Dedektifi</b></div>
<p>Şüpheli mesajı masaya bırak. Kanıtları toplayalım, ne yapman gerektiğini söyleyelim.</p></div>
<img alt="Oltaya takılmış bir mesaj balonu" src="data:image/svg+xml;base64,{base64.b64encode(_CIZIM.encode()).decode()}">
</div>"""


def olcek(puan: int) -> str:
    """Risk puanını 20 parçalı ölçek olarak çizer."""
    renk = "#F0455A" if puan >= 50 else "#2FC48D"
    dolu = round(puan / 5)
    parcalar = "".join(f'<i style="background:{renk}"></i>' if i < dolu else "<i></i>" for i in range(20))
    return (
        f'<div class="olcek-baslik"><span>Risk puanı</span><b>{puan} / 100</b></div>'
        f'<div class="olcek" role="img" aria-label="Risk puanı 100 üzerinden {puan}">{parcalar}</div>'
    )
