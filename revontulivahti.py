"""Revontulivahti: ilmoitus puhelimeen, kun R-luku, pimeys ja pilvisyys ovat kunnossa.
R-data: Ilmatieteen laitos (CC BY 4.0). Sää: Open-Meteo. Ilmoitus: ntfy.sh."""
import json, os, urllib.request
from datetime import datetime, timezone

ASEMA = "RAN"                 # Ranua
LAT, LON = 66.17, 29.15       # Ruka
R_RAJA = 200                  # Ranuan punainen raja
PILVIRAJA = 60                # hälytys vain, jos pilvisyys (%) on enintään tämä
TAUKO = "60m"                 # enintään yksi hälytys tunnissa

R_URL = "https://space.fmi.fi/MIRACLE/RWC/data/r_index_latest_en.json"
SAA_URL = (f"https://api.open-meteo.com/v1/forecast?latitude={LAT}&longitude={LON}"
           "&current=cloud_cover,is_day")


def hae(url):
    with urllib.request.urlopen(url, timeout=30) as vastaus:
        return vastaus.read().decode("utf-8")


def laheta(aihe, teksti):
    pyynto = urllib.request.Request(f"https://ntfy.sh/{aihe}", data=teksti.encode("utf-8"),
                                    headers={"Title": "Revontulet", "Priority": "high"})
    urllib.request.urlopen(pyynto, timeout=30)


def main():
    aihe = os.environ["NTFY_TOPIC"]
    if os.environ.get("TESTI") == "true":
        laheta(aihe, "Testi: revontulivahti toimii.")
        return print("Testiviesti lähetetty")

    asema = json.loads(hae(R_URL))["data"][ASEMA]
    r = float(asema["R-index"])
    ika = (datetime.now(timezone.utc) - datetime.fromisoformat(asema["Time"])).total_seconds() / 60
    if ika > 30:
        return print(f"R-data on vanhaa ({ika:.0f} min), ei hälytystä")
    if r < R_RAJA:
        return print(f"R={r:.0f}, alle rajan")

    saa = json.loads(hae(SAA_URL))["current"]
    if saa["is_day"]:
        return print(f"R={r:.0f}, mutta on valoisaa")
    if saa["cloud_cover"] > PILVIRAJA:
        return print(f"R={r:.0f}, mutta pilvisyys {saa['cloud_cover']} %")

    if hae(f"https://ntfy.sh/{aihe}/json?poll=1&since={TAUKO}").count('"event":"message"'):
        return print("Hälytetty jo äskettäin")

    laheta(aihe, f"R={r:.0f} (Ranua), pilvisyys {saa['cloud_cover']} %. Katso taivaalle!")
    print("Hälytys lähetetty")


if __name__ == "__main__":
    main()
