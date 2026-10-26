"""Geometria del sitio: rumbos a los hitos y posicion solar (NOAA).

Sin dependencias externas.
"""
import math
from datetime import datetime, timedelta, timezone

LAT = -27.35351
LON = -55.8940528
TZ = -3

HITOS = {
    "Anfiteatro (escenario Alcibiades)": (-27.35315, -55.89359),
    "Parque Republica del Paraguay": (-27.35535, -55.89275),
    "Encarnacion centro": (-27.33200, -55.86800),
    "Centro Posadas": (-27.36700, -55.89600),
    "Costanera (rotonda Roca)": (-27.34920, -55.89870),
}
COMPASS = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
           "S", "SSO", "SO", "OSO", "O", "ONO", "NO", "NNO"]


def hav_bearing(a, b):
    R = 6371000.0
    la1, lo1 = math.radians(a[0]), math.radians(a[1])
    la2, lo2 = math.radians(b[0]), math.radians(b[1])
    dla, dlo = la2 - la1, lo2 - lo1
    h = math.sin(dla / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin(dlo / 2) ** 2
    d = 2 * R * math.asin(math.sqrt(h))
    y = math.sin(dlo) * math.cos(la2)
    x = math.cos(la1) * math.sin(la2) - math.sin(la1) * math.cos(la2) * math.cos(dlo)
    return d, (math.degrees(math.atan2(y, x)) + 360) % 360


def compass(b):
    return COMPASS[int((b % 360) / 22.5 + 0.5) % 16]


def _jd(dt_utc):
    y, m = dt_utc.year, dt_utc.month
    d = dt_utc.day + (dt_utc.hour + dt_utc.minute / 60 + dt_utc.second / 3600) / 24.0
    if m <= 2:
        y -= 1
        m += 12
    A = y // 100
    B = 2 - A + A // 4
    return int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + d + B - 1524.5


def solar(dt_local):
    """(altura, azimut) del sol en grados. dt_local: datetime naive hora local."""
    utc = dt_local.replace(tzinfo=timezone(timedelta(hours=TZ))).astimezone(timezone.utc)
    jd = _jd(utc)
    T = (jd - 2451545.0) / 36525.0

    L0 = (280.46646 + T * (36000.76983 + T * 0.0003032)) % 360
    M = 357.52911 + T * (35999.05029 - 0.0001537 * T)
    e = 0.016708634 - T * (0.000042037 + 0.0000001267 * T)
    Mr = math.radians(M)
    C = (math.sin(Mr) * (1.914602 - T * (0.004817 + 0.000014 * T))
         + math.sin(2 * Mr) * (0.019993 - 0.000101 * T)
         + math.sin(3 * Mr) * 0.000289)
    true_long = L0 + C
    omega = 125.04 - 1934.136 * T
    app_long = math.radians(true_long - 0.00569 - 0.00478 * math.sin(math.radians(omega)))
    eps0 = 23 + (26 + (21.448 - T * (46.815 + T * (0.00059 - T * 0.001813))) / 60) / 60
    eps = math.radians(eps0 + 0.00256 * math.cos(math.radians(omega)))
    dec = math.asin(math.sin(eps) * math.sin(app_long))

    y = math.tan(eps / 2) ** 2
    L0r = math.radians(L0)
    eqtime = 4 * math.degrees(
        y * math.sin(2 * L0r) - 2 * e * math.sin(Mr)
        + 4 * e * y * math.sin(Mr) * math.cos(2 * L0r)
        - 0.5 * y * y * math.sin(4 * L0r) - 1.25 * e * e * math.sin(2 * Mr))

    minutes = utc.hour * 60 + utc.minute + utc.second / 60
    # ojo: 'minutes' ya esta en UTC, por eso NO se resta el huso horario
    tst = (minutes + eqtime + 4 * LON) % 1440
    ha = math.radians(tst / 4 - 180)

    lat = math.radians(LAT)
    alt = math.asin(math.sin(lat) * math.sin(dec) + math.cos(lat) * math.cos(dec) * math.cos(ha))
    az = math.atan2(math.sin(ha),
                    math.cos(ha) * math.sin(lat) - math.tan(dec) * math.cos(lat))
    return math.degrees(alt), (math.degrees(az) + 180) % 360


if __name__ == "__main__":
    print("=" * 76)
    print("SITIO  lat %.5f  lon %.5f   (Posadas, Misiones)   TZ UTC%+d" % (LAT, LON, TZ))
    print("=" * 76)

    print("\n--- Rumbos y distancias desde el edificio ---")
    for name, c in HITOS.items():
        d, b = hav_bearing((LAT, LON), c)
        print("  %-36s %6.0f m   rumbo %5.1f deg  %s" % (name, d, b, compass(b)))

    print("\n--- Sol: altura / azimut / rumbo ---")
    for label, (mm, dd) in [("21 jun (invierno)", (6, 21)), ("21 dic (verano)", (12, 21)),
                            ("20 oct (hoy)", (10, 20)), ("21 mar (equinoccio)", (3, 21))]:
        print("  %s" % label)
        prev = None
        for h in range(11, 22):
            alt, az = solar(datetime(2026, mm, dd, h, 0))
            mark = ""
            if prev is not None and prev > 0 >= alt:
                mark = "  <-- puesta de sol"
            if 0 < alt < 10:
                mark += "   [golden hour]"
            if mark:
                print("     %02d:00  alt %6.1f  az %5.1f  %-4s%s" % (h, alt, az, compass(az), mark))
            prev = alt

    b_enc = hav_bearing((LAT, LON), HITOS["Encarnacion centro"])[1]
    print("\n--- Orientacion ---")
    print("  Encarnacion esta a %.1f deg (%s)." % (b_enc, compass(b_enc)))
    print("  La fachada del balcon debe mirar a ese rumbo.")
