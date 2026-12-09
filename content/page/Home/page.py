<<<<<<< HEAD
import inspect
import logging
import time
from datetime import datetime

import flet as ft

from content._components.ui import (
    ACCENT, BG, DIVIDER, ICON_BG, MUTED, SOFT,
    card, section_label, txt,
)
from content.page.Kamala.page import KamalaMascotDialog
from content.service.location_store import get_coords
from content.service.profile_manager import Profiles
from content.service.weather_manager import WeatherManager
from content.util.math_location import distance_m

MIN_REFRESH = 600  # detik; lewati fetch otomatis jika data masih baru

# Home tidak memakai GPS. Posisi cuaca = pusat Kota Bandung sampai halaman
# Record mengirim posisi baru lewat location_store.
MOVE_REFRESH_M = 3000  # pindah lebih dari ini -> muat ulang cuaca

# Dicek sekali saja, bukan di setiap fetch
_FETCH_PARAMS = inspect.signature(WeatherManager.fetch).parameters
_FETCH_HAS_COORDS = "lat" in _FETCH_PARAMS and "lon" in _FETCH_PARAMS


async def fetch_weather(force, coords):
    kwargs = {"force": force}
    if coords:
        if _FETCH_HAS_COORDS:
            kwargs["lat"], kwargs["lon"] = coords
        # kalau fetch() belum menerima lat/lon, WeatherManager memakai
        # lokasi bawaannya sendiri
    return await WeatherManager.fetch(**kwargs)
=======
from datetime import datetime, date

from kivy.clock import Clock
from kivy.lang import Builder
from kivy.properties import StringProperty
from kivy.uix.modalview import ModalView

from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.relativelayout import MDRelativeLayout  # noqa: F401 (dipakai di .kv)
from kivymd.uix.label import MDLabel, MDIcon  # noqa: F401
from kivymd.uix.textfield import MDTextField, MDTextFieldTrailingIcon  # noqa: F401
from kivymd.uix.button import MDButton, MDButtonText, MDIconButton  # noqa: F401
from kivymd.uix.scrollview import MDScrollView  # noqa: F401
from kivymd.uix.divider import MDDivider  # noqa: F401
from kivymd.uix.pickers import MDModalDatePicker

from content.util.paths import Paths
from content.service.profile_manager import Profiles
from content.service.weather_manager import WeatherManager
>>>>>>> upstream/main


def _num(value, suffix=""):
    try:
        return f"{round(float(value))}{suffix}"
    except (TypeError, ValueError):
        return "-"


<<<<<<< HEAD
def _stat(icon, caption):
    value = txt("-", size=14, weight=ft.FontWeight.BOLD, align=ft.TextAlign.CENTER)
    col = ft.Column(
        [ft.Icon(icon, size=22, color=ACCENT), value,
         txt(caption, size=11, color=MUTED, align=ft.TextAlign.CENTER)],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=4, expand=True,
    )
    return col, value


def _slot_card(stamp, icon, temp, desc):
    return card(
        ft.Column(
            [txt(stamp, size=12, color=MUTED, weight=ft.FontWeight.BOLD,
                 align=ft.TextAlign.CENTER),
             ft.Icon(icon, size=36, color=ACCENT),
             txt(temp, size=20, weight=ft.FontWeight.BOLD, align=ft.TextAlign.CENTER),
             txt(desc, size=12, color=SOFT, align=ft.TextAlign.CENTER, max_lines=1)],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=6,
        ),
        padding=12, radius=20, width=112, height=148,
    )


class HomePage:
    def __init__(self, ctx):
        self.ctx = ctx
        self._loading = False
        self._signature = None
        self._ok_at = 0.0  # waktu (monotonic) terakhir berhasil memuat cuaca
        self._coords = None  # koordinat yang dipakai pada pemuatan terakhir
        self.kamala_dialog = KamalaMascotDialog(ctx.page)

        self.location = txt("Memuat lokasi...", size=14, max_lines=1, expand=True)
        self.temp = txt("--°", size=44, weight=ft.FontWeight.W_500)
        self.desc = txt("Memuat cuaca...", size=14, color=MUTED)
        self.icon = ft.Icon(ft.Icons.CLOUD, size=44, color=ACCENT)
        self.hu_col, self.hu = _stat(ft.Icons.WATER_DROP_OUTLINED, "Kelembapan")
        self.ws_col, self.ws = _stat(ft.Icons.AIR, "Angin")
        self.tcc_col, self.tcc = _stat(ft.Icons.CLOUD_OUTLINED, "Awan")
        self.status = txt("", size=12, color=SOFT, align=ft.TextAlign.CENTER)
        self.forecast = ft.ListView(horizontal=True, spacing=12, height=156)

        self.now_card = card(ft.Column([
            ft.Row([
                ft.Icon(ft.Icons.LOCATION_ON_OUTLINED, size=22, color=ACCENT),
                self.location,
                ft.IconButton(ft.Icons.REFRESH, icon_color=ACCENT,
                              on_click=self._on_refresh),
            ], spacing=8),
            ft.Row([
                ft.Container(width=76, height=76, bgcolor=ICON_BG, border_radius=24,
                             alignment=ft.Alignment.CENTER, content=self.icon),
                ft.Column([self.temp, self.desc], spacing=0),
            ], spacing=16),
            ft.Divider(color=DIVIDER),
            ft.Row([self.hu_col, self.ws_col, self.tcc_col], spacing=8),
        ], spacing=14))

        main_content = ft.Column([
            ft.Container(
                padding=ft.Padding.only(left=20, right=20, top=20, bottom=24),
                content=ft.Column([
                    section_label("CUACA HARI INI"), self.now_card,
                    section_label("PRAKIRAAN 24 JAM"), self.forecast, self.status,
                ], spacing=18),
            ),
        ], scroll=ft.ScrollMode.AUTO, expand=True)

        self.view = ft.Container(
            bgcolor=BG, expand=True,
            content=ft.Stack([main_content, self.kamala_dialog.overlay], expand=True),
        )

    # ---------------- siklus halaman ----------------

    async def on_enter(self):
        # Dialog profil tampil duluan, tidak menunggu jaringan.
        # Dibungkus supaya error dialog tidak menghentikan pemuatan cuaca.
        if not Profiles.Exists():
            try:
                self.kamala_dialog.open_profile_setup()
            except Exception:
                logging.exception("Gagal membuka dialog profil")
        await self.refresh_weather()

    async def on_leave(self):
        pass

    # ---------------- cuaca ----------------

    def _set_status(self, text):
        if self.status.value != text:
            self.status.value = text
            self.status.update()

    async def _on_refresh(self, e):
        await self.refresh_weather(force=True)

    async def refresh_weather(self, force=False):
        if self._loading:
            return

        coords = get_coords()
        moved = (
            self._coords is None
            or distance_m(self._coords[0], self._coords[1], coords[0], coords[1])
            > MOVE_REFRESH_M
        )
        if not force and not moved and time.monotonic() - self._ok_at < MIN_REFRESH:
            return

        self._loading = True
        result = None
        try:
            self._set_status("Memuat cuaca...")
            result, _ = await fetch_weather(force or moved, coords)
        except Exception:
            logging.exception("Gagal meminta data cuaca")
        finally:
            self._loading = False

        self._apply_weather(result)
        if result and not result.get("stale"):
            self._coords = coords

    def _apply_weather(self, result):
        if not result:
            self._set_status("Gagal memuat cuaca. Periksa koneksi internet.")
            return
        try:
            now_slot, upcoming = WeatherManager.select(result["slots"])
            now_dt = WeatherManager._dt(now_slot["dt"])
            desc = now_slot.get("desc") or ""

            self.location.value = str(result.get("location") or "-")
            self.temp.value = _num(now_slot.get("t"), "°")
            self.desc.value = desc or "-"
            self.icon.icon = WeatherManager.icon_for(desc, now_dt.hour)
            self.hu.value = _num(now_slot.get("hu"), "%")
            self.ws.value = _num(now_slot.get("ws"), " km/j")
            self.tcc.value = _num(now_slot.get("tcc"), "%")

            if result.get("stale"):
                self.status.value = "Data tersimpan (offline) · Sumber: BMKG"
            elif result.get("fetched_at"):
                jam = datetime.fromtimestamp(result["fetched_at"]).strftime("%H:%M")
                self.status.value = f"Diperbarui {jam} · Sumber: BMKG"
            else:
                self.status.value = "Sumber: BMKG"

            # Hanya update bagian yang berubah, bukan seluruh halaman
            self.now_card.update()
            self.status.update()
            if self._update_forecast(upcoming):
                self.forecast.update()

            if not result.get("stale"):
                self._ok_at = time.monotonic()
        except Exception:
            logging.exception("Gagal memproses data cuaca")
            self._set_status("Data cuaca tidak dapat diproses.")

    def _update_forecast(self, upcoming):
        """Return True kalau isi forecast berubah."""
        today = datetime.now().date()
        cards = []
=======
class WeatherSlotCard(MDBoxLayout):
    stamp = StringProperty()
    icon = StringProperty("weather-cloudy")
    temp = StringProperty()
    desc = StringProperty()


class WeatherStat(MDBoxLayout):
    icon = StringProperty()
    value = StringProperty()
    caption = StringProperty()

class ModalCreateProfile(ModalView):

    auto_dismiss = False
    _date_picker = None
    _date_touch = None

    def date_touch_down(self, field, touch):
        self._date_touch = touch.uid if field.collide_point(*touch.pos) else None

    def date_touch_up(self, field, touch):
        if self._date_touch == touch.uid and field.collide_point(*touch.pos):
            self._date_touch = None
            self.open_date_picker()

    def open_date_picker(self):
        field = self.ids.tanggal

        if self._date_picker and self._date_picker.parent:
            return

        try:
            d = datetime.strptime(field.text, "%d/%m/%Y").date()
        except (ValueError, TypeError):
            d = date(2000, 1, 1)

        picker = MDModalDatePicker(
            year=d.year,
            month=d.month,
            day=d.day,
            max_date=date.today(),
        )
        picker.bind(
            on_ok=self._on_date_ok,
            on_cancel=lambda inst, *a: inst.dismiss(),
        )
        self._date_picker = picker
        picker.open()

    def _on_date_ok(self, picker, *args):
        selected = picker.get_date()
        if selected:
            self.ids.tanggal.text = selected[0].strftime("%d/%m/%Y")
            self.ids.tanggal.error = False
        picker.dismiss()

    def save(self):
        nama = self.ids.nama.text.strip()
        tanggal = self.ids.tanggal.text.strip()
        berat = self.ids.berat.text.strip()
        tinggi = self.ids.tinggi.text.strip()

        nama_ok = bool(nama)

        try:
            datetime.strptime(tanggal, "%d/%m/%Y")
            tanggal_ok = True
        except (ValueError, TypeError):
            tanggal_ok = False

        try:
            berat_value = float(berat)
            berat_ok = berat_value > 0
        except (ValueError, TypeError):
            berat_value = 0
            berat_ok = False

        try:
            tinggi_value = float(tinggi)
            tinggi_ok = tinggi_value > 0
        except (ValueError, TypeError):
            tinggi_value = 0
            tinggi_ok = False

        self.ids.nama.error = not nama_ok
        self.ids.tanggal.error = not tanggal_ok
        self.ids.berat.error = not berat_ok
        self.ids.tinggi.error = not tinggi_ok

        if not all((nama_ok, tanggal_ok, berat_ok, tinggi_ok)):
            return

        try:
            Profiles.CreateData(
                nama,
                tanggal,
                berat_value,
                tinggi_value
            )
        except Exception as e:
            print(f"[ERROR] Gagal menyimpan profil: {e}")
            return

        self.dismiss()


class Home(MDScreen):

    weather_location = StringProperty("Memuat lokasi...")
    weather_temp = StringProperty("--°")
    weather_desc = StringProperty("Memuat cuaca...")
    weather_icon = StringProperty("weather-cloudy")
    weather_hu = StringProperty("-")
    weather_ws = StringProperty("-")
    weather_tcc = StringProperty("-")
    weather_status = StringProperty("")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.profile_modal = None
        self.profile_event = None
        self._weather_loading = False

    def on_enter(self, *args):
        self.refresh_weather()

        if Profiles.Exists():
            return

        if self.profile_modal and self.profile_modal.parent:
            return

        if self.profile_event:
            self.profile_event.cancel()

        self.profile_event = Clock.schedule_once(
            self.show_profile_modal,
            0.2
        )

    def show_profile_modal(self, dt):

        self.profile_event = None

        if Profiles.Exists():
            return

        if self.profile_modal and self.profile_modal.parent:
            return

        self.profile_modal = ModalCreateProfile()
        self.profile_modal.open()

    # ------------------------------------------------------------------
    # Cuaca
    # ------------------------------------------------------------------
    def refresh_weather(self, force=False):
        if self._weather_loading:
            return
        self._weather_loading = True
        self.weather_status = "Memuat cuaca..."
        WeatherManager.fetch(self._on_weather, force=force)

    def _on_weather(self, result, error):
        self._weather_loading = False

        if not result:
            self.weather_status = "Gagal memuat cuaca. Periksa koneksi internet."
            return

        now_slot, upcoming = WeatherManager.select(result["slots"])
        now_dt = WeatherManager._dt(now_slot["dt"])

        self.weather_location = result["location"]
        self.weather_temp = _num(now_slot["t"], "°")
        self.weather_desc = now_slot["desc"] or "-"
        self.weather_icon = WeatherManager.icon_for(now_slot["desc"], now_dt.hour)
        self.weather_hu = _num(now_slot["hu"], "%")
        self.weather_ws = _num(now_slot["ws"], " km/j")
        self.weather_tcc = _num(now_slot["tcc"], "%")

        if result.get("stale"):
            self.weather_status = "Data tersimpan (offline) · Sumber: BMKG"
        else:
            jam = datetime.fromtimestamp(result["fetched_at"]).strftime("%H:%M")
            self.weather_status = f"Diperbarui {jam} · Sumber: BMKG"

        row = self.ids.forecast_row
        row.clear_widgets()

        today = datetime.now().date()
>>>>>>> upstream/main
        for slot in upcoming:
            dt = WeatherManager._dt(slot["dt"])
            stamp = dt.strftime("%H:%M")
            if dt.date() != today:
                stamp = "Bsk " + stamp
<<<<<<< HEAD
            desc = slot.get("desc") or ""
            cards.append((
                stamp,
                WeatherManager.icon_for(desc, dt.hour),
                _num(slot.get("t"), "°"),
                desc or "-",
            ))

        signature = tuple((s, str(i), t, d) for s, i, t, d in cards)
        if signature == self._signature:
            return False
        self._signature = signature
        self.forecast.controls = [_slot_card(*c) for c in cards]
        return True
=======

            row.add_widget(WeatherSlotCard(
                stamp=stamp,
                icon=WeatherManager.icon_for(slot["desc"], dt.hour),
                temp=_num(slot["t"], "°"),
                desc=slot["desc"] or "-",
            ))


Builder.load_file(
    Paths.file("page", "Home", "page.kv")
)
>>>>>>> upstream/main
