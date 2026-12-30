"""Solar position from the NOAA solar calculator equations (no refraction).

Azimuth is degrees clockwise from true north; elevation is geometric degrees
above the horizon. Accuracy is about 0.01 degrees for 1950-2050, far finer than
any sculpture measurement available here.
"""
from __future__ import annotations

from datetime import datetime, timezone
from math import acos, asin, cos, degrees, radians, sin, tan

# Campus point from Wikipedia (George Bush Center for Intelligence): 38 deg 57' 6.12" N,
# 77 deg 8' 48.12" W. The courtyard lies within a few hundred metres of it.
SITE_LAT = 38 + 57 / 60 + 6.12 / 3600
SITE_LON = -(77 + 8 / 60 + 48.12 / 3600)


def julian_day(when: datetime) -> float:
    when = when.astimezone(timezone.utc)
    y, m = when.year, when.month
    d = when.day + (when.hour + (when.minute + (when.second + when.microsecond / 1e6) / 60) / 60) / 24
    if m <= 2:
        y, m = y - 1, m + 12
    a = y // 100
    b = 2 - a + a // 4
    return int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + d + b - 1524.5


def sun_position(when: datetime, lat: float = SITE_LAT, lon: float = SITE_LON):
    """Return (azimuth_deg, elevation_deg) for an aware datetime."""
    jc = (julian_day(when) - 2451545.0) / 36525.0
    l0 = (280.46646 + jc * (36000.76983 + jc * 0.0003032)) % 360
    m = 357.52911 + jc * (35999.05029 - 0.0001537 * jc)
    e = 0.016708634 - jc * (0.000042037 + 0.0000001267 * jc)
    c = (sin(radians(m)) * (1.914602 - jc * (0.004817 + 0.000014 * jc))
         + sin(radians(2 * m)) * (0.019993 - 0.000101 * jc) + sin(radians(3 * m)) * 0.000289)
    app = l0 + c - 0.00569 - 0.00478 * sin(radians(125.04 - 1934.136 * jc))
    mean_obl = 23 + (26 + (21.448 - jc * (46.815 + jc * (0.00059 - jc * 0.001813))) / 60) / 60
    obl = mean_obl + 0.00256 * cos(radians(125.04 - 1934.136 * jc))
    decl = degrees(asin(sin(radians(obl)) * sin(radians(app))))
    vy = tan(radians(obl / 2)) ** 2
    eq_time = 4 * degrees(vy * sin(2 * radians(l0)) - 2 * e * sin(radians(m))
                          + 4 * e * vy * sin(radians(m)) * cos(2 * radians(l0))
                          - 0.5 * vy * vy * sin(4 * radians(l0)) - 1.25 * e * e * sin(2 * radians(m)))
    utc = when.astimezone(timezone.utc)
    minutes = utc.hour * 60 + utc.minute + utc.second / 60 + utc.microsecond / 6e7
    tst = (minutes + eq_time + 4 * lon) % 1440
    ha = tst / 4 - 180 if tst / 4 >= 0 else tst / 4 + 180
    cos_zen = sin(radians(lat)) * sin(radians(decl)) + cos(radians(lat)) * cos(radians(decl)) * cos(radians(ha))
    zen = degrees(acos(max(-1.0, min(1.0, cos_zen))))
    denom = cos(radians(lat)) * sin(radians(zen))
    if abs(denom) < 1e-12:
        az = 180.0
    else:
        x = max(-1.0, min(1.0, (sin(radians(lat)) * cos(radians(zen)) - sin(radians(decl))) / denom))
        az = (degrees(acos(x)) + 180) % 360 if ha > 0 else (540 - degrees(acos(x))) % 360
    return az, 90 - zen


def sun_vector(when: datetime, lat: float = SITE_LAT, lon: float = SITE_LON):
    """Unit vector toward the sun in (east, north, up)."""
    az, el = sun_position(when, lat, lon)
    return (cos(radians(el)) * sin(radians(az)), cos(radians(el)) * cos(radians(az)), sin(radians(el)))
