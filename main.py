from datetime import date, timedelta
from flask import Flask, redirect, render_template, request, url_for

from database import veri_kaydet, veri_yukle

app = Flask(__name__)


def bugun_tarih():
    return date.today().isoformat()


def dal_ekle(veri, tarih=None):
    hedef_tarih = tarih or bugun_tarih()
    kayitlar = veri["kayitlar"]

    if hedef_tarih not in kayitlar:
        kayitlar[hedef_tarih] = {
            "sinir": veri["ayarlar"]["sinir"],
            "adet": 1,
        }
    else:
        kayitlar[hedef_tarih]["adet"] += 1

    return veri


def geri_al(veri, tarih=None):
    hedef_tarih = tarih or bugun_tarih()
    kayitlar = veri["kayitlar"]

    if hedef_tarih in kayitlar and kayitlar[hedef_tarih]["adet"] > 0:
        kayitlar[hedef_tarih]["adet"] -= 1

    return veri


def ayarlari_guncelle(veri, yeni_sinir, yeni_maliyet):
    if yeni_sinir < 1:
        raise ValueError("Günlük sınır en az 1 olmalıdır.")
    if yeni_maliyet < 0:
        raise ValueError("Birim maliyet negatif olamaz.")

    veri["ayarlar"]["sinir"] = int(yeni_sinir)
    veri["ayarlar"]["maliyet"] = round(float(yeni_maliyet), 2)
    return veri


def ozetleri_hesapla(veri, bugun=None):
    bugun_str = bugun or bugun_tarih()
    kayitlar = veri["kayitlar"]
    birim_maliyet = veri["ayarlar"]["maliyet"]
    guncel_sinir = veri["ayarlar"]["sinir"]

    if bugun_str in kayitlar:
        bugun_adet = kayitlar[bugun_str]["adet"]
        bugun_sinir = kayitlar[bugun_str]["sinir"]
    else:
        bugun_adet = 0
        bugun_sinir = guncel_sinir

    kalan = bugun_sinir - bugun_adet
    yuzde = min(int((bugun_adet / bugun_sinir) * 100), 100) if bugun_sinir > 0 else 0

    bugun_ozet = {
        "tarih": bugun_str,
        "adet": bugun_adet,
        "sinir": bugun_sinir,
        "kalan": kalan,
        "yuzde": yuzde,
        "asildi": bugun_adet > bugun_sinir,
    }

    gunluk_liste = []
    toplam_adet = 0

    for tarih_str in sorted(kayitlar.keys(), reverse=True):
        kayit = kayitlar[tarih_str]
        adet = kayit["adet"]
        sinir = kayit["sinir"]
        toplam_adet += adet
        gunluk_liste.append({
            "tarih": tarih_str,
            "adet": adet,
            "sinir": sinir,
            "tutar": round(adet * birim_maliyet, 2),
            "asildi": adet > sinir,
        })

    haftalik_sozluk = {}
    for tarih_str, kayit in kayitlar.items():
        tarih_obj = date.fromisoformat(tarih_str)
        iso_yil, iso_hafta, _ = tarih_obj.isocalendar()
        anahtar = (iso_yil, iso_hafta)

        if anahtar not in haftalik_sozluk:
            pazartesi = date.fromisocalendar(iso_yil, iso_hafta, 1)
            pazar = pazartesi + timedelta(days=6)
            haftalik_sozluk[anahtar] = {
                "anahtar": anahtar,
                "etiket": f"{pazartesi.isoformat()} / {pazar.isoformat()}",
                "hafta_no": f"{iso_yil}-H{iso_hafta:02d}",
                "adet": 0,
                "gun_sayisi": 0,
            }

        haftalik_sozluk[anahtar]["adet"] += kayit["adet"]
        haftalik_sozluk[anahtar]["gun_sayisi"] += 1

    haftalik_liste = []
    for anahtar in sorted(haftalik_sozluk.keys(), reverse=True):
        grup = haftalik_sozluk[anahtar]
        grup["tutar"] = round(grup["adet"] * birim_maliyet, 2)
        haftalik_liste.append(grup)

    aylik_sozluk = {}
    for tarih_str, kayit in kayitlar.items():
        ay_anahtari = tarih_str[:7]
        if ay_anahtari not in aylik_sozluk:
            aylik_sozluk[ay_anahtari] = {
                "ay": ay_anahtari,
                "adet": 0,
                "gun_sayisi": 0,
            }
        aylik_sozluk[ay_anahtari]["adet"] += kayit["adet"]
        aylik_sozluk[ay_anahtari]["gun_sayisi"] += 1

    aylik_liste = []
    for ay_anahtari in sorted(aylik_sozluk.keys(), reverse=True):
        grup = aylik_sozluk[ay_anahtari]
        grup["tutar"] = round(grup["adet"] * birim_maliyet, 2)
        aylik_liste.append(grup)

    genel_ozet = {
        "toplam_adet": toplam_adet,
        "toplam_tutar": round(toplam_adet * birim_maliyet, 2),
        "kayitli_gun": len(kayitlar),
        "gunluk_ortalama": round(toplam_adet / len(kayitlar), 1) if kayitlar else 0,
    }

    return {
        "bugun": bugun_ozet,
        "genel": genel_ozet,
        "ayarlar": veri["ayarlar"],
        "gunluk": gunluk_liste,
        "haftalik": haftalik_liste,
        "aylik": aylik_liste,
    }


@app.route("/", methods=["GET"])
def ana_sayfa():
    veri = veri_yukle()
    ozet = ozetleri_hesapla(veri)
    return render_template("index.html", ozet=ozet)


@app.route("/ekle", methods=["POST"])
def rota_ekle():
    veri = veri_yukle()
    dal_ekle(veri)
    veri_kaydet(veri)
    return redirect(url_for("ana_sayfa"))


@app.route("/geri-al", methods=["POST"])
def rota_geri_al():
    veri = veri_yukle()
    geri_al(veri)
    veri_kaydet(veri)
    return redirect(url_for("ana_sayfa"))


@app.route("/ayarlar", methods=["POST"])
def rota_ayarlar():
    veri = veri_yukle()
    try:
        yeni_sinir = int(request.form.get("sinir", veri["ayarlar"]["sinir"]))
        yeni_maliyet = float(request.form.get("maliyet", veri["ayarlar"]["maliyet"]))
        ayarlari_guncelle(veri, yeni_sinir, yeni_maliyet)
        veri_kaydet(veri)
    except ValueError:
        pass
    return redirect(url_for("ana_sayfa"))


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
