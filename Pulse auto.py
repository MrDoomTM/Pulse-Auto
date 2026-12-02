import sys, os, json, time, threading, traceback, random, math, ctypes
from datetime import datetime, timedelta

try:
    import tkinter as tk
    from tkinter import messagebox, filedialog, colorchooser, scrolledtext
except Exception as e:
    print("tkinter:", e); sys.exit(1)

try:
    import win32gui, win32api, win32con, win32process
except ImportError:
    print("pip install pywin32"); sys.exit(1)

try:
    import psutil; HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False

try:
    from PIL import Image, ImageTk, ImageEnhance, ImageFilter, ImageDraw
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

try:
    import keyboard; HAS_KEYBOARD = True
except ImportError:
    HAS_KEYBOARD = False

try:
    import winsound; HAS_SOUND = True
except ImportError:
    HAS_SOUND = False

try:
    import pystray
    from pystray import MenuItem, Menu
    HAS_TRAY = True
except ImportError:
    HAS_TRAY = False

SETTINGS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pulse_settings.json")
STATS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pulse_stats.json")

# Темы — с более мягкими border
THEMES = {
    "dark":   {"name":"Тёмная","bg":"#0b0b0e","card":"#131318","card2":"#191921","fg":"#e8e8ef","muted":"#6a6a7a",
               "btn":"#1e1e26","btn_hover":"#2a2a34","entry":"#0f0f14","accent":"#5b9dff",
               "border":"#1e1e26","track":"#0b0b0e","danger":"#e53935","success":"#3ddc84","warning":"#ffb300"},
    "green":  {"name":"Зелёная","bg":"#0a1210","card":"#0f1e18","card2":"#142a20","fg":"#c8f0d8","muted":"#5a8a72",
               "btn":"#173a28","btn_hover":"#205038","entry":"#060d0a","accent":"#3ddc84",
               "border":"#173a28","track":"#0a1210","danger":"#e53935","success":"#3ddc84","warning":"#ffb300"},
    "red":    {"name":"Красная","bg":"#120a0a","card":"#1e1010","card2":"#2a1616","fg":"#ffb0b0","muted":"#8a5a5a",
               "btn":"#3a1818","btn_hover":"#502424","entry":"#0a0606","accent":"#ff5252",
               "border":"#3a1818","track":"#120a0a","danger":"#ff5252","success":"#3ddc84","warning":"#ffb300"},
    "light":  {"name":"Белая","bg":"#f2f2f5","card":"#ffffff","card2":"#f8f8fa","fg":"#1a1a24","muted":"#7a7a8a",
               "btn":"#e8e8ec","btn_hover":"#d8d8dc","entry":"#ffffff","accent":"#1976d2",
               "border":"#e4e4e8","track":"#f2f2f5","danger":"#d32f2f","success":"#2e7d32","warning":"#f57c00"},
    "blue":   {"name":"Синяя","bg":"#0a0e16","card":"#0f1824","card2":"#141f30","fg":"#c8ddf0","muted":"#5a7a9a",
               "btn":"#172a42","btn_hover":"#203a5a","entry":"#060a12","accent":"#4d9eff",
               "border":"#172a42","track":"#0a0e16","danger":"#e53935","success":"#3ddc84","warning":"#ffb300"},
    "purple": {"name":"Фиолетовая","bg":"#0e0a16","card":"#161022","card2":"#1e1430","fg":"#e0c8f0","muted":"#7a5a9a",
               "btn":"#28163e","btn_hover":"#3a2056","entry":"#08050e","accent":"#b96dff",
               "border":"#28163e","track":"#0e0a16","danger":"#e53935","success":"#3ddc84","warning":"#ffb300"},
    "orange": {"name":"Оранжевая","bg":"#160d04","card":"#20160a","card2":"#2c200e","fg":"#ffd8a8","muted":"#9a7a4a",
               "btn":"#3e2a10","btn_hover":"#563a18","entry":"#0e0803","accent":"#ff8c1a",
               "border":"#3e2a10","track":"#160d04","danger":"#e53935","success":"#3ddc84","warning":"#ffb300"},
    "sunset": {"name":"Закат","bg":"#160a10","card":"#20101a","card2":"#2c1624","fg":"#ffc8b8","muted":"#9a6a6a",
               "btn":"#3e1a2c","btn_hover":"#54243c","entry":"#0e060a","accent":"#ff6b6b",
               "border":"#3e1a2c","track":"#160a10","danger":"#ff5252","success":"#3ddc84","warning":"#ffb300"},
    "ocean":  {"name":"Океан","bg":"#041218","card":"#0a1c24","card2":"#0e2630","fg":"#a8e8f0","muted":"#4a7a85",
               "btn":"#0e3a48","btn_hover":"#155464","entry":"#020a0e","accent":"#20d4e8",
               "border":"#0e3a48","track":"#041218","danger":"#e53935","success":"#3ddc84","warning":"#ffb300"},
    "pink":   {"name":"Розовая","bg":"#160814","card":"#20101c","card2":"#2c1628","fg":"#ffc8e8","muted":"#9a6a8a",
               "btn":"#3e1a32","btn_hover":"#54244a","entry":"#0e040c","accent":"#ff5ccc",
               "border":"#3e1a32","track":"#160814","danger":"#e53935","success":"#3ddc84","warning":"#ffb300"},
    "cyber":  {"name":"Киберпанк","bg":"#080808","card":"#0e0e16","card2":"#14141e","fg":"#e0e0f0","muted":"#7a7a90",
               "btn":"#16162a","btn_hover":"#20203a","entry":"#060608","accent":"#00ffc8",
               "border":"#16162a","track":"#080808","danger":"#ff0066","success":"#00ffc8","warning":"#ffcc00"},
    "forest": {"name":"Лес","bg":"#080f06","card":"#0e1a0c","card2":"#142414","fg":"#c8e8b0","muted":"#5a8050",
               "btn":"#163814","btn_hover":"#205a1e","entry":"#04080a","accent":"#8fdc3d",
               "border":"#163814","track":"#080f06","danger":"#e53935","success":"#8fdc3d","warning":"#ffb300"},
}

KEY_OPTIONS = {"Space": win32con.VK_SPACE, "W":0x57, "A":0x41, "S":0x53, "D":0x44,
               "Shift": win32con.VK_SHIFT, "Ctrl": win32con.VK_CONTROL,
               "E":0x45, "Q":0x51, "R":0x52, "F":0x46}


def is_winter():
    return time.localtime().tm_mon in (12, 1, 2)


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


# ============================================================
# SNOW OVERLAY (без изменений, только компактнее)
# ============================================================
class SnowOverlay:
    def __init__(self, root):
        self.root = root
        self.win = tk.Toplevel(root)
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)
        try: self.win.attributes("-transparentcolor", "#010101")
        except Exception: pass
        try: self.win.attributes("-alpha", 0.96)
        except Exception: pass
        self.canvas = tk.Canvas(self.win, bg="#010101", highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True)
        self.flakes = []; self.running = False; self.after_id = None
        self.images = {}; self._t = 0
        self._gen_images()
        self._make_clickthrough()
        self._sync_geometry()
        root.bind("<Configure>", self._on_root_configure, add="+")
        self.win.withdraw()

    def _gen_images(self):
        if not HAS_PIL: return
        for size in (3, 4, 6, 8, 10, 14, 18, 24, 30):
            self.images[f"dot_{size}"] = self._make_dot(size)
        for size in (10, 14, 20, 26):
            self.images[f"star_{size}"] = self._make_star(size)
        for size in (12, 18, 24):
            self.images[f"sparkle_{size}"] = self._make_sparkle(size)

    def _make_dot(self, size):
        s = size * 4
        img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        cx, cy = s // 2, s // 2
        for r in range(int(size * 1.6), 0, -1):
            a = int(70 * (1 - r / (size * 1.6)))
            draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(210, 225, 255, a))
        for r in range(int(size * 0.7), 0, -1):
            a = int(255 * (1 - r / (size * 0.7)))
            draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, a))
        img = img.filter(ImageFilter.GaussianBlur(size * 0.4))
        return ImageTk.PhotoImage(img)

    def _make_star(self, size):
        s = size * 4
        img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        glow = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        cx, cy = s // 2, s // 2
        for r in range(size, 0, -1):
            a = int(110 * (1 - r / size))
            gd.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(200, 220, 255, a))
        glow = glow.filter(ImageFilter.GaussianBlur(size * 0.4))
        img = Image.alpha_composite(img, glow)
        draw = ImageDraw.Draw(img)
        for angle in range(0, 360, 60):
            rad = math.radians(angle)
            x2 = cx + int(size * 0.9 * math.cos(rad)); y2 = cy + int(size * 0.9 * math.sin(rad))
            draw.line((cx, cy, x2, y2), fill=(255, 255, 255, 230), width=max(1, size // 6))
            for sub in (-30, 30):
                sr = math.radians(angle + sub)
                mx = cx + int(size * 0.5 * math.cos(rad)); my = cy + int(size * 0.5 * math.sin(rad))
                ex = mx + int(size * 0.32 * math.cos(sr)); ey = my + int(size * 0.32 * math.sin(sr))
                draw.line((mx, my, ex, ey), fill=(255, 255, 255, 180), width=max(1, size // 8))
        img = img.filter(ImageFilter.GaussianBlur(0.6))
        return ImageTk.PhotoImage(img)

    def _make_sparkle(self, size):
        s = size * 4
        img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img); cx, cy = s // 2, s // 2
        for angle in (0, 90):
            rad = math.radians(angle)
            x2 = cx + int(size * 0.9 * math.cos(rad)); y2 = cy + int(size * 0.9 * math.sin(rad))
            x3 = cx - int(size * 0.9 * math.cos(rad)); y3 = cy - int(size * 0.9 * math.sin(rad))
            draw.line((x3, y3, x2, y2), fill=(255, 255, 255, 255), width=max(1, size // 5))
        for r in range(size // 2, 0, -1):
            a = int(255 * (1 - r / (size // 2)))
            draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, a))
        img = img.filter(ImageFilter.GaussianBlur(size * 0.12))
        return ImageTk.PhotoImage(img)

    def _make_clickthrough(self):
        try:
            GWL_EXSTYLE = -20; WS_EX_LAYERED = 0x80000; WS_EX_TRANSPARENT = 0x20
            WS_EX_TOOLWINDOW = 0x80; WS_EX_NOACTIVATE = 0x08000000
            hwnd = self.win.winfo_id(); user32 = ctypes.windll.user32
            styles = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            user32.SetWindowLongW(hwnd, GWL_EXSTYLE,
                                   styles | WS_EX_LAYERED | WS_EX_TRANSPARENT
                                   | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE)
        except Exception: pass

    def _sync_geometry(self):
        try:
            x = self.root.winfo_rootx(); y = self.root.winfo_rooty()
            w = self.root.winfo_width(); h = self.root.winfo_height()
            if w > 10 and h > 10:
                self.win.geometry(f"{w}x{h}+{x}+{y}")
        except Exception: pass

    def _on_root_configure(self, e):
        if e.widget == self.root: self._sync_geometry()

    def start(self, intensity):
        self.stop()
        count = {"off": 0, "light": 40, "medium": 120, "heavy": 240}.get(intensity, 0)
        if count == 0 or not self.images:
            try: self.win.withdraw()
            except Exception: pass
            return
        self._sync_geometry()
        try:
            self.win.deiconify(); self.win.lift()
        except Exception: pass
        self.running = True
        try:
            w = max(self.win.winfo_width(), 1280); h = max(self.win.winfo_height(), 920)
        except Exception: w, h = 1280, 920
        for _ in range(count): self._create_flake(w, h)
        self._update()

    def _create_flake(self, w, h):
        r = random.random()
        if r < 0.55:
            layer="far"; kind="dot"; sizes=[3,4,6]; speed_rng=(0.2,0.6)
        elif r < 0.9:
            layer="mid"; kind=random.choices(["dot","star"],weights=[3,1])[0]
            sizes=[6,8,10] if kind=="dot" else [10,14]; speed_rng=(0.6,1.3)
        else:
            layer="near"; kind=random.choices(["star","sparkle","dot"],weights=[2,2,1])[0]
            sizes={"star":[14,20,26],"sparkle":[12,18,24],"dot":[18,24,30]}[kind]; speed_rng=(1.3,2.5)
        size = random.choice(sizes); img = self.images[f"{kind}_{size}"]
        x = random.uniform(0, w); y = random.uniform(-h, h)
        try:
            fid = self.canvas.create_image(x, y, image=img, anchor="center")
            self.flakes.append({"id": fid, "x": x, "y": y,
                                "speed": random.uniform(*speed_rng),
                                "drift": random.uniform(-0.3, 0.3),
                                "phase": random.uniform(0, 6.28),
                                "sway": random.uniform(0.2, 1.5) * (1 if layer=="near" else 0.5),
                                "freq": random.uniform(0.02, 0.06), "layer": layer})
        except Exception: pass

    def _update(self):
        if not self.running: return
        try:
            w = self.canvas.winfo_width(); h = self.canvas.winfo_height()
        except Exception:
            self.after_id = self.win.after(33, self._update); return
        if w <= 1 or h <= 1:
            self.after_id = self.win.after(33, self._update); return
        self._t += 0.05
        wind = (math.sin(self._t*0.3)*0.5 + math.sin(self._t*0.7)*0.3 + math.sin(self._t*1.4)*0.15) * 1.8
        wf = {"far": 0.4, "mid": 0.7, "near": 1.0}
        for f in self.flakes:
            f["y"] += f["speed"]; f["phase"] += f["freq"]
            f["x"] += math.sin(f["phase"])*f["sway"] + f["drift"] + wind*wf[f["layer"]]
            if f["y"] > h+30:
                f["y"] = random.uniform(-80,-20); f["x"] = random.uniform(0,w)
            if f["x"] < -40: f["x"] = w+20
            if f["x"] > w+40: f["x"] = -20
            try: self.canvas.coords(f["id"], f["x"], f["y"])
            except Exception: pass
        self.after_id = self.win.after(33, self._update)

    def stop(self):
        self.running = False
        if self.after_id:
            try: self.win.after_cancel(self.after_id)
            except Exception: pass
            self.after_id = None
        for f in self.flakes:
            try: self.canvas.delete(f["id"])
            except Exception: pass
        self.flakes = []
        try: self.win.withdraw()
        except Exception: pass


class HotkeyManager:
    def __init__(self, on_start, on_stop):
        self.on_start, self.on_stop = on_start, on_stop
        self.thread = None; self.running = False
        self.use_keyboard = HAS_KEYBOARD
        self._handles = []; self._ids = {}
        self.status_msg = ""; self.method = "none"

    def start(self, bs, bt):
        self.stop(); self.running = True
        self.status_msg = ""; self.method = "none"
        if self.use_keyboard: self._start_keyboard(bs, bt)
        else: self._start_win32(bs, bt)

    def _start_keyboard(self, bs, bt):
        try:
            if bs: self._handles.append(keyboard.add_hotkey(bs, self._wrap(self.on_start), suppress=False))
            if bt: self._handles.append(keyboard.add_hotkey(bt, self._wrap(self.on_stop), suppress=False))
            self.method = "keyboard"; self.status_msg = f"✓ {bs} / {bt}"
        except Exception as e:
            self.status_msg = f"⚠ {e} → Win32"
            self.use_keyboard = False; self._start_win32(bs, bt)

    def _wrap(self, fn):
        def inner():
            try: fn()
            except Exception: pass
        return inner

    def _start_win32(self, bs, bt):
        self.method = "win32"
        self.thread = threading.Thread(target=self._loop_win32, args=(bs, bt), daemon=True)
        self.thread.start()
        self.status_msg = f"⚠ Win32: {bs} / {bt}"

    def stop(self):
        self.running = False
        if self.use_keyboard:
            for h in list(self._handles):
                try: keyboard.remove_hotkey(h)
                except Exception: pass
            self._handles.clear()
        if self.thread and self.thread.is_alive():
            try: win32api.PostThreadMessage(self.thread.ident, win32con.WM_QUIT, 0, 0)
            except Exception: pass
        self.thread = None

    def parse(self, s):
        parts = [p.strip() for p in s.split("+") if p.strip()]
        if not parts: return False
        for p in parts:
            pl = p.lower()
            if pl in ("ctrl", "alt", "shift"): continue
            if len(p) == 1 and p.upper() in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789": continue
            if pl.startswith("f") and pl[1:].isdigit() and 1 <= int(pl[1:]) <= 12: continue
            if pl == "space": continue
            return False
        return True

    def _loop_win32(self, bs, bt):
        try:
            self._ids = {}
            for action, bind in (("start", bs), ("stop", bt)):
                parts = [p.strip() for p in bind.split("+") if p.strip()]
                mods = 0; vk = None
                mm = {"ctrl": win32con.MOD_CONTROL, "alt": win32con.MOD_ALT, "shift": win32con.MOD_SHIFT}
                for p in parts:
                    pl = p.lower()
                    if pl in mm: mods |= mm[pl]
                    elif len(p) == 1 and p.upper() in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789": vk = ord(p.upper())
                    elif pl.startswith("f") and pl[1:].isdigit() and 1 <= int(pl[1:]) <= 12: vk = win32con.VK_F1 + int(pl[1:]) - 1
                    elif pl == "space": vk = win32con.VK_SPACE
                if vk is None: continue
                hid = 100 + len(self._ids)
                try:
                    win32gui.RegisterHotKey(None, hid, mods, vk)
                    self._ids[hid] = action
                except Exception: pass
            while self.running:
                try: msg = win32gui.GetMessage(None, 0, 0)
                except Exception: break
                if not msg: break
                if msg[1] == win32con.WM_HOTKEY:
                    a = self._ids.get(msg[2])
                    if a == "start": self.on_start()
                    elif a == "stop": self.on_stop()
        finally:
            for hid in list(self._ids.keys()):
                try: win32gui.UnregisterHotKey(None, hid)
                except Exception: pass


def do_mouse_click(button="left", click_type="single"):
    if button == "right": d, u = win32con.MOUSEEVENTF_RIGHTDOWN, win32con.MOUSEEVENTF_RIGHTUP
    elif button == "middle": d, u = win32con.MOUSEEVENTF_MIDDLEDOWN, win32con.MOUSEEVENTF_MIDDLEUP
    else: d, u = win32con.MOUSEEVENTF_LEFTDOWN, win32con.MOUSEEVENTF_LEFTUP
    count = {"single": 1, "double": 2, "triple": 3}.get(click_type, 1)
    try:
        for i in range(count):
            win32api.mouse_event(d, 0, 0, 0, 0); time.sleep(0.012)
            win32api.mouse_event(u, 0, 0, 0, 0)
            if i < count - 1: time.sleep(0.04)
    except Exception: pass


def do_key_press(vk):
    try:
        scan = win32api.MapVirtualKey(vk, 0)
        win32api.keybd_event(vk, scan, 0, 0)
        time.sleep(0.05)
        win32api.keybd_event(vk, scan, win32con.KEYEVENTF_KEYUP, 0)
    except Exception: pass


def beep_start():
    if HAS_SOUND:
        try: winsound.Beep(880, 80)
        except Exception: pass


def beep_stop():
    if HAS_SOUND:
        try: winsound.Beep(440, 80)
        except Exception: pass


class PulseAuto:
    def __init__(self, root):
        self.root = root
        self.root.title("Pulse Auto")
        self.root.geometry("1200x900")
        self.root.minsize(1050, 720)
        self.root.configure(bg="#0b0b0e")

        self.running = False; self.target_hwnd = 0
        self.sent_count = 0; self.start_time = 0.0; self.total_count = 0
        self.bg_photo = None; self.bg_preview_photo = None
        self._bg_timer = None; self._pulse_job = None
        self.recording = False; self.recording_target = None
        self.windows = []; self.settings_visible = False
        self._settings_built = False
        self._snapshot = None
        self.colorable = []
        self._wheel_bound = False
        self._last_tab = "Основное"
        self.event_log = []
        self.stats_data = {}
        self.tray_icon = None
        self._tray_thread = None
        self._in_tray = False

        self.settings = {
            "action_type": "single", "key": "Space", "interval": 60.0,
            "click_interval_ms": 50, "mouse_button": "left", "click_type": "single",
            "repeat_mode": "infinite", "repeat_count": 100,
            "hotkey_start": "F6", "hotkey_stop": "F7",
            "duration": 0, "window_hwnd": 0, "window_title": "",
            "background": "", "bg_dim": 0.30, "theme": "dark",
            "snow_intensity": "medium", "snow_ignore_season": False,
            "start_delay": 0, "sound_enabled": False, "total_count": 0,
            "custom_colors": {
                "bg":"#0b0b0e","card":"#131318","card2":"#191921","fg":"#e8e8ef","muted":"#6a6a7a",
                "btn":"#1e1e26","btn_hover":"#2a2a34","entry":"#0f0f14","accent":"#5b9dff",
                "border":"#1e1e26","track":"#0b0b0e","danger":"#e53935","success":"#3ddc84","warning":"#ffb300",
            },
        }
        self.load_settings()
        self.load_stats()
        self.total_count = int(self.settings.get("total_count", 0))

        s = self.settings
        self.action_var = tk.StringVar(value=s.get("action_type","single"))
        self.key_var = tk.StringVar(value=s.get("key","Space"))
        self.interval_var = tk.DoubleVar(value=float(s.get("interval",60.0)))
        self.click_ms_var = tk.IntVar(value=int(s.get("click_interval_ms",50)))
        self.mouse_var = tk.StringVar(value=s.get("mouse_button","left"))
        self.click_type_var = tk.StringVar(value=s.get("click_type","single"))
        self.repeat_mode_var = tk.StringVar(value=s.get("repeat_mode","infinite"))
        self.repeat_count_var = tk.IntVar(value=int(s.get("repeat_count",100)))
        self.duration_var = tk.IntVar(value=int(s.get("duration",0)))
        self.theme_var = tk.StringVar(value=s.get("theme","dark"))
        self.bg_dim_var = tk.DoubleVar(value=float(s.get("bg_dim",0.30)))
        self.bind_start_var = tk.StringVar(value=s.get("hotkey_start","F6"))
        self.bind_stop_var = tk.StringVar(value=s.get("hotkey_stop","F7"))
        self.snow_intensity_var = tk.StringVar(value=s.get("snow_intensity","medium"))
        self.snow_ignore_var = tk.BooleanVar(value=bool(s.get("snow_ignore_season", False)))
        self.start_delay_var = tk.IntVar(value=int(s.get("start_delay",0)))
        self.sound_enabled_var = tk.BooleanVar(value=bool(s.get("sound_enabled",False)))

        self.hotkeys = HotkeyManager(
            on_start=lambda: self.root.after(0, self.start),
            on_stop=lambda: self.root.after(0, self.stop),
        )

        self.build_ui()
        self.apply_theme()
        self.snow = SnowOverlay(self.root)
        self.root.after(200, self._apply_background)
        self.root.after(400, self._auto_snow_start)
        self.root.bind("<Configure>", self._on_resize)
        self.hotkeys.start(self.settings["hotkey_start"], self.settings["hotkey_stop"])
        self.root.after(500, self._update_hotkey_status)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.log_event("Программа запущена", "info")

    # ============================================================
    # ИКОНКА ДЛЯ ТРЕЯ — squircle + молния + pulse-точки
    # ============================================================
    def _build_tray_icon(self):
        if not HAS_PIL: return None
        try:
            size = 256
            img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            C = self.C()
            accent_rgb = hex_to_rgb(C["accent"])

            # Gradient squircle — от accent к darker
            grad = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            gd = ImageDraw.Draw(grad)
            for i in range(size):
                t = i / size
                r = int(accent_rgb[0] * (1 - t * 0.45))
                g = int(accent_rgb[1] * (1 - t * 0.45))
                b = int(accent_rgb[2] * (1 - t * 0.45))
                gd.line([(0, i), (size, i)], fill=(r, g, b, 255))

            # Squircle маска
            mask = Image.new("L", (size, size), 0)
            md = ImageDraw.Draw(mask)
            md.rounded_rectangle((8, 8, size-8, size-8), radius=60, fill=255)
            img.paste(grad, (0, 0), mask)

            # Тонкая внутренняя окантовка (glow)
            border = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            bd = ImageDraw.Draw(border)
            bd.rounded_rectangle((10, 10, size-10, size-10), radius=58,
                                  outline=(255, 255, 255, 60), width=2)
            img = Image.alpha_composite(img, border)

            # Молния — белая, с лёгким свечением
            bolt_layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            bl = ImageDraw.Draw(bolt_layer)
            cx = size // 2
            bolt = [
                (cx + 22, 50),
                (cx - 52, 135),
                (cx - 8, 135),
                (cx - 18, 210),
                (cx + 56, 118),
                (cx + 12, 118),
                (cx + 30, 50),
            ]
            bl.polygon(bolt, fill=(255, 255, 255, 255))
            # Glow вокруг молнии
            glow = bolt_layer.filter(ImageFilter.GaussianBlur(6))
            img = Image.alpha_composite(img, glow)
            img = Image.alpha_composite(img, bolt_layer)

            # Маленькие "pulse" точки в углу (символ пульса/скорости)
            pd = ImageDraw.Draw(img)
            pd.ellipse((size-56, size-56, size-44, size-44), fill=(255, 255, 255, 220))
            pd.ellipse((size-72, size-52, size-64, size-44), fill=(255, 255, 255, 140))
            pd.ellipse((size-82, size-50, size-76, size-44), fill=(255, 255, 255, 80))

            return img.resize((64, 64), Image.Resampling.LANCZOS)
        except Exception as e:
            print("icon:", e); return None

    # ============================================================
    # ЖУРНАЛ И СТАТИСТИКА
    # ============================================================
    def log_event(self, text, etype="info"):
        entry = {"ts": datetime.now().isoformat(timespec="seconds"),
                 "text": text, "type": etype}
        self.event_log.append(entry)
        if len(self.event_log) > 1000: self.event_log = self.event_log[-1000:]
        try: self._append_log_to_widget(entry)
        except Exception: pass

    def _append_log_to_widget(self, entry):
        if not hasattr(self, "log_text"): return
        C = self.C()
        try:
            self.log_text.config(state="normal")
            ts = entry["ts"].replace("T", " ")
            self.log_text.insert("end", f"[{ts}]  ", "ts")
            self.log_text.insert("end", f"{entry['text']}\n", entry["type"])
            self.log_text.config(state="disabled")
            self.log_text.see("end")
        except Exception: pass

    def load_stats(self):
        try:
            if os.path.exists(STATS_FILE):
                with open(STATS_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.event_log = data.get("log", [])
                self.stats_data = data.get("stats", {})
        except Exception:
            self.event_log = []; self.stats_data = {}

    def save_stats(self):
        try:
            with open(STATS_FILE, "w", encoding="utf-8") as f:
                json.dump({"log": self.event_log[-1000:], "stats": self.stats_data},
                          f, ensure_ascii=False, indent=2)
        except Exception: pass

    def _stat_click(self):
        now = datetime.now(); day = now.strftime("%Y-%m-%d"); hour = str(now.hour)
        if day not in self.stats_data: self.stats_data[day] = {"hours": {}}
        d = self.stats_data[day]
        if "hours" not in d: d["hours"] = {}
        d["hours"][hour] = d["hours"].get(hour, 0) + 1
        if len(self.stats_data) > 30:
            keys = sorted(self.stats_data.keys())[-30:]
            self.stats_data = {k: self.stats_data[k] for k in keys}

    def _stats_today(self):
        day = datetime.now().strftime("%Y-%m-%d")
        return sum(self.stats_data.get(day, {}).get("hours", {}).values())

    def _stats_week(self):
        today = datetime.now(); total = 0
        for i in range(7):
            day = (today - timedelta(days=i)).strftime("%Y-%m-%d")
            total += sum(self.stats_data.get(day, {}).get("hours", {}).values())
        return total

    def _draw_chart(self):
        if not hasattr(self, "chart_canvas"): return
        c = self.chart_canvas
        try: c.delete("all")
        except Exception: return
        C = self.C()
        try:
            w = c.winfo_width(); h = c.winfo_height()
        except Exception: return
        if w < 100 or h < 100: return

        pad_l, pad_r, pad_t, pad_b = 36, 12, 18, 22
        cw = w - pad_l - pad_r; ch = h - pad_t - pad_b
        today = datetime.now().strftime("%Y-%m-%d")
        hours = self.stats_data.get(today, {}).get("hours", {})
        max_v = max(hours.values()) if hours else 0
        if max_v == 0: max_v = 4
        bar_w = cw / 24

        for i in range(5):
            y = pad_t + ch * i / 4
            c.create_line(pad_l, y, w - pad_r, y, fill=C["border"], dash=(1, 3))
            val = int(max_v * (4 - i) / 4)
            c.create_text(pad_l - 6, y, text=str(val),
                          fill=C["muted"], font=("Segoe UI", 8), anchor="e")

        for hour in range(24):
            v = hours.get(str(hour), 0)
            bh = (v / max_v) * ch if max_v > 0 else 0
            x1 = pad_l + hour * bar_w + 1
            y1 = pad_t + ch - bh
            x2 = pad_l + (hour + 1) * bar_w - 1
            y2 = pad_t + ch
            if bh > 0:
                c.create_rectangle(x1, y1, x2, y2, fill=C["accent"], outline="")
            if hour % 4 == 0:
                c.create_text(pad_l + hour * bar_w + bar_w / 2,
                              h - 10, text=f"{hour:02d}",
                              fill=C["muted"], font=("Segoe UI", 8))

        total = sum(hours.values())
        c.create_text(w // 2, 8, text=f"{total} кликов сегодня",
                      fill=C["muted"], font=("Segoe UI", 8))

    def _refresh_stats_ui(self):
        try:
            if hasattr(self, "stat_today"):
                self.stat_today.config(text=str(self._stats_today()))
                self.stat_week.config(text=str(self._stats_week()))
                self.stat_all.config(text=str(self.total_count))
            self._draw_chart()
        except Exception: pass

    # ============================================================
    # ТРЕЙ
    # ============================================================
    def minimize_to_tray(self):
        if not HAS_TRAY:
            messagebox.showwarning("Трей",
                "pystray не установлен.\n\nУстановите: pip install pystray")
            return
        if self._in_tray: return
        try:
            if self.tray_icon is None:
                img = self._build_tray_icon()
                if img is None: return
                menu = Menu(
                    MenuItem("Показать", self._tray_show, default=True),
                    MenuItem("Старт", lambda *_: self.root.after(0, self.start)),
                    MenuItem("Стоп", lambda *_: self.root.after(0, self.stop)),
                    Menu.SEPARATOR,
                    MenuItem("Выход", self._tray_quit),
                )
                self.tray_icon = pystray.Icon("PulseAuto", img, "Pulse Auto", menu)
                self._tray_thread = threading.Thread(target=self.tray_icon.run, daemon=True)
                self._tray_thread.start()
            self.root.withdraw()
            self._in_tray = True
            self.log_event("Свёрнуто в трей", "info")
        except Exception as e: print("tray:", e)

    def _tray_show(self, icon=None, item=None):
        try: self.root.after(0, self._show_window)
        except Exception: pass

    def _tray_quit(self, icon=None, item=None):
        try: self.root.after(0, self._quit_from_tray)
        except Exception: pass

    def _show_window(self):
        try:
            self.root.deiconify(); self.root.lift(); self.root.focus_force()
            self._in_tray = False
            self.log_event("Показано из трея", "info")
        except Exception: pass

    def _quit_from_tray(self):
        try:
            self.stop(); self.hotkeys.stop(); self.save_to_file(); self.save_stats()
            if self.tray_icon:
                try: self.tray_icon.stop()
                except Exception: pass
            try: self.snow.stop()
            except Exception: pass
            self.root.destroy()
        except Exception: pass

    # ============================================================
    # ЗАГРУЗКА
    # ============================================================
    def _auto_snow_start(self):
        if not self._snow_allowed():
            self.settings["snow_intensity"] = "off"; self.snow_intensity_var.set("off"); return
        self.snow.start(self.settings.get("snow_intensity","medium"))

    def _snow_allowed(self):
        if self.settings.get("snow_ignore_season"): return True
        return is_winter()

    def load_settings(self):
        try:
            if os.path.exists(SETTINGS_FILE):
                with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                    d = json.load(f)
                for k in self.settings:
                    if k in d:
                        if k == "custom_colors" and isinstance(d[k], dict):
                            self.settings[k].update(d[k])
                        else: self.settings[k] = d[k]
        except Exception: pass

    def save_to_file(self):
        try:
            self.settings["total_count"] = self.total_count
            with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, ensure_ascii=False, indent=2)
        except Exception: pass

    def on_close(self):
        self.stop(); self.hotkeys.stop(); self.save_to_file(); self.save_stats()
        if self.tray_icon:
            try: self.tray_icon.stop()
            except Exception: pass
        try: self.snow.stop()
        except Exception: pass
        self.root.destroy()

    def reg(self, w, bg="card", fg="fg"):
        self.colorable.append((w, bg, fg)); return w

    def _cleanup_colorable(self):
        self.colorable = [(w,b,f) for w,b,f in self.colorable if self._we(w)]

    def _we(self, w):
        try: return w.winfo_exists()
        except Exception: return False

    def C(self):
        t = self.settings.get("theme","dark")
        if t == "custom": return self.settings.get("custom_colors", THEMES["dark"])
        return THEMES.get(t, THEMES["dark"])

    def apply_theme(self):
        C = self.C()
        try: self.root.configure(bg=C["bg"])
        except Exception: pass
        if hasattr(self, "bg_canvas"):
            try: self.bg_canvas.config(bg=C["bg"])
            except Exception: pass
        for w, bk, fk in self.colorable:
            for attr, key in (
                ("bg",bk),("fg",fk),("activebackground","btn_hover"),("activeforeground","fg"),
                ("selectcolor","accent"),("highlightbackground","border"),("troughcolor","track"),
                ("readonlybackground","entry"),("insertbackground","fg"),
                ("selectbackground","accent"),("selectforeground","bg"),
                ("highlightcolor","accent"),("disabledforeground","muted"),
            ):
                try: w.config(**{attr: C[key]})
                except Exception: pass
        self._update_tab_styles()
        self._update_mode_btn_styles()
        self._update_quick_mode_btns()
        self._update_quick_mouse_btns()
        # Обновляем теги лога
        if hasattr(self, "log_text"):
            try:
                self.log_text.tag_config("ts", foreground=C["muted"])
                self.log_text.tag_config("info", foreground=C["fg"])
                self.log_text.tag_config("start", foreground=C["success"])
                self.log_text.tag_config("stop", foreground=C["warning"])
                self.log_text.tag_config("error", foreground=C["danger"])
                self.log_text.tag_config("click", foreground=C["muted"])
            except Exception: pass
        self.root.after(50, self._draw_chart)

    def _on_resize(self, e):
        if e.widget == self.root:
            if self._bg_timer:
                try: self.root.after_cancel(self._bg_timer)
                except Exception: pass
            self._bg_timer = self.root.after(300, self._on_root_resize)

    def _on_root_resize(self):
        self._apply_background()
        if self.snow:
            try: self.snow._sync_geometry()
            except Exception: pass
        self._draw_chart()

    def _apply_background(self):
        if not hasattr(self, "bg_canvas"): return
        C = self.C()
        try: self.bg_canvas.delete("bgimage")
        except Exception: pass
        path = self.settings.get("background","")
        if not HAS_PIL or not path or not os.path.exists(path):
            try: self.bg_canvas.config(bg=C["bg"])
            except Exception: pass
            return
        try:
            w = max(self.root.winfo_width(), 1200)
            h = max(self.root.winfo_height(), 900)
            img = Image.open(path).convert("RGB")
            rs = img.width / img.height; rw = w / h
            if rs > rw: nh = img.height; nw = int(img.height * rw)
            else: nw = img.width; nh = int(img.width / rw)
            l = (img.width - nw) // 2; t = (img.height - nh) // 2
            img = img.crop((l, t, l + nw, t + nh))
            img = img.resize((w, h), Image.Resampling.LANCZOS)
            dim = float(self.settings.get("bg_dim", 0.30))
            if dim > 0:
                img = ImageEnhance.Brightness(img).enhance(max(0.10, 1.0 - dim))
            self.bg_photo = ImageTk.PhotoImage(img)
            self.bg_canvas.create_image(0, 0, image=self.bg_photo, anchor="nw", tags="bgimage")
            self.bg_canvas.tag_lower("bgimage")
        except Exception as e: print("bg:", e)

    def _update_bg_preview(self):
        if not hasattr(self, "bg_preview"): return
        C = self.C()
        path = self.settings.get("background","")
        if not HAS_PIL or not path or not os.path.exists(path):
            try:
                self.bg_preview.config(image="", text="Не выбран",
                                        bg=C["card2"], fg=C["muted"], width=44, height=7)
                self.bg_preview.image = None
            except Exception: pass
            return
        try:
            img = Image.open(path).convert("RGB")
            tw, th = 380, 150
            r = img.width / img.height
            if r > tw / th: nh = th; nw = int(th * r)
            else: nw = tw; nh = int(tw / r)
            img = img.resize((nw, nh), Image.Resampling.LANCZOS)
            l = (nw - tw) // 2; t = (nh - th) // 2
            img = img.crop((l, t, l + tw, t + th))
            self.bg_preview_photo = ImageTk.PhotoImage(img)
            self.bg_preview.config(image=self.bg_preview_photo, text="", width=tw, height=th)
            self.bg_preview.image = self.bg_preview_photo
        except Exception: pass

    def choose_background(self):
        p = filedialog.askopenfilename(title="Изображение",
            filetypes=[("Изображения","*.jpg *.jpeg *.png *.bmp *.gif"),("Все","*.*")])
        if p:
            self.settings["background"] = p
            self._apply_background(); self._update_bg_preview()
            if hasattr(self, "bg_path_label"):
                try: self.bg_path_label.config(text=os.path.basename(p))
                except Exception: pass

    def remove_background(self):
        self.settings["background"] = ""
        self._apply_background(); self._update_bg_preview()
        if hasattr(self, "bg_path_label"):
            try: self.bg_path_label.config(text="не выбран")
            except Exception: pass

    def get_windows(self):
        res = []
        def cb(h, _):
            try:
                if win32gui.IsWindowVisible(h):
                    t = win32gui.GetWindowText(h)
                    if t.strip():
                        p = "?"
                        if HAS_PSUTIL:
                            try:
                                _, pid = win32process.GetWindowThreadProcessId(h)
                                p = psutil.Process(pid).name()
                            except Exception: pass
                        res.append((h, p, t))
            except Exception: pass
            return True
        win32gui.EnumWindows(cb, None)
        return res

    def refresh_windows(self):
        try:
            self.windows = self.get_windows()
            self.window_list.delete(0, tk.END)
            for h, p, t in self.windows:
                self.window_list.insert(tk.END, f"  {p}  ›  {t}")
            cur = self.settings.get("window_hwnd", 0)
            for i, (h, _, _) in enumerate(self.windows):
                if h == cur:
                    self.window_list.selection_set(i); self.window_list.see(i); return
            if self.windows: self.window_list.selection_set(0)
        except Exception: pass

    def _get_hwnd(self):
        try:
            s = self.window_list.curselection()
            if s: return self.windows[s[0]][0]
        except Exception: pass
        return 0

    def _get_title(self):
        try:
            s = self.window_list.curselection()
            if s: return self.windows[s[0]][2]
        except Exception: pass
        return ""

    # ============================================================
    # ГЛАВНЫЙ UI — МИНИМАЛИЗМ
    # ============================================================
    def build_ui(self):
        C = self.C()

        self.bg_canvas = tk.Canvas(self.root, highlightthickness=0, bd=0, bg=C["bg"])
        self.bg_canvas.place(x=0, y=0, relwidth=1, relheight=1)

        # HEADER — минимальный
        header = tk.Frame(self.root, bg=C["bg"])
        header.pack(fill="x", padx=24, pady=(16, 8))
        self.reg(header, "bg")

        self.title_label = tk.Label(header, text="Pulse Auto",
                                      font=("Segoe UI", 18, "bold"),
                                      bg=C["bg"], fg=C["fg"])
        self.title_label.pack(side="left")
        self.reg(self.title_label, "bg")

        # Кнопки трей / снег / настройки — текстовые, минимальные
        self.settings_btn = tk.Button(header, text="Настройки", command=self.toggle_settings,
                                        font=("Segoe UI", 9), relief="flat", bd=0,
                                        cursor="hand2", padx=12, pady=6,
                                        bg=C["btn"], fg=C["muted"])
        self.settings_btn.pack(side="right", padx=(4, 0))
        self.reg(self.settings_btn, "btn", "muted")
        self._hover_text(self.settings_btn, C["btn"], C["btn_hover"], C["muted"], C["fg"])

        self.tray_btn = tk.Button(header, text="В трей", command=self.minimize_to_tray,
                                    font=("Segoe UI", 9), relief="flat", bd=0,
                                    cursor="hand2", padx=12, pady=6,
                                    bg=C["btn"], fg=C["muted"])
        self.tray_btn.pack(side="right", padx=(4, 0))
        self.reg(self.tray_btn, "btn", "muted")
        self._hover_text(self.tray_btn, C["btn"], C["btn_hover"], C["muted"], C["fg"])

        self.snow_toggle_btn = tk.Button(header, text="❄", command=self._toggle_snow,
                                          font=("Segoe UI", 11), relief="flat", bd=0,
                                          cursor="hand2", padx=10, pady=6,
                                          bg=C["btn"], fg=C["muted"])
        self.snow_toggle_btn.pack(side="right", padx=(4, 0))
        self.reg(self.snow_toggle_btn, "btn", "muted")
        self._hover_text(self.snow_toggle_btn, C["btn"], C["btn_hover"], C["muted"], C["fg"])
        self._update_snow_toggle_btn()

        # MAIN AREA — две колонки
        self.main_area = tk.Frame(self.root, bg=C["bg"])
        self.main_area.pack(fill="both", expand=True, padx=24, pady=(4, 16))
        self.reg(self.main_area, "bg")

        left_col = tk.Frame(self.main_area, bg=C["bg"])
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 8))
        self.reg(left_col, "bg")

        right_col = tk.Frame(self.main_area, bg=C["bg"], width=300)
        right_col.pack(side="right", fill="y", padx=(8, 0))
        right_col.pack_propagate(False)
        self.reg(right_col, "bg")

        self._build_left_column(left_col)
        self._build_right_column(right_col)

        self.settings_outer = None
        self._settings_built = False

        self.refresh_windows()
        self.update_info()

    def _build_left_column(self, parent):
        C = self.C()
        self.main_card = tk.Frame(parent, bg=C["card"], bd=0,
                                    highlightthickness=1, highlightbackground=C["border"])
        self.main_card.pack(fill="both", expand=True)
        self.reg(self.main_card, "card")

        inner = tk.Frame(self.main_card, bg=C["card"])
        inner.pack(fill="both", expand=True, padx=24, pady=20)
        self.reg(inner, "card")

        # Статус
        hero = tk.Frame(inner, bg=C["card"])
        hero.pack(fill="x", pady=(0, 6))
        self.reg(hero, "card")

        self.status_dot = tk.Canvas(hero, width=14, height=14, bd=0,
                                      highlightthickness=0, bg=C["card"])
        self.status_dot.pack(side="left", padx=(0, 10), pady=2)
        self._dot_id = self.status_dot.create_oval(2, 2, 12, 12, fill=C["muted"], outline="")

        self.status_label = tk.Label(hero, text="Готов", font=("Segoe UI", 18, "bold"),
                                       bg=C["card"], fg=C["fg"])
        self.status_label.pack(side="left")
        self.reg(self.status_label, "card")

        self.stats_label = tk.Label(hero, text="0  ·  00:00",
                                      font=("Segoe UI", 11), bg=C["card"], fg=C["muted"])
        self.stats_label.pack(side="right", pady=4)
        self.reg(self.stats_label, "card", "muted")

        self.info_label = tk.Label(inner, text="", font=("Segoe UI", 10),
                                     bg=C["card"], fg=C["muted"], anchor="w")
        self.info_label.pack(fill="x", pady=(0, 2))
        self.reg(self.info_label, "card", "muted")

        self.hotkey_status = tk.Label(inner, text="", font=("Segoe UI", 9),
                                        bg=C["card"], fg=C["muted"], anchor="w")
        self.hotkey_status.pack(fill="x", pady=(0, 12))
        self.reg(self.hotkey_status, "card", "muted")

        # Прогресс — тонкая линия
        self.progress_bar = tk.Frame(inner, bg=C["track"], height=2, bd=0, highlightthickness=0)
        self.progress_bar.pack(fill="x", pady=(0, 16))
        self.reg(self.progress_bar, "track")
        self.progress_fill = tk.Frame(self.progress_bar, bg=C["accent"], height=2)
        self.progress_fill.place(x=0, y=0, relheight=1, relwidth=0)
        self.reg(self.progress_fill, "accent")

        # Окно
        tk.Label(inner, text="Целевое окно", font=("Segoe UI", 9),
                 bg=C["card"], fg=C["muted"], anchor="w").pack(fill="x", pady=(0, 6))
        self.reg(inner.winfo_children()[-1], "card", "muted")

        win_row = tk.Frame(inner, bg=C["card"])
        win_row.pack(fill="x", pady=(0, 16))
        self.reg(win_row, "card")

        list_wrap = tk.Frame(win_row, bg=C["entry"], highlightthickness=1,
                              highlightbackground=C["border"])
        list_wrap.pack(side="left", fill="x", expand=True)
        self.reg(list_wrap, "entry")

        self.window_list = tk.Listbox(list_wrap, height=4, font=("Segoe UI", 10),
                                        bd=0, relief="flat", activestyle="none",
                                        bg=C["entry"], fg=C["fg"],
                                        selectbackground=C["accent"], selectforeground="#ffffff",
                                        highlightthickness=0)
        self.window_list.pack(side="left", fill="both", expand=True, padx=10, pady=8)
        self.reg(self.window_list, "entry")

        sc = tk.Scrollbar(list_wrap, orient="vertical", command=self.window_list.yview,
                           bg=C["btn"], troughcolor=C["track"], bd=0, relief="flat", width=8)
        sc.pack(side="right", fill="y", pady=6, padx=(0, 6))
        self.reg(sc, "btn")
        self.window_list.config(yscrollcommand=sc.set)

        self.refresh_btn = tk.Button(win_row, text="↻", command=self.refresh_windows,
                                       font=("Segoe UI", 13), relief="flat", bd=0,
                                       cursor="hand2", padx=10, pady=6,
                                       bg=C["btn"], fg=C["muted"])
        self.refresh_btn.pack(side="right", padx=(8, 0), anchor="n")
        self.reg(self.refresh_btn, "btn", "muted")
        self._hover_text(self.refresh_btn, C["btn"], C["btn_hover"], C["muted"], C["fg"])

        # Кнопки СТАРТ/СТОП
        bf = tk.Frame(inner, bg=C["card"])
        bf.pack(fill="x", pady=(4, 8))
        self.reg(bf, "card")

        self.start_btn = tk.Button(bf, text="СТАРТ", command=self.start,
                                     font=("Segoe UI", 14, "bold"), relief="flat", bd=0,
                                     cursor="hand2", pady=16,
                                     bg=C["accent"], fg="#ffffff")
        self.start_btn.pack(side="left", expand=True, fill="x", padx=(0, 6))
        self.reg(self.start_btn, "accent", "fg")
        self._hover(self.start_btn, C["accent"], C["btn_hover"])

        self.stop_btn = tk.Button(bf, text="СТОП", command=self.stop,
                                    font=("Segoe UI", 14, "bold"), relief="flat", bd=0,
                                    cursor="hand2", pady=16, state="disabled",
                                    bg=C["btn"], fg=C["muted"])
        self.stop_btn.pack(side="left", expand=True, fill="x", padx=(6, 0))
        self.reg(self.stop_btn, "btn", "muted")
        self._hover(self.stop_btn, C["btn"], C["btn_hover"])

        # Быстрый тест
        test_row = tk.Frame(inner, bg=C["card"])
        test_row.pack(fill="x", pady=(8, 0))
        self.reg(test_row, "card")

        self.quick_test_btn = tk.Button(test_row, text="Быстрый тест", command=self.quick_test,
                                          font=("Segoe UI", 9), relief="flat", bd=0,
                                          cursor="hand2", padx=10, pady=6,
                                          bg=C["btn"], fg=C["muted"])
        self.quick_test_btn.pack(side="left")
        self.reg(self.quick_test_btn, "btn", "muted")
        self._hover_text(self.quick_test_btn, C["btn"], C["btn_hover"], C["muted"], C["fg"])

        self.total_label = tk.Label(test_row, text=f"Всего: {self.total_count}",
                                      font=("Segoe UI", 9), bg=C["card"], fg=C["muted"])
        self.total_label.pack(side="right")
        self.reg(self.total_label, "card", "muted")

    def _build_right_column(self, parent):
        C = self.C()
        card = tk.Frame(parent, bg=C["card"], bd=0,
                         highlightthickness=1, highlightbackground=C["border"])
        card.pack(fill="both", expand=True)
        self.reg(card, "card")

        inner = tk.Frame(card, bg=C["card"])
        inner.pack(fill="x", padx=20, pady=20)
        self.reg(inner, "card")

        tk.Label(inner, text="Режим", font=("Segoe UI", 9),
                 bg=C["card"], fg=C["muted"], anchor="w").pack(fill="x", pady=(0, 6))
        self.reg(inner.winfo_children()[-1], "card", "muted")

        mode_row = tk.Frame(inner, bg=C["card"])
        mode_row.pack(fill="x", pady=(0, 14))
        self.reg(mode_row, "card")

        self.quick_mode_btns = {}
        for v, lab in (("single", "Клавиша"), ("autoclick", "Кликер")):
            b = tk.Button(mode_row, text=lab, command=lambda x=v: self._set_action_mode(x),
                          font=("Segoe UI", 10, "bold"), relief="flat", bd=0,
                          cursor="hand2", pady=10, bg=C["btn"], fg=C["fg"])
            b.pack(side="left", expand=True, fill="x", padx=2)
            self.reg(b, "btn")
            self._hover(b, C["btn"], C["btn_hover"])
            self.quick_mode_btns[v] = b

        # Тонкий разделитель
        sep = tk.Frame(inner, bg=C["border"], height=1)
        sep.pack(fill="x", pady=(0, 14))
        self.reg(sep, "border")

        self.quick_mouse_label = tk.Label(inner, text="Кнопка мыши",
                                            font=("Segoe UI", 9),
                                            bg=C["card"], fg=C["muted"], anchor="w")
        self.reg(self.quick_mouse_label, "card", "muted")

        self.quick_mouse_row = tk.Frame(inner, bg=C["card"])
        self.reg(self.quick_mouse_row, "card")
        self.quick_mouse_btns = {}
        for v, lab in (("left", "ЛКМ"), ("right", "ПКМ"), ("middle", "СКМ")):
            b = tk.Button(self.quick_mouse_row, text=lab,
                          command=lambda x=v: self._set_mouse_button(x),
                          font=("Segoe UI", 9, "bold"), relief="flat", bd=0,
                          cursor="hand2", pady=8, bg=C["btn"], fg=C["fg"])
            b.pack(side="left", expand=True, fill="x", padx=1)
            self.reg(b, "btn")
            self._hover(b, C["btn"], C["btn_hover"])
            self.quick_mouse_btns[v] = b

        self.quick_interval_label = tk.Label(inner, text="Интервал",
                                               font=("Segoe UI", 9),
                                               bg=C["card"], fg=C["muted"], anchor="w")
        self.reg(self.quick_interval_label, "card", "muted")

        self.quick_value_label = tk.Label(inner, text="", font=("Segoe UI", 22, "bold"),
                                            bg=C["card"], fg=C["accent"], anchor="w")
        self.quick_value_label.pack(fill="x", pady=(2, 4))
        self.reg(self.quick_value_label, "card", "accent")

        self.quick_sec_scale = tk.Scale(inner, from_=0.5, to=120, orient="horizontal",
                                          variable=self.interval_var,
                                          command=self._quick_upd_sec, showvalue=False,
                                          bg=C["card"], fg=C["fg"], highlightthickness=0, bd=0,
                                          sliderlength=18, troughcolor=C["track"],
                                          activebackground=C["accent"])
        self.reg(self.quick_sec_scale, "card")

        self.quick_ms_scale = tk.Scale(inner, from_=1, to=10000, orient="horizontal",
                                         variable=self.click_ms_var,
                                         command=self._quick_upd_ms, showvalue=False,
                                         bg=C["card"], fg=C["fg"], highlightthickness=0, bd=0,
                                         sliderlength=18, troughcolor=C["track"],
                                         activebackground=C["accent"])
        self.reg(self.quick_ms_scale, "card")

        self.quick_presets_sec = tk.Frame(inner, bg=C["card"])
        self.reg(self.quick_presets_sec, "card")
        self.quick_presets_ms = tk.Frame(inner, bg=C["card"])
        self.reg(self.quick_presets_ms, "card")

        self.quick_sec_presets = {}
        for sec in (1, 5, 10, 30, 60):
            b = tk.Button(self.quick_presets_sec, text=f"{sec}",
                          command=lambda s=sec: self._quick_set_sec(s),
                          font=("Segoe UI", 9), relief="flat", bd=0,
                          cursor="hand2", pady=5, bg=C["btn"], fg=C["muted"])
            b.pack(side="left", expand=True, fill="x", padx=1)
            self.reg(b, "btn", "muted")
            self._hover_text(b, C["btn"], C["btn_hover"], C["muted"], C["fg"])
            self.quick_sec_presets[sec] = b

        self.quick_ms_presets = {}
        for ms in (10, 50, 100, 250, 500):
            b = tk.Button(self.quick_presets_ms, text=f"{ms}",
                          command=lambda m=ms: self._quick_set_ms(m),
                          font=("Segoe UI", 9), relief="flat", bd=0,
                          cursor="hand2", pady=5, bg=C["btn"], fg=C["muted"])
            b.pack(side="left", expand=True, fill="x", padx=1)
            self.reg(b, "btn", "muted")
            self._hover_text(b, C["btn"], C["btn_hover"], C["muted"], C["fg"])
            self.quick_ms_presets[ms] = b

        self._update_quick_layout()
        self._update_quick_mode_btns()
        self._update_quick_mouse_btns()

    # ---- Быстрая панель ----
    def _update_quick_layout(self):
        mode = self.action_var.get() if hasattr(self, "action_var") else "single"
        for w in (self.quick_mouse_label, self.quick_mouse_row,
                  self.quick_sec_scale, self.quick_ms_scale,
                  self.quick_presets_sec, self.quick_presets_ms):
            try: w.pack_forget()
            except Exception: pass
        if mode == "single":
            self.quick_sec_scale.pack(fill="x", pady=(0, 4))
            self.quick_presets_sec.pack(fill="x", pady=(4, 0))
            self._update_quick_value()
            self._upd_quick_sec_presets()
        else:
            self.quick_mouse_label.pack(fill="x", pady=(4, 4))
            self.quick_mouse_row.pack(fill="x", pady=(0, 12))
            self.quick_ms_scale.pack(fill="x", pady=(0, 4))
            self.quick_presets_ms.pack(fill="x", pady=(4, 0))
            self._update_quick_value()
            self._upd_quick_ms_presets()

    def _update_quick_value(self):
        try:
            if self.action_var.get() == "single":
                self.quick_value_label.config(text=f"{self.interval_var.get():.1f} с")
            else:
                self.quick_value_label.config(text=f"{self.click_ms_var.get()} мс")
        except Exception: pass

    def _quick_upd_sec(self, v):
        try:
            self.interval_var.set(float(v)); self.settings["interval"] = float(v)
            self._update_quick_value(); self._upd_quick_sec_presets(); self.update_info()
        except Exception: pass

    def _quick_upd_ms(self, v):
        try:
            self.click_ms_var.set(int(float(v))); self.settings["click_interval_ms"] = int(float(v))
            self._update_quick_value(); self._upd_quick_ms_presets(); self.update_info()
        except Exception: pass

    def _quick_set_sec(self, sec):
        try:
            self.interval_var.set(sec); self._quick_upd_sec(sec)
        except Exception: pass

    def _quick_set_ms(self, ms):
        try:
            self.click_ms_var.set(ms); self._quick_upd_ms(ms)
        except Exception: pass

    def _upd_quick_sec_presets(self):
        if not hasattr(self, "quick_sec_presets"): return
        C = self.C()
        try: cur = float(self.interval_var.get())
        except Exception: cur = 0
        for s, b in self.quick_sec_presets.items():
            try:
                b.config(bg=C["accent"] if abs(s-cur) < 0.1 else C["btn"],
                         fg="#ffffff" if abs(s-cur) < 0.1 else C["muted"])
            except Exception: pass

    def _upd_quick_ms_presets(self):
        if not hasattr(self, "quick_ms_presets"): return
        C = self.C()
        try: cur = int(self.click_ms_var.get())
        except Exception: cur = 0
        for m, b in self.quick_ms_presets.items():
            try:
                b.config(bg=C["accent"] if m == cur else C["btn"],
                         fg="#ffffff" if m == cur else C["muted"])
            except Exception: pass

    def _update_quick_mode_btns(self):
        if not hasattr(self, "quick_mode_btns"): return
        C = self.C(); cur = self.action_var.get()
        for v, b in self.quick_mode_btns.items():
            try:
                b.config(bg=C["accent"] if v == cur else C["btn"],
                         fg="#ffffff" if v == cur else C["fg"])
            except Exception: pass

    def _update_quick_mouse_btns(self):
        if not hasattr(self, "quick_mouse_btns"): return
        C = self.C(); cur = self.mouse_var.get()
        for v, b in self.quick_mouse_btns.items():
            try:
                b.config(bg=C["accent"] if v == cur else C["btn"],
                         fg="#ffffff" if v == cur else C["fg"])
            except Exception: pass

    def _set_action_mode(self, val):
        self.action_var.set(val); self.settings["action_type"] = val
        self._update_quick_mode_btns(); self._update_quick_layout()
        self._update_mode_btn_styles()
        if self.settings_visible: self._rebuild_action_content()
        self.update_info()

    def _set_mouse_button(self, val):
        self.mouse_var.set(val); self.settings["mouse_button"] = val
        self._update_quick_mouse_btns(); self._upd_mouse_btn_styles()
        self.update_info()

    def _update_hotkey_status(self):
        try:
            msg = self.hotkeys.status_msg or "не активны"
            color = "success" if "✓" in msg else ("warning" if "⚠" in msg else "muted")
            C = self.C()
            self.hotkey_status.config(text=f"Бинды: {msg}", fg=C.get(color, C["muted"]))
        except Exception: pass
        self.root.after(2500, self._update_hotkey_status)

    def _toggle_snow(self):
        if not self._snow_allowed():
            messagebox.showinfo("Снег", "Снег доступен только зимой.\n"
                                          "Включите тест-режим в настройках.")
            return
        cur = self.settings.get("snow_intensity","medium")
        new = "off" if cur != "off" else "medium"
        self.settings["snow_intensity"] = new; self.snow_intensity_var.set(new)
        if self.snow: self.snow.start(new)
        self._update_snow_toggle_btn()
        if hasattr(self, "snow_btns"): self._upd_snow_btn_styles()

    def _update_snow_toggle_btn(self):
        try:
            cur = self.settings.get("snow_intensity","medium")
            allowed = self._snow_allowed()
            if not allowed:
                self.snow_toggle_btn.config(text="❄", fg=self.C()["muted"])
            elif cur == "off":
                self.snow_toggle_btn.config(text="❄", fg=self.C()["muted"])
            else:
                self.snow_toggle_btn.config(text="❄", fg=self.C()["accent"])
        except Exception: pass

    def _hover(self, w, normal, hover):
        try:
            def enter(e):
                try:
                    if str(w["state"]) != "disabled": w.config(bg=hover)
                except Exception: pass
            def leave(e):
                try:
                    if str(w["state"]) != "disabled": w.config(bg=normal)
                except Exception: pass
            w.bind("<Enter>", enter, add="+")
            w.bind("<Leave>", leave, add="+")
        except Exception: pass

    def _hover_text(self, w, normal_bg, hover_bg, normal_fg, hover_fg):
        """Мягкий hover — только цвет текста меняется, фон почти не двигается."""
        try:
            def enter(e):
                try:
                    if str(w["state"]) != "disabled":
                        w.config(bg=hover_bg, fg=hover_fg)
                except Exception: pass
            def leave(e):
                try:
                    if str(w["state"]) != "disabled":
                        w.config(bg=normal_bg, fg=normal_fg)
                except Exception: pass
            w.bind("<Enter>", enter, add="+")
            w.bind("<Leave>", leave, add="+")
        except Exception: pass

    # ============================================================
    # SETTINGS — МИНИМАЛИСТИЧНЫЕ
    # ============================================================
    def _build_settings_once(self):
        if self._settings_built: return
        self._settings_built = True
        C = self.C()

        self.settings_outer = tk.Frame(self.root, bg=C["bg"])
        self.reg(self.settings_outer, "bg")

        tab_bar = tk.Frame(self.settings_outer, bg=C["bg"])
        tab_bar.pack(fill="x", padx=24, pady=(0, 8))
        self.reg(tab_bar, "bg")
        self.tab_bar = tab_bar
        self.tabs = {}; self.tab_btns = {}
        for name in ("Основное", "Действие", "Бинды", "Обои", "История"):
            b = tk.Button(tab_bar, text=name, relief="flat", bd=0, cursor="hand2",
                          font=("Segoe UI", 9), padx=14, pady=8,
                          bg=C["btn"], fg=C["muted"],
                          command=lambda n=name: self.switch_tab(n))
            b.pack(side="left", padx=(0, 3))
            self.reg(b, "btn", "muted")
            self.tab_btns[name] = b

        scroll_wrap = tk.Frame(self.settings_outer, bg=C["bg"])
        scroll_wrap.pack(fill="both", expand=True, padx=24, pady=8)
        self.reg(scroll_wrap, "bg")

        self.settings_canvas = tk.Canvas(scroll_wrap, bg=C["bg"], highlightthickness=0, bd=0)
        vbar = tk.Scrollbar(scroll_wrap, orient="vertical", command=self.settings_canvas.yview,
                             bg=C["btn"], troughcolor=C["track"], bd=0, relief="flat", width=8)
        self.settings_canvas.configure(yscrollcommand=vbar.set)
        vbar.pack(side="right", fill="y")
        self.settings_canvas.pack(side="left", fill="both", expand=True)

        self.tab_container = tk.Frame(self.settings_canvas, bg=C["bg"])
        self.settings_canvas.create_window((0, 0), window=self.tab_container, anchor="nw")
        self.tab_container.bind("<Configure>",
            lambda e: self.settings_canvas.configure(scrollregion=self.settings_canvas.bbox("all")))
        self.settings_canvas.bind("<Configure>", self._resize_settings_inner)
        self.settings_canvas.bind("<Enter>", self._bind_wheel)
        self.settings_canvas.bind("<Leave>", self._unbind_wheel)

        for n in ("Основное","Действие","Бинды","Обои","История"):
            self.tabs[n] = tk.Frame(self.tab_container, bg=C["bg"])
            self.reg(self.tabs[n], "bg")

        self.build_tab_main(self.tabs["Основное"])
        self.build_tab_action(self.tabs["Действие"])
        self.build_tab_binds(self.tabs["Бинды"])
        self.build_tab_bg(self.tabs["Обои"])
        self.build_tab_history(self.tabs["История"])

        save_row = tk.Frame(self.settings_outer, bg=C["bg"])
        save_row.pack(fill="x", padx=24, pady=(4, 12))
        self.reg(save_row, "bg")

        self.reset_btn = tk.Button(save_row, text="Сброс", command=self.reset_defaults,
                                     font=("Segoe UI", 9), relief="flat", bd=0,
                                     cursor="hand2", width=10, pady=10,
                                     bg=C["btn"], fg=C["muted"])
        self.reset_btn.pack(side="left")
        self.reg(self.reset_btn, "btn", "muted")
        self._hover_text(self.reset_btn, C["btn"], C["btn_hover"], C["muted"], C["fg"])

        self.cancel_btn = tk.Button(save_row, text="Отмена", command=self.cancel_settings,
                                      font=("Segoe UI", 9), relief="flat", bd=0,
                                      cursor="hand2", width=10, pady=10,
                                      bg=C["btn"], fg=C["muted"])
        self.cancel_btn.pack(side="right", padx=(8, 0))
        self.reg(self.cancel_btn, "btn", "muted")
        self._hover_text(self.cancel_btn, C["btn"], C["btn_hover"], C["muted"], C["fg"])

        self.save_btn = tk.Button(save_row, text="Сохранить", command=self.save_settings,
                                    font=("Segoe UI", 10, "bold"), relief="flat", bd=0,
                                    cursor="hand2", width=14, pady=10,
                                    bg=C["accent"], fg="#ffffff")
        self.save_btn.pack(side="right")
        self.reg(self.save_btn, "accent", "fg")
        self._hover(self.save_btn, C["accent"], C["btn_hover"])

    def _resize_settings_inner(self, event):
        try:
            items = self.settings_canvas.find_all()
            if items:
                self.settings_canvas.itemconfig(items[0], width=event.width)
        except Exception: pass

    def _bind_wheel(self, event):
        if not self._wheel_bound:
            self.root.bind_all("<MouseWheel>", self._on_mousewheel)
            self._wheel_bound = True

    def _unbind_wheel(self, event):
        if self._wheel_bound:
            self.root.unbind_all("<MouseWheel>")
            self._wheel_bound = False

    def _on_mousewheel(self, event):
        try:
            if self._we(self.settings_canvas):
                self.settings_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        except Exception: pass

    def _card(self, parent, title):
        C = self.C()
        card = tk.Frame(parent, bg=C["card"], highlightthickness=1, highlightbackground=C["border"])
        card.pack(fill="x", pady=(0, 10))
        self.reg(card, "card")
        tk.Label(card, text=title, font=("Segoe UI", 11, "bold"),
                 bg=C["card"], fg=C["fg"]).pack(anchor="w", padx=18, pady=(14, 10))
        self.reg(card.winfo_children()[-1], "card")
        body = tk.Frame(card, bg=C["card"])
        body.pack(fill="x", padx=18, pady=(0, 16))
        self.reg(body, "card")
        return body

    def build_tab_main(self, parent):
        C = self.C()
        body = self._card(parent, "Тема")
        preset_row = tk.Frame(body, bg=C["card"])
        preset_row.pack(fill="x", pady=(0, 12))
        self.reg(preset_row, "card")
        self.theme_btns = {}
        for i, k in enumerate(THEMES.keys()):
            th = THEMES[k]
            b = tk.Radiobutton(preset_row, text=th["name"], value=k, variable=self.theme_var,
                               command=self.on_theme_change, indicatoron=False,
                               font=("Segoe UI", 9), relief="flat", bd=0,
                               cursor="hand2", padx=8, pady=6,
                               bg=C["btn"], fg=C["muted"], selectcolor=C["accent"])
            b.grid(row=i//4, column=i%4, padx=2, pady=2, sticky="ew")
            self.reg(b, "btn", "muted")
            self.theme_btns[k] = b
        for c in range(4): preset_row.columnconfigure(c, weight=1)

        self.custom_btn = tk.Button(body, text="Своя тема", command=self.open_custom_theme,
                                     font=("Segoe UI", 9), relief="flat", bd=0,
                                     cursor="hand2", padx=14, pady=8,
                                     bg=C["btn"], fg=C["muted"])
        self.custom_btn.pack(anchor="w")
        self.reg(self.custom_btn, "btn", "muted")
        self._hover_text(self.custom_btn, C["btn"], C["btn_hover"], C["muted"], C["fg"])

        body2 = self._card(parent, "Длительность")
        self.duration_label = tk.Label(body2, text=self._fmt_dur(self.duration_var.get()),
                                         font=("Segoe UI", 12, "bold"),
                                         bg=C["card"], fg=C["accent"])
        self.duration_label.pack(anchor="w", pady=(0, 4))
        self.reg(self.duration_label, "card", "accent")
        tk.Scale(body2, from_=0, to=300, orient="horizontal", variable=self.duration_var,
                 command=self._upd_dur, showvalue=False, bg=C["card"], fg=C["fg"],
                 highlightthickness=0, bd=0, sliderlength=20,
                 troughcolor=C["track"], activebackground=C["accent"]).pack(fill="x")
        self.reg(body2.winfo_children()[-1], "card")

        body3 = self._card(parent, "Задержка перед стартом")
        self.delay_label = tk.Label(body3, text=f"{self.start_delay_var.get()} сек",
                                      font=("Segoe UI", 12, "bold"),
                                      bg=C["card"], fg=C["accent"])
        self.delay_label.pack(anchor="w", pady=(0, 4))
        self.reg(self.delay_label, "card", "accent")
        tk.Scale(body3, from_=0, to=10, orient="horizontal", variable=self.start_delay_var,
                 command=self._upd_delay, showvalue=False, bg=C["card"], fg=C["fg"],
                 highlightthickness=0, bd=0, sliderlength=20,
                 troughcolor=C["track"], activebackground=C["accent"]).pack(fill="x")
        self.reg(body3.winfo_children()[-1], "card")

        body4 = self._card(parent, "Звук")
        cb = tk.Checkbutton(body4, text="Сигнал при старте/стопе",
                             variable=self.sound_enabled_var, font=("Segoe UI", 10),
                             bg=C["card"], fg=C["fg"], selectcolor=C["accent"],
                             activebackground=C["card"], activeforeground=C["fg"],
                             relief="flat", bd=0, anchor="w")
        cb.pack(anchor="w")
        self.reg(cb, "card")

    def _upd_delay(self, v):
        try:
            self.delay_label.config(text=f"{int(float(v))} сек")
            self.settings["start_delay"] = int(float(v))
        except Exception: pass

    def open_custom_theme(self):
        C = self.C()
        win = tk.Toplevel(self.root)
        win.title("Своя тема")
        win.geometry("480x680")
        win.configure(bg=C["bg"])
        win.transient(self.root)

        tk.Label(win, text="Цвета", font=("Segoe UI", 13, "bold"),
                 bg=C["bg"], fg=C["fg"]).pack(pady=(16, 8))

        cc = dict(self.settings.get("custom_colors", THEMES["dark"]))
        keys = [("bg","Фон"),("card","Карточки"),("card2","Карточки 2"),
                ("btn","Кнопки"),("btn_hover","Hover"),
                ("accent","Акцент"),("fg","Текст"),("muted","Текст 2"),
                ("entry","Поля"),("border","Границы"),("track","Дорожки")]

        frame = tk.Frame(win, bg=C["bg"])
        frame.pack(fill="both", expand=True, padx=20, pady=8)

        for k, label in keys:
            row = tk.Frame(frame, bg=C["bg"])
            row.pack(fill="x", pady=3)
            tk.Label(row, text=label, font=("Segoe UI", 10),
                     bg=C["bg"], fg=C["fg"], width=16, anchor="w").pack(side="left")
            sw = tk.Label(row, text="", bg=cc.get(k,"#000000"), width=5, relief="flat", bd=0)
            sw.pack(side="left", padx=6, ipady=4)

            def pick(kk=k, sw_widget=sw):
                col = colorchooser.askcolor(initialcolor=cc.get(kk,"#000000"), title=f"Цвет: {kk}")
                if col and col[1]:
                    cc[kk] = col[1]; sw_widget.config(bg=col[1])

            tk.Button(row, text="...", command=pick, font=("Segoe UI", 9),
                      bg=C["btn"], fg=C["muted"], relief="flat", bd=0, cursor="hand2",
                      padx=10, pady=3).pack(side="left", padx=4)

        btn_row = tk.Frame(win, bg=C["bg"])
        btn_row.pack(fill="x", pady=14, padx=20)

        def apply_custom():
            self.settings["custom_colors"] = dict(cc)
            self.theme_var.set("custom"); self.settings["theme"] = "custom"
            self.apply_theme()
            if self.snow and self.settings.get("snow_intensity","medium") != "off":
                self.snow.start(self.settings.get("snow_intensity","medium"))
            win.destroy()

        tk.Button(btn_row, text="Применить", command=apply_custom,
                  font=("Segoe UI", 10, "bold"), bg=C["accent"], fg="#ffffff",
                  relief="flat", bd=0, cursor="hand2", padx=16, pady=8).pack(side="right", padx=4)
        tk.Button(btn_row, text="Отмена", command=win.destroy,
                  font=("Segoe UI", 10), bg=C["btn"], fg=C["muted"],
                  relief="flat", bd=0, cursor="hand2", padx=16, pady=8).pack(side="right", padx=4)

    def build_tab_action(self, parent):
        C = self.C()
        top = tk.Frame(parent, bg=C["card"], highlightthickness=1, highlightbackground=C["border"])
        top.pack(fill="x", pady=(0, 10))
        self.reg(top, "card")
        tk.Label(top, text="Режим", font=("Segoe UI", 11, "bold"),
                 bg=C["card"], fg=C["fg"]).pack(anchor="w", padx=18, pady=(14, 10))
        self.reg(top.winfo_children()[-1], "card")

        tb = tk.Frame(top, bg=C["card"]); tb.pack(fill="x", padx=18, pady=(0, 14))
        self.reg(tb, "card")
        self.mode_toggle_btns = {}
        for v, lab in (("single", "Клавиша"), ("autoclick", "Кликер (OP)")):
            b = tk.Button(tb, text=lab, command=lambda x=v: self._set_action_mode(x),
                          font=("Segoe UI", 10, "bold"), relief="flat", bd=0,
                          cursor="hand2", padx=16, pady=12,
                          bg=C["btn"], fg=C["fg"])
            b.pack(side="left", expand=True, fill="x", padx=(0, 4) if v=="single" else (4, 0))
            self.reg(b, "btn")
            self._hover(b, C["btn"], C["btn_hover"])
            self.mode_toggle_btns[v] = b

        self.action_content = tk.Frame(parent, bg=C["bg"])
        self.action_content.pack(fill="x", pady=(0, 10))
        self.reg(self.action_content, "bg")

        warn = tk.Frame(parent, bg=C["card2"], highlightthickness=1, highlightbackground=C["border"])
        warn.pack(fill="x")
        self.reg(warn, "card2")
        tk.Label(warn, text="CS2 игнорирует сторонний ввод в матче. Проверяйте в браузере.",
                 font=("Segoe UI", 9), bg=C["card2"], fg=C["warning"],
                 wraplength=1000, justify="left").pack(padx=18, pady=12, anchor="w")

        self._rebuild_action_content()
        self._update_mode_btn_styles()

    def _rebuild_action_content(self):
        if not hasattr(self, "action_content"): return
        for w in self.action_content.winfo_children():
            try: w.destroy()
            except Exception: pass
        self._cleanup_colorable()
        if self.action_var.get() == "single":
            self._build_single_card(self.action_content)
        else:
            self._build_op_clicker_card(self.action_content)

    def _build_single_card(self, parent):
        C = self.C()
        card = tk.Frame(parent, bg=C["card"], highlightthickness=1, highlightbackground=C["border"])
        card.pack(fill="x", pady=(0, 10))
        self.reg(card, "card")
        tk.Label(card, text="Нажатие", font=("Segoe UI", 11, "bold"),
                 bg=C["card"], fg=C["fg"]).pack(anchor="w", padx=18, pady=(14, 10))
        self.reg(card.winfo_children()[-1], "card")
        body = tk.Frame(card, bg=C["card"]); body.pack(fill="x", padx=18, pady=(0, 16))
        self.reg(body, "card")

        tk.Label(body, text="Клавиша", font=("Segoe UI", 9),
                 bg=C["card"], fg=C["muted"]).pack(anchor="w")
        self.reg(body.winfo_children()[-1], "card", "muted")
        km = tk.OptionMenu(body, self.key_var, *KEY_OPTIONS.keys())
        km.config(font=("Segoe UI", 10), bg=C["btn"], fg=C["fg"],
                  activebackground=C["btn_hover"], activeforeground=C["fg"],
                  relief="flat", bd=0, highlightthickness=0, width=18, anchor="w")
        km["menu"].config(bg=C["btn"], fg=C["fg"], activebackground=C["accent"],
                          activeforeground="#ffffff")
        km.pack(anchor="w", pady=(4, 12))
        self.reg(km, "btn")

        tk.Label(body, text="Интервал, сек", font=("Segoe UI", 9),
                 bg=C["card"], fg=C["muted"]).pack(anchor="w")
        self.reg(body.winfo_children()[-1], "card", "muted")
        lbl = tk.Label(body, text=f"{self.interval_var.get():.1f} сек",
                        font=("Segoe UI", 20, "bold"), bg=C["card"], fg=C["accent"])
        lbl.pack(anchor="w", pady=(4, 2))
        self.reg(lbl, "card", "accent")

        def _upd(v):
            try:
                sec = float(v); lbl.config(text=f"{sec:.1f} сек")
                self.settings["interval"] = sec; self.update_info()
            except Exception: pass
        tk.Scale(body, from_=0.5, to=120, orient="horizontal", variable=self.interval_var,
                 command=_upd, showvalue=False, bg=C["card"], fg=C["fg"],
                 highlightthickness=0, bd=0, sliderlength=20,
                 troughcolor=C["track"], activebackground=C["accent"]).pack(fill="x", pady=(4, 12))
        self.reg(body.winfo_children()[-1], "card")

        self.test_key_btn = tk.Button(body, text="Тест нажатия", command=self.test_key,
                                        font=("Segoe UI", 9), relief="flat", bd=0,
                                        cursor="hand2", padx=12, pady=6,
                                        bg=C["btn"], fg=C["muted"])
        self.test_key_btn.pack(anchor="w")
        self.reg(self.test_key_btn, "btn", "muted")
        self._hover_text(self.test_key_btn, C["btn"], C["btn_hover"], C["muted"], C["fg"])

    def _build_op_clicker_card(self, parent):
        C = self.C()
        card = tk.Frame(parent, bg=C["card"], highlightthickness=1, highlightbackground=C["border"])
        card.pack(fill="x", pady=(0, 10))
        self.reg(card, "card")
        tk.Label(card, text="Автокликер", font=("Segoe UI", 11, "bold"),
                 bg=C["card"], fg=C["fg"]).pack(anchor="w", padx=18, pady=(14, 10))
        self.reg(card.winfo_children()[-1], "card")
        body = tk.Frame(card, bg=C["card"]); body.pack(fill="x", padx=18, pady=(0, 16))
        self.reg(body, "card")

        tk.Label(body, text="Кнопка мыши", font=("Segoe UI", 9),
                 bg=C["card"], fg=C["muted"]).pack(anchor="w")
        self.reg(body.winfo_children()[-1], "card", "muted")
        mf = tk.Frame(body, bg=C["card"]); mf.pack(fill="x", pady=(6, 10))
        self.reg(mf, "card")
        self.mouse_btn_widgets = {}
        for v, lab in (("left","ЛКМ"), ("right","ПКМ"), ("middle","СКМ")):
            b = tk.Button(mf, text=lab, command=lambda x=v: self._set_mouse_button(x),
                          font=("Segoe UI", 10, "bold"), relief="flat", bd=0,
                          cursor="hand2", pady=8, bg=C["btn"], fg=C["fg"])
            b.pack(side="left", expand=True, fill="x", padx=2)
            self.reg(b, "btn"); self._hover(b, C["btn"], C["btn_hover"])
            self.mouse_btn_widgets[v] = b
        self._upd_mouse_btn_styles()

        tk.Label(body, text="Тип клика", font=("Segoe UI", 9),
                 bg=C["card"], fg=C["muted"]).pack(anchor="w")
        self.reg(body.winfo_children()[-1], "card", "muted")
        tf = tk.Frame(body, bg=C["card"]); tf.pack(fill="x", pady=(6, 10))
        self.reg(tf, "card")
        self.click_type_btns = {}
        for v, lab in (("single","Single"), ("double","Double"), ("triple","Triple")):
            b = tk.Button(tf, text=lab, command=lambda x=v: self._set_click_type(x),
                          font=("Segoe UI", 10, "bold"), relief="flat", bd=0,
                          cursor="hand2", pady=8, bg=C["btn"], fg=C["fg"])
            b.pack(side="left", expand=True, fill="x", padx=2)
            self.reg(b, "btn"); self._hover(b, C["btn"], C["btn_hover"])
            self.click_type_btns[v] = b
        self._upd_click_type_styles()

        tk.Label(body, text="Интервал, мс", font=("Segoe UI", 9),
                 bg=C["card"], fg=C["muted"]).pack(anchor="w")
        self.reg(body.winfo_children()[-1], "card", "muted")
        lbl = tk.Label(body, text=f"{self.click_ms_var.get()} мс",
                        font=("Segoe UI", 20, "bold"), bg=C["card"], fg=C["accent"])
        lbl.pack(anchor="w", pady=(4, 2))
        self.reg(lbl, "card", "accent")

        def _upd(v):
            try:
                ms = int(float(v)); lbl.config(text=f"{ms} мс")
                self.settings["click_interval_ms"] = ms; self.update_info()
            except Exception: pass
        tk.Scale(body, from_=1, to=10000, orient="horizontal", variable=self.click_ms_var,
                 command=_upd, showvalue=False, bg=C["card"], fg=C["fg"],
                 highlightthickness=0, bd=0, sliderlength=20,
                 troughcolor=C["track"], activebackground=C["accent"]).pack(fill="x", pady=(4, 12))
        self.reg(body.winfo_children()[-1], "card")

        tk.Label(body, text="Повторение", font=("Segoe UI", 9),
                 bg=C["card"], fg=C["muted"]).pack(anchor="w")
        self.reg(body.winfo_children()[-1], "card", "muted")
        rf = tk.Frame(body, bg=C["card"]); rf.pack(fill="x", pady=(6, 12))
        self.reg(rf, "card")
        self.repeat_btns = {}
        for v, lab in (("infinite","∞"), ("count","N")):
            b = tk.Button(rf, text=lab, command=lambda x=v: self._set_repeat_mode(x),
                          font=("Segoe UI", 10, "bold"), relief="flat", bd=0,
                          cursor="hand2", pady=6, width=5, bg=C["btn"], fg=C["fg"])
            b.pack(side="left", padx=(0, 4))
            self.reg(b, "btn"); self._hover(b, C["btn"], C["btn_hover"])
            self.repeat_btns[v] = b
        self.repeat_count_entry = tk.Entry(rf, textvariable=self.repeat_count_var, width=8,
                                            font=("Segoe UI", 10), bg=C["btn"], fg=C["fg"],
                                            relief="flat", bd=0, highlightthickness=1,
                                            highlightbackground=C["border"], justify="center")
        self.repeat_count_entry.pack(side="left", ipady=4)
        self.reg(self.repeat_count_entry, "btn")
        self._upd_repeat_btn_styles()

        self.test_click_btn = tk.Button(body, text="Тест клика", command=self.test_click,
                                          font=("Segoe UI", 9), relief="flat", bd=0,
                                          cursor="hand2", padx=12, pady=6,
                                          bg=C["btn"], fg=C["muted"])
        self.test_click_btn.pack(anchor="w")
        self.reg(self.test_click_btn, "btn", "muted")
        self._hover_text(self.test_click_btn, C["btn"], C["btn_hover"], C["muted"], C["fg"])

    def _update_mode_btn_styles(self):
        if not hasattr(self, "mode_toggle_btns"): return
        C = self.C(); cur = self.action_var.get()
        for v, b in self.mode_toggle_btns.items():
            try:
                b.config(bg=C["accent"] if v == cur else C["btn"],
                         fg="#ffffff" if v == cur else C["fg"])
            except Exception: pass

    def _upd_mouse_btn_styles(self):
        if not hasattr(self, "mouse_btn_widgets"): return
        C = self.C(); cur = self.mouse_var.get()
        for v, b in self.mouse_btn_widgets.items():
            try:
                b.config(bg=C["accent"] if v == cur else C["btn"],
                         fg="#ffffff" if v == cur else C["fg"])
            except Exception: pass

    def _set_click_type(self, val):
        self.click_type_var.set(val); self.settings["click_type"] = val
        self._upd_click_type_styles(); self.update_info()

    def _upd_click_type_styles(self):
        if not hasattr(self, "click_type_btns"): return
        C = self.C(); cur = self.click_type_var.get()
        for v, b in self.click_type_btns.items():
            try:
                b.config(bg=C["accent"] if v == cur else C["btn"],
                         fg="#ffffff" if v == cur else C["fg"])
            except Exception: pass

    def _set_repeat_mode(self, val):
        self.repeat_mode_var.set(val); self.settings["repeat_mode"] = val
        self._upd_repeat_btn_styles()

    def _upd_repeat_btn_styles(self):
        if not hasattr(self, "repeat_btns"): return
        C = self.C(); cur = self.repeat_mode_var.get()
        for v, b in self.repeat_btns.items():
            try:
                b.config(bg=C["accent"] if v == cur else C["btn"],
                         fg="#ffffff" if v == cur else C["fg"])
            except Exception: pass
        try:
            self.repeat_count_entry.config(state="normal" if cur=="count" else "disabled")
        except Exception: pass

    def build_tab_binds(self, parent):
        C = self.C()
        body = self._card(parent, "Горячие клавиши")

        info_card = tk.Frame(body, bg=C["card2"], highlightthickness=1, highlightbackground=C["border"])
        info_card.pack(fill="x", pady=(0, 12))
        self.reg(info_card, "card2")
        kb_status = "✓ keyboard" if HAS_KEYBOARD else "✗ нет keyboard"
        kb_color = "success" if HAS_KEYBOARD else "warning"
        tk.Label(info_card, text=kb_status, font=("Segoe UI", 9, "bold"),
                 bg=C["card2"], fg=C[kb_color], anchor="w").pack(fill="x", padx=14, pady=(10, 2))
        self.reg(info_card.winfo_children()[-1], "card2", kb_color)
        tk.Label(info_card, text="Запустите от администратора для работы в играх.",
                 font=("Segoe UI", 9), bg=C["card2"], fg=C["muted"],
                 anchor="w", justify="left").pack(fill="x", padx=14, pady=(0, 10))
        self.reg(info_card.winfo_children()[-1], "card2", "muted")

        self._bind_row(body, "Старт", self.bind_start_var, "start")
        self._bind_row(body, "Стоп", self.bind_stop_var, "stop")

        self.rec_status = tk.Label(body, text="", font=("Segoe UI", 9, "italic"),
                                    bg=C["card"], fg=C["muted"])
        self.rec_status.pack(anchor="w", pady=(8, 0))
        self.reg(self.rec_status, "card", "muted")

        btn_row = tk.Frame(body, bg=C["card"])
        btn_row.pack(fill="x", pady=(12, 0))
        self.reg(btn_row, "card")

        self.test_binds_btn = tk.Button(btn_row, text="Проверить", command=self.test_binds,
                                          font=("Segoe UI", 9), relief="flat", bd=0,
                                          cursor="hand2", padx=12, pady=6,
                                          bg=C["btn"], fg=C["muted"])
        self.test_binds_btn.pack(side="left", padx=(0, 6))
        self.reg(self.test_binds_btn, "btn", "muted")
        self._hover_text(self.test_binds_btn, C["btn"], C["btn_hover"], C["muted"], C["fg"])

        self.reapply_binds_btn = tk.Button(btn_row, text="Переустановить", command=self.reapply_binds,
                                             font=("Segoe UI", 9), relief="flat", bd=0,
                                             cursor="hand2", padx=12, pady=6,
                                             bg=C["btn"], fg=C["muted"])
        self.reapply_binds_btn.pack(side="left")
        self.reg(self.reapply_binds_btn, "btn", "muted")
        self._hover_text(self.reapply_binds_btn, C["btn"], C["btn_hover"], C["muted"], C["fg"])

        self.binds_status = tk.Label(body, text="", font=("Segoe UI", 9),
                                       bg=C["card"], fg=C["muted"], justify="left", wraplength=900)
        self.binds_status.pack(anchor="w", pady=(8, 0))
        self.reg(self.binds_status, "card", "muted")

    def _bind_row(self, parent, label, var, target):
        C = self.C()
        row = tk.Frame(parent, bg=C["card"]); row.pack(fill="x", pady=(0, 8))
        self.reg(row, "card")
        tk.Label(row, text=label, font=("Segoe UI", 10), width=7, anchor="w",
                 bg=C["card"], fg=C["fg"]).pack(side="left")
        self.reg(row.winfo_children()[-1], "card")
        e = tk.Entry(row, textvariable=var, width=18, font=("Segoe UI", 10),
                     state="readonly", readonlybackground=C["entry"],
                     bg=C["entry"], fg=C["fg"], relief="flat", bd=0,
                     highlightthickness=1, highlightbackground=C["border"])
        e.pack(side="left", padx=(0, 8), ipady=6)
        self.reg(e, "entry")
        btn = tk.Button(row, text="Записать", command=lambda: self.start_recording(target),
                         font=("Segoe UI", 9), relief="flat", bd=0, cursor="hand2",
                         padx=12, pady=6, bg=C["btn"], fg=C["muted"])
        btn.pack(side="left")
        self.reg(btn, "btn", "muted"); self._hover_text(btn, C["btn"], C["btn_hover"], C["muted"], C["fg"])
        if target == "start": self.rec_start_btn = btn
        else: self.rec_stop_btn = btn

    def build_tab_bg(self, parent):
        C = self.C()
        body = self._card(parent, "Обои")
        if not HAS_PIL:
            tk.Label(body, text="Pillow не установлен", font=("Segoe UI", 10),
                     bg=C["card"], fg=C["danger"]).pack(anchor="w")
            self.reg(body.winfo_children()[-1], "card", "danger")
            return

        row = tk.Frame(body, bg=C["card"]); row.pack(fill="x", pady=(0, 8))
        self.reg(row, "card")
        self.choose_bg_btn = tk.Button(row, text="Выбрать", command=self.choose_background,
                                         font=("Segoe UI", 9), relief="flat", bd=0,
                                         cursor="hand2", padx=12, pady=6,
                                         bg=C["btn"], fg=C["muted"])
        self.choose_bg_btn.pack(side="left")
        self.reg(self.choose_bg_btn, "btn", "muted")
        self._hover_text(self.choose_bg_btn, C["btn"], C["btn_hover"], C["muted"], C["fg"])

        self.remove_bg_btn = tk.Button(row, text="Убрать", command=self.remove_background,
                                         font=("Segoe UI", 9), relief="flat", bd=0,
                                         cursor="hand2", padx=12, pady=6,
                                         bg=C["btn"], fg=C["muted"])
        self.remove_bg_btn.pack(side="left", padx=6)
        self.reg(self.remove_bg_btn, "btn", "muted")
        self._hover_text(self.remove_bg_btn, C["btn"], C["btn_hover"], C["muted"], C["fg"])

        self.bg_path_label = tk.Label(body,
                                        text=os.path.basename(self.settings.get("background","")) or "не выбран",
                                        font=("Segoe UI", 9),
                                        bg=C["card"], fg=C["muted"])
        self.bg_path_label.pack(anchor="w", pady=(4, 8))
        self.reg(self.bg_path_label, "card", "muted")

        self.bg_preview = tk.Label(body, text="", width=380, height=150,
                                     bg=C["card2"], fg=C["muted"],
                                     font=("Segoe UI", 9), relief="flat", bd=0)
        self.bg_preview.pack(anchor="w", pady=(0, 8))
        self.reg(self.bg_preview, "card2", "muted")

        self.bg_dim_label = tk.Label(body, text=f"Затемнение: {self.bg_dim_var.get():.2f}",
                                       font=("Segoe UI", 9),
                                       bg=C["card"], fg=C["muted"])
        self.bg_dim_label.pack(anchor="w", pady=(0, 2))
        self.reg(self.bg_dim_label, "card", "muted")
        tk.Scale(body, from_=0.0, to=0.85, resolution=0.05, orient="horizontal",
                 variable=self.bg_dim_var, command=self._upd_dim, showvalue=False,
                 bg=C["card"], fg=C["fg"], highlightthickness=0, bd=0, sliderlength=20,
                 troughcolor=C["track"], activebackground=C["accent"]).pack(fill="x", pady=(0, 4))
        self.reg(body.winfo_children()[-1], "card")
        self.root.after(100, self._update_bg_preview)

        body2 = self._card(parent, "Снег")
        season_text = "✓ Сейчас зима" if is_winter() else "⚠ Сейчас не зима — заблокирован"
        season_color = "success" if is_winter() else "warning"
        self.season_label = tk.Label(body2, text=season_text, font=("Segoe UI", 9),
                                       bg=C["card"], fg=C[season_color], anchor="w")
        self.season_label.pack(fill="x", pady=(0, 8))
        self.reg(self.season_label, "card", season_color)

        snow_row = tk.Frame(body2, bg=C["card"]); snow_row.pack(fill="x", pady=(0, 8))
        self.reg(snow_row, "card")
        self.snow_btns = {}
        for v, lab in (("off","Выкл"), ("light","Мало"),
                        ("medium","Средне"), ("heavy","Много")):
            b = tk.Button(snow_row, text=lab, command=lambda x=v: self._set_snow(x),
                          font=("Segoe UI", 9), relief="flat", bd=0,
                          cursor="hand2", pady=8, bg=C["btn"], fg=C["muted"])
            b.pack(side="left", expand=True, fill="x", padx=1)
            self.reg(b, "btn", "muted")
            self._hover_text(b, C["btn"], C["btn_hover"], C["muted"], C["fg"])
            self.snow_btns[v] = b
        self._upd_snow_btn_styles()

        cb = tk.Checkbutton(body2, text="Разрешить вне сезона (для теста)",
                             variable=self.snow_ignore_var,
                             command=self._on_snow_ignore_change,
                             font=("Segoe UI", 9), bg=C["card"], fg=C["muted"],
                             selectcolor=C["accent"], activebackground=C["card"],
                             activeforeground=C["fg"], relief="flat", bd=0, anchor="w")
        cb.pack(anchor="w", pady=(4, 0))
        self.reg(cb, "card", "muted")

    def build_tab_history(self, parent):
        C = self.C()
        summary_card = tk.Frame(parent, bg=C["card"], highlightthickness=1,
                                  highlightbackground=C["border"])
        summary_card.pack(fill="x", pady=(0, 10))
        self.reg(summary_card, "card")
        tk.Label(summary_card, text="Статистика", font=("Segoe UI", 11, "bold"),
                 bg=C["card"], fg=C["fg"]).pack(anchor="w", padx=18, pady=(14, 10))
        self.reg(summary_card.winfo_children()[-1], "card")

        stats_row = tk.Frame(summary_card, bg=C["card"])
        stats_row.pack(fill="x", padx=18, pady=(0, 16))
        self.reg(stats_row, "card")

        def make_stat(parent, title, first=False):
            f = tk.Frame(parent, bg=C["card2"], highlightthickness=1,
                          highlightbackground=C["border"])
            f.pack(side="left", expand=True, fill="x",
                   padx=(0, 4) if not first else (0, 4) if title != "всего" else (4, 0))
            self.reg(f, "card2")
            v = tk.Label(f, text="0", font=("Segoe UI", 20, "bold"),
                          bg=C["card2"], fg=C["accent"])
            v.pack(pady=(8, 0))
            self.reg(v, "card2", "accent")
            tk.Label(f, text=title, font=("Segoe UI", 8), bg=C["card2"], fg=C["muted"]).pack(pady=(0, 8))
            self.reg(f.winfo_children()[-1], "card2", "muted")
            return v

        self.stat_today = make_stat(stats_row, "сегодня", True)
        self.stat_week = make_stat(stats_row, "неделя")
        self.stat_all = make_stat(stats_row, "всего")

        chart_card = tk.Frame(parent, bg=C["card"], highlightthickness=1,
                                highlightbackground=C["border"])
        chart_card.pack(fill="x", pady=(0, 10))
        self.reg(chart_card, "card")
        tk.Label(chart_card, text="По часам", font=("Segoe UI", 11, "bold"),
                 bg=C["card"], fg=C["fg"]).pack(anchor="w", padx=18, pady=(14, 6))
        self.reg(chart_card.winfo_children()[-1], "card")

        self.chart_canvas = tk.Canvas(chart_card, bg=C["card2"], height=180,
                                       highlightthickness=0)
        self.chart_canvas.pack(fill="x", padx=18, pady=(0, 14))
        self.reg(self.chart_canvas, "card2")
        self.chart_canvas.bind("<Configure>", lambda e: self._draw_chart())

        log_card = tk.Frame(parent, bg=C["card"], highlightthickness=1,
                              highlightbackground=C["border"])
        log_card.pack(fill="both", expand=True)
        self.reg(log_card, "card")

        log_header = tk.Frame(log_card, bg=C["card"])
        log_header.pack(fill="x", padx=18, pady=(14, 6))
        self.reg(log_header, "card")

        tk.Label(log_header, text="Журнал", font=("Segoe UI", 11, "bold"),
                 bg=C["card"], fg=C["fg"]).pack(side="left")
        self.reg(log_header.winfo_children()[-1], "card")

        clear_log_btn = tk.Button(log_header, text="Очистить", command=self._clear_log,
                                    font=("Segoe UI", 9), relief="flat", bd=0,
                                    cursor="hand2", padx=10, pady=4,
                                    bg=C["btn"], fg=C["muted"])
        clear_log_btn.pack(side="right")
        self.reg(clear_log_btn, "btn", "muted")
        self._hover_text(clear_log_btn, C["btn"], C["btn_hover"], C["muted"], C["fg"])

        self.log_text = scrolledtext.ScrolledText(
            log_card, height=10, font=("Consolas", 9),
            bg=C["entry"], fg=C["fg"], relief="flat", bd=0,
            highlightthickness=0, wrap="word", state="disabled"
        )
        self.log_text.pack(fill="both", expand=True, padx=18, pady=(0, 16))
        self.reg(self.log_text, "entry")
        self.log_text.tag_config("ts", foreground=C["muted"])
        self.log_text.tag_config("info", foreground=C["fg"])
        self.log_text.tag_config("start", foreground=C["success"])
        self.log_text.tag_config("stop", foreground=C["warning"])
        self.log_text.tag_config("error", foreground=C["danger"])
        self.log_text.tag_config("click", foreground=C["muted"])

        self.root.after(100, self._populate_log)
        self.root.after(150, self._refresh_stats_ui)

    def _populate_log(self):
        try:
            self.log_text.config(state="normal")
            self.log_text.delete("1.0", "end")
            for entry in self.event_log[-200:]:
                ts = entry.get("ts","").replace("T", " ")
                txt = entry.get("text","")
                et = entry.get("type","info")
                self.log_text.insert("end", f"[{ts}]  ", "ts")
                self.log_text.insert("end", f"{txt}\n", et)
            self.log_text.see("end")
            self.log_text.config(state="disabled")
        except Exception: pass

    def _clear_log(self):
        if not messagebox.askyesno("Очистить журнал", "Удалить все записи?"): return
        self.event_log = []
        self._populate_log()
        self.save_stats()

    def _on_snow_ignore_change(self):
        self.settings["snow_ignore_season"] = bool(self.snow_ignore_var.get())
        self._update_snow_toggle_btn()

    def _upd_dim(self, v):
        try:
            self.settings["bg_dim"] = float(v)
            self.bg_dim_label.config(text=f"Затемнение: {float(v):.2f}")
            self._apply_background()
        except Exception: pass

    def _set_snow(self, val):
        if val != "off" and not self._snow_allowed():
            messagebox.showinfo("Снег", "Снег доступен только зимой.")
            return
        self.snow_intensity_var.set(val); self.settings["snow_intensity"] = val
        if self.snow: self.snow.start(val)
        self._upd_snow_btn_styles(); self._update_snow_toggle_btn()

    def _upd_snow_btn_styles(self):
        if not hasattr(self, "snow_btns"): return
        C = self.C(); cur = self.settings.get("snow_intensity","medium")
        for v, b in self.snow_btns.items():
            try:
                b.config(bg=C["accent"] if v == cur else C["btn"],
                         fg="#ffffff" if v == cur else C["muted"])
            except Exception: pass

    def test_binds(self):
        try:
            msg = self.hotkeys.status_msg or "не активны"
            self.binds_status.config(text=f"Метод: {self.hotkeys.method} | {msg}\n"
                                           f"Старт: {self.bind_start_var.get()}, Стоп: {self.bind_stop_var.get()}")
        except Exception: pass

    def reapply_binds(self):
        try:
            ns = self.bind_start_var.get().strip(); nt = self.bind_stop_var.get().strip()
            if not ns or not nt: return
            if not self.hotkeys.parse(ns) or not self.hotkeys.parse(nt):
                messagebox.showwarning("Бинды", "Не распознано"); return
            self.hotkeys.start(ns, nt)
            self.root.after(500, self._update_hotkey_status)
            self.binds_status.config(text=f"Переустановлено: {self.hotkeys.status_msg}")
            self.log_event("Бинды переустановлены", "info")
        except Exception: pass

    def test_key(self):
        try:
            vk = KEY_OPTIONS.get(self.key_var.get(), win32con.VK_SPACE)
            do_key_press(vk)
            self._set_status("Тест нажатия", "success")
            self.log_event(f"Тест нажатия: {self.key_var.get()}", "info")
            self.root.after(1500, lambda: self._set_status("Готов", "muted") if not self.running else None)
        except Exception: pass

    def test_click(self):
        try:
            do_mouse_click(button=self.mouse_var.get(), click_type=self.click_type_var.get())
            self._set_status("Тест клика", "success")
            self.log_event(f"Тест клика: {self.mouse_var.get()}", "info")
            self.root.after(1500, lambda: self._set_status("Готов", "muted") if not self.running else None)
        except Exception: pass

    def quick_test(self):
        try:
            if self.action_var.get() == "single":
                vk = KEY_OPTIONS.get(self.key_var.get(), win32con.VK_SPACE)
                do_key_press(vk)
                self._set_status("Тест: клавиша", "success")
                self.log_event(f"Быстрый тест: {self.key_var.get()}", "info")
            else:
                do_mouse_click(button=self.mouse_var.get(),
                               click_type=self.click_type_var.get())
                self._set_status("Тест: клик", "success")
                self.log_event(f"Быстрый тест: {self.mouse_var.get()}", "info")
            self.root.after(1500, lambda: self._set_status("Готов", "muted") if not self.running else None)
        except Exception: pass

    def _upd_dur(self, v):
        try:
            self.duration_label.config(text=self._fmt_dur(int(float(v))))
            self.settings["duration"] = int(float(v))
        except Exception: pass

    def _fmt_dur(self, m):
        if m == 0: return "Бесконечно"
        if m >= 60:
            h, mm = divmod(m, 60)
            return f"{h} ч {mm} мин" if mm else f"{h} ч"
        return f"{m} мин"

    def on_theme_change(self):
        self.settings["theme"] = self.theme_var.get()
        self.apply_theme()
        self._apply_background()
        if self.snow and self.settings.get("snow_intensity","medium") != "off":
            self.snow.start(self.settings.get("snow_intensity","medium"))
        if hasattr(self, "action_content") and self.settings_visible:
            self._rebuild_action_content()
        self._upd_snow_btn_styles()

    def _update_tab_styles(self):
        if not hasattr(self, "tab_btns"): return
        C = self.C()
        for n, b in self.tab_btns.items():
            try:
                active = self.tabs[n].winfo_ismapped()
                b.config(bg=C["card"] if active else C["btn"],
                         fg=C["accent"] if active else C["muted"])
            except Exception: pass

    def toggle_settings(self):
        if self.settings_visible: self._close_settings()
        else: self._open_settings()

    def _open_settings(self):
        self._snapshot = dict(self.settings)
        self._build_settings_once()
        try: self.main_area.pack_forget()
        except Exception: pass
        self.settings_outer.pack(fill="both", expand=True, padx=24, pady=(0, 12))
        self.settings_visible = True
        self.settings_btn.config(text="Назад")
        self._update_tab_styles()
        self._update_mode_btn_styles()
        self._upd_snow_btn_styles()
        self.switch_tab(self._last_tab)
        self.log_event("Открыты настройки", "info")

    def _close_settings(self):
        try: self.settings_outer.pack_forget()
        except Exception: pass
        self.main_area.pack(fill="both", expand=True, padx=24, pady=(4, 16))
        self.settings_visible = False
        self.settings_btn.config(text="Настройки")

    def switch_tab(self, name):
        self._last_tab = name
        for n, f in self.tabs.items(): f.pack_forget()
        self.tabs[name].pack(fill="both", expand=True)
        self._update_tab_styles()
        try: self.settings_canvas.yview_moveto(0)
        except Exception: pass
        if name == "Действие": self._rebuild_action_content()
        elif name == "Обои":
            self._update_bg_preview()
            self._upd_snow_btn_styles()
        elif name == "История":
            self._populate_log()
            self._refresh_stats_ui()

    def update_info(self):
        s = self.settings
        try:
            s["action_type"] = self.action_var.get()
            s["key"] = self.key_var.get()
            s["interval"] = float(self.interval_var.get())
            s["click_interval_ms"] = int(self.click_ms_var.get())
            s["mouse_button"] = self.mouse_var.get()
            s["click_type"] = self.click_type_var.get()
            s["repeat_mode"] = self.repeat_mode_var.get()
            s["repeat_count"] = int(self.repeat_count_var.get())
            s["duration"] = int(self.duration_var.get())
            s["start_delay"] = int(self.start_delay_var.get())
            s["sound_enabled"] = bool(self.sound_enabled_var.get())
        except Exception: pass

        if s["action_type"] == "single":
            d = f"{s['key']}  ·  каждые {s['interval']:.1f} сек"
        else:
            btn = {"left":"ЛКМ","right":"ПКМ","middle":"СКМ"}.get(s['mouse_button'],'?')
            ct = {"single":"","double":" ×2","triple":" ×3"}.get(s['click_type'],'')
            rep = "∞" if s['repeat_mode']=='infinite' else f"{s['repeat_count']}×"
            d = f"{btn}{ct}  ·  {s['click_interval_ms']} мс  ·  {rep}"
        try: self.info_label.config(text=d)
        except Exception: pass

    def _start_pulse(self):
        self._stop_pulse()
        self._pulse_phase = 0
        self._pulse()

    def _stop_pulse(self):
        if self._pulse_job:
            try: self.root.after_cancel(self._pulse_job)
            except Exception: pass
            self._pulse_job = None
        self._pulse_phase = 0
        self._draw_dot()

    def _pulse(self):
        if not self.running: return
        self._pulse_phase = (getattr(self, "_pulse_phase", 0) + 1) % 20
        self._draw_dot()
        self._pulse_job = self.root.after(80, self._pulse)

    def _draw_dot(self):
        try:
            C = self.C()
            phase = getattr(self, "_pulse_phase", 0)
            if self.running:
                size = 3 + int(abs(7 - (phase % 20)) / 2)
                self.status_dot.coords(self._dot_id, 7-size, 7-size, 7+size, 7+size)
                self.status_dot.itemconfig(self._dot_id, fill=C["success"])
            else:
                self.status_dot.coords(self._dot_id, 2, 2, 12, 12)
                self.status_dot.itemconfig(self._dot_id, fill=C["muted"])
        except Exception: pass

    def start_recording(self, target):
        self.recording_target = target; self.recording = True
        self.rec_status.config(text="Запись... нажмите (Esc — отмена)")
        self.rec_start_btn.config(state="disabled")
        self.rec_stop_btn.config(state="disabled")
        threading.Thread(target=self._record_loop, daemon=True).start()

    def _record_loop(self):
        try:
            while any(win32api.GetAsyncKeyState(c) & 0x8000 for c in range(0x08, 0xFF)):
                time.sleep(0.02)
            mods = 0; vk = None
            while self.recording:
                for code in range(0x08, 0xFF):
                    if not (win32api.GetAsyncKeyState(code) & 0x8000): continue
                    if code in (win32con.VK_CONTROL, win32con.VK_LCONTROL, win32con.VK_RCONTROL):
                        mods |= win32con.MOD_CONTROL
                    elif code in (win32con.VK_MENU, win32con.VK_LMENU, win32con.VK_RMENU):
                        mods |= win32con.MOD_ALT
                    elif code in (win32con.VK_SHIFT, win32con.VK_LSHIFT, win32con.VK_RSHIFT):
                        mods |= win32con.MOD_SHIFT
                    elif code == win32con.VK_ESCAPE:
                        self.recording = False
                        self.root.after(0, lambda: self._finish_rec(None)); return
                    elif code not in (win32con.VK_LWIN, win32con.VK_RWIN):
                        vk = code
                    while win32api.GetAsyncKeyState(code) & 0x8000: time.sleep(0.01)
                    if vk is not None:
                        self.recording = False
                        self.root.after(0, lambda m=mods, v=vk: self._finish_rec((m,v))); return
                time.sleep(0.01)
        except Exception:
            self.recording = False
            self.root.after(0, lambda: self._finish_rec(None))

    def _finish_rec(self, r):
        self.rec_start_btn.config(state="normal")
        self.rec_stop_btn.config(state="normal")
        if r is None:
            self.rec_status.config(text="Отменено"); return
        mods, vk = r; name = self._vk_name(vk)
        if name is None:
            self.rec_status.config(text=f"VK={vk} не поддерживается"); return
        parts = []
        if mods & win32con.MOD_CONTROL: parts.append("Ctrl")
        if mods & win32con.MOD_ALT: parts.append("Alt")
        if mods & win32con.MOD_SHIFT: parts.append("Shift")
        parts.append(name); combo = "+".join(parts)
        if self.recording_target == "start": self.bind_start_var.set(combo)
        else: self.bind_stop_var.set(combo)
        self.rec_status.config(text=f"Записано: {combo}")
        self.settings["hotkey_start" if self.recording_target=="start" else "hotkey_stop"] = combo
        self.hotkeys.start(self.bind_start_var.get(), self.bind_stop_var.get())
        self.root.after(500, self._update_hotkey_status)
        self.log_event(f"Бинд: {combo}", "info")

    def _vk_name(self, vk):
        if 0x41 <= vk <= 0x5A: return chr(vk)
        if 0x30 <= vk <= 0x39: return chr(vk)
        if win32con.VK_F1 <= vk <= win32con.VK_F12: return f"F{vk-win32con.VK_F1+1}"
        if vk == win32con.VK_SPACE: return "Space"
        return None

    def save_settings(self):
        self.update_info()
        hwnd = self._get_hwnd()
        if hwnd:
            self.settings["window_hwnd"] = hwnd
            self.settings["window_title"] = self._get_title()
        ns = self.bind_start_var.get().strip(); nt = self.bind_stop_var.get().strip()
        if not ns or not nt:
            messagebox.showwarning("Бинды", "Поля пустые."); return
        if ns.lower() == nt.lower():
            messagebox.showwarning("Бинды", "Совпадают."); return
        if not self.hotkeys.parse(ns) or not self.hotkeys.parse(nt):
            messagebox.showwarning("Бинды", "Не распознано."); return
        self.settings["hotkey_start"] = ns; self.settings["hotkey_stop"] = nt
        self.settings["snow_intensity"] = self.snow_intensity_var.get()
        self.settings["snow_ignore_season"] = bool(self.snow_ignore_var.get())
        self.settings["sound_enabled"] = bool(self.sound_enabled_var.get())
        self.settings["start_delay"] = int(self.start_delay_var.get())
        self.hotkeys.start(ns, nt)
        self.root.after(500, self._update_hotkey_status)
        self.save_to_file(); self.save_stats()
        self._snapshot = dict(self.settings)
        self.update_info()
        self._close_settings()
        self.log_event("Настройки сохранены", "info")

    def cancel_settings(self):
        if self._snapshot:
            self.settings = dict(self._snapshot)
            s = self.settings
            self.action_var.set(s.get("action_type","single"))
            self.key_var.set(s.get("key","Space"))
            self.interval_var.set(float(s.get("interval",60.0)))
            self.click_ms_var.set(int(s.get("click_interval_ms",50)))
            self.mouse_var.set(s.get("mouse_button","left"))
            self.click_type_var.set(s.get("click_type","single"))
            self.repeat_mode_var.set(s.get("repeat_mode","infinite"))
            self.repeat_count_var.set(int(s.get("repeat_count",100)))
            self.duration_var.set(int(s.get("duration",0)))
            self.theme_var.set(s.get("theme","dark"))
            self.bg_dim_var.set(float(s.get("bg_dim",0.30)))
            self.bind_start_var.set(s.get("hotkey_start","F6"))
            self.bind_stop_var.set(s.get("hotkey_stop","F7"))
            self.snow_intensity_var.set(s.get("snow_intensity","medium"))
            self.snow_ignore_var.set(bool(s.get("snow_ignore_season", False)))
            self.start_delay_var.set(int(s.get("start_delay",0)))
            self.sound_enabled_var.set(bool(s.get("sound_enabled",False)))
            self.apply_theme()
            self._apply_background()
            if self.snow: self.snow.start(s.get("snow_intensity","medium"))
            if self.settings_visible: self._rebuild_action_content()
            self._update_quick_layout()
            self._update_quick_mode_btns()
            self._update_quick_mouse_btns()
            self.update_info()
        self._close_settings()

    def reset_defaults(self):
        if not messagebox.askyesno("Сброс", "Вернуть к умолчанию?"): return
        defaults = {
            "action_type": "single", "key": "Space", "interval": 60.0,
            "click_interval_ms": 50, "mouse_button": "left", "click_type": "single",
            "repeat_mode": "infinite", "repeat_count": 100,
            "hotkey_start": "F6", "hotkey_stop": "F7", "duration": 0,
            "background": "", "bg_dim": 0.30, "theme": "dark",
            "snow_intensity": "medium", "snow_ignore_season": False,
            "start_delay": 0, "sound_enabled": False,
        }
        self.settings.update(defaults)
        self.action_var.set("single"); self.key_var.set("Space")
        self.interval_var.set(60.0); self.click_ms_var.set(50)
        self.mouse_var.set("left"); self.click_type_var.set("single")
        self.repeat_mode_var.set("infinite"); self.repeat_count_var.set(100)
        self.duration_var.set(0); self.theme_var.set("dark")
        self.bg_dim_var.set(0.30)
        self.bind_start_var.set("F6"); self.bind_stop_var.set("F7")
        self.snow_intensity_var.set("medium"); self.snow_ignore_var.set(False)
        self.start_delay_var.set(0); self.sound_enabled_var.set(False)
        self.apply_theme(); self._apply_background()
        if self.snow: self.snow.start("medium" if self._snow_allowed() else "off")
        if self.settings_visible: self._rebuild_action_content()
        self._update_quick_layout()
        self._update_quick_mode_btns()
        self._update_quick_mouse_btns()
        self.update_info()
        self.log_event("Сброс", "info")

    def start(self):
        if self.running: return
        hwnd = self._get_hwnd()
        if not hwnd:
            self._set_status("Выберите окно", "danger")
            self.log_event("Ошибка: окно не выбрано", "error"); return
        self.update_info()
        delay = int(self.settings.get("start_delay",0))
        if delay > 0:
            self._set_status(f"Через {delay}...", "warning")
            self.log_event(f"Старт через {delay} сек", "info")
            def countdown(n):
                if n <= 0: return self._do_start(hwnd)
                self._set_status(f"Через {n}...", "warning")
                self.root.after(1000, lambda: countdown(n-1))
            countdown(delay)
        else:
            self._do_start(hwnd)

    def _do_start(self, hwnd):
        if self.settings.get("sound_enabled"): beep_start()
        self.target_hwnd = hwnd; self.running = True
        self.sent_count = 0; self.start_time = time.time()
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self._set_status("Работаю", "success")
        mode = self.settings["action_type"]
        desc = self.settings["key"] if mode == "single" else self.settings["mouse_button"]
        self.log_event(f"Старт ({mode}, {desc})", "start")
        self._start_pulse()
        threading.Thread(target=self._worker, daemon=True).start()

    def stop(self):
        if self.running and self.settings.get("sound_enabled"): beep_stop()
        was = self.running
        self.running = False
        try:
            self.start_btn.config(state="normal")
            self.stop_btn.config(state="disabled")
            self._set_status("Остановлено", "muted")
            self._stop_pulse()
            if was:
                self.log_event(f"Стоп · {self.sent_count} действий", "stop")
        except Exception: pass

    def _set_status(self, text, color="accent"):
        C = self.C()
        try: self.status_label.config(text=text, fg=C.get(color, C["accent"]))
        except Exception: pass

    def _update_progress(self):
        try:
            dur = self.settings.get("duration", 0)
            if dur > 0 and self.start_time:
                frac = min(1.0, (time.time() - self.start_time) / (dur * 60))
                self.progress_fill.place_configure(relwidth=frac)
            else:
                self.progress_fill.place_configure(relwidth=0)
        except Exception: pass

    def _worker(self):
        try:
            while self.running:
                if not win32gui.IsWindow(self.target_hwnd):
                    self.root.after(0, lambda: self._set_status("Окно закрылось", "danger"))
                    self.log_event("Окно закрылось", "error"); break
                mode = self.settings["action_type"]
                if mode == "single":
                    vk = KEY_OPTIONS.get(self.settings["key"], win32con.VK_SPACE)
                    win32api.PostMessage(self.target_hwnd, win32con.WM_KEYDOWN, vk, 0)
                    time.sleep(0.05)
                    win32api.PostMessage(self.target_hwnd, win32con.WM_KEYUP, vk, 0)
                    wait = self.settings["interval"]
                else:
                    do_mouse_click(button=self.settings.get("mouse_button","left"),
                                   click_type=self.settings.get("click_type","single"))
                    wait = max(0.001, self.settings.get("click_interval_ms",50) / 1000.0)
                    if self.settings.get("repeat_mode") == "count":
                        if self.sent_count + 1 >= self.settings.get("repeat_count", 100):
                            self.sent_count += 1; self.total_count += 1
                            self._stat_click()
                            self.root.after(0, self._upd_stats)
                            self.root.after(0, self.stop); break
                self.sent_count += 1; self.total_count += 1
                self._stat_click()
                self.root.after(0, self._upd_stats)
                self.root.after(0, self._update_progress)
                waited = 0.0
                step = 0.005 if wait < 0.5 else 0.02
                while waited < wait and self.running:
                    time.sleep(step); waited += step
                if self.settings["duration"] > 0 and \
                   (time.time()-self.start_time) >= self.settings["duration"]*60:
                    self.root.after(0, self.stop); break
        except Exception as e:
            print("worker:", e)
            self.log_event(f"Ошибка: {e}", "error")
            self.root.after(0, lambda: self._set_status("Ошибка", "danger"))
        finally:
            self.running = False
            try:
                self.root.after(0, lambda: self.start_btn.config(state="normal"))
                self.root.after(0, lambda: self.stop_btn.config(state="disabled"))
                self.root.after(0, self._stop_pulse)
                self.root.after(0, self._refresh_stats_ui)
            except Exception: pass

    def _upd_stats(self):
        el = int(time.time()-self.start_time) if self.start_time else 0
        m, s = divmod(el, 60)
        try:
            self.stats_label.config(text=f"{self.sent_count}  ·  {m:02d}:{s:02d}")
            self.total_label.config(text=f"Всего: {self.total_count}")
        except Exception: pass


def main():
    try: root = tk.Tk()
    except Exception as e: print("Tk:", e); return
    try: app = PulseAuto(root)
    except Exception as e:
        print("init:"); traceback.print_exc()
        try: messagebox.showerror("Ошибка", f"{e}\n\nПодробности в консоли.")
        except Exception: pass
        return
    root.mainloop()


if __name__ == "__main__":
    main()