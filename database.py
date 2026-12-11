import json
import os

DOSYA_ADI = "database.json"

VARSAYILAN_VERI = {
    "ayarlar": {
        "sinir": 6,
        "maliyet": 6.5,
    },
    "kayitlar": {},
}


def _varsayilan_kopya():
    return {
        "ayarlar": dict(VARSAYILAN_VERI["ayarlar"]),
        "kayitlar": {},
    }


def veri_yukle(dosya_yolu=DOSYA_ADI):
    if not os.path.exists(dosya_yolu):
        veri = _varsayilan_kopya()
        veri_kaydet(veri, dosya_yolu)
        return veri

    try:
        with open(dosya_yolu, "r", encoding="utf-8") as dosya:
            veri = json.load(dosya)
    except (json.JSONDecodeError, OSError):
        veri = _varsayilan_kopya()
        veri_kaydet(veri, dosya_yolu)
        return veri

    if "ayarlar" not in veri or "kayitlar" not in veri:
        veri = _varsayilan_kopya()
        veri_kaydet(veri, dosya_yolu)

    return veri


def veri_kaydet(veri, dosya_yolu=DOSYA_ADI):
    with open(dosya_yolu, "w", encoding="utf-8") as dosya:
        json.dump(veri, dosya, indent=2, ensure_ascii=False)
