<<<<<<< HEAD
import asyncio
import math
import time
import traceback

import flet as ft
import flet_geolocator as fg
import flet_map as fm

from content._components.ui import BG, ERROR, MUTED, ORANGE, SURFACE, button, txt
from content.page.Map.page import DEFAULT_CENTER, make_tile_layer
from content.service.heading import HeadingFilter
from content.service.history_manager import HistoryManager
from content.service.profile_manager import Profiles
from content.service.tracker import Pipeline, simulate_walk
from content.util.math_location import (
    calories_from_movement,
    fmt_distance,
    path_length_haversine,
    valid_weight,
)

STOP_CONFIRM_SECONDS = 3
WATCHDOG_STALE = 30.0
WATCHDOG_FIRST_FIX = 90.0
GPS_INTERVAL_MS = 1000

FRAME_DT = 1.0 / 60.0
MARKER_LERP = 0.14
HEADING_LERP = 0.18

MIN_SEGMENT_METERS = 0.6
MAX_GAP_METERS = 35.0
INTERP_STEP_METERS = 5.0
CHAIKIN_PASSES = 2
SPLINE_SUBDIV = 3
MARKER_SIZE = 20
MAP_INITIAL_ZOOM = 16
MAP_MAX_ZOOM = 21

EMA_ALPHA_MIN = 0.18
EMA_ALPHA_MAX = 0.55
EMA_ACC_GOOD = 5.0
EMA_ACC_BAD = 25.0
EMA_SPEED_FAST = 6.0


def fmt_clock(seconds, paused=False):
    h, rem = divmod(int(max(0, seconds)), 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}" + ("  (jeda otomatis)" if paused else "")


def _as_latlon(pt):
    if isinstance(pt, fm.MapLatitudeLongitude):
        return float(pt.latitude), float(pt.longitude)
    if hasattr(pt, "latitude") and hasattr(pt, "longitude"):
        return float(pt.latitude), float(pt.longitude)
    if isinstance(pt, (tuple, list)) and len(pt) >= 2:
        return float(pt[0]), float(pt[1])
    raise TypeError(f"Unsupported coordinate point: {type(pt).__name__}")


def _center_tuple(center):
    try:
        return _as_latlon(center)
    except Exception:
        return (-6.9175, 107.6191)


def _haversine_m(lat1, lon1, lat2, lon2):
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(min(1.0, math.sqrt(a)))


def _lerp_angle_deg(cur_deg, target_deg, t):
    diff = ((target_deg - cur_deg + 180.0) % 360.0) - 180.0
    return (cur_deg + diff * t) % 360.0


def _ema_alpha(speed_mps, accuracy_m):
    s = 0.0 if speed_mps is None else max(0.0, min(speed_mps, EMA_SPEED_FAST))
    sp = s / EMA_SPEED_FAST
    acc = max(EMA_ACC_GOOD, min(accuracy_m or EMA_ACC_BAD, EMA_ACC_BAD))
    ap = 1.0 - (acc - EMA_ACC_GOOD) / (EMA_ACC_BAD - EMA_ACC_GOOD)
    w = 0.5 * sp + 0.5 * ap
    return EMA_ALPHA_MIN + (EMA_ALPHA_MAX - EMA_ALPHA_MIN) * w


def _densify(points, max_gap=MAX_GAP_METERS, step=INTERP_STEP_METERS):
    if len(points) < 2:
        return points[:]
    out = [points[0]]
    for a, b in zip(points, points[1:]):
        gap = _haversine_m(a[0], a[1], b[0], b[1])
        if gap > max_gap:
            n = max(1, int(gap // step))
            for i in range(1, n):
                t = i / n
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        out.append(b)
    return out


def _chaikin_smooth(points, passes=CHAIKIN_PASSES):
    pts = points[:]
    if len(pts) < 3 or passes <= 0:
        return pts
    for _ in range(passes):
        if len(pts) < 3:
            break
        nxt = [pts[0]]
        for i in range(len(pts) - 1):
            p0, p1 = pts[i], pts[i + 1]
            q = (0.75 * p0[0] + 0.25 * p1[0], 0.75 * p0[1] + 0.25 * p1[1])
            r = (0.25 * p0[0] + 0.75 * p1[0], 0.25 * p0[1] + 0.75 * p1[1])
            nxt.append(q)
            nxt.append(r)
        nxt.append(pts[-1])
        pts = nxt
    return pts


def _catmull_rom_centripetal(points, subdiv=SPLINE_SUBDIV, alpha=0.5):
    n = len(points)
    if n < 3:
        return points[:]
    p_first = (2 * points[0][0] - points[1][0], 2 * points[0][1] - points[1][1])
    p_last = (2 * points[-1][0] - points[-2][0], 2 * points[-1][1] - points[-2][1])
    pts = [p_first] + points + [p_last]
    out = [points[0]]
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]

        def tj(ti, pa, pb):
            d = _haversine_m(pa[0], pa[1], pb[0], pb[1])
            return ti + max(d, 1e-3) ** alpha

        t0 = 0.0
        t1 = tj(t0, p0, p1)
        t2 = tj(t1, p1, p2)
        t3 = tj(t2, p2, p3)
        if t2 - t1 < 1e-9:
            out.append(p2)
            continue
        for j in range(1, subdiv + 1):
            t = t1 + (t2 - t1) * (j / subdiv)
            a1 = tuple((t1 - t) / (t1 - t0) * p0[k] + (t - t0) / (t1 - t0) * p1[k] for k in (0, 1))
            a2 = tuple((t2 - t) / (t2 - t1) * p1[k] + (t - t1) / (t2 - t1) * p2[k] for k in (0, 1))
            a3 = tuple((t3 - t) / (t3 - t2) * p2[k] + (t - t2) / (t3 - t2) * p3[k] for k in (0, 1))
            b1 = tuple((t2 - t) / (t2 - t0) * a1[k] + (t - t0) / (t2 - t0) * a2[k] for k in (0, 1))
            b2 = tuple((t3 - t) / (t3 - t1) * a2[k] + (t - t1) / (t3 - t1) * a3[k] for k in (0, 1))
            c = tuple((t2 - t) / (t2 - t1) * b1[k] + (t - t1) / (t2 - t1) * b2[k] for k in (0, 1))
            out.append(c)
    out.append(points[-1])
    return out


def _smooth_segment(points):
    pts_norm = [_as_latlon(p) for p in points]
    if len(pts_norm) < 2:
        return pts_norm
    dense = _densify(pts_norm)
    if len(dense) < 3:
        return dense
    chaikin = _chaikin_smooth(dense)
    return _catmull_rom_centripetal(chaikin)


class RecordSession:
    def __init__(self):
        self.reset()

    def reset(self):
        self.recording = False
        self.started_at = 0.0
        self.paused = False
        self.pause_start = 0.0
        self.paused_total = 0.0
        self.segments = [[]]
        self.cur_sid = None
        self.marker_pos = None
        self.f_ema = None

    def _filtered(self, lat, lon, speed, acc):
        lat, lon = float(lat), float(lon)
        if self.f_ema is None:
            self.f_ema = (lat, lon)
            return self.f_ema
        a = _ema_alpha(speed, acc)
        la = self.f_ema[0] + (lat - self.f_ema[0]) * a
        lo = self.f_ema[1] + (lon - self.f_ema[1]) * a
        self.f_ema = (la, lo)
        return self.f_ema

    def add_point(self, lat, lon, sid, speed=None, acc=None):
        new_segment = sid != self.cur_sid
        if new_segment:
            self.cur_sid = sid
            self.f_ema = None
            if self.segments[-1]:
                self.segments.append([])
        la, lo = self._filtered(lat, lon, speed, acc)
        seg = self.segments[-1]
        if seg:
            last = _as_latlon(seg[-1])
            if _haversine_m(last[0], last[1], la, lo) < MIN_SEGMENT_METERS:
                return new_segment
        seg.append((la, lo))
        self.marker_pos = (la, lo)
        return new_segment

    def handle_event(self, ev, ts):
=======
import json
import os
import time
from collections import deque

from kivy.animation import Animation
from kivy.clock import Clock
from kivy.factory import Factory
from kivy.graphics import Color, Line
from kivy.lang import Builder
from kivy.properties import BooleanProperty
from kivy.uix.modalview import ModalView
from kivy_garden.mapview import MapLayer, MapView  # MapView: supaya @MapView terdaftar di Factory
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen

from content.util.paths import Paths
from content.service.track_manager import TrackManager
from content.service.history_manager import HistoryManager
from content.service.compass_manager import CompassManager

LIVE_FILE = Paths.TRACK

ORANGE = (1, 0.4, 0.13, 1)


class RecordModal(ModalView):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.started = False

    def on_start(self):
        if self.started:
            return

        if not TrackManager.has_permission():
            TrackManager.ask_permission(self._after_permission)
            return

        if not TrackManager.gps_enabled():
            self._warn("GPS mati. Nyalakan lokasi dulu, lalu tekan Start.")
            return

        self._begin()

    def _after_permission(self, granted):
        if granted:
            self.on_start()
        else:
            self._warn("Izin lokasi diperlukan untuk merekam.")

    def _begin(self):
        app = MDApp.get_running_app()
        record = app.root.ids.screen_manager.get_screen("Record")

        if not TrackManager.start():
            self._warn("Gagal menjalankan perekaman.")
            return

        record.start_timer()
        self.started = True
        self.dismiss()

    def _warn(self, text):
        from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText
        MDSnackbar(
            MDSnackbarText(text=text),
            y=dp(24),
            pos_hint={"center_x": .5},
            size_hint_x=.9,
        ).open()

    def on_dismiss(self):
        if not self.started:
            app = MDApp.get_running_app()
            app.root.ids.screen_manager.current = "Home"
            app.root.ids.navbar.select("Home")

class TrackLine(MapLayer):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.segments = [[]]
        self.lines = []        # satu objek Line per segmen
        self.tail_line = None  # garis pendek menuju marker
        self.tail_pos = None   # (lat, lon) ujung ekor

    def _new_line(self, points=None):
        with self.canvas:
            Color(*ORANGE)
            line = Line(points=points or [], width=3, cap="round", joint="round")
        self.lines.append(line)
        return line

    def add_point(self, lat, lon):
        self.segments[-1].append((lat, lon))

        mapview = self.parent
        if mapview is None:
            return

        if len(self.lines) < len(self.segments):
            self._new_line()

        x, y = mapview.get_window_xy_from(lat, lon, mapview.zoom)
        self.lines[-1].points += [x, y]

    def break_line(self):
        if self.segments[-1]:
            self.segments.append([])
        self.clear_tail()

    def set_tail(self, lat, lon):
        mapview = self.parent
        seg = self.segments[-1]
        if mapview is None or not seg:
            return

        self.tail_pos = (lat, lon)

        if self.tail_line is None:
            with self.canvas:
                Color(*ORANGE)
                self.tail_line = Line(width=3, cap="round", joint="round")

        zoom = mapview.zoom
        ax, ay = mapview.get_window_xy_from(seg[-1][0], seg[-1][1], zoom)
        bx, by = mapview.get_window_xy_from(lat, lon, zoom)
        self.tail_line.points = [ax, ay, bx, by]

    def clear_tail(self):
        self.tail_pos = None
        if self.tail_line is not None:
            self.tail_line.points = []

    def clear(self):
        self.segments = [[]]
        self.lines = []
        self.tail_line = None
        self.tail_pos = None
        self.canvas.clear()

    def reposition(self):
        # Dipanggil MapView saat geser/zoom: hitung ulang semua titik.
        mapview = self.parent
        if mapview is None:
            return

        self.canvas.clear()
        self.lines = []
        self.tail_line = None
        zoom = mapview.zoom

        for seg in self.segments:
            if not seg:
                continue
            pts = []
            for lat, lon in seg:
                pts += mapview.get_window_xy_from(lat, lon, zoom)
            self._new_line(pts)

        if self.tail_pos:
            self.set_tail(*self.tail_pos)


class Record(MDScreen):
    _clock = None
    _compass_clock = None
    _anim = None
    _target = None

    recording = BooleanProperty(False)
    paused = BooleanProperty(False)
    follow_heading = BooleanProperty(False)

    started_at = 0
    marker_pos = None
    cur_sid = None
    centered = False
    pause_start = 0
    paused_total = 0
    last_ts = None
    _offset = 0

    def on_kv_post(self, base_widget):
        self.map_view = self.ids.map_view
        self.human_position = self.ids.human_position
        self.status = self.ids.status
        self.queue = deque()

        try:
            cache = os.path.join(MDApp.get_running_app().user_data_dir, "map_cache")
            os.makedirs(cache, exist_ok=True)
            self.map_view.map_source.cache_dir = cache
        except Exception as e:
            print("[record] cache_dir gagal diatur:", e)

        self.map_view.bind(zoom=self.update_marker_scale)
        self.update_marker_scale(self.map_view, self.map_view.zoom)

    def on_enter(self):
        self._start_compass()
        if self.recording:
            self._schedule()
            self.tick(0)  # kejar titik yang masuk saat layar tidak aktif
        else:
            Factory.RecordModal().open()

    def on_leave(self):
        self._stop_compass()
        self.cancel_timers()
        self._flush()

    # ------------------------------------------------------------------
    # Kompas & rotasi peta
    # ------------------------------------------------------------------
    def _start_compass(self):
        CompassManager.start()
        if self._compass_clock is None:
            self._compass_clock = Clock.schedule_interval(self._update_compass, 1 / 20)

    def _stop_compass(self):
        if self._compass_clock:
            self._compass_clock.cancel()
            self._compass_clock = None
        CompassManager.stop()

    def _update_compass(self, dt):
        h = CompassManager.heading()
        if h is None:
            return
        self.ids.compass.angle = h
        if self.follow_heading:
            self.map_view.bearing = h        # peta diputar berlawanan arah jarum jam
            self.human_position.rot = -h     # marker tetap tegak di layar

    def toggle_follow(self):
        self.follow_heading = not self.follow_heading
        if self.follow_heading:
            if self.marker_pos:
                self.map_view.center_on(*self.marker_pos)
        else:
            self.map_view.bearing = 0
            self.human_position.rot = 0

    # ------------------------------------------------------------------
    # Baca data dari tracker
    # ------------------------------------------------------------------
    def read_new_points(self):
        path = Paths.database(LIVE_FILE)
        if not os.path.exists(path):
            return []

        try:
            with open(path, "rb") as f:
                f.seek(self._offset)
                chunk = f.read()
        except OSError:
            return []

        end = chunk.rfind(b"\n")
        if end < 0:
            return []
        self._offset += end + 1

        hasil = []
        for baris in chunk[:end].split(b"\n"):
            try:
                p = json.loads(baris)
            except ValueError:
                continue
            if "ev" in p:
                self.handle_event(p)
                continue
            try:
                lat = float(p["lat"])
                lon = float(p["lon"])
                ts = float(p.get("ts", 0))
                sid = p.get("seg", 0)
            except (ValueError, KeyError, TypeError):
                continue
            if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                continue
            if ts < self.started_at - 1:
                continue
            hasil.append((lat, lon, ts, sid))
        return hasil

    def handle_event(self, p):
        try:
            ts = float(p.get("ts", time.time()))
        except (ValueError, TypeError):
            return
        ev = p.get("ev")
>>>>>>> upstream/main
        if ev == "pause" and not self.paused:
            self.paused = True
            self.pause_start = ts
        elif ev == "resume" and self.paused:
            self.paused_total += max(0, ts - self.pause_start)
            self.paused = False

<<<<<<< HEAD
    def paused_seconds(self, now):
        return self.paused_total + (max(0, now - self.pause_start) if self.paused else 0)

    def active_seconds(self, now):
        return max(0, now - self.started_at - self.paused_seconds(now))


class RecordPage:
    road_snap_fn = None

    def __init__(self, ctx):
        self.ctx = ctx
        self.session = RecordSession()
        self.pipeline = None
        self.geo = None
        self.heading = HeadingFilter()

        self.follow_heading = False
        self.stop_armed = False
        self.centered = False
        self.foreground = True
        self.visible = False
        self._dialog_open = False
        self._tasks = []
        self._stop_task = None
        self._ticker_task = None
        self._motion_task = None
        self._last_raw = 0.0
        self._started_mono = 0.0
        self.gps_status = ""

        self._visual_pos = None
        self._target_pos = None
        self._visual_heading = 0.0

        self._polys = []
        self.poly_layer = fm.PolylineLayer(polylines=[])

        c_lat, c_lon = _center_tuple(DEFAULT_CENTER)
        self.human_icon = ft.Container(
            content=ft.Image(src="icon/track.png", width=MARKER_SIZE, height=MARKER_SIZE))
        self.human = fm.Marker(
            coordinates=fm.MapLatitudeLongitude(c_lat, c_lon),
            width=MARKER_SIZE, height=MARKER_SIZE,
            content=self.human_icon, visible=False, alignment=ft.Alignment.CENTER)
        self.marker_layer = fm.MarkerLayer(markers=[self.human])
        self.map = fm.Map(
            expand=True, initial_center=fm.MapLatitudeLongitude(c_lat, c_lon),
            initial_zoom=MAP_INITIAL_ZOOM, min_zoom=10, max_zoom=MAP_MAX_ZOOM,
            layers=[make_tile_layer(), self.poly_layer, self.marker_layer])

        self.timer = txt("00:00:00", size=22, weight=ft.FontWeight.W_500, max_lines=1)
        self.status = txt("Menunggu GPS...", size=12, color=MUTED)
        status_card = ft.Container(
            left=12, top=16, right=144, bgcolor=SURFACE, border_radius=16,
            padding=ft.Padding.symmetric(horizontal=12, vertical=8),
            content=ft.Column([self.timer, self.status], spacing=2, tight=True))

        self.compass_icon = ft.Icon(ft.Icons.NAVIGATION, size=34, color="#CA1111",
                                    rotate=ft.Rotate(angle=0))
        compass = ft.Container(
            width=56, height=56, border_radius=28,
            bgcolor=ft.Colors.with_opacity(0.9, "#FFFFFF"),
            alignment=ft.Alignment.CENTER, content=self.compass_icon)
        self.follow_btn = button("North-up", self._on_toggle_follow, bgcolor="#9E9E9E")
        self.follow_btn.width = 120
        right_col = ft.Column([compass, self.follow_btn], right=12, top=16,
                              horizontal_alignment=ft.CrossAxisAlignment.END, spacing=12)

        self.stop_btn = button("STOP", self._on_stop_pressed, bgcolor="#CA1111")
        self.stop_btn.width = 240
        self.stop_row = ft.Row([self.stop_btn], left=0, right=0, bottom=40,
                               alignment=ft.MainAxisAlignment.CENTER, visible=False)

        self.view = ft.Container(
            bgcolor=BG, expand=True,
            content=ft.Stack([self.map, status_card, right_col, self.stop_row], expand=True))

    async def on_enter(self):
        self.visible = True
        if self.session.recording:
            self._redraw_all()
            self._ensure_loops()
        else:
            self._open_start_dialog()

    async def on_leave(self):
        self.visible = False

    def suspend_ui(self):
        self.foreground = False

    def resume_ui(self):
        self.foreground = True
        if self.session.recording and self.visible:
            self._redraw_all()
            self._tick()

    @property
    def ui_active(self):
        return self.foreground and self.visible

    def _open_start_dialog(self):
        if self._dialog_open:
            return
        self._dialog_open = True
        page = self.ctx.page
        started = {"ok": False}
        message = txt("", size=12, color=ERROR, visible=False)

        def warn(text):
            message.value = text
            message.visible = True
            message.update()

        async def back(e):
            page.pop_dialog()

        async def start(e):
            if started["ok"]:
                return
            message.visible = False
            message.update()
            ok, err = await self._preflight()
            if not ok:
                return warn(err)
            if not await self._begin():
                return warn("Gagal menjalankan perekaman.")
            started["ok"] = True
            page.pop_dialog()

        def dismissed(e):
            self._dialog_open = False
            if not started["ok"]:
                self.ctx.page.run_task(self.ctx.navigate, "Home")

        page.show_dialog(ft.AlertDialog(
            modal=True, bgcolor=SURFACE, on_dismiss=dismissed,
            title=ft.Text("Record"),
            content=ft.Column([txt("Siap mulai merekam aktivitasmu?", color=MUTED), message],
                              tight=True, spacing=12, width=280),
            actions=[button("Back", back, bgcolor="#9E9E9E"),
                     button("Start", start, bgcolor=ORANGE)],
        ))

    async def _preflight(self):
        if not self.ctx.is_mobile:
            return True, ""
        geo = self.ctx.geolocator
        try:
            status = await geo.get_permission_status()
            if status in (fg.GeolocatorPermissionStatus.DENIED,
                          fg.GeolocatorPermissionStatus.UNABLE_TO_DETERMINE):
                status = await geo.request_permission()
            if status == fg.GeolocatorPermissionStatus.DENIED_FOREVER:
                return False, "Izin lokasi ditolak permanen. Aktifkan lewat Pengaturan aplikasi."
            if status in (fg.GeolocatorPermissionStatus.DENIED,
                          fg.GeolocatorPermissionStatus.UNABLE_TO_DETERMINE):
                return False, "Izin lokasi diperlukan untuk merekam."
            if not await geo.is_location_service_enabled():
                return False, "GPS mati. Nyalakan lokasi dulu, lalu tekan Start lagi."
        except Exception as e:
            print("[record] cek izin/GPS error:", repr(e))
            return False, "Gagal memeriksa izin atau GPS."
        try:
            await self.ctx.notifications.request_permissions()
        except Exception:
            pass
        return True, ""

    async def _begin(self):
        s = self.session
        s.reset()
        s.recording = True
        s.started_at = time.time()
        self._started_mono = time.monotonic()
        self._last_raw = 0.0
        self.gps_status = ""
        self.centered = False
        self._visual_pos = None
        self._target_pos = None
        self._visual_heading = 0.0
        self.heading.reset()
        self._polys = []
        self.poly_layer.polylines = []
        self.human.visible = False
        self.timer.value = "00:00:00"
        self.status.value = "Menunggu GPS..."
        self.stop_row.visible = True

        profile = Profiles.Read()
        weight_kg = valid_weight(profile.get("berat_badan") or getattr(self.ctx, "weight_kg", None))
        self.ctx.weight_kg = weight_kg
        self.pipeline = Pipeline(on_data=self._on_pipeline_data, weight_kg=weight_kg)

        try:
            if self.ctx.is_mobile:
                self._start_stream()
            else:
                self._spawn(simulate_walk, self.pipeline, lambda: self.session.recording)
        except Exception as e:
            print("[record] start stream error:", repr(e))
            s.recording = False
            self.stop_row.visible = False
            return False

        self._ensure_loops()
        self._spawn(self._watchdog)
        self.view.update()
        return True

    def _spawn(self, handler, *args):
        task = self.ctx.page.run_task(handler, *args)
        self._tasks.append(task)
        return task

    def _ensure_loops(self):
        if self._ticker_task is None or self._ticker_task.done():
            self._ticker_task = self._spawn(self._ticker)
        if self._motion_task is None or self._motion_task.done():
            self._motion_task = self._spawn(self._motion_loop)

    def _geo_config(self):
        if self.ctx.page.platform == ft.PagePlatform.ANDROID:
            return fg.GeolocatorAndroidConfiguration(
                accuracy=fg.GeolocatorPositionAccuracy.BEST,
                distance_filter=0,
                interval_duration=ft.Duration(milliseconds=GPS_INTERVAL_MS),
                foreground_notification_config=fg.ForegroundNotificationConfiguration(
                    notification_title="JAGJAG sedang merekam",
                    notification_text="Rute aktivitasmu sedang direkam.",
                    notification_channel_name="Perekaman rute",
                    notification_enable_wake_lock=True,
                    notification_set_ongoing=True,
                ),
            )
        return fg.GeolocatorConfiguration(
            accuracy=fg.GeolocatorPositionAccuracy.BEST, distance_filter=0)

    def _start_stream(self):
        self._stop_stream()
        self.geo = fg.Geolocator(
            configuration=self._geo_config(),
            on_position_change=self._on_position,
            on_error=self._on_geo_error,
        )
        self.ctx.page.services.append(self.geo)
        self.ctx.page.update()

    def _stop_stream(self):
        if self.geo is not None:
            try:
                self.ctx.page.services.remove(self.geo)
                self.ctx.page.update()
            except Exception as e:
                print("[record] stop stream error:", repr(e))
            self.geo = None

    def _on_geo_error(self, e):
        self.gps_status = f"GPS error: {str(e.data)[:60]}"

    def _on_position(self, e):
        s = self.session
        pos = e.position
        if not s.recording or pos is None:
            return
        self._last_raw = time.time()
        ts = pos.timestamp.timestamp() if pos.timestamp else time.time()
        acc = pos.accuracy or 0.0
        self.heading.update(pos.heading, pos.speed)
        ok = self.pipeline.feed(pos.latitude, pos.longitude, acc, ts)
        if ok:
            self.gps_status = f"GPS aktif (±{acc:.0f} m)"
        else:
            self.gps_status = f"Sinyal lemah (±{acc:.0f} m), coba di tempat terbuka"

    def _on_pipeline_data(self, data):
        s = self.session
        if "ev" in data:
            s.handle_event(data["ev"], float(data.get("ts", time.time())))
            return
        try:
            lat, lon = _as_latlon((data["lat"], data["lon"]))
            ts = float(data.get("ts", 0))
        except Exception:
            traceback.print_exc()
            return
        if ts < s.started_at - 1:
            return
        speed = data.get("speed")
        acc = data.get("accuracy") or data.get("acc")
        s.add_point(lat, lon, data.get("seg", 0), speed=speed, acc=acc)
        if self.ui_active and s.marker_pos:
            m_lat, m_lon = _as_latlon(s.marker_pos)
            self._sync_segment_polyline(len(s.segments) - 1)
            self._set_target_position(m_lat, m_lon)

    def _make_poly(self, coords):
        return fm.PolylineMarker(
            coordinates=coords,
            color=ORANGE,
            stroke_width=4,
            stroke_cap=ft.StrokeCap.ROUND,
            stroke_join=ft.StrokeJoin.ROUND,
        )

    def _sync_segment_polyline(self, seg_idx):
        segs = self.session.segments
        while len(self._polys) <= seg_idx:
            self._polys.append(None)
        if seg_idx < 0 or seg_idx >= len(segs):
            return
        smooth = _smooth_segment(segs[seg_idx])
        if len(smooth) < 2:
            self._polys[seg_idx] = None
        else:
            coords = [fm.MapLatitudeLongitude(la, lo) for la, lo in smooth]
            if self._polys[seg_idx] is None:
                self._polys[seg_idx] = self._make_poly(coords)
            else:
                self._polys[seg_idx].coordinates = coords
        self.poly_layer.polylines = [p for p in self._polys if p is not None]
        self.poly_layer.update()

    def _redraw_all(self):
        segs = self.session.segments
        if self.road_snap_fn is not None:
            try:
                segs = self.road_snap_fn(segs)
            except Exception as e:
                print("[record] road snap gagal:", repr(e))
        self._polys = []
        for seg in segs:
            smooth = _smooth_segment(seg)
            if len(smooth) >= 2:
                coords = [fm.MapLatitudeLongitude(la, lo) for la, lo in smooth]
                self._polys.append(self._make_poly(coords))
        self.poly_layer.polylines = list(self._polys)
        if self.session.marker_pos:
            lat, lon = _as_latlon(self.session.marker_pos)
            self._visual_pos = (lat, lon)
            self._target_pos = (lat, lon)
            self.human.coordinates = fm.MapLatitudeLongitude(lat, lon)
            self.human.visible = True
            self.marker_layer.update()
        self.view.update()

    def _set_target_position(self, lat, lon):
        pt = (lat, lon)
        self._target_pos = pt
        if self._visual_pos is None:
            self._visual_pos = pt
            self.human.coordinates = fm.MapLatitudeLongitude(lat, lon)
            self.human.visible = True
            self.marker_layer.update()
        if not self.centered:
            self.centered = True
            self._spawn(self._center, lat, lon)

    async def _motion_loop(self):
        while self.session.recording:
            await asyncio.sleep(FRAME_DT)
            if not self.ui_active or self._target_pos is None:
                continue

            if self._visual_pos is None:
                self._visual_pos = self._target_pos

            t_lat, t_lon = self._target_pos
            v_lat, v_lon = self._visual_pos
            dist_m = _haversine_m(v_lat, v_lon, t_lat, t_lon)

            moved = False
            if dist_m > 0.05:
                n_lat = v_lat + (t_lat - v_lat) * MARKER_LERP
                n_lon = v_lon + (t_lon - v_lon) * MARKER_LERP
                self._visual_pos = (n_lat, n_lon)
                self.human.coordinates = fm.MapLatitudeLongitude(n_lat, n_lon)
                self.human.visible = True
                moved = True

            target_h = self.heading.value()
            if target_h is not None:
                next_h = _lerp_angle_deg(self._visual_heading, float(target_h), HEADING_LERP)
                if abs(next_h - self._visual_heading) > 0.05:
                    self._visual_heading = next_h
                    self._apply_heading_visuals(heading_deg=self._visual_heading, update=True)
                    moved = True

            if moved:
                self.marker_layer.update()

    async def _center(self, lat, lon):
        lat, lon = _as_latlon((lat, lon))
        h = self.heading.value()
        rotation = -h if (self.follow_heading and h is not None) else None
        try:
            await self.map.move_to(
                destination=fm.MapLatitudeLongitude(lat, lon), rotation=rotation,
                animation_duration=ft.Duration(milliseconds=250))
        except Exception as e:
            print("[record] move_to gagal:", repr(e))

    def _apply_heading_visuals(self, heading_deg=None, update=True):
        h = self._visual_heading if heading_deg is None else heading_deg
        self.compass_icon.rotate = ft.Rotate(angle=-math.radians(h or 0))
        self.human.rotate = self.follow_heading
        self.human_icon.rotate = ft.Rotate(
            angle=0 if self.follow_heading else math.radians(h or 0))
        if update:
            self.compass_icon.update()
            self.human_icon.update()

    async def _on_toggle_follow(self, e):
        self.follow_heading = not self.follow_heading
        self.follow_btn.content = "Heading-up" if self.follow_heading else "North-up"
        self.follow_btn.bgcolor = ORANGE if self.follow_heading else "#9E9E9E"
        self.follow_btn.update()
        self._apply_heading_visuals()
        self.marker_layer.update()
        if self.follow_heading and self.session.marker_pos:
            await self._center(*_as_latlon(self.session.marker_pos))
        else:
            try:
                await self.map.reset_rotation()
            except Exception:
                pass

    async def _ticker(self):
        while self.session.recording:
            try:
                self._tick()
            except Exception as e:
                print("[record] tick error:", repr(e))
            await asyncio.sleep(1)

    def _tick(self):
        s = self.session
        if self.pipeline:
            self.pipeline.flush()
        if not self.ui_active:
            return
        now = time.time()
        duration = s.active_seconds(now)
        self.timer.value = fmt_clock(duration, s.paused)

        distance = path_length_haversine(s.segments)
        profile = Profiles.Read()
        weight = valid_weight(profile.get("berat_badan") or getattr(self.ctx, "weight_kg", None))
        calories = calories_from_movement(distance, duration, weight)

        if s.marker_pos:
            m_lat, m_lon = _as_latlon(s.marker_pos)
            pos = f"{m_lat:.5f}, {m_lon:.5f}"
        else:
            pos = self.gps_status or "Menunggu GPS..."
        direction = HeadingFilter.label(self.heading.value())
        lines = [pos, f"{fmt_distance(distance)}  •  {calories:.0f} kcal"]
        if direction:
            lines.append(direction)
        if s.marker_pos and self.gps_status:
            lines.append(self.gps_status)
        self.status.value = "\n".join(lines)

        if self.follow_heading and self._visual_pos:
            self._spawn(self._center, *self._visual_pos)

        self.view.update()

    async def _watchdog(self):
        while self.session.recording:
            await asyncio.sleep(5)
            if not self.session.recording or not self.ctx.is_mobile:
                continue
            waited = time.monotonic() - self._started_mono
            if not self._last_raw:
                self.gps_status = f"Menunggu sinyal GPS ({int(waited)} dtk)..."
                stale = waited > WATCHDOG_FIRST_FIX
            else:
                stale = time.time() - self._last_raw > WATCHDOG_STALE
            if stale:
                self.gps_status = "Tidak ada sinyal, mendaftar ulang GPS..."
                try:
                    self._start_stream()
                except Exception as e:
                    print("[record] restart stream gagal:", repr(e))
                self._last_raw = time.time()
                self._started_mono = time.monotonic()

    async def _on_stop_pressed(self, e):
        if not self.session.recording:
            return
        if not self.stop_armed:
            self._set_armed(True)
            self._stop_task = self.ctx.page.run_task(self._disarm_later)
            return
        self._set_armed(False)
        await self.stop_tracking()

    async def _disarm_later(self):
        await asyncio.sleep(STOP_CONFIRM_SECONDS)
        self._set_armed(False)

    def _set_armed(self, armed):
        self.stop_armed = armed
        self.stop_btn.content = "Tekan lagi untuk berhenti" if armed else "STOP"
        self.stop_btn.bgcolor = "#7A0A0A" if armed else "#CA1111"
        try:
            self.stop_btn.update()
        except Exception:
            pass

    async def stop_tracking(self):
        s = self.session
        self._set_armed(False)
        self._stop_stream()
        if self.pipeline:
            self.pipeline.flush()
        now = time.time()
        s.recording = False
        saved = None
        try:
            profile = Profiles.Read()
            weight = valid_weight(profile.get("berat_badan") or getattr(self.ctx, "weight_kg", None))
            distance = path_length_haversine(s.segments)
            duration = s.active_seconds(now)
            calories = calories_from_movement(distance, duration, weight)
            saved = HistoryManager.add(
                started_at=s.started_at, ended_at=now,
                paused_s=s.paused_seconds(now), segments=s.segments,
                distance_m=distance, calories=calories,
            )
        except Exception as e:
            print("[record] simpan riwayat error:", repr(e))

        for t in self._tasks:
            try:
                t.cancel()
            except Exception:
                pass
        self._tasks.clear()
        self._ticker_task = None
        self._motion_task = None

        if self.follow_heading:
            self.follow_heading = False
            self.follow_btn.content = "North-up"
            self.follow_btn.bgcolor = "#9E9E9E"
        self.stop_row.visible = False
        s.marker_pos = None
        self._visual_pos = None
        self._target_pos = None
        s.paused = False
        self.human.visible = False

        self.ctx.snack("Perekaman disimpan ke riwayat" if saved
                       else "Perekaman dihentikan (jalur terlalu pendek, tidak disimpan)")
        await self.ctx.navigate("Home")
=======
    # ------------------------------------------------------------------
    # Titik baru -> antrean -> animasi marker (hanya jalan saat ada titik)
    # ------------------------------------------------------------------
    def process_new_points(self):
        points = self.read_new_points()
        if not points:
            return

        self.queue.extend(points)

        # Antrean menumpuk (mis. habis layar mati): gambar langsung tanpa animasi.
        if len(self.queue) > 4:
            self._stop_anim()
            while len(self.queue) > 4:
                lat, lon, ts, sid = self.queue.popleft()
                self._commit(lat, lon, sid)
                self.last_ts = ts
            self.move_marker(*self.marker_pos)
            self.ids.track_line.clear_tail()

        if self._anim is None:
            self._next()

    def _commit(self, lat, lon, sid):
        """Kunci titik ke garis utama."""
        line = self.ids.track_line
        if sid != self.cur_sid:
            self.cur_sid = sid
            line.break_line()
        line.add_point(lat, lon)
        self.marker_pos = (lat, lon)

    def _next(self):
        if not self.queue:
            self._anim = None
            return

        lat, lon, ts, sid = self.queue.popleft()

        # Titik pertama / segmen baru: loncat langsung, tanpa animasi.
        if sid != self.cur_sid or self.marker_pos is None:
            self._commit(lat, lon, sid)
            self.last_ts = ts
            self.move_marker(lat, lon)
            if not self.centered or self.follow_heading:
                self.centered = True
                self.map_view.center_on(lat, lon)
            self._next()
            return

        # Durasi = selisih waktu asli antar titik, jadi laju marker = laju asli.
        gap = 1.0 if self.last_ts is None else ts - self.last_ts
        gap = max(0.3, min(6.0, gap)) / (1 + len(self.queue))
        self.last_ts = ts

        self._target = (lat, lon, sid)
        anim = Animation(lat=lat, lon=lon, duration=gap, t="linear")
        anim.bind(on_progress=self._on_anim_progress,
                  on_complete=self._on_anim_done)
        self._anim = anim
        anim.start(self.human_position)

    def _on_anim_progress(self, anim, widget, progress):
        if self.follow_heading:
            self.map_view.center_on(widget.lat, widget.lon)  # peta tetap berpusat di marker
        layer = getattr(widget, "_layer", None)
        if layer:
            layer.reposition()
        self.ids.track_line.set_tail(widget.lat, widget.lon)

    def _on_anim_done(self, anim, widget):
        self._anim = None
        if self._target:
            lat, lon, sid = self._target
            self._target = None
            self._commit(lat, lon, sid)
            self.ids.track_line.clear_tail()
        self._next()

    def _stop_anim(self, commit=True):
        if self._anim is None:
            return
        self._anim.cancel(self.human_position)
        self._anim = None
        target, self._target = self._target, None
        if target and commit:
            self._commit(*target)

    def _flush(self):
        """Selesaikan semua titik yang tertunda tanpa animasi."""
        self._stop_anim()
        while self.queue:
            lat, lon, ts, sid = self.queue.popleft()
            self._commit(lat, lon, sid)
            self.last_ts = ts
        if self.marker_pos:
            self.move_marker(*self.marker_pos)
        self.ids.track_line.clear_tail()

    def move_marker(self, lat, lon):
        self.human_position.lat = lat
        self.human_position.lon = lon

        layer = getattr(self.human_position, "_layer", None)
        if layer:
            layer.reposition()

    def tick(self, dt):
        self.process_new_points()

        now = time.time()
        diam = self.paused_total + (now - self.pause_start if self.paused else 0)
        detik = int(max(0, now - self.started_at - diam))
        jam, sisa = divmod(detik, 3600)
        menit, detik = divmod(sisa, 60)

        if self.marker_pos:
            posisi = f"{self.marker_pos[0]:.5f}, {self.marker_pos[1]:.5f}"
        else:
            posisi = "Menunggu GPS..."

        waktu = f"{jam:02d}:{menit:02d}:{detik:02d}"
        if self.paused:
            waktu += "  (jeda otomatis)"

        arah = CompassManager.label(CompassManager.heading())
        self.status.text = f"{waktu}\n{posisi}" + (f"\n{arah}" if arah else "")

    def update_marker_scale(self, map_view, zoom):
        size = max(8, min(48, 24 * (2 ** (zoom - 14))))
        self.human_position.size = (size, size)

    # ------------------------------------------------------------------
    # Kontrol rekaman
    # ------------------------------------------------------------------
    def start_timer(self):
        self.cancel_timers()
        self._stop_anim(commit=False)

        self.recording = True
        self.started_at = time.time()
        self.queue = deque()
        self.marker_pos = None
        self.cur_sid = None
        self.last_ts = None
        self.centered = False
        self.paused = False
        self.pause_start = 0
        self.paused_total = 0
        self.ids.track_line.clear()

        try:
            path = Paths.database(LIVE_FILE)
            open(path, "ab").close()
            self._offset = os.path.getsize(path)
        except OSError as e:
            print("[record] gagal siapkan file track:", e)
            self._offset = 0

        self._schedule()

    def _schedule(self):
        self.cancel_timers()
        self._clock = Clock.schedule_interval(self.tick, 1)

    def cancel_timers(self):
        if self._clock:
            self._clock.cancel()
            self._clock = None

    def save_history(self):
        now = time.time()
        paused = self.paused_total
        if self.paused:
            paused += max(0, now - self.pause_start)

        return HistoryManager.add(
            started_at=self.started_at,
            ended_at=now,
            paused_s=paused,
            segments=self.ids.track_line.segments,
        )

    def stop_tracking(self):
        TrackManager.stop()
        self.cancel_timers()

        self.process_new_points()
        self._flush()

        saved = self.save_history()

        self.recording = False
        self.marker_pos = None
        self.status.text = (
            "Perekaman disimpan ke riwayat" if saved
            else "Perekaman dihentikan (jalur terlalu pendek, tidak disimpan)"
        )

        app = MDApp.get_running_app()
        app.root.ids.screen_manager.current = "Home"
        app.root.ids.navbar.select("Home")


Builder.load_file(Paths.file("page", "Record", "page.kv"))
>>>>>>> upstream/main
