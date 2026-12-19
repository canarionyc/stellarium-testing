"""Generate mobile-optimized vector SVG sky snapshots for Mithras .ssc scenes.

Connects to a running Stellarium RemoteControl server on localhost:8090 to fetch
exact J2000 star coordinates, epoch-of-date precession, ecliptic obliquity, and
planetary/lunar positions for all 13 scenes across the three Mithras .ssc scripts.

Outputs pure SVG files only (no PNG copies) into:
    C:\\dev\\stellarium-testing\\Mithras\\Snapshots\\
"""

from __future__ import annotations

import http.client
import json
import math
import os
import sys
import time
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from adjustText import adjust_text

# Keep text editable and crisp in SVG exports
plt.rcParams["svg.fonttype"] = "none"
plt.rcParams["font.family"] = "DejaVu Sans"

STELLARIUM_HOST = "localhost"
STELLARIUM_PORT = 8090
SKYCULTURE_JSON = Path(r"C:\Program Files\Stellarium\skycultures\modern\index.json")
OUTPUT_DIR = Path(r"C:\dev\stellarium-testing\Mithras\Snapshots")

# Low-proper-motion anchor stars spread widely across sky for SO(3) Procrustes fits
ANCHOR_HIPS = [24436, 27989, 102098, 63608]  # Rigel, Betelgeuse, Deneb, Vindemiatrix (or 65474 Spica)
PLANETS = ["Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn"]
GUIDE_STAR_HIPS = {
    21421: "Aldebaran",
    65474: "Spica",
    49669: "Regulus",
    80763: "Antares",
    37279: "Procyon",
    14576: "Algol",
    11767: "Polaris",
}

PLANET_STYLE = {
    "Sun": ("#FDE047", 115, "o", "Sun"),
    "Moon": ("#E2E8F0", 95, "o", "Moon"),
    "Mercury": ("#CBD5E1", 34, "o", "Mercury"),
    "Venus": ("#FEF08A", 50, "o", "Venus"),
    "Mars": ("#F87171", 42, "o", "Mars"),
    "Jupiter": ("#FDBA74", 62, "o", "Jupiter"),
    "Saturn": ("#E9D5FF", 46, "o", "Saturn"),
}

# Locations matching the .ssc files
LOC_TARSUS = {"name": "Tarsus (Cilicia)", "latitude": 36.9167, "longitude": 34.8956, "altitude": 20}
LOC_ROME = {"name": "Rome", "latitude": 41.8902, "longitude": 12.4922, "altitude": 20}
LOC_NEMRUD = {"name": "Nemrud Dagh", "latitude": 37.9806, "longitude": 38.7408, "altitude": 2134}

SCENES = [
    {
        "filename": "01_Tour_1A_Age_of_Taurus_3000BCE.svg",
        "script": "Mithras_Module1_Sky_Tour.ssc",
        "title": "Tour 1A: Age of Taurus (~3000 BCE)",
        "subtitle": "Vernal Equinox in Taurus; Perseus stands above the Bull.",
        "date_label": "3000 BCE, Apr 16 (00:00 UTC)",
        "location": LOC_TARSUS,
        "jday": 625778.5000,
        "mode": "eq",
        "center_ra_deg": 0.0,
        "center_dec_deg": 10.0,
        "fov_deg": 85.0,
        "highlight": ["Tau", "Per", "Ari"],
        "accent": "#FBBF24",
        "show_planets": False,
        "caption": "Ecliptic crosses the Celestial Equator inside Taurus. Phrygian-capped Perseus stands directly above the Bull (Ulansey model).",
    },
    {
        "filename": "02_Tour_1B_Tauroctony_Band_3000BCE.svg",
        "script": "Mithras_Module1_Sky_Tour.ssc",
        "title": "Tour 1B: Tauroctony Star Band (~3000 BCE)",
        "subtitle": "Equatorial constellations from Scorpius to Taurus.",
        "date_label": "3000 BCE, Apr 16 (00:00 UTC)",
        "location": LOC_TARSUS,
        "jday": 625778.5000,
        "mode": "eq",
        "center_ra_deg": 97.5,
        "center_dec_deg": -5.0,
        "fov_deg": 155.0,
        "highlight": ["Tau", "CMi", "Hya", "Crt", "Crv", "Vir", "Sco"],
        "accent": "#FBBF24",
        "show_planets": False,
        "caption": "Along the ~3000 BCE Equator (E to W): Scorpius, Spica (Vir), Corvus, Crater, Hydra, Canis Minor, and Taurus.",
    },
    {
        "filename": "03_Tour_2_Precession_Aries_150CE.svg",
        "script": "Mithras_Module1_Sky_Tour.ssc",
        "title": "Tour 2: Precession into Aries (150 CE)",
        "subtitle": "Vernal Equinox shifted out of Taurus into Aries.",
        "date_label": "150 CE, Mar 21 (12:00 UTC)",
        "location": LOC_ROME,
        "jday": 1775925.0000,
        "mode": "eq",
        "center_ra_deg": 0.0,
        "center_dec_deg": 5.0,
        "fov_deg": 85.0,
        "highlight": ["Ari", "Tau", "Psc", "Per"],
        "accent": "#FBBF24",
        "show_planets": True,
        "caption": "By Roman Mithraism (150 CE), precession has moved the Vernal Equinox backward from Taurus into Aries.",
    },
    {
        "filename": "04_Tour_3_Rome_Spring_Sky_May150CE.svg",
        "script": "Mithras_Module1_Sky_Tour.ssc",
        "title": "Tour 3: Roman Spring Evening (May 150 CE)",
        "subtitle": "Taurus sets W while Scorpius rises E (Insler/Beck).",
        "date_label": "150 CE, May 2 (19:15 UTC)",
        "location": LOC_ROME,
        "jday": 1775967.3021,
        "mode": "altaz",
        "center_alt_deg": 22.0,
        "center_az_deg": 180.0,
        "fov_deg": 145.0,
        "highlight": ["Tau", "Leo", "Hya", "Crt", "Crv", "Vir", "Sco"],
        "accent": "#67E8F9",
        "show_planets": True,
        "caption": "Facing South at twilight: Taurus sinks west (right), Hydra/Crater/Corvus/Leo span South, Scorpius rises east (left).",
    },
    {
        "filename": "05_Tour_4_Nemrud_Dagh_Lion_Horoscope_62BCE.svg",
        "script": "Mithras_Module1_Sky_Tour.ssc",
        "title": "Tour 4: Nemrud Dagh Lion Horoscope (62 BCE)",
        "subtitle": "Moon, Jupiter, Mercury, and Mars near Regulus in Leo.",
        "date_label": "62 BCE, Jul 7 (17:30 UTC)",
        "location": LOC_NEMRUD,
        "jday": 1698965.2292,
        "mode": "altaz_target",
        "target_name": "HIP 49669",
        "fov_deg": 32.0,
        "highlight": ["Leo"],
        "accent": "#FBBF24",
        "show_planets": True,
        "caption": "Antiochus I royal relief conjunction: crescent Moon, Jupiter, Mercury, and Mars gathered beside Regulus in Leo.",
    },
    {
        "filename": "06_Beck_1_Porphyry_Cave_150CE.svg",
        "script": "Mithras_Beck_StarTalk_Harmony_Model.ssc",
        "title": "Beck 1: Porphyry's Cave Geometry (150 CE)",
        "subtitle": "Equinox seat flanked by Cancer and Capricorn gates.",
        "date_label": "150 CE, Mar 22 (12:00 UTC)",
        "location": LOC_ROME,
        "jday": 1775926.0000,
        "mode": "eq",
        "center_ra_deg": 45.0,
        "center_dec_deg": 12.0,
        "fov_deg": 135.0,
        "highlight": ["Ari", "Tau", "Cnc", "Cap", "Gem"],
        "accent": "#67E8F9",
        "show_planets": True,
        "caption": "De Antro 24: Sun at Vernal Equinox (Aries). North = Cancer (soul descent), South = Capricorn (soul ascent).",
    },
    {
        "filename": "07_Beck_2_Rome_Spring_Sky_May150CE.svg",
        "script": "Mithras_Beck_StarTalk_Harmony_Model.ssc",
        "title": "Beck 2: Living Roman Sky (May 2, 150 CE)",
        "subtitle": "No precession needed: Taurus sets as Scorpius rises.",
        "date_label": "150 CE, May 2 (19:15 UTC)",
        "location": LOC_ROME,
        "jday": 1775967.3021,
        "mode": "altaz",
        "center_alt_deg": 22.0,
        "center_az_deg": 180.0,
        "fov_deg": 148.0,
        "highlight": ["Tau", "Leo", "Hya", "Crt", "Crv", "Vir", "Sco"],
        "accent": "#67E8F9",
        "show_planets": True,
        "caption": "Insler/Beck seasonal sky over Rome: Taurus sinks into western twilight while Scorpius rises in the east.",
    },
    {
        "filename": "08_Beck_3_Houses_Exaltations_Aug150CE.svg",
        "script": "Mithras_Beck_StarTalk_Harmony_Model.ssc",
        "title": "Beck 3: Houses & Exaltations (Aug 150 CE)",
        "subtitle": "Sun in Leo (domicile) and Moon in Taurus (exaltation).",
        "date_label": "150 CE, Aug 4 (12:00 UTC)",
        "location": LOC_ROME,
        "jday": 1776061.0000,
        "mode": "eq",
        "center_ra_deg": 97.5,
        "center_dec_deg": 18.0,
        "fov_deg": 125.0,
        "highlight": ["Leo", "Tau", "Cnc", "Gem"],
        "accent": "#67E8F9",
        "show_planets": True,
        "caption": "Sun in Leo (solar domicile, fire/Cautes) while Moon stands in Taurus (lunar exaltation, bull/moisture).",
    },
    {
        "filename": "09_Beck_4_Harmony_Opposites_Nov150CE.svg",
        "script": "Mithras_Beck_StarTalk_Harmony_Model.ssc",
        "title": "Beck 4: Harmony of Opposites (Nov 150 CE)",
        "subtitle": "Sun in Scorpius, 180 deg opposite Taurus.",
        "date_label": "150 CE, Nov 5 (12:00 UTC)",
        "location": LOC_ROME,
        "jday": 1776154.0000,
        "mode": "eq",
        "center_ra_deg": 225.0,
        "center_dec_deg": -18.0,
        "fov_deg": 100.0,
        "highlight": ["Sco", "Lib", "Vir", "Oph"],
        "accent": "#67E8F9",
        "show_planets": True,
        "caption": "Opposite Taurus (Cautes, spring/ascent) stands Scorpius (Cautopates, autumn/descent toward winter solstice).",
    },
    {
        "filename": "10_Ulansey_1_Perseus_Taurus_2500BCE.svg",
        "script": "Mithras_Ulansey_Precession_Model.ssc",
        "title": "Ulansey 1: Perseus Over Bull (~2500 BCE)",
        "subtitle": "Vernal Equinox sits in Taurus beneath Perseus.",
        "date_label": "2500 BCE, Apr 12 (00:00 UTC)",
        "location": LOC_TARSUS,
        "jday": 808399.5000,
        "mode": "eq",
        "center_ra_deg": 0.0,
        "center_dec_deg": 15.0,
        "fov_deg": 82.0,
        "highlight": ["Per", "Tau", "Ari"],
        "accent": "#FBBF24",
        "show_planets": False,
        "caption": "Vernal Equinox sits in Taurus. Directly north stands Perseus (hero of Tarsus, wearing a Phrygian cap).",
    },
    {
        "filename": "11_Ulansey_2_Equatorial_Band_2500BCE.svg",
        "script": "Mithras_Ulansey_Precession_Model.ssc",
        "title": "Ulansey 2: Equator Star Map (~2500 BCE)",
        "subtitle": "Tauroctony animals aligned on the Celestial Equator.",
        "date_label": "2500 BCE, Apr 12 (00:00 UTC)",
        "location": LOC_TARSUS,
        "jday": 808399.5000,
        "mode": "eq",
        "center_ra_deg": 93.75,
        "center_dec_deg": -4.0,
        "fov_deg": 158.0,
        "highlight": ["Tau", "CMi", "Hya", "Crt", "Crv", "Vir", "Sco"],
        "accent": "#FBBF24",
        "show_planets": False,
        "caption": "Equator of date (~2500 BCE): Taurus -> Canis Minor -> Hydra -> Crater -> Corvus -> Spica -> Scorpius.",
    },
    {
        "filename": "12_Ulansey_3_Summer_Solstice_Leo_2500BCE.svg",
        "script": "Mithras_Ulansey_Precession_Model.ssc",
        "title": "Ulansey 3: Summer Solstice in Leo (~2500 BCE)",
        "subtitle": "Solstice fire (Leo) above Hydra and Crater (water).",
        "date_label": "2500 BCE, Apr 12 (00:00 UTC)",
        "location": LOC_TARSUS,
        "jday": 808399.5000,
        "mode": "eq",
        "center_ra_deg": 90.0,
        "center_dec_deg": 22.0,
        "fov_deg": 78.0,
        "highlight": ["Leo", "Hya", "Crt", "Cnc"],
        "accent": "#FBBF24",
        "show_planets": False,
        "caption": "During the Age of Taurus, the Summer Solstice stood in Leo (fire) above Hydra/Crater (water).",
    },
    {
        "filename": "13_Ulansey_4_Hipparchus_Precession_128BCE.svg",
        "script": "Mithras_Ulansey_Precession_Model.ssc",
        "title": "Ulansey 4: Hipparchus Era (128 BCE)",
        "subtitle": "Equinox shifts ~33 deg backward into Aries.",
        "date_label": "128 BCE, Mar 24 (12:00 UTC)",
        "location": LOC_TARSUS,
        "jday": 1674754.0000,
        "mode": "eq",
        "center_ra_deg": 0.0,
        "center_dec_deg": 10.0,
        "fov_deg": 85.0,
        "highlight": ["Ari", "Tau", "Per", "Psc"],
        "accent": "#FBBF24",
        "show_planets": True,
        "caption": "By Hipparchus (128 BCE), precession has moved the equinox out of Taurus into Aries ('slaying' the Age of Taurus).",
    },
]


class StellariumHTTP:
    """Lightweight persistent HTTP client for Stellarium RemoteControl."""

    def __init__(self, host: str, port: int) -> None:
        self.host = host
        self.port = port
        self.conn: Optional[http.client.HTTPConnection] = None

    def _connect(self) -> None:
        self.close()
        self.conn = http.client.HTTPConnection(self.host, self.port, timeout=10)

    def close(self) -> None:
        if self.conn is not None:
            try:
                self.conn.close()
            except Exception:
                pass
            self.conn = None

    def get_json(self, path: str, params: Optional[dict] = None) -> dict:
        if params:
            path = path + "?" + urllib.parse.urlencode(params)
        for attempt in range(2):
            try:
                if self.conn is None:
                    self._connect()
                assert self.conn is not None
                self.conn.request("GET", path)
                resp = self.conn.getresponse()
                body = resp.read().decode("utf-8")
                if resp.status != 200:
                    raise RuntimeError(f"GET {path} -> HTTP {resp.status}: {body[:200]}")
                return json.loads(body)
            except Exception:
                self._connect()
                if attempt == 1:
                    raise
        raise RuntimeError(f"Unreachable GET {path}")

    def post_form(self, path: str, body: dict) -> str:
        encoded = urllib.parse.urlencode(body)
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        for attempt in range(2):
            try:
                if self.conn is None:
                    self._connect()
                assert self.conn is not None
                self.conn.request("POST", path, body=encoded, headers=headers)
                resp = self.conn.getresponse()
                data = resp.read().decode("utf-8")
                if resp.status != 200:
                    raise RuntimeError(f"POST {path} -> HTTP {resp.status}: {data[:200]}")
                return data
            except Exception:
                self._connect()
                if attempt == 1:
                    raise
        raise RuntimeError(f"Unreachable POST {path}")


def radec_to_vec(ra_deg: float, dec_deg: float) -> np.ndarray:
    ra = math.radians(ra_deg)
    dec = math.radians(dec_deg)
    cd = math.cos(dec)
    return np.array([cd * math.cos(ra), cd * math.sin(ra), math.sin(dec)], dtype=float)


def altaz_to_vec(alt_deg: float, az_deg: float) -> np.ndarray:
    """Right-handed X=North, Y=West, Z=Up (Stellarium azimuth: 0=N, 90=E, 180=S, 270=W)."""
    alt = math.radians(alt_deg)
    az = math.radians(az_deg)
    ca = math.cos(alt)
    return np.array([ca * math.cos(az), -ca * math.sin(az), math.sin(alt)], dtype=float)


def fit_rotation(src_vecs: List[np.ndarray], dst_vecs: List[np.ndarray]) -> Tuple[np.ndarray, float]:
    """Orthogonal Procrustes SO(3) rotation R minimizing ||R @ s_i - d_i||."""
    a_mat = np.column_stack(src_vecs)  # 3 x N
    b_mat = np.column_stack(dst_vecs)  # 3 x N
    u_mat, _, vt_mat = np.linalg.svd(b_mat @ a_mat.T)
    rot = u_mat @ vt_mat
    if np.linalg.det(rot) < 0:
        u_mat[:, -1] *= -1
        rot = u_mat @ vt_mat
    max_err = 0.0
    for s_v, d_v in zip(src_vecs, dst_vecs):
        dot_val = float(np.clip(np.dot(rot @ s_v, d_v), -1.0, 1.0))
        err_deg = math.degrees(math.acos(dot_val))
        if err_deg > max_err:
            max_err = err_deg
    return rot, max_err


def bv_to_hex(bv: Optional[float]) -> str:
    """Map B-V color index to a clean star tint on a dark background."""
    if bv is None:
        return "#F8FAFC"
    if bv < 0.0:
        return "#BAE6FD"
    if bv < 0.4:
        return "#E0F2FE"
    if bv < 0.8:
        return "#FEF9C3"
    if bv < 1.2:
        return "#FED7AA"
    return "#FCA5A5"


def vmag_to_size(vmag: Optional[float], highlighted: bool) -> float:
    if vmag is None:
        vmag = 4.5
    base = max(1.8, (5.8 - vmag) * 4.4)
    if highlighted:
        return min(34.0, base * 1.35)
    return min(22.0, base * 0.82)


def load_constellations() -> List[dict]:
    with SKYCULTURE_JSON.open("r", encoding="utf-8") as fh:
        raw = json.load(fh)
    result = []
    for c in raw.get("constellations", []):
        cid = c.get("id", "")
        parts = cid.split()
        abbr = parts[-1] if parts else cid
        common = c.get("common_name", {})
        name = common.get("english") or common.get("native") or abbr
        # Use concise IAU-style name for cleaner mobile labels
        if name == "Northern Crown":
            name = "Corona Bor."
        result.append({
            "abbr": abbr,
            "name": name,
            "lines": c.get("lines", []),
        })
    return result


def build_basis_eq(ra_deg: float, dec_deg: float) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    center = radec_to_vec(ra_deg, dec_deg)
    ra_rad = math.radians(ra_deg)
    east = np.array([-math.sin(ra_rad), math.cos(ra_rad), 0.0], dtype=float)
    north = np.cross(center, east)
    north /= np.linalg.norm(north)
    # Looking outward: East is left (-east), North is up (+north)
    return center, -east, north


def build_basis_altaz(alt_deg: float, az_deg: float) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    center = altaz_to_vec(alt_deg, az_deg)
    zenith = np.array([0.0, 0.0, 1.0], dtype=float)
    # In right-handed (N, W, U): facing South (center=-N), center x U = +W (right hand)
    right = np.cross(center, zenith)
    rn = np.linalg.norm(right)
    if rn < 1e-6:
        right = np.array([0.0, 1.0, 0.0], dtype=float)
    else:
        right /= rn
    up = np.cross(right, center)
    up /= np.linalg.norm(up)
    return center, right, up


def project_vec(
    vec: np.ndarray, center: np.ndarray, right: np.ndarray, up: np.ndarray
) -> Tuple[float, float, float]:
    dot_c = float(np.dot(vec, center))
    denom = 1.0 + dot_c
    if denom <= 1e-4:
        return 1e9, 1e9, dot_c
    k = 2.0 / denom
    x = k * float(np.dot(vec, right))
    y = k * float(np.dot(vec, up))
    return x, y, dot_c


def render_scene(
    scene: dict,
    constellations: List[dict],
    stars_j2000: Dict[int, dict],
    rot_eq: np.ndarray,
    rot_altaz: Optional[np.ndarray],
    obliquity_deg: float,
    planets_info: Dict[str, dict],
    target_altaz: Optional[Tuple[float, float]],
    out_path: Path,
) -> None:
    is_altaz = scene["mode"].startswith("altaz")
    if is_altaz:
        assert rot_altaz is not None
        if scene["mode"] == "altaz_target":
            assert target_altaz is not None
            c_alt, c_az = target_altaz
        else:
            c_alt, c_az = scene["center_alt_deg"], scene["center_az_deg"]
        center, right, up = build_basis_altaz(c_alt, c_az)
        frame_note = f"Alt/Az (Alt {c_alt:.0f} deg, Az {c_az:.0f} deg)"
    else:
        center, right, up = build_basis_eq(scene["center_ra_deg"], scene["center_dec_deg"])
        ra_h = scene["center_ra_deg"] / 15.0
        frame_note = f"Eq of date (RA {ra_h:.1f}h, Dec {scene['center_dec_deg']:+.0f} deg)"

    half_x = 2.0 * math.tan(math.radians(scene["fov_deg"]) / 4.0)
    half_y = half_x * 1.06
    clip_lim = max(half_x, half_y) * 1.5

    def to_frame(vec_j2000: np.ndarray) -> np.ndarray:
        return (rot_altaz @ vec_j2000) if is_altaz else (rot_eq @ vec_j2000)

    def to_frame_ofdate(vec_ofdate: np.ndarray) -> np.ndarray:
        if is_altaz:
            assert rot_altaz is not None
            return (rot_altaz @ rot_eq.T) @ vec_ofdate
        return vec_ofdate

    # Pre-project all stars
    proj_stars: Dict[int, Tuple[float, float, float]] = {}
    for hip, sdata in stars_j2000.items():
        v_frame = to_frame(sdata["vec_j2000"])
        proj_stars[hip] = project_vec(v_frame, center, right, up)

    highlight_set = set(scene["highlight"])
    accent = scene["accent"]

    # Create mobile-first portrait figure (Samsung Galaxy S22 friendly)
    fig = plt.figure(figsize=(6.4, 8.8), facecolor="#050B16")
    # Header axis, Sky map axis, Footer legend/caption axis
    ax_hdr = fig.add_axes([0.04, 0.855, 0.92, 0.115], facecolor="#050B16")
    ax_hdr.axis("off")

    ax = fig.add_axes([0.045, 0.165, 0.91, 0.675], facecolor="#070E1F")
    ax.set_xlim(-half_x, half_x)
    ax.set_ylim(-half_y, half_y)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_edgecolor("#1E293B")
        spine.set_linewidth(1.2)

    ax_ftr = fig.add_axes([0.04, 0.025, 0.92, 0.12], facecolor="#0B1324")
    ax_ftr.set_xticks([])
    ax_ftr.set_yticks([])
    for spine in ax_ftr.spines.values():
        spine.set_edgecolor("#1E293B")
        spine.set_linewidth(0.9)

    # Header typography
    ax_hdr.text(0.0, 0.90, scene["script"].replace(".ssc", ""), color="#94A3B8", fontsize=8.0, va="top", fontweight="bold")
    ax_hdr.text(1.0, 0.90, f"FOV {scene['fov_deg']:.0f} deg", color="#94A3B8", fontsize=8.0, va="top", ha="right")
    ax_hdr.text(0.0, 0.62, scene["title"], color="#F8FAFC", fontsize=12.8, fontweight="bold", va="top")
    ax_hdr.text(0.0, 0.30, f"{scene['date_label']}  |  {scene['location']['name']}", color=accent, fontsize=8.8, va="top", fontweight="bold")
    ax_hdr.text(0.0, 0.06, frame_note, color="#94A3B8", fontsize=7.8, va="top")

    # Subtle radial sky vignette ring (no raster, pure vector circle)
    for r_frac, alpha in [(0.55, 0.08), (0.85, 0.06)]:
        circ = mpatches.Circle((0, 0), half_x * r_frac, fill=False, ec="#1E3A5F", lw=0.6, ls=":", alpha=alpha + 0.25, zorder=1)
        ax.add_patch(circ)

    # Draw horizon ground band for Alt/Az scenes
    if is_altaz:
        az_vals = np.linspace(0.0, 360.0, 361)
        hx, hy = [], []
        for az in az_vals:
            hv = altaz_to_vec(0.0, float(az))
            px, py, dc = project_vec(hv, center, right, up)
            if dc > -0.25 and abs(px) < clip_lim * 2.0 and abs(py) < clip_lim * 2.0:
                hx.append(px)
                hy.append(py)
            else:
                hx.append(np.nan)
                hy.append(np.nan)
        # Build ground polygon below horizon where visible
        valid_pairs = [(x, y) for x, y in zip(hx, hy) if not (math.isnan(x) or math.isnan(y))]
        if len(valid_pairs) >= 2:
            valid_pairs.sort(key=lambda pt: pt[0])
            xs = [pt[0] for pt in valid_pairs]
            ys = [pt[1] for pt in valid_pairs]
            poly_x = [xs[0]] + xs + [xs[-1]]
            poly_y = [-half_y * 1.2] + ys + [-half_y * 1.2]
            ax.fill(poly_x, poly_y, color="#0D1729", alpha=0.88, zorder=3)
            ax.plot(xs, ys, color="#34D399", lw=1.35, alpha=0.85, zorder=4)

        # Cardinal labels along horizon
        cardinals = [(0, "N"), (45, "NE"), (90, "E"), (135, "SE"), (180, "S"), (225, "SW"), (270, "W"), (315, "NW")]
        for az, cname in cardinals:
            px, py, dc = project_vec(altaz_to_vec(0.0, float(az)), center, right, up)
            if dc > 0.0 and -half_x * 0.94 <= px <= half_x * 0.94 and -half_y * 0.94 <= py <= half_y * 0.94:
                ax.text(
                    px, py - half_y * 0.045, cname, color="#34D399",
                    fontsize=8.8 if len(cname) == 1 else 7.2,
                    fontweight="bold", ha="center", va="top", zorder=9,
                )

    # Helper to draw great circles (Equator / Ecliptic of date) cleanly without wrap jumps
    def plot_great_circle(pts_ofdate: List[np.ndarray], color: str, lw: float, ls: str, alpha: float) -> None:
        seg_x: List[float] = []
        seg_y: List[float] = []
        prev: Optional[Tuple[float, float]] = None
        max_jump = half_x * 0.85
        for v_od in pts_ofdate:
            px, py, dc = project_vec(to_frame_ofdate(v_od), center, right, up)
            ok = (dc > -0.2) and (abs(px) < clip_lim) and (abs(py) < clip_lim)
            if ok and prev is not None:
                if math.hypot(px - prev[0], py - prev[1]) > max_jump:
                    ok = False
            if ok:
                seg_x.append(px)
                seg_y.append(py)
                prev = (px, py)
            else:
                if len(seg_x) >= 2:
                    ax.plot(seg_x, seg_y, color=color, lw=lw, ls=ls, alpha=alpha, zorder=5)
                seg_x, seg_y = [], []
                prev = None
        if len(seg_x) >= 2:
            ax.plot(seg_x, seg_y, color=color, lw=lw, ls=ls, alpha=alpha, zorder=5)

    # Celestial Equator of date
    eq_pts = [radec_to_vec(float(ra), 0.0) for ra in range(0, 362, 2)]
    plot_great_circle(eq_pts, "#38BDF8", 1.35, "--", 0.90)

    # Ecliptic of date (using Stellarium's obliquity of date)
    eps = math.radians(obliquity_deg)
    ecl_pts = []
    for lam_deg in range(0, 362, 2):
        lam = math.radians(float(lam_deg))
        x = math.cos(lam)
        y = math.sin(lam) * math.cos(eps)
        z = math.sin(lam) * math.sin(eps)
        ecl_pts.append(np.array([x, y, z], dtype=float))
    plot_great_circle(ecl_pts, "#F59E0B", 1.45, "-", 0.92)

    # Equinox and Solstice markers (of date)
    texts = []
    pt_xs: List[float] = []
    pt_ys: List[float] = []

    cardinal_ecl = [
        (0.0, "Vernal Eq", "#38BDF8"),
        (90.0, "Sum. Sol", "#F59E0B"),
        (180.0, "Autumn Eq", "#38BDF8"),
        (270.0, "Win. Sol", "#F59E0B"),
    ]
    for lam_deg, lbl, col in cardinal_ecl:
        lam = math.radians(lam_deg)
        v_od = np.array([math.cos(lam), math.sin(lam) * math.cos(eps), math.sin(lam) * math.sin(eps)], dtype=float)
        px, py, dc = project_vec(to_frame_ofdate(v_od), center, right, up)
        if dc > 0.0 and -half_x * 0.92 <= px <= half_x * 0.92 and -half_y * 0.92 <= py <= half_y * 0.92:
            ax.scatter([px], [py], s=68, marker="D", fc="#070E1F", ec=col, lw=1.6, zorder=10)
            pt_xs.append(px)
            pt_ys.append(py)
            t = ax.text(
                px, py, lbl, color=col, fontsize=7.6, fontweight="bold",
                ha="center", va="bottom",
                bbox=dict(boxstyle="round,pad=0.14", fc="#050B16", ec=col, lw=0.6, alpha=0.86),
                zorder=12,
            )
            texts.append(t)

    # Draw constellation stick figures (background first, highlighted on top)
    highlighted_hips = set()
    max_seg = half_x * 0.95
    for pass_hi in (False, True):
        for c in constellations:
            is_hi = c["abbr"] in highlight_set
            if is_hi != pass_hi:
                continue
            line_col = accent if is_hi else "#2C3E58"
            line_w = 1.55 if is_hi else 0.65
            line_a = 0.95 if is_hi else 0.60
            z_ord = 6 if is_hi else 2
            in_pts = []
            for chain in c["lines"]:
                prev_xy: Optional[Tuple[float, float]] = None
                for item in chain:
                    if not isinstance(item, int) or item not in proj_stars:
                        prev_xy = None
                        continue
                    px, py, dc = proj_stars[item]
                    if is_hi:
                        highlighted_hips.add(item)
                    if dc > -0.25 and abs(px) < clip_lim and abs(py) < clip_lim:
                        if prev_xy is not None and math.hypot(px - prev_xy[0], py - prev_xy[1]) < max_seg:
                            ax.plot([prev_xy[0], px], [prev_xy[1], py], color=line_col, lw=line_w, alpha=line_a, zorder=z_ord)
                        prev_xy = (px, py)
                        if -half_x * 0.90 <= px <= half_x * 0.90 and -half_y * 0.88 <= py <= half_y * 0.90:
                            in_pts.append((px, py))
                    else:
                        prev_xy = None
            # Label highlighted constellations at centroid of visible stars
            if is_hi and in_pts:
                cx = float(np.mean([p[0] for p in in_pts]))
                cy = float(np.mean([p[1] for p in in_pts]))
                t = ax.text(
                    cx, cy, c["name"].upper(), color=accent, fontsize=8.0, fontweight="bold",
                    ha="center", va="center",
                    bbox=dict(boxstyle="round,pad=0.14", fc="#050B16", ec="none", alpha=0.68),
                    zorder=11,
                )
                texts.append(t)

    # Draw stars (background and highlighted)
    bg_x, bg_y, bg_s, bg_c = [], [], [], []
    hi_x, hi_y, hi_s, hi_c = [], [], [], []
    for hip, sdata in stars_j2000.items():
        px, py, dc = proj_stars[hip]
        if dc <= 0.0 or abs(px) > half_x or abs(py) > half_y:
            continue
        is_hi = hip in highlighted_hips
        sz = vmag_to_size(sdata["vmag"], is_hi)
        col = bv_to_hex(sdata["bv"])
        if is_hi:
            hi_x.append(px)
            hi_y.append(py)
            hi_s.append(sz)
            hi_c.append(col)
        else:
            bg_x.append(px)
            bg_y.append(py)
            bg_s.append(sz)
            bg_c.append(col)

    if bg_x:
        ax.scatter(bg_x, bg_y, s=bg_s, c=bg_c, alpha=0.72, edgecolors="none", zorder=3)
    if hi_x:
        ax.scatter(hi_x, hi_y, s=hi_s, c=hi_c, alpha=0.98, edgecolors="#070E1F", linewidths=0.35, zorder=7)

    # Key Mithraic guide stars (labels only when in-frame)
    for hip, sname in GUIDE_STAR_HIPS.items():
        if hip not in proj_stars:
            continue
        px, py, dc = proj_stars[hip]
        if dc > 0.0 and -half_x * 0.90 <= px <= half_x * 0.90 and -half_y * 0.88 <= py <= half_y * 0.90:
            if hip in highlighted_hips or scene["fov_deg"] <= 110.0:
                ax.scatter([px], [py], s=42, fc="none", ec="#F8FAFC", lw=0.7, alpha=0.65, zorder=8)
                pt_xs.append(px)
                pt_ys.append(py)
                t = ax.text(px, py, sname, color="#E2E8F0", fontsize=7.0, ha="left", va="bottom", zorder=11)
                texts.append(t)

    # Draw planets / Sun / Moon when enabled and in-frame
    if scene["show_planets"]:
        for pname in PLANETS:
            pdata = planets_info.get(pname)
            if not pdata:
                continue
            if is_altaz:
                v_p = altaz_to_vec(pdata["altitude"], pdata["azimuth"])
            else:
                v_p = radec_to_vec(pdata["ra"], pdata["dec"])
            px, py, dc = project_vec(v_p, center, right, up)
            if dc > 0.0 and -half_x * 0.92 <= px <= half_x * 0.92 and -half_y * 0.90 <= py <= half_y * 0.90:
                col, sz, mk, lbl = PLANET_STYLE[pname]
                ax.scatter([px], [py], s=sz * 1.9, fc=col, ec="none", alpha=0.18, zorder=8)
                ax.scatter([px], [py], s=sz, marker=mk, fc=col, ec="#050B16", lw=0.8, zorder=9)
                pt_xs.append(px)
                pt_ys.append(py)
                t = ax.text(
                    px, py, lbl, color=col, fontsize=8.0, fontweight="bold",
                    ha="left", va="bottom",
                    bbox=dict(boxstyle="round,pad=0.12", fc="#050B16", ec=col, lw=0.55, alpha=0.82),
                    zorder=13,
                )
                texts.append(t)

    # Subtle North/South orientation hint in top corner
    if is_altaz:
        ax.text(0.02, 0.97, "ZENITH UP", transform=ax.transAxes, color="#64748B", fontsize=6.5, fontweight="bold", va="top")
        ax.text(0.98, 0.97, "E <-  -> W", transform=ax.transAxes, color="#64748B", fontsize=6.5, fontweight="bold", va="top", ha="right")
    else:
        ax.text(0.02, 0.97, "NORTH UP", transform=ax.transAxes, color="#64748B", fontsize=6.5, fontweight="bold", va="top")
        ax.text(0.98, 0.97, "E <-  -> W", transform=ax.transAxes, color="#64748B", fontsize=6.5, fontweight="bold", va="top", ha="right")

    # Apply physical label repulsion so mobile text stays collision-free
    if texts:
        try:
            adjust_text(
                texts,
                x=pt_xs if pt_xs else None,
                y=pt_ys if pt_ys else None,
                ax=ax,
                expand=(1.18, 1.25),
                force_text=(0.45, 0.70),
                force_points=(0.55, 0.80),
                lim=180,
                arrowprops=dict(arrowstyle="-", color="#64748B", lw=0.55, alpha=0.7),
            )
        except Exception as exc:
            print(f"[WARN] adjust_text fallback on {scene['filename']}: {exc}")

    # Footer legend + study takeaway caption
    legend_items = [
        ("#38BDF8", "--", "Equator of date"),
        ("#F59E0B", "-", "Ecliptic of date"),
        (accent, "-", "Key constellations"),
    ]
    if scene["show_planets"]:
        legend_items.append(("#FDE047", "o", "Sun/Moon/Planets"))
    if is_altaz:
        legend_items.append(("#34D399", "-", "Horizon"))

    x_cursor = 0.03
    for col, style, text_lbl in legend_items:
        if style == "o":
            ax_ftr.scatter([x_cursor + 0.012], [0.78], s=26, c=col, transform=ax_ftr.transAxes, clip_on=False)
        else:
            ax_ftr.plot([x_cursor, x_cursor + 0.032], [0.78, 0.78], color=col, ls=style, lw=1.6, transform=ax_ftr.transAxes)
        ax_ftr.text(x_cursor + 0.042, 0.78, text_lbl, color="#CBD5E1", fontsize=6.9, va="center", transform=ax_ftr.transAxes)
        x_cursor += 0.235 if len(legend_items) <= 4 else 0.193

    ax_ftr.plot([0.025, 0.975], [0.60, 0.60], color="#1E293B", lw=0.8, transform=ax_ftr.transAxes)
    ax_ftr.text(
        0.03, 0.48, scene["caption"], color="#E2E8F0", fontsize=7.9,
        va="top", ha="left", wrap=True, transform=ax_ftr.transAxes,
    )

    fig.savefig(out_path, format="svg", facecolor=fig.get_facecolor())
    plt.close(fig)


def validate_svg(path: Path) -> None:
    tree = ET.parse(path)
    root = tree.getroot()
    if "svg" not in root.tag.lower():
        raise ValueError(f"{path.name}: root tag is not svg ({root.tag})")
    if "viewBox" not in root.attrib:
        raise ValueError(f"{path.name}: missing viewBox attribute")


def main() -> int:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    client = StellariumHTTP(STELLARIUM_HOST, STELLARIUM_PORT)

    # Save current Stellarium state so we leave it exactly as we found it
    orig = client.get_json("/api/main/status")
    orig_loc = orig["location"]
    orig_time = orig["time"]
    print(f"[INFO] Connected to Stellarium at {STELLARIUM_HOST}:{STELLARIUM_PORT}")
    print(f"[INFO] Saved initial location: {orig_loc['name']} ({orig_loc['latitude']:.4f}, {orig_loc['longitude']:.4f})")

    constellations = load_constellations()
    unique_hips = sorted({
        h for c in constellations for chain in c["lines"] for h in chain if isinstance(h, int)
    })
    print(f"[INFO] Loaded {len(constellations)} constellations, querying {len(unique_hips)} HIP stars...")

    t0 = time.time()
    stars_j2000: Dict[int, dict] = {}
    for hip in unique_hips:
        info = client.get_json("/api/objects/info", {"name": f"HIP {hip}", "format": "json"})
        if not info.get("found"):
            continue
        stars_j2000[hip] = {
            "vec_j2000": radec_to_vec(float(info["raJ2000"]), float(info["decJ2000"])),
            "vmag": float(info["vmag"]) if "vmag" in info else 4.5,
            "bv": float(info["bV"]) if "bV" in info else None,
            "name": info.get("localized-name", ""),
        }
    print(f"[INFO] Cached {len(stars_j2000)} stars in {time.time() - t0:.2f}s")

    try:
        for scene in SCENES:
            loc = scene["location"]
            client.post_form("/api/location/setlocationfields", {
                "latitude": str(loc["latitude"]),
                "longitude": str(loc["longitude"]),
                "altitude": str(loc["altitude"]),
                "name": loc["name"],
                "planet": "Earth",
            })
            client.post_form("/api/main/time", {
                "time": str(scene["jday"]),
                "timerate": "0",
            })
            # Let Stellarium recompute ephemerides for the requested JD/location
            time.sleep(0.08)

            src_vecs: List[np.ndarray] = []
            dst_eq: List[np.ndarray] = []
            dst_altaz: List[np.ndarray] = []
            obliquity_deg = 23.44
            for ahip in ANCHOR_HIPS:
                ainfo = client.get_json("/api/objects/info", {"name": f"HIP {ahip}", "format": "json"})
                src_vecs.append(stars_j2000[ahip]["vec_j2000"])
                dst_eq.append(radec_to_vec(float(ainfo["ra"]), float(ainfo["dec"])))
                dst_altaz.append(altaz_to_vec(float(ainfo["altitude"]), float(ainfo["azimuth"])))
                obliquity_deg = float(ainfo.get("ecliptic-obliquity", obliquity_deg))

            rot_eq, err_eq = fit_rotation(src_vecs, dst_eq)
            rot_altaz, err_az = fit_rotation(src_vecs, dst_altaz)

            planets_info: Dict[str, dict] = {}
            if scene["show_planets"]:
                for pname in PLANETS:
                    pinfo = client.get_json("/api/objects/info", {"name": pname, "format": "json"})
                    if pinfo.get("found"):
                        planets_info[pname] = {
                            "ra": float(pinfo["ra"]),
                            "dec": float(pinfo["dec"]),
                            "altitude": float(pinfo["altitude"]),
                            "azimuth": float(pinfo["azimuth"]),
                            "vmag": float(pinfo.get("vmag", 1.0)),
                        }

            target_altaz: Optional[Tuple[float, float]] = None
            if scene["mode"] == "altaz_target":
                tinfo = client.get_json("/api/objects/info", {"name": scene["target_name"], "format": "json"})
                target_altaz = (float(tinfo["altitude"]), float(tinfo["azimuth"]))

            out_path = OUTPUT_DIR / scene["filename"]
            render_scene(
                scene=scene,
                constellations=constellations,
                stars_j2000=stars_j2000,
                rot_eq=rot_eq,
                rot_altaz=rot_altaz if scene["mode"].startswith("altaz") else None,
                obliquity_deg=obliquity_deg,
                planets_info=planets_info,
                target_altaz=target_altaz,
                out_path=out_path,
            )
            validate_svg(out_path)
            size_kb = out_path.stat().st_size / 1024.0
            print(f"[OK] {scene['filename']} ({size_kb:.1f} KB | eq_err={err_eq:.4f} deg | az_err={err_az:.4f} deg | eps={obliquity_deg:.3f} deg)")
    finally:
        # Restore original location and live time
        try:
            client.post_form("/api/location/setlocationfields", {
                "latitude": str(orig_loc["latitude"]),
                "longitude": str(orig_loc["longitude"]),
                "altitude": str(orig_loc.get("altitude", 0)),
                "name": orig_loc.get("name", ""),
                "planet": orig_loc.get("planet", "Earth"),
            })
            restore_jd = time.time() / 86400.0 + 2440587.5 if orig_time.get("isTimeNow") else orig_time["jday"]
            client.post_form("/api/main/time", {
                "time": str(restore_jd),
                "timerate": str(orig_time.get("timerate", 1.0 / 86400.0)),
            })
            print("[INFO] Restored Stellarium location and clock.")
        except Exception as exc:
            print(f"[WARN] Could not restore Stellarium state: {exc}")
        client.close()

    print(f"[DONE] Generated {len(SCENES)} SVG snapshots in {OUTPUT_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
