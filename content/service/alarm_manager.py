<<<<<<< HEAD
"""Pengingat makan memakai notifikasi lokal terjadwal (flet-notifications).

Pengganti AlarmClock intent di versi Kivy. Notifikasi berulang setiap hari
pada jam yang sama (DateTimeComponents.TIME) dan dipulihkan otomatis setelah
reboot oleh plugin.
"""
import zlib
from datetime import datetime, timedelta

import flet_notifications as fn

CHANNEL_ID = "jagjag_meal"


class AlarmManager:
    notifications = None  # diisi App saat start
=======
from collections import deque

from kivy.clock import Clock
from kivy.utils import platform


class AlarmManager:
    GAP = 0.8

    _queue = deque()
    _event = None
>>>>>>> upstream/main

    @staticmethod
    def label(name, hhmm):
        return f"Waktunya makan: {name} ({hhmm})"

<<<<<<< HEAD
    @staticmethod
    def notif_id(name, hhmm) -> int:
        return zlib.crc32(f"{name}|{hhmm}".encode("utf-8")) & 0x7FFFFFFF

    @staticmethod
    def next_occurrence(hhmm, now=None) -> datetime:
        now = now or datetime.now()
        hour, minute = map(int, hhmm.split(":"))
        when = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if when <= now:
            when += timedelta(days=1)
        return when

    @classmethod
    def _options(cls):
        return fn.NotificationOptions(
            android=fn.AndroidOptions(
                channel=fn.NotificationChannel(
                    id=CHANNEL_ID,
                    name="Pengingat makan",
                    description="Pengingat jadwal makan harian",
                    importance=fn.AndroidImportance.HIGH,
                ),
                priority=fn.AndroidPriority.HIGH,
            )
        )

    @classmethod
    async def schedule(cls, name, times) -> bool:
        svc = cls.notifications
        if svc is None:
            return False

        try:
            exact = await svc.can_schedule_exact_alarms()
        except Exception:
            exact = False
        mode = (fn.AndroidScheduleMode.EXACT_ALLOW_WHILE_IDLE if exact
                else fn.AndroidScheduleMode.INEXACT_ALLOW_WHILE_IDLE)

        ok = True
        for hhmm in times:
            try:
                await svc.schedule(
                    cls.notif_id(name, hhmm),
                    when=cls.next_occurrence(hhmm),
                    title="Waktunya makan",
                    body=cls.label(name, hhmm),
                    match_components=fn.DateTimeComponents.TIME,
                    options=cls._options(),
                    schedule_mode=mode,
                )
            except Exception as e:
                print(f"[alarm] gagal jadwal {name} {hhmm}:", repr(e))
                ok = False
        return ok

    @classmethod
    async def cancel(cls, name, times) -> bool:
        svc = cls.notifications
        if svc is None:
            return False
        ok = True
        for hhmm in times:
            try:
                await svc.cancel(cls.notif_id(name, hhmm))
            except Exception as e:
                print(f"[alarm] gagal batal {name} {hhmm}:", repr(e))
                ok = False
        return ok
=======
    @classmethod
    def schedule(cls, name, times):
        return cls._enqueue([("set", name, t) for t in times])

    @classmethod
    def cancel(cls, name, times):
        return cls._enqueue([("dismiss", name, t) for t in times])

    @classmethod
    def _enqueue(cls, jobs):
        if platform != "android":
            print("[alarm] bukan Android, dilewati:", jobs)
            return False

        cls._queue.extend(jobs)
        if cls._event is None:
            cls._event = Clock.schedule_interval(cls._pump, cls.GAP)
            cls._pump(0)
        return True

    @classmethod
    def _pump(cls, dt):
        if not cls._queue:
            if cls._event:
                cls._event.cancel()
                cls._event = None
            return

        action, name, hhmm = cls._queue.popleft()
        try:
            if action == "set":
                cls._set(name, hhmm)
            else:
                cls._dismiss(name, hhmm)
        except Exception as e:
            print(f"[alarm] gagal {action} {name} {hhmm}:", e)

    @classmethod
    def _set(cls, name, hhmm):
        from jnius import autoclass

        Intent = autoclass("android.content.Intent")
        AlarmClock = autoclass("android.provider.AlarmClock")
        ArrayList = autoclass("java.util.ArrayList")
        Integer = autoclass("java.lang.Integer")
        activity = autoclass("org.kivy.android.PythonActivity").mActivity

        hour, minute = map(int, hhmm.split(":"))
        days = ArrayList()
        for d in range(1, 8):
            days.add(Integer(d))

        intent = Intent(AlarmClock.ACTION_SET_ALARM)
        intent.putExtra(AlarmClock.EXTRA_HOUR, hour)
        intent.putExtra(AlarmClock.EXTRA_MINUTES, minute)
        intent.putExtra(AlarmClock.EXTRA_MESSAGE, cls.label(name, hhmm))
        intent.putExtra(AlarmClock.EXTRA_SKIP_UI, True)
        intent.putIntegerArrayListExtra(AlarmClock.EXTRA_DAYS, days)
        activity.startActivity(intent)

    @classmethod
    def _dismiss(cls, name, hhmm):
        from jnius import autoclass

        Intent = autoclass("android.content.Intent")
        AlarmClock = autoclass("android.provider.AlarmClock")
        activity = autoclass("org.kivy.android.PythonActivity").mActivity

        intent = Intent(AlarmClock.ACTION_DISMISS_ALARM)
        intent.putExtra(AlarmClock.EXTRA_ALARM_SEARCH_MODE,
                        AlarmClock.ALARM_SEARCH_MODE_LABEL)
        intent.putExtra(AlarmClock.EXTRA_MESSAGE, cls.label(name, hhmm))
        activity.startActivity(intent)
>>>>>>> upstream/main
