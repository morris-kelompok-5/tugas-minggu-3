<<<<<<< HEAD
"""Pipeline filter GPS + simulator desktop.

Logika filter (akurasi, umur fix, lompatan, Kalman sederhana, jeda otomatis)
dipindahkan apa adanya dari versi Kivy. Bedanya: titik tidak lagi dikirim
lewat file antar-proses, melainkan lewat callback `on_data`. File
track.jsonl tetap ditulis sebagai cadangan kalau aplikasi dimatikan OS.
"""
import asyncio
import json
import math
import random
import time

from content.config.paths import Paths
from content.page.Map.page import DEFAULT_CENTER
from content.util.math_location import (
    DEFAULT_WEIGHT_KG,
    calories_from_movement,
    distance_m,
    is_valid_coord,
    valid_weight,
)

MAX_ACCURACY = 40.0
FIRST_FIX_ACCURACY = 80.0
MAX_AGE = 15.0
MIN_MOVE = 2.5
PAUSE_MOVE = 5.0
=======
import json
import math
import os
import sys
import threading
import time

ROOT = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from content.util.math_location import distance_m, is_valid_coord
from content.util.paths import Paths

LIVE_FILE = Paths.TRACK

MAX_ACCURACY = 25.0
MAX_AGE = 10.0
MIN_MOVE = 5.0
PAUSE_MOVE = 6.0
>>>>>>> upstream/main
MAX_SPEED = 15.0
PROCESS_NOISE = 3.0
GAP_BREAK = 15.0
PAUSE_AFTER = 8.0

<<<<<<< HEAD

class Pipeline:

    def __init__(self, on_data=None, persist=True, weight_kg=DEFAULT_WEIGHT_KG):
        self.on_data = on_data
        self.persist = persist
        self.weight_kg = valid_weight(weight_kg)

=======
# Watchdog: restart registrasi GPS kalau tidak ada fix valid.
WATCHDOG_STALE = 30.0        # setelah sudah pernah dapat fix
WATCHDOG_FIRST_FIX = 90.0    # menunggu fix pertama (cold start bisa lama)

GPS_INTERVAL_MS = 1500
USE_WAKELOCK = False


class Pipeline:

    def __init__(self):
>>>>>>> upstream/main
        self.lat = None
        self.lon = None
        self.var = -1.0
        self.t = 0.0
        self.saved = None
        self.rejects = 0
        self.sid = 0
        self.last_fix = 0.0
        self.paused = False
        self.last_move = 0.0
        self.move_ref = None
<<<<<<< HEAD

        self.total_distance_m = 0.0
        self.total_calories = 0.0
        self._last_saved_t = 0.0
        self._saved_sid = None
        self._buffer = []
        self.live_path = Paths.database(Paths.TRACK)

        if persist:
            try:
                open(self.live_path, "wb").close()
            except OSError:
                self.persist = False

    # ---------------- penyimpanan cadangan ----------------

    def flush(self):
        if not self._buffer or not self.persist:
            self._buffer.clear()
            return
        batch = "".join(self._buffer)
        self._buffer.clear()
        try:
            with open(self.live_path, "ab") as f:
                f.write(batch.encode("utf-8"))
        except OSError as e:
            print("[tracker] flush gagal:", repr(e))

    def _append(self, data):
        if self.on_data:
            try:
                self.on_data(data)
            except Exception as e:
                print("[tracker] callback error:", repr(e))
        if self.persist:
            self._buffer.append(json.dumps(data, separators=(",", ":")) + "\n")
            if len(self._buffer) >= 50:
                self.flush()

    # ---------------- segmen & jeda otomatis ----------------

    def _new_segment(self, lat, lon, acc, t):
        self.sid += 1
        self.lat = float(lat)
        self.lon = float(lon)
        self.var = max(float(acc), 1.0) ** 2
        self.t = float(t)
        self.saved = (self.lat, self.lon)
        self.move_ref = (self.lat, self.lon)
        self.last_move = self.t
        self.rejects = 0
        if self.paused:
            self.paused = False
            self._append({"ev": "resume", "ts": self.t})
        self._last_saved_t = self.t
        self._saved_sid = self.sid
        self._append({
            "lat": self.lat,
            "lon": self.lon,
            "ts": self.t,
            "seg": self.sid,
            "accuracy": float(acc),
            "speed": 0.0,
        })

    def _set_paused(self, paused, t):
        if self.paused == paused:
            return
        self.paused = paused
        self._append({"ev": "pause" if paused else "resume", "ts": float(t)})

    def _update_calories(self, d_step, dt, speed_mps):
        if d_step <= 0 or dt <= 0:
            return
        self.total_distance_m += d_step
        self.total_calories += calories_from_movement(d_step, dt, self.weight_kg)

    # ---------------- pipeline ----------------

    def feed(self, lat, lon, acc, t):
        """True kalau fix dianggap layak (walau tidak selalu disimpan)."""
        if lat is None or lon is None:
            return False
        try:
            lat = float(lat)
            lon = float(lon)
            t = float(t)
        except (TypeError, ValueError):
            return False

=======
        self.live_path = Paths.database(LIVE_FILE)

        os.makedirs(os.path.dirname(self.live_path), exist_ok=True)

    def feed(self, lat, lon, acc, t):
>>>>>>> upstream/main
        if not is_valid_coord(lat, lon):
            return False

        now = time.time()
        age = now - t
<<<<<<< HEAD
=======

>>>>>>> upstream/main
        if age > MAX_AGE or age < -5:
            return False

        if not acc or acc <= 0:
            acc = 10.0
<<<<<<< HEAD
        acc = float(acc)

        limit = FIRST_FIX_ACCURACY if self.var < 0 else MAX_ACCURACY
        if acc > limit:
            return False

        self.last_fix = now

=======

        if acc > MAX_ACCURACY:
            return False

        # Fix valid sudah diterima meskipun nantinya tidak perlu
        # disimpan karena pergerakannya terlalu kecil.
>>>>>>> upstream/main
        if self.var < 0:
            self._new_segment(lat, lon, acc, t)
            return True

        dt = max(0.0, t - self.t)
<<<<<<< HEAD
=======

>>>>>>> upstream/main
        if dt > GAP_BREAK:
            self._new_segment(lat, lon, acc, t)
            return True

        d_raw = distance_m(self.lat, self.lon, lat, lon)
<<<<<<< HEAD
        if dt > 0 and (d_raw / dt) > MAX_SPEED:
            self.rejects += 1
            if self.rejects >= 3:
                self._new_segment(lat, lon, acc, t)
                return True
            return False

        self.rejects = 0

        # Prediksi & update Kalman 1D per sumbu (lat & lon)
        if dt > 0:
            self.var += (PROCESS_NOISE * dt) ** 2
        meas_var = max(acc, 1.0) ** 2
        gain = self.var / (self.var + meas_var)
        k_lat = self.lat + gain * (lat - self.lat)
        k_lon = self.lon + gain * (lon - self.lon)
        self.var = (1.0 - gain) * self.var

        step_dist = distance_m(self.lat, self.lon, k_lat, k_lon)
        speed_mps = (step_dist / dt) if dt > 0 else 0.0

        self.lat = k_lat
        self.lon = k_lon
        self.t = t

        # Cek pergerakan untuk jeda otomatis
        if self.move_ref is None:
            self.move_ref = (self.lat, self.lon)
            self.last_move = t

        moved_from_ref = distance_m(self.move_ref[0], self.move_ref[1], self.lat, self.lon)
        if moved_from_ref >= PAUSE_MOVE:
            self.move_ref = (self.lat, self.lon)
            self.last_move = t
            if self.paused:
                self._set_paused(False, t)
        elif (t - self.last_move) >= PAUSE_AFTER and not self.paused:
            self._set_paused(True, t)

        if self.paused:
            return True

        if self.saved is None:
            self.saved = (self.lat, self.lon)
            self._last_saved_t = t
            self._saved_sid = self.sid

        d_saved = distance_m(self.saved[0], self.saved[1], self.lat, self.lon)
        if d_saved >= MIN_MOVE:
            step_dt = max(0.0, t - self._last_saved_t) if self._saved_sid == self.sid else dt
            self._update_calories(d_saved, step_dt, speed_mps)
            self.saved = (self.lat, self.lon)
            self._last_saved_t = t
            self._saved_sid = self.sid
            self._append({
                "lat": self.lat,
                "lon": self.lon,
                "ts": self.t,
                "seg": self.sid,
                "accuracy": acc,
                "speed": speed_mps,
            })

        return True


async def simulate_walk(pipeline, is_running):
    """Simulasi jalur memutar di sekitar DEFAULT_CENTER untuk pengujian desktop."""
    base_lat, base_lon = float(DEFAULT_CENTER[0]), float(DEFAULT_CENTER[1])
    radius_m = 45.0
    angle = 0.0
    step_angle = 0.14

    while is_running():
        lat = base_lat + (radius_m * math.sin(angle)) / 111320.0
        lon = base_lon + (radius_m * math.cos(angle)) / (
            111320.0 * max(0.1, math.cos(math.radians(base_lat)))
        )
        jitter_lat = random.uniform(-0.8, 0.8) / 111320.0
        jitter_lon = random.uniform(-0.8, 0.8) / 111320.0
        pipeline.feed(lat + jitter_lat, lon + jitter_lon, acc=6.0, t=time.time())
        angle += step_angle
        await asyncio.sleep(1.0)
=======

        if d_raw / max(dt, 1.0) > MAX_SPEED:
            self.rejects += 1

            if self.rejects < 3:
                return True

            self._new_segment(lat, lon, acc, t)
            return True

        self.rejects = 0

        self.var += dt * PROCESS_NOISE ** 2
        k = self.var / (self.var + acc * acc)

        self.lat += k * (lat - self.lat)
        self.lon += k * (lon - self.lon)

        self.var = (1 - k) * self.var
        self.t = t

        self._update_pause(acc, t)

        if self.saved is not None:
            d = distance_m(
                self.saved[0],
                self.saved[1],
                self.lat,
                self.lon
            )

            if d < max(MIN_MOVE, acc * 0.5):
                return True

        self._save(self.lat, self.lon, acc, t)
        return True

    def _update_pause(self, acc, t):
        if self.move_ref is None:
            self.move_ref = (self.lat, self.lon)
            self.last_move = t
            return

        d = distance_m(
            self.move_ref[0],
            self.move_ref[1],
            self.lat,
            self.lon
        )

        if d >= max(PAUSE_MOVE, acc * 0.5):
            self.move_ref = (self.lat, self.lon)
            self.last_move = t

            if self.paused:
                self.paused = False
                self._append({"ev": "resume", "ts": t})

        elif not self.paused and t - self.last_move >= PAUSE_AFTER:
            self.paused = True
            self._append({"ev": "pause", "ts": self.last_move})

    def _new_segment(self, lat, lon, acc, t):
        self.lat = lat
        self.lon = lon
        self.var = acc * acc
        self.t = t

        self.rejects = 0
        self.move_ref = (lat, lon)
        self.last_move = t

        if self.paused:
            self.paused = False
            self._append({"ev": "resume", "ts": t})

        self.sid = int(t)
        self._save(lat, lon, acc, t)

    def _append(self, data):
        line = json.dumps(data) + "\n"

        with open(self.live_path, "ab") as f:
            f.write(line.encode("utf-8"))

    def _save(self, lat, lon, acc, t):
        self.saved = (lat, lon)

        self._append({
            "lat": round(lat, 7),
            "lon": round(lon, 7),
            "acc": acc,
            "ts": t,
            "seg": self.sid,
        })


def run_android():
    from jnius import autoclass, PythonJavaClass, java_method

    PythonService = autoclass("org.kivy.android.PythonService")
    Context = autoclass("android.content.Context")
    PowerManager = autoclass("android.os.PowerManager")
    Looper = autoclass("android.os.Looper")
    LocationManager = autoclass("android.location.LocationManager")

    service = PythonService.mService

    if service is None:
        print("[tracker] PythonService tidak tersedia")
        return

    # Looper ditangkap SEKALI di thread utama service, lalu dipakai ulang
    # oleh semua registrasi. Thread watchdog tidak punya Looper sendiri,
    # jadi Looper.myLooper() di sana mengembalikan None dan restart gagal.
    try:
        if Looper.myLooper() is None:
            Looper.prepare()
        looper = Looper.myLooper()
    except Exception as e:
        print("[tracker] gagal menyiapkan Looper:", e)
        return

    pipe = Pipeline()

    stop = threading.Event()
    need_restart = threading.Event()

    registration_lock = threading.RLock()

    state = {
        "backend": None,
        "registered_at": 0.0,
        "last_error": None,
        "fused_broken": False,   # True -> pakai LocationManager saja
    }

    wake = None

    if USE_WAKELOCK:
        try:
            pm = service.getSystemService(Context.POWER_SERVICE)
            wake = pm.newWakeLock(
                PowerManager.PARTIAL_WAKE_LOCK,
                "jagjag:tracker"
            )
            wake.acquire()
            print("[tracker] wakelock aktif")
        except Exception as e:
            print("[tracker] wakelock gagal:", e)

    lm = service.getSystemService(Context.LOCATION_SERVICE)

    # Listener ini mengimplementasikan dua interface:
    # 1. Android LocationManager
    # 2. Google Play Services Fused Location
    class Listener(PythonJavaClass):

        __javainterfaces__ = [
            "android/location/LocationListener",
            "com/google/android/gms/location/LocationListener",
        ]

        __javacontext__ = "app"

        @java_method("(Landroid/location/Location;)V")
        def onLocationChanged(self, loc):
            try:
                acc = loc.getAccuracy() if loc.hasAccuracy() else None

                valid = pipe.feed(
                    loc.getLatitude(),
                    loc.getLongitude(),
                    acc,
                    loc.getTime() / 1000.0,
                )

                if valid:
                    pipe.last_fix = time.time()

            except Exception as e:
                print("[tracker] gagal proses lokasi:", e)

        @java_method("(Ljava/lang/String;)V")
        def onProviderEnabled(self, provider):
            print("[tracker] provider aktif:", provider)
            need_restart.set()

        @java_method("(Ljava/lang/String;)V")
        def onProviderDisabled(self, provider):
            print("[tracker] provider nonaktif:", provider)

        @java_method("(Ljava/lang/String;ILandroid/os/Bundle;)V")
        def onStatusChanged(self, provider, status, extras):
            pass

    listener = Listener()

    class FusedSuccess(PythonJavaClass):

        __javainterfaces__ = [
            "com/google/android/gms/tasks/OnSuccessListener"
        ]

        __javacontext__ = "app"

        @java_method("(Ljava/lang/Object;)V")
        def onSuccess(self, result):
            print("[tracker] Fused Location berhasil terdaftar")

    class FusedFailure(PythonJavaClass):

        __javainterfaces__ = [
            "com/google/android/gms/tasks/OnFailureListener"
        ]

        __javacontext__ = "app"

        @java_method("(Ljava/lang/Exception;)V")
        def onFailure(self, error):
            print("[tracker] Fused Location gagal:", error)

            state["last_error"] = str(error)
            # Jangan coba Fused lagi, restart berikutnya pindah
            # ke LocationManager GPS.
            state["fused_broken"] = True
            need_restart.set()

    # Simpan referensi agar callback Java tidak di-GC.
    fused_success = FusedSuccess()
    fused_failure = FusedFailure()

    def make_fused():
        try:
            Availability = autoclass(
                "com.google.android.gms.common.GoogleApiAvailability"
            )

            result = Availability.getInstance().isGooglePlayServicesAvailable(
                service
            )

            if result != 0:
                print("[tracker] Google Play Services tidak tersedia:", result)
                return None

            LocationServices = autoclass(
                "com.google.android.gms.location.LocationServices"
            )

            Builder = autoclass(
                "com.google.android.gms.location.LocationRequest$Builder"
            )

            # PRIORITY_HIGH_ACCURACY = 100
            request = (
                Builder(100, GPS_INTERVAL_MS)
                .setMinUpdateIntervalMillis(GPS_INTERVAL_MS // 2)
                .build()
            )

            client = LocationServices.getFusedLocationProviderClient(service)

            return client, request

        except Exception as e:
            print("[tracker] Fused Location tidak tersedia:", e)
            return None

    fused = make_fused()

    def register_location_manager():
        try:
            with registration_lock:
                if stop.is_set():
                    return False

                try:
                    lm.removeUpdates(listener)
                except Exception:
                    pass

                lm.requestLocationUpdates(
                    LocationManager.GPS_PROVIDER,
                    GPS_INTERVAL_MS,
                    0.0,
                    listener,
                    looper
                )

                state["backend"] = "location_manager"
                state["registered_at"] = time.time()

                print("[tracker] menggunakan LocationManager GPS")
                return True

        except Exception as e:
            print("[tracker] LocationManager gagal:", e)
            state["last_error"] = str(e)
            return False

    def unregister():
        with registration_lock:
            if fused:
                try:
                    fused[0].removeLocationUpdates(listener)
                except Exception as e:
                    print("[tracker] hapus Fused gagal:", e)

            try:
                lm.removeUpdates(listener)
            except Exception as e:
                print("[tracker] hapus LocationManager gagal:", e)

            state["backend"] = None

    def register():
        if stop.is_set():
            return False

        if fused and not state["fused_broken"]:
            try:
                with registration_lock:
                    if stop.is_set():
                        return False

                    fused[0].requestLocationUpdates(
                        fused[1],
                        listener,
                        looper
                    ).addOnSuccessListener(fused_success).addOnFailureListener(
                        fused_failure
                    )

                    state["backend"] = "fused"
                    state["registered_at"] = time.time()
                    state["last_error"] = None

                    print("[tracker] meminta registrasi Fused Location")
                    return True

            except Exception as e:
                print("[tracker] registrasi Fused gagal:", e)
                state["last_error"] = str(e)
                state["fused_broken"] = True

        return register_location_manager()

    def watchdog():
        while not stop.wait(5):
            if need_restart.is_set():
                need_restart.clear()

                print("[tracker] watchdog: permintaan restart")
                unregister()
                register()
                continue

            registered_at = state["registered_at"]

            if registered_at <= 0:
                continue

            now = time.time()
            last_fix = pipe.last_fix

            if last_fix >= registered_at:
                # Sudah pernah dapat fix sejak registrasi terakhir.
                ref, limit = last_fix, WATCHDOG_STALE
            else:
                # Belum ada fix sejak registrasi: beri waktu lebih lama.
                ref, limit = registered_at, WATCHDOG_FIRST_FIX

            if now - ref > limit:
                print(
                    "[tracker] watchdog: GPS tidak menerima fix valid "
                    f"selama {int(now - ref)} detik"
                )

                unregister()
                register()

    try:
        if not register():
            print(
                "[tracker] registrasi GPS gagal. "
                "Periksa izin lokasi dan pengaturan lokasi perangkat."
            )
            return

        threading.Thread(
            target=watchdog,
            daemon=True,
            name="GPS-Watchdog"
        ).start()

        print("[tracker] service GPS berjalan")
        Looper.loop()

    except Exception as e:
        print("[tracker] Android runner error:", e)

    finally:
        stop.set()
        need_restart.set()

        unregister()

        if wake is not None:
            try:
                if wake.isHeld():
                    wake.release()
            except Exception:
                pass

        print("[tracker] service GPS dihentikan")


def watch_parent():
    try:
        sys.stdin.buffer.read()
    except Exception:
        pass

    os._exit(0)


def run_desktop():
    import random

    if "--watch-parent" in sys.argv:
        threading.Thread(
            target=watch_parent,
            daemon=True
        ).start()

    print("[tracker] bukan Android, simulasi jalan kaki")

    pipe = Pipeline()

    lat, lon = -6.9175, 107.6191
    step = 0

    while True:
        step += 1
        lat += 0.000012
        lon += 0.000015 * math.sin(step / 8.0)

        if step % 60 == 30:
            print("[tracker] simulasi: berdiri diam 15 detik")

            for _ in range(15):
                pipe.feed(
                    lat + random.gauss(0, 0.000008),
                    lon + random.gauss(0, 0.000008),
                    8.0,
                    time.time()
                )

                time.sleep(1)

        if step % 60 == 0:
            print("[tracker] simulasi: sinyal hilang 20 detik + pindah jauh")

            time.sleep(20)
            lat += 0.05

        pipe.feed(
            lat + random.gauss(0, 0.000008),
            lon + random.gauss(0, 0.000008),
            8.0,
            time.time()
        )

        time.sleep(1)


if __name__ == "__main__":
    try:
        import jnius
    except ImportError:
        run_desktop()
    else:
        run_android()
>>>>>>> upstream/main
