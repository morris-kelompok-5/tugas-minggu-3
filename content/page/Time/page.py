<<<<<<< HEAD
import flet as ft

from content._components.ui import (
    ACCENT, BG, CARD, ERROR, ICON_BG, MUTED, TEXT, button, card, icon_badge,
    number_filter, outlined_field, txt,
)
from content.config.paths import Paths
from content.service.alarm_manager import AlarmManager

DEFAULT_TIMES = {
    1: ["08:00"],
    2: ["08:00", "18:00"],
    3: ["07:00", "12:00", "19:00"],
    4: ["07:00", "11:00", "15:00", "19:00"],
    5: ["06:00", "10:00", "13:00", "16:00", "20:00"],
}


def validate_schedule(name, frequency, times):
    """Return (None, (name, [HH:MM...])) kalau valid, atau (pesan_error, None)."""
    name = name.strip()
    if not name:
        return "Nama jadwal tidak boleh kosong.", None
    if not frequency.isdigit():
        return "Frekuensi harus berupa angka.", None
    count = int(frequency)
    if count not in DEFAULT_TIMES:
        return "Frekuensi harus antara 1 sampai 5.", None

    raw = [v.strip() for v in times.split(",")]
    if len(raw) != count:
        return f"Jumlah jam harus {count}, pisahkan dengan koma.", None

    result = []
    for value in raw:
        try:
            hour, minute = map(int, value.split(":"))
        except ValueError:
            return f"Format jam '{value}' salah (gunakan HH:MM).", None
        if not (0 <= hour <= 23 and 0 <= minute <= 59):
            return f"Jam '{value}' tidak valid.", None
        result.append(f"{hour:02d}:{minute:02d}")

    if len(set(result)) != len(result):
        return "Ada jam yang sama, setiap jam harus berbeda.", None
    return None, (name, result)


def _chip(text):
    return ft.Container(
        bgcolor=ICON_BG, border_radius=16,
        padding=ft.Padding.only(left=10, right=12, top=6, bottom=6),
        content=ft.Row([ft.Icon(ft.Icons.ACCESS_TIME, size=16, color=ACCENT),
                        txt(text, weight=ft.FontWeight.BOLD)],
                       spacing=4, tight=True),
    )


class TimePage:
    def __init__(self, ctx):
        self.ctx = ctx
        self.schedules = []
        self.list = ft.Column(spacing=12, scroll=ft.ScrollMode.AUTO, expand=True)
        self.empty = ft.Container(
            padding=ft.Padding.only(top=48),
            content=ft.Column([
                ft.Icon(ft.Icons.RESTAURANT, size=72, color=ICON_BG),
                txt("Belum ada jadwal makan", size=16, weight=ft.FontWeight.W_500,
                    align=ft.TextAlign.CENTER),
                txt("Tekan tombol Tambah untuk membuat jadwal pertamamu",
                    color=MUTED, align=ft.TextAlign.CENTER),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10),
        )

        header = card(ft.Row([
            ft.Column([txt("Jadwal Makan", size=24, weight=ft.FontWeight.W_500),
                       txt("Atur pengingat waktu makan harianmu", color=MUTED)],
                      spacing=4, expand=True),
            button("Tambah", self._open_add, icon=ft.Icons.ADD),
        ]), radius=28)

        self.view = ft.Container(
            bgcolor=BG, expand=True, padding=16,
            content=ft.Column([header, self.empty, self.list], spacing=16, expand=True),
        )

    async def on_enter(self):
        self._load()
        self._refresh()

    async def on_leave(self):
        pass

    def _load(self):
        data = Paths.read_json(Paths.SCHEDULES)
        self.schedules = data if isinstance(data, list) else []

    def _save(self):
        Paths.write_json(self.schedules, Paths.SCHEDULES)

    def _refresh(self):
        self.empty.visible = not self.schedules
        self.list.controls = [self._schedule_card(i, s) for i, s in enumerate(self.schedules)]
        self.view.update()

    def _schedule_card(self, index, schedule):
        times = schedule["times"]

        async def delete(e, i=index):
            await self._delete(i)

        return card(ft.Column([
            ft.Row([
                icon_badge(ft.Icons.RESTAURANT, size=44, icon_size=22, radius=22),
                ft.Column([txt(schedule["name"], size=16, weight=ft.FontWeight.W_500),
                           txt(f"{len(times)}x makan sehari", color=MUTED)],
                          spacing=0, expand=True),
                ft.IconButton(ft.Icons.DELETE_OUTLINE, icon_color=ERROR, on_click=delete),
            ], spacing=12),
            ft.Row([_chip(t) for t in times], wrap=True, spacing=8, run_spacing=8),
        ], spacing=12), padding=16, radius=20)

    # ---------------- dialog tambah ----------------

    def _open_add(self, e):
        page = self.ctx.page
        name = outlined_field("Nama jadwal", "Jadwal Makan")
        freq = outlined_field("Frekuensi makan per hari (1-5)", "3",
                              keyboard_type=ft.KeyboardType.NUMBER,
                              input_filter=ft.InputFilter(regex_string=r"[0-9]*", allow=True))
        times = outlined_field("Jam (contoh: 07:00, 12:00, 19:00)",
                               ", ".join(DEFAULT_TIMES[3]))
        error = txt("", color=ERROR)

        def freq_changed(e):
            if freq.value.isdigit() and int(freq.value) in DEFAULT_TIMES:
                times.value = ", ".join(DEFAULT_TIMES[int(freq.value)])
                times.update()

        freq.on_change = freq_changed

        async def submit(e):
            err, parsed = validate_schedule(name.value, freq.value, times.value)
            if err:
                error.value = err
                error.update()
                return
            n, ts = parsed
            self.schedules.append({"name": n, "times": ts})
            self._save()
            await AlarmManager.schedule(n, ts)
            page.pop_dialog()
            self._refresh()

        page.show_dialog(ft.AlertDialog(
            modal=True, scrollable=True, bgcolor=BG,
            title=ft.Text("Tambah Jadwal Makan"),
            content=ft.Column([
                name, freq, times,
                txt("Waktu otomatis dapat kamu ubah secara manual.", color=MUTED, size=12),
                error,
            ], tight=True, spacing=14, width=320),
            actions=[ft.TextButton("Batal", on_click=lambda e: page.pop_dialog()),
                     button("Simpan", submit, icon=ft.Icons.CHECK)],
        ))

    async def _delete(self, index):
        if 0 <= index < len(self.schedules):
            s = self.schedules.pop(index)
            await AlarmManager.cancel(s["name"], s["times"])
            self._save()
            self._refresh()
=======
from kivy.lang import Builder
from kivy.properties import (
    BooleanProperty,
    ListProperty,
    NumericProperty,
    ObjectProperty,
    StringProperty,
)
from kivy.uix.modalview import ModalView

from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.relativelayout import MDRelativeLayout  # noqa: F401 (dipakai di .kv)
from kivymd.uix.gridlayout import MDGridLayout  # noqa: F401
from kivymd.uix.label import MDLabel, MDIcon  # noqa: F401
from kivymd.uix.textfield import MDTextField  # noqa: F401
from kivymd.uix.button import MDButton, MDButtonText, MDButtonIcon  # noqa: F401
from kivymd.uix.button import MDIconButton  # noqa: F401
from kivymd.uix.scrollview import MDScrollView  # noqa: F401

from content.util.paths import Paths
from content.service.alarm_manager import AlarmManager


class TimeChip(MDBoxLayout):
    text = StringProperty()


class ScheduleCard(MDBoxLayout):
    title = StringProperty()
    times = ListProperty()
    index = NumericProperty(0)
    screen = ObjectProperty()

    def on_kv_post(self, base_widget):
        for value in self.times:
            self.ids.chips.add_widget(TimeChip(text=value))


class AddScheduleModal(ModalView):
    screen = ObjectProperty()

    def on_kv_post(self, base_widget):
        self.ids.time_input.text = ", ".join(self.screen.DEFAULT_TIMES[3])

    def update_times(self, value):
        if value.isdigit():
            count = int(value)

            if count in self.screen.DEFAULT_TIMES:
                self.ids.time_input.text = ", ".join(
                    self.screen.DEFAULT_TIMES[count]
                )

    def submit(self):
        self.screen.add_schedule(
            self.ids.name_input.text,
            self.ids.frequency_input.text,
            self.ids.time_input.text,
            self,
            self.ids.error_label
        )


class Time(MDScreen):

    DEFAULT_TIMES = {
        1: ["08:00"],
        2: ["08:00", "18:00"],
        3: ["07:00", "12:00", "19:00"],
        4: ["07:00", "11:00", "15:00", "19:00"],
        5: ["06:00", "10:00", "13:00", "16:00", "20:00"]
    }

    empty = BooleanProperty(True)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.schedules = []
        self.load_schedules()

    def on_enter(self, *args):
        self.load_schedules()
        self.refresh_schedules()

    def load_schedules(self):
        data = Paths.read_json(Paths.SCHEDULES)

        self.schedules = data if isinstance(data, list) else []

    def save_schedules(self):
        Paths.write_json(self.schedules, Paths.SCHEDULES)

    def refresh_schedules(self):
        container = self.ids.schedule_list
        container.clear_widgets()

        self.empty = not self.schedules

        for index, schedule in enumerate(self.schedules):
            container.add_widget(
                ScheduleCard(
                    title=schedule["name"],
                    times=schedule["times"],
                    index=index,
                    screen=self
                )
            )

    def open_add_modal(self):
        AddScheduleModal(screen=self).open()

    def add_schedule(self, name, frequency, times, modal, error_label=None):
        def fail(message):
            if error_label is not None:
                error_label.text = message

        name = name.strip()

        if not name:
            return fail("Nama jadwal tidak boleh kosong.")

        if not frequency.isdigit():
            return fail("Frekuensi harus berupa angka.")

        count = int(frequency)

        if count not in self.DEFAULT_TIMES:
            return fail("Frekuensi harus antara 1 sampai 5.")

        raw_list = [
            value.strip()
            for value in times.split(",")
        ]

        if len(raw_list) != count:
            return fail(f"Jumlah jam harus {count}, pisahkan dengan koma.")

        time_list = []
        for value in raw_list:
            try:
                hour, minute = map(int, value.split(":"))

                if not (0 <= hour <= 23 and 0 <= minute <= 59):
                    return fail(f"Jam '{value}' tidak valid.")

            except ValueError:
                return fail(f"Format jam '{value}' salah (gunakan HH:MM).")

            time_list.append(f"{hour:02d}:{minute:02d}")  # "7:0" -> "07:00"

        if len(set(time_list)) != len(time_list):
            return fail("Ada jam yang sama, setiap jam harus berbeda.")

        self.schedules.append({
            "name": name,
            "times": time_list
        })

        self.save_schedules()
        AlarmManager.schedule(name, time_list)
        self.refresh_schedules()
        modal.dismiss()

    def delete_schedule(self, index):
        if 0 <= index < len(self.schedules):
            schedule = self.schedules.pop(index)
            AlarmManager.cancel(schedule["name"], schedule["times"])
            self.save_schedules()
            self.refresh_schedules()


Builder.load_file(Paths.file("page", "Time", "page.kv"))
>>>>>>> upstream/main
