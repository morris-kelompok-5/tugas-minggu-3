<<<<<<< HEAD
"""Cuaca via Open-Meteo (langsung pakai latitude & longitude)."""
import asyncio
import json
import ssl
import time
import urllib.parse
import urllib.request
from datetime import datetime

import flet as ft

from content.config.paths import Paths

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
DEFAULT_COORDS = (-6.9147, 107.6098) 
CACHE_TTL = 600
TIMEOUT = 15

WMO_DESC = {
    0: "Cerah",
    1: "Cerah Berawan",
    2: "Berawan",
    3: "Mendung",
    45: "Kabut",
    48: "Kabut",
    51: "Gerimis",
    53: "Gerimis",
    55: "Gerimis",
    61: "Hujan",
    63: "Hujan",
    65: "Hujan Lebat",
    80: "Hujan Lokal",
    81: "Hujan",
    82: "Hujan Lebat",
    95: "Hujan Petir",
    96: "Hujan Petir",
    99: "Hujan Petir",
}


def _ssl_context():
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return None


class WeatherManager:
    _mem = None

    @classmethod
    async def fetch(cls, lat=None, lon=None, force=False, **kwargs):
        if lat is None or lon is None:
            lat, lon = DEFAULT_COORDS
        lat, lon = float(lat), float(lon)
        key = f"{lat:.3f},{lon:.3f}"

        mem = cls._mem
        if (not force and mem and mem.get("coord_key") == key
                and (time.time() - mem["fetched_at"]) < CACHE_TTL):
            return mem, None

        try:
            raw = await asyncio.to_thread(cls._download, lat, lon)
            result = cls.parse(raw, lat, lon, key)
            cls._mem = result
            cls._save(result)
            return result, None
        except Exception as e:
            cached = cls._load(key)
            return (dict(cached, stale=True) if cached else None), str(e)

    @staticmethod
    def _download(lat, lon):
        query = urllib.parse.urlencode({
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,cloud_cover,weather_code",
            "hourly": "temperature_2m,relative_humidity_2m,wind_speed_10m,cloud_cover,weather_code",
            "timezone": "auto",
            "forecast_days": 2,
        })
        url = f"{OPEN_METEO_URL}?{query}"
        req = urllib.request.Request(url, headers={"User-Agent": "JagJag/0.1"})
        with urllib.request.urlopen(req, timeout=TIMEOUT, context=_ssl_context()) as r:
            return json.loads(r.read().decode("utf-8"))

    @staticmethod
    def _dt(text):
        try:
            clean = str(text).replace("T", " ")[:19]
            if len(clean) == 16:
                clean += ":00"
            return datetime.strptime(clean, "%Y-%m-%d %H:%M:%S")
=======
import json
import os
import threading
import time
from datetime import datetime

import requests
from kivy.app import App
from kivy.clock import Clock

API_URL = "https://api.bmkg.go.id/publik/prakiraan-cuaca"

DEFAULT_ADM4 = "32.73.01.1004"

CACHE_TTL = 600 
TIMEOUT = 15


class WeatherManager:
    _mem = None
    @classmethod
    def fetch(cls, callback, adm4=DEFAULT_ADM4, force=False):
        """callback(result, error). result bisa tetap ada walau error (data cache lama)."""
        mem = cls._mem
        if (not force and mem and mem["adm4"] == adm4
                and time.time() - mem["fetched_at"] < CACHE_TTL):
            Clock.schedule_once(lambda dt: callback(mem, None), 0)
            return

        threading.Thread(
            target=cls._worker, args=(callback, adm4), daemon=True
        ).start()

    @classmethod
    def _worker(cls, callback, adm4):
        result, error = None, None
        try:
            resp = requests.get(
                API_URL,
                params={"adm4": adm4},
                headers={"User-Agent": "JagJag/0.1"},
                timeout=TIMEOUT,
            )
            resp.raise_for_status()
            result = cls.parse(resp.json(), adm4)
            cls._mem = result
            cls._save(result)
        except Exception as e:
            error = str(e)
            cached = cls._load(adm4)
            result = dict(cached, stale=True) if cached else None

        Clock.schedule_once(lambda dt: callback(result, error), 0)

    # ------------------------------------------------------------------
    # Olah data
    # ------------------------------------------------------------------
    @staticmethod
    def _dt(text):
        try:
            return datetime.strptime(str(text)[:19], "%Y-%m-%d %H:%M:%S")
>>>>>>> upstream/main
        except ValueError:
            return None

    @classmethod
<<<<<<< HEAD
    def parse(cls, data, lat, lon, key):
        hourly = data.get("hourly") or {}
        times = hourly.get("time") or []
        temps = hourly.get("temperature_2m") or []
        hus = hourly.get("relative_humidity_2m") or []
        wss = hourly.get("wind_speed_10m") or []
        tccs = hourly.get("cloud_cover") or []
        codes = hourly.get("weather_code") or []

        slots = []
        for i, t_str in enumerate(times):
            dt_obj = cls._dt(t_str)
            if not dt_obj:
                continue
            code = codes[i] if i < len(codes) else 0
            desc = WMO_DESC.get(int(code) if code is not None else -1, "Berawan")
            slots.append({
                "dt": dt_obj.strftime("%Y-%m-%d %H:%M:%S"),
                "t": temps[i] if i < len(temps) else None,
                "hu": hus[i] if i < len(hus) else None,
                "ws": wss[i] if i < len(wss) else None,
                "tcc": tccs[i] if i < len(tccs) else None,
                "desc": desc,
            })

        if not slots:
            raise ValueError("Data cuaca kosong")

        return {
            "coord_key": key,
            "fetched_at": time.time(),
            "location": f"{lat:.4f}, {lon:.4f}",
=======
    def parse(cls, data, adm4):
        lokasi = data.get("lokasi") or {}
        first = (data.get("data") or [{}])[0]

        slots = []
        for day in first.get("cuaca", []):
            for s in day:
                slots.append({
                    "dt": str(s.get("local_datetime", "")),
                    "t": s.get("t"),
                    "hu": s.get("hu"),
                    "ws": s.get("ws"),
                    "tcc": s.get("tcc"),
                    "desc": s.get("weather_desc") or "",
                })

        slots = [s for s in slots if cls._dt(s["dt"])]
        slots.sort(key=lambda s: s["dt"])
        if not slots:
            raise ValueError("Data cuaca kosong")

        place = ", ".join(
            x for x in (lokasi.get("desa"), lokasi.get("kecamatan"), lokasi.get("kotkab")) if x
        )

        return {
            "adm4": adm4,
            "fetched_at": time.time(),
            "location": place or adm4,
>>>>>>> upstream/main
            "slots": slots,
            "stale": False,
        }

    @classmethod
    def select(cls, slots, count=8):
        now = datetime.now()
        current = 0
        for i, s in enumerate(slots):
            if cls._dt(s["dt"]) <= now:
                current = i
            else:
                break
        return slots[current], slots[current + 1: current + 1 + count]

    @staticmethod
    def icon_for(desc, hour):
        d = (desc or "").lower()
        night = hour < 6 or hour >= 18
<<<<<<< HEAD
        if "petir" in d:
            return ft.Icons.THUNDERSTORM
        if "lebat" in d:
            return ft.Icons.WATER_DROP
        if "hujan" in d or "gerimis" in d:
            return ft.Icons.UMBRELLA
        if "kabut" in d:
            return ft.Icons.FOGGY
        if "cerah berawan" in d:
            return ft.Icons.NIGHTS_STAY if night else ft.Icons.FILTER_DRAMA
        if "berawan" in d or "mendung" in d:
            return ft.Icons.CLOUD
        if "cerah" in d:
            return ft.Icons.NIGHTLIGHT_ROUND if night else ft.Icons.WB_SUNNY
        return ft.Icons.CLOUD
=======

        if "petir" in d:
            return "weather-lightning-rainy"
        if "lebat" in d:
            return "weather-pouring"
        if "hujan" in d:
            return "weather-rainy"
        if "kabut" in d or "kabur" in d:
            return "weather-fog"
        if "asap" in d:
            return "weather-hazy"
        if "cerah berawan" in d:
            return "weather-night-partly-cloudy" if night else "weather-partly-cloudy"
        if "berawan" in d:
            return "weather-cloudy"
        if "cerah" in d:
            return "weather-night" if night else "weather-sunny"
        return "weather-cloudy"

    # ------------------------------------------------------------------
    # Cache di disk (supaya tetap tampil saat offline)
    # ------------------------------------------------------------------
    @staticmethod
    def _cache_file():
        try:
            base = App.get_running_app().user_data_dir
        except Exception:
            base = "."
        return os.path.join(base, "weather_cache.json")
>>>>>>> upstream/main

    @classmethod
    def _save(cls, result):
        try:
<<<<<<< HEAD
            Paths.write_json(result, Paths.WEATHER_CACHE)
=======
            with open(cls._cache_file(), "w", encoding="utf-8") as f:
                json.dump(result, f)
>>>>>>> upstream/main
        except OSError as e:
            print("[weather] gagal simpan cache:", e)

    @classmethod
<<<<<<< HEAD
    def _load(cls, key):
        data = Paths.read_json(Paths.WEATHER_CACHE)
        return data if isinstance(data, dict) and data.get("coord_key") == key else None
=======
    def _load(cls, adm4):
        try:
            with open(cls._cache_file(), "r", encoding="utf-8") as f:
                data = json.load(f)
            return data if data.get("adm4") == adm4 else None
        except (OSError, ValueError):
            return None
>>>>>>> upstream/main
