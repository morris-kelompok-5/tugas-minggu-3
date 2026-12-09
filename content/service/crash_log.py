<<<<<<< HEAD
"""Log crash sederhana (file teks). Salin/kirim dilakukan di layer UI."""
import re
import time

from content.config.paths import Paths

=======
import os
import re
import time

>>>>>>> upstream/main
MAX_CHARS = 200000
MAX_SHARE_CHARS = 100000


<<<<<<< HEAD
def file_path() -> str:
    return Paths.database(Paths.CRASH)


def read() -> str:
=======
def file_path():
    base = os.environ.get("ANDROID_PRIVATE") or os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    )
    return os.path.join(base, "crash.log")


def read():
>>>>>>> upstream/main
    try:
        with open(file_path(), encoding="utf-8") as f:
            return f.read()
    except Exception:
        return ""


<<<<<<< HEAD
def append(text) -> None:
=======
def append(text):
>>>>>>> upstream/main
    entry = "===== {} =====\n{}\n\n".format(
        time.strftime("%Y-%m-%d %H:%M:%S"), str(text).rstrip()
    )
    data = (read() + entry)[-MAX_CHARS:]

    if not data.startswith("===== "):
        cut = data.find("\n===== ")
        data = data[cut + 1:] if cut != -1 else entry

    try:
        with open(file_path(), "w", encoding="utf-8") as f:
            f.write(data)
    except Exception:
        pass


<<<<<<< HEAD
def read_entries() -> list:
=======
def read_entries():
>>>>>>> upstream/main
    parts = re.split(r"(?m)^(?=[=]{5} )", read())
    return [p.strip("\n") for p in parts if p.strip()]


<<<<<<< HEAD
def clear() -> None:
    try:
        import os
=======
def clear():
    try:
>>>>>>> upstream/main
        os.remove(file_path())
    except Exception:
        pass


<<<<<<< HEAD
# ---------------------------------------------------------------------
# Deteksi sesi sebelumnya yang mati diam-diam (dibunuh OS / OOM / native crash)
# ---------------------------------------------------------------------

END_MARKERS = ("[CLEAN EXIT]", "[MAIN]", "[THREAD]", "[ASYNC]", "[FLET]", "[SYSEXIT]", "Traceback")


def check_previous_session() -> None:
    tail = read()[-20000:]
    start = tail.rfind("[SESSION START]")
    if start == -1:
        return
    if not any(m in tail[start:] for m in END_MARKERS):
        append(
            "[WARNING] Sesi sebelumnya BERAKHIR TANPA JEJAK. Kemungkinan: dibunuh OS "
            "(OOM/battery optimization) atau native crash."
        )


def install_hooks() -> None:
    import sys
    import threading
    import traceback

    def main_hook(t, v, tb):
        append("[MAIN]\n" + "".join(traceback.format_exception(t, v, tb)))

    def thread_hook(args):
        append("[THREAD]\n" + "".join(
            traceback.format_exception(args.exc_type, args.exc_value, args.exc_traceback)))

    sys.excepthook = main_hook
    threading.excepthook = thread_hook


def install_loop_hook(loop) -> None:
    def handler(_loop, context):
        exc = context.get("exception")
        text = context.get("message", "")
        if exc:
            import traceback
            text += "\n" + "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))
        append("[ASYNC]\n" + text)

    loop.set_exception_handler(handler)
=======
def copy_text(text):
    try:
        from kivy.core.clipboard import Clipboard

        Clipboard.copy(text)
        return True
    except Exception:
        return False


def share_text(text):
    try:
        from kivy.utils import platform

        if platform != "android":
            return False

        from jnius import autoclass

        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        Intent = autoclass("android.content.Intent")
        String = autoclass("java.lang.String")

        intent = Intent()
        intent.setAction(Intent.ACTION_SEND)
        intent.putExtra(Intent.EXTRA_SUBJECT, String("Crash log JAGJAG"))
        intent.putExtra(Intent.EXTRA_TEXT, String(text[-MAX_SHARE_CHARS:]))
        intent.setType("text/plain")

        chooser = Intent.createChooser(intent, String("Kirim crash log"))
        PythonActivity.mActivity.startActivity(chooser)
        return True
    except Exception as e:
        print("[crash_log] share gagal:", e)
        return False
>>>>>>> upstream/main
