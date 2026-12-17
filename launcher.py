"""FOX security: лаунчер для Windows.
Вставьте ссылку на браузер и нажмите «Запустить»: браузер откроется в отдельном окне.
Последняя ссылка запоминается."""
import json
import os
import shutil
import subprocess
import sys
import webbrowser
from urllib.parse import urlparse

APP = "FOX security"
DEFAULT_URL = ""  # сюда можно вписать постоянную ссылку, тогда она будет подставляться сама

BG, CARD, FG, DIM, RED, LINE = "#000000", "#101010", "#ffffff", "#9a9a9a", "#ff6b6b", "#2c2c2c"


def config_path():
    base = os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), ".config")
    return os.path.join(base, APP, "launcher.json")


def load_url():
    try:
        with open(config_path(), encoding="utf-8") as f:
            return str(json.load(f).get("url") or "")
    except (OSError, ValueError, AttributeError):
        return ""


def save_url(url):
    try:
        path = config_path()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"url": url}, f)
    except OSError:
        pass


def normalize(raw):
    """Проверяет вставленную ссылку. Возвращает (ссылка, текст ошибки)."""
    t = (raw or "").strip().strip("\"'<>")
    if not t:
        return None, "Вставьте ссылку на браузер"
    if any(c.isspace() for c in t):
        return None, "В ссылке не должно быть пробелов"
    if "://" not in t:
        t = "https://" + t
    try:
        p = urlparse(t)
        host = p.hostname
        p.port
    except ValueError:
        return None, "Ссылка выглядит неправильно"
    if p.scheme not in ("http", "https") or not host:
        return None, "Нужна ссылка вида https://..."
    return t, None


def find_app_browser():
    """Edge есть в каждой Windows 10 и 11, Chrome ставят многие: берём любой из них."""
    found = [shutil.which("msedge"), shutil.which("chrome")]
    for var in ("PROGRAMFILES(X86)", "PROGRAMFILES", "LOCALAPPDATA"):
        base = os.environ.get(var)
        if base:
            found.append(os.path.join(base, "Microsoft", "Edge", "Application", "msedge.exe"))
            found.append(os.path.join(base, "Google", "Chrome", "Application", "chrome.exe"))
    for path in found:
        if path and os.path.isfile(path):
            return path
    return None


def launch(url):
    exe = find_app_browser()
    if exe:
        try:
            subprocess.Popen([exe, "--app=" + url], close_fds=True)  # отдельное окно без панели вкладок
            return True
        except OSError:
            pass
    return bool(webbrowser.open(url))


def resource(name):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)


def main():
    import tkinter as tk

    root = tk.Tk()
    root.title(APP)
    root.configure(bg=BG)
    root.resizable(False, False)
    try:
        root.iconbitmap(resource("icon.ico"))
    except Exception:
        pass

    var = tk.StringVar(value=load_url() or DEFAULT_URL)
    pad = {"padx": 28}

    tk.Label(root, text="FOX security", bg=BG, fg=FG, font=("Segoe UI", 22, "bold")).pack(pady=(26, 2), **pad)
    tk.Label(root, text="Безопасный браузер", bg=BG, fg=DIM, font=("Segoe UI", 11)).pack(**pad)

    tk.Label(root, text="Ссылка на браузер", bg=BG, fg=FG, font=("Segoe UI", 10, "bold"), anchor="w").pack(
        fill="x", pady=(22, 6), **pad)
    entry = tk.Entry(root, textvariable=var, width=44, bg=CARD, fg=FG, insertbackground=FG, relief="flat",
                     font=("Segoe UI", 11), highlightthickness=1, highlightbackground=LINE, highlightcolor=FG)
    entry.pack(fill="x", ipady=8, **pad)

    status = tk.Label(root, text="", bg=BG, fg=DIM, font=("Segoe UI", 9), anchor="w", justify="left", wraplength=400)
    status.pack(fill="x", pady=(8, 0), **pad)

    def say(text, color=DIM):
        status.config(text=text, fg=color)

    def paste():
        try:
            var.set(root.clipboard_get().strip())
            say("")
        except tk.TclError:
            say("Буфер обмена пуст", RED)

    def start(event=None):
        url, err = normalize(var.get())
        if err:
            say(err, RED)
            return
        save_url(url)
        say("Открываю браузер...")
        root.update_idletasks()
        if launch(url):
            root.after(1200, root.destroy)
        else:
            say("Не удалось открыть окно. Скопируйте ссылку в обычный браузер.", RED)

    row = tk.Frame(root, bg=BG)
    row.pack(fill="x", pady=(16, 0), **pad)
    tk.Button(row, text="Вставить", command=paste, bg=CARD, fg=FG, activebackground=LINE, activeforeground=FG,
              relief="flat", font=("Segoe UI", 10, "bold"), padx=16, pady=9, cursor="hand2").pack(side="left")
    tk.Button(row, text="Запустить", command=start, bg=FG, fg="#000000", activebackground="#d8d8d8",
              activeforeground="#000000", relief="flat", font=("Segoe UI", 10, "bold"), padx=26, pady=9,
              cursor="hand2").pack(side="right")

    tk.Label(root, text="Ссылка меняется, если владелец перезапустил сервер. Тогда вставьте новую.",
             bg=BG, fg=DIM, font=("Segoe UI", 9), wraplength=400, justify="left", anchor="w").pack(
        fill="x", pady=(18, 24), **pad)

    root.bind("<Return>", start)
    root.update_idletasks()
    w, h = root.winfo_reqwidth(), root.winfo_reqheight()
    root.geometry("+%d+%d" % ((root.winfo_screenwidth() - w) // 2, (root.winfo_screenheight() - h) // 3))
    entry.focus_set()
    root.mainloop()


if __name__ == "__main__":
    main()
