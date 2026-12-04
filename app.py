from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import customtkinter as ctk
from PIL import Image, ImageDraw


APP = "Paowang Design Studio"
APP_VERSION = "1.3.0"
ROOT = (Path(sys.executable).resolve().parent
        if getattr(sys, "frozen", False) else Path(__file__).resolve().parent)
SETTINGS = ROOT / "toolbox-settings.json"
FONT = "Microsoft YaHei UI"

# Fixed paths on this machine, used as a fallback after relative paths.
FIXED = {
    "cutout_py": Path(r"D:\炮王电商设计工具\程序\炮王专业抠图\runtime\pythonw.exe"),
    "cutout_app": Path(r"D:\炮王电商设计工具\程序\炮王专业抠图\app.py"),
    "psd": Path(r"D:\炮王电商设计工具\程序\PSD一键转PNG工具\PSDTool.exe"),
    "upscale": Path(r"C:\Program Files\Upscayl\Upscayl.exe"),
}

# Which process name to watch for duplicate-launch detection.
PROC_HINTS = {
    "cutout": ("pythonw.exe", "professional-cutout"),
    "psd": ("PSDTool.exe", "PSD"),
    "upscale": ("Upscayl.exe", "Upscayl"),
}


def configure_windows_identity():
    """Give the toolbox its own stable taskbar identity and icon grouping."""
    if not sys.platform.startswith("win"):
        return
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            "Paowang.DesignStudio.Toolbox")
    except Exception:
        pass


def ensure_single_instance():
    """Keep one toolbox window; a repeated taskbar click restores it."""
    if not sys.platform.startswith("win"):
        return True
    try:
        import ctypes
        from ctypes import wintypes

        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        mutex = kernel32.CreateMutexW(None, False, "Local\\PaowangDesignStudio")
        if not mutex:
            return True
        # Keep the handle alive for the lifetime of this process.
        global _INSTANCE_MUTEX
        _INSTANCE_MUTEX = mutex
        if ctypes.get_last_error() != 183:  # ERROR_ALREADY_EXISTS
            return True

        user32 = ctypes.WinDLL("user32", use_last_error=True)
        hwnd = user32.FindWindowW(None, APP)
        if hwnd:
            user32.ShowWindow(hwnd, 9)  # SW_RESTORE
            user32.SetForegroundWindow(hwnd)
        return False
    except Exception:
        return True


def relative_candidates(root=ROOT):
    """Return portable candidates for source, frozen and integrated layouts.

    The official package uses Chinese folder names, while early development
    packages used ``professional-cutout``.  Search both without depending on
    this computer's drive letter.
    """
    root = Path(root)
    bases = []
    for base in (root, *list(root.parents)[:4]):
        for candidate in (base, base / "程序"):
            if candidate not in bases:
                bases.append(candidate)

    cutout_dirs = []
    for base in bases:
        for name in ("炮王专业抠图", "professional-cutout"):
            folder = base / name
            if folder not in cutout_dirs:
                cutout_dirs.append(folder)

    def unique(items):
        return tuple(dict.fromkeys(Path(item) for item in items))

    return {
        "cutout_py": unique(
            [folder / "runtime" / "pythonw.exe" for folder in cutout_dirs] +
            [folder / ".venv" / "Scripts" / "pythonw.exe"
             for folder in cutout_dirs]),
        "cutout_app": unique(folder / "app.py" for folder in cutout_dirs),
        "psd": unique(base / "PSD一键转PNG工具" / "PSDTool.exe"
                      for base in bases),
        "upscale": unique(
            [base / "Upscayl" / "Upscayl.exe" for base in bases] +
            [Path(r"C:\Program Files\Upscayl\Upscayl.exe")]),
    }


TOOLS = {
    "cutout": {
        "name": "专业 AI 抠图",
        "description": "产品图、透明材质、毛发与硬边抠图\n默认输出透明 PNG，支持 CUDA 批量处理",
        "color": "#2563EB",
        "kind": "cutout",
    },
    "psd": {
        "name": "PSD / PSB 导图",
        "description": "渲染图、主副图画板与高级 A+ 导出\n支持超大 PSB、批量画板和进度显示",
        "color": "#7C3AED",
        "kind": "layers",
    },
    "upscale": {
        "name": "AI 高清放大",
        "description": "使用 Upscayl 放大产品图和设计素材\n适合模糊修复、细节增强与 2×/4× 放大",
        "color": "#0891B2",
        "kind": "sparkles",
    },
}

# (settings key, friendly label, file dialog filter)
PATH_FIELDS = [
    ("cutout_py", "抠图运行环境 (pythonw.exe)", "可执行程序 *.exe"),
    ("cutout_app", "抠图主程序 (app.py)", "Python 程序 *.py"),
    ("psd", "PSD 导图程序 (PSDTool.exe)", "可执行程序 *.exe"),
    ("upscale", "高清放大程序 (Upscayl.exe)", "可执行程序 *.exe"),
]


def vector_icon(kind, color, canvas=160):
    image = Image.new("RGBA", (canvas, canvas), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    s = canvas / 24
    w = max(3, round(1.7 * s))

    def p(*values):
        return tuple(round(v * s) for v in values)

    def line(values):
        draw.line(p(*values), fill=color, width=w, joint="curve")

    if kind == "cutout":
        draw.ellipse(p(3, 4, 9, 10), outline=color, width=w)
        draw.ellipse(p(3, 14, 9, 20), outline=color, width=w)
        line((8, 9, 20, 18)); line((8, 15, 20, 6))
    elif kind == "layers":
        line((12, 3, 21, 8, 12, 13, 3, 8, 12, 3))
        line((4, 12, 12, 17, 20, 12)); line((4, 16, 12, 21, 20, 16))
    else:
        line((12, 2, 12, 7)); line((12, 17, 12, 22))
        line((2, 12, 7, 12)); line((17, 12, 22, 12))
        line((5, 5, 8, 8)); line((16, 16, 19, 19))
        line((19, 5, 16, 8)); line((8, 16, 5, 19))
        draw.ellipse(p(9, 9, 15, 15), fill=color)
    return image


class Toolbox:
    def __init__(self):
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        self.root = ctk.CTk()
        self.root.title(APP)
        self.root.geometry("1080x680")
        self.root.minsize(900, 600)
        self.root.configure(fg_color="#F1F5F9")
        self.images = {}
        self.settings = self._load_settings()
        self.status = ctk.StringVar(value="三个工具已就绪 · 点击卡片按钮启动")
        self.card_states = {}      # key -> {state_lbl, detail_lbl, button}
        self.settings_window = None
        self._set_icon()
        self._build()
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    # --------------------------------------------------------------- settings
    def _load_settings(self):
        try:
            data = json.loads(SETTINGS.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return {k: str(v) for k, v in data.items() if v}
        except (OSError, ValueError, TypeError):
            pass
        return {}

    def save_settings(self):
        try:
            SETTINGS.write_text(
                json.dumps(self.settings, ensure_ascii=False, indent=2), encoding="utf-8")
        except OSError as exc:
            self.status.set(f"设置保存失败：{exc}")

    def resolve(self, key):
        """custom setting -> relative path -> fixed machine path."""
        custom = self.settings.get(key)
        if custom and Path(custom).exists():
            return Path(custom)
        relatives = relative_candidates().get(key, ())
        for rel in relatives:
            if rel.exists():
                return rel
        fixed = FIXED.get(key)
        if fixed and fixed.exists():
            return fixed
        # Return the most meaningful path to show in the UI (relative first).
        return (relatives[0] if relatives else None) or fixed or Path(custom or "")

    # ------------------------------------------------------------------- icon
    def _set_icon(self):
        icon = ROOT / "toolbox.ico"
        if icon.exists():
            try:
                self.root.iconbitmap(str(icon))
            except Exception:
                pass

    # ------------------------------------------------------------------- build
    def _build(self):
        header = ctk.CTkFrame(self.root, height=132, corner_radius=0, fg_color="#111827")
        header.pack(fill="x")
        header.pack_propagate(False)
        title = ctk.CTkFrame(header, fg_color="transparent")
        title.pack(fill="both", expand=True, padx=42, pady=24)
        ctk.CTkLabel(title, text=APP, text_color="white",
                     font=(FONT, 28, "bold")).pack(anchor="w")
        ctk.CTkLabel(title, text="抠图 · PSD 导图 · 高清放大，一站式完成电商图片处理",
                     text_color="#94A3B8", font=(FONT, 12)).pack(anchor="w", pady=(5, 0))
        badge = ctk.CTkLabel(title, text="本地处理  ·  文件不会上传", text_color="#86EFAC",
                             fg_color="#16352A", corner_radius=14,
                             font=(FONT, 10, "bold"))
        badge.place(relx=1, rely=.5, anchor="e")

        # Reserve the footer before the expanding card area.  Packing the
        # expanding body first can push the footer and the card buttons below
        # the visible client area on 768p screens or at 125% Windows scaling.
        footer = ctk.CTkFrame(self.root, height=64, corner_radius=0, fg_color="#E2E8F0")
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)
        ctk.CTkLabel(footer, textvariable=self.status, text_color="#334155",
                     font=(FONT, 10), wraplength=720, justify="left").pack(side="left", padx=42)
        ctk.CTkButton(footer, text="⚙ 设置", width=76, height=30,
                      fg_color="#CBD5E1", hover_color="#94A3B8", text_color="#1E293B",
                      font=(FONT, 10, "bold"), command=self.open_settings).pack(side="right", padx=26)
        ctk.CTkLabel(footer, text=f"v{APP_VERSION}  ·  Windows 本地版", text_color="#94A3B8",
                     font=(FONT, 9)).pack(side="right")

        body = ctk.CTkFrame(self.root, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=32, pady=(18, 10))
        for index, (key, config) in enumerate(TOOLS.items()):
            card = self._tool_card(body, key, config)
            card.grid(row=0, column=index, sticky="nsew", padx=10)
            body.grid_columnconfigure(index, weight=1)
        body.grid_rowconfigure(0, weight=1)

    def _tool_card(self, parent, key, config):
        card = ctk.CTkFrame(parent, fg_color="white", corner_radius=18,
                            border_width=1, border_color="#E2E8F0")
        # Pack the primary action first and pin it to the bottom.  Tk's packer
        # allocates space in packing order; if the descriptive content is
        # packed first on a short screen, it can consume the card and clip the
        # button entirely.
        ready, state_text, detail = self._availability(key)
        button = ctk.CTkButton(card, text="打开工具", height=44, corner_radius=12,
                               fg_color=config["color"], hover_color=config["color"],
                               state="normal" if ready else "disabled",
                               font=(FONT, 13, "bold"),
                               command=lambda name=key: self.launch(name))
        button.pack(side="bottom", fill="x", padx=24, pady=(8, 18))

        icon_bg = ctk.CTkFrame(card, width=82, height=82, corner_radius=22,
                               fg_color=config["color"])
        icon_bg.pack(anchor="w", padx=24, pady=(20, 14))
        icon_bg.pack_propagate(False)
        image = ctk.CTkImage(vector_icon(config["kind"], "white"), size=(48, 48))
        self.images[key] = image
        ctk.CTkLabel(icon_bg, text="", image=image).pack(expand=True)
        ctk.CTkLabel(card, text=config["name"], text_color="#0F172A",
                     font=(FONT, 19, "bold")).pack(anchor="w", padx=24)
        ctk.CTkLabel(card, text=config["description"], text_color="#64748B",
                     justify="left", wraplength=260,
                     font=(FONT, 10)).pack(anchor="w", padx=24, pady=(7, 12))
        state_lbl = ctk.CTkLabel(card, text=state_text,
                                 text_color=("#16A34A" if ready else "#DC2626"),
                                 font=(FONT, 10, "bold"))
        state_lbl.pack(anchor="w", padx=24)
        detail_lbl = ctk.CTkLabel(card, text=detail, text_color="#94A3B8", wraplength=260,
                                  justify="left", font=(FONT, 8))
        detail_lbl.pack(anchor="w", padx=24, pady=(3, 8))
        ctk.CTkFrame(card, fg_color="transparent").pack(fill="both", expand=True)
        self.card_states[key] = {"state": state_lbl, "detail": detail_lbl, "button": button}
        return card

    def _availability(self, key):
        needed = self._required_paths(key)
        missing = [p for p in needed if not p.exists()]
        if missing:
            detail = "缺少：" + "、".join(p.name for p in missing)
            return False, "●  未找到", detail
        # Show the main executable; cutout is composed of two paths.
        detail = str(needed[0])
        return True, "●  已安装", detail

    def _required_paths(self, key):
        if key == "cutout":
            return (self.resolve("cutout_py"), self.resolve("cutout_app"))
        return (self.resolve(key),)

    def refresh_cards(self):
        for key in TOOLS:
            ready, state_text, detail = self._availability(key)
            widgets = self.card_states[key]
            widgets["state"].configure(
                text=state_text, text_color=("#16A34A" if ready else "#DC2626"))
            widgets["detail"].configure(text=detail)
            widgets["button"].configure(state="normal" if ready else "disabled")

    # ------------------------------------------------------------------- launch
    def launch(self, key):
        needed = self._required_paths(key)
        missing = [p for p in needed if not p.exists()]
        if missing:
            message = f"启动失败：找不到 {missing[0].name}\n路径：{missing[0]}\n请点击右下角「设置」重新定位。"
            self.status.set(message)
            return

        # Prevent duplicate launch: detect an existing process and activate it.
        existing = self._find_existing(key)
        if existing:
            title_keyword = {"cutout": "炮王专业抠图", "psd": "PSD", "upscale": "Upscayl"}.get(key)
            activated = self._activate(existing) or bool(title_keyword and self._activate_title(title_keyword))
            name = TOOLS[key]["name"]
            if activated:
                self.status.set(f"{name} 已经在运行，已为你切换到该窗口（未重复启动）。")
            else:
                self.status.set(f"{name} 已经在运行，未重复启动。请到任务栏手动切换。")
            return

        # Note when a custom path had to be ignored (e.g. after moving PCs).
        fallback_note = ""
        keys_to_check = ("cutout_py", "cutout_app") if key == "cutout" else (key,)
        for ck in keys_to_check:
            custom = self.settings.get(ck)
            if custom and not Path(custom).exists():
                fallback_note = "（自定义路径无效，已使用自动查找的路径）"
                break

        try:
            if key == "cutout":
                py = self.resolve("cutout_py")
                app = self.resolve("cutout_app")
                env = os.environ.copy()
                # Portable full package keeps both the model cache and Python
                # runtime next to app.py. Point rembg at that local package so
                # moving the toolbox to another drive never downloads to C:.
                if (app.parent / "models").exists():
                    env["U2NET_HOME"] = str(app.parent)
                runtime = app.parent / "runtime"
                # py 是 <runtime>\pythonw.exe，因此 py.parent 才是 runtime。
                # 用 py.parent.parent 会恒为 False，导致 PYTHONHOME / PATH
                # 永远不设置，抠图只能跑 CPU。这里按 py.parent 判定。
                if runtime.exists() and py.parent == runtime:
                    env["PYTHONHOME"] = str(runtime)
                    site = runtime / "Lib" / "site-packages"
                    # onnxruntime 的 CUDA provider 及其 cublas/cudnn 依赖
                    # 分散在多个目录，必须全部加入 PATH，否则会静默回退 CPU。
                    dll_dirs = [
                        runtime,
                        site / "onnxruntime" / "capi",
                        site / "nvidia" / "cu13" / "bin" / "x86_64",
                        site / "nvidia" / "cudnn" / "bin",
                    ]
                    extra = os.pathsep.join(str(d) for d in dll_dirs if d.exists())
                    env["PATH"] = extra + os.pathsep + env.get("PATH", "")
                subprocess.Popen([str(py), str(app)], cwd=str(app.parent), env=env)
            else:
                exe = self.resolve(key)
                subprocess.Popen([str(exe)], cwd=str(exe.parent))
            self.status.set(f"已启动：{TOOLS[key]['name']}{fallback_note}")
        except OSError as exc:
            self.status.set(f"启动失败：{exc} · 请点击「设置」检查路径")

    # ---- duplicate detection / window activation (Windows only) -------------
    @staticmethod
    def _process_snapshot():
        """Return {pid: executable_name} using the Windows Toolhelp32 API.

        Pure ctypes — no WMIC/PowerShell dependency, no external process,
        works even where wmic.exe has been removed (Windows 11 24H2+).
        """
        result = {}
        if not sys.platform.startswith("win"):
            return result
        try:
            import ctypes
            from ctypes import wintypes

            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

            class PROCESSENTRY32W(ctypes.Structure):
                _fields_ = [
                    ("dwSize", wintypes.DWORD),
                    ("cntUsage", wintypes.DWORD),
                    ("th32ProcessID", wintypes.DWORD),
                    ("th32DefaultHeapID", ctypes.POINTER(ctypes.c_ulong)),
                    ("th32ModuleID", wintypes.DWORD),
                    ("cntThreads", wintypes.DWORD),
                    ("th32ParentProcessID", wintypes.DWORD),
                    ("pcPriClassBase", ctypes.c_long),
                    ("dwFlags", wintypes.DWORD),
                    ("szExeFile", wintypes.WCHAR * 260),
                ]

            TH32CS_SNAPPROCESS = 0x00000002
            INVALID_HANDLE = wintypes.HANDLE(-1).value
            snapshot = kernel32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
            if snapshot == INVALID_HANDLE:
                return result
            try:
                entry = PROCESSENTRY32W()
                entry.dwSize = ctypes.sizeof(PROCESSENTRY32W)
                ok = kernel32.Process32FirstW(snapshot, ctypes.byref(entry))
                while ok:
                    result[int(entry.th32ProcessID)] = entry.szExeFile.lower()
                    ok = kernel32.Process32NextW(snapshot, ctypes.byref(entry))
            finally:
                kernel32.CloseHandle(snapshot)
        except Exception:
            pass
        return result

    def _find_existing(self, key):
        """Return a matching PID when the tool is already running."""
        exe_hint, _ = PROC_HINTS[key]
        snapshot = self._process_snapshot()
        matches = [pid for pid, name in snapshot.items() if name == exe_hint.lower()]
        if not matches:
            return None
        if key == "cutout":
            # pythonw.exe is shared by other tools; only treat it as the
            # cutout app when its window title matches our app. If no visible
            # matching window exists, do not block a legitimate launch.
            title_match = self._find_window_by_title("炮王专业抠图")
            if title_match:
                return title_match
            return None
        return matches[0]

    @staticmethod
    def _visible_windows():
        """Return list of (hwnd, pid, title) for visible titled windows."""
        windows = []
        if not sys.platform.startswith("win"):
            return windows
        try:
            import ctypes
            from ctypes import wintypes

            user32 = ctypes.WinDLL("user32", use_last_error=True)
            EnumWindowsProc = ctypes.WINFUNCTYPE(
                wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

            def callback(hwnd, _lparam):
                if user32.IsWindowVisible(hwnd):
                    length = user32.GetWindowTextLengthW(hwnd)
                    if length > 0:
                        buf = ctypes.create_unicode_buffer(length + 1)
                        user32.GetWindowTextW(hwnd, buf, length + 1)
                        p = wintypes.DWORD()
                        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(p))
                        windows.append((hwnd, int(p.value), buf.value))
                return True

            user32.EnumWindows(EnumWindowsProc(callback), 0)
        except Exception:
            pass
        return windows

    @classmethod
    def _find_window_by_title(cls, keyword):
        for hwnd, pid, title in cls._visible_windows():
            if keyword in title:
                return pid
        return None

    @classmethod
    def _activate(cls, pid):
        """Bring a visible window belonging to pid to the foreground."""
        if not pid or not sys.platform.startswith("win"):
            return False
        try:
            import ctypes
            hwnd = None
            for h, p, _title in cls._visible_windows():
                if p == pid:
                    hwnd = h
                    break
            if not hwnd:
                return False
            return cls._show_window(hwnd)
        except Exception:
            return False

    @classmethod
    def _activate_title(cls, keyword):
        """Bring a visible window whose title contains keyword to foreground."""
        if not keyword:
            return False
        try:
            for hwnd, _pid, title in cls._visible_windows():
                if keyword.lower() in title.lower():
                    return cls._show_window(hwnd)
        except Exception:
            pass
        return False

    @staticmethod
    def _show_window(hwnd):
        try:
            import ctypes
            user32 = ctypes.WinDLL("user32", use_last_error=True)
            SW_RESTORE = 9
            user32.ShowWindow(hwnd, SW_RESTORE)
            user32.SetForegroundWindow(hwnd)
            return True
        except Exception:
            return False

    # ----------------------------------------------------------------- settings
    def open_settings(self):
        if self.settings_window is not None and self.settings_window.winfo_exists():
            self.settings_window.lift()
            return
        top = ctk.CTkToplevel(self.root)
        self.settings_window = top
        top.title("工具箱设置")
        top.geometry("720x560")
        top.minsize(680, 520)
        top.resizable(True, True)
        top.lift()
        top.transient(self.root)

        head = ctk.CTkFrame(top, fg_color="transparent")
        head.pack(fill="x", padx=24, pady=(18, 6))
        ctk.CTkLabel(head, text="路径设置", text_color="#0F172A",
                     font=(FONT, 18, "bold")).pack(anchor="w")
        ctk.CTkLabel(head, text="优先使用下方自定义路径；未设置时自动查找相对路径，再回退到本机固定路径。",
                     text_color="#64748B", font=(FONT, 10), wraplength=660,
                     justify="left").pack(anchor="w", pady=(4, 0))

        scroll = ctk.CTkScrollableFrame(top, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=18, pady=8)

        self.path_vars = {}
        self.path_status = {}
        for key, label, filt in PATH_FIELDS:
            self.path_vars[key] = ctk.StringVar(value=str(self.resolve(key)))
            row = ctk.CTkFrame(scroll, fg_color="#F8FAFC", corner_radius=10)
            row.pack(fill="x", pady=6)
            top_row = ctk.CTkFrame(row, fg_color="transparent")
            top_row.pack(fill="x", padx=12, pady=(10, 2))
            ctk.CTkLabel(top_row, text=label, text_color="#0F172A",
                         font=(FONT, 11, "bold")).pack(side="left")
            status = ctk.CTkLabel(top_row, text="检查中…", text_color="#64748B",
                                  font=(FONT, 9))
            status.pack(side="right")
            self.path_status[key] = status
            entry_row = ctk.CTkFrame(row, fg_color="transparent")
            entry_row.pack(fill="x", padx=12, pady=(2, 10))
            ctk.CTkEntry(entry_row, textvariable=self.path_vars[key],
                         font=(FONT, 9)).pack(side="left", fill="x", expand=True, padx=(0, 6))
            ctk.CTkButton(entry_row, text="浏览…", width=64, height=28,
                          fg_color="#E2E8F0", hover_color="#CBD5E1", text_color="#1E293B",
                          font=(FONT, 10),
                          command=lambda k=key, f=filt: self.browse_path(k, f)).pack(side="left", padx=(0, 6))
            ctk.CTkButton(entry_row, text="打开文件夹", width=84, height=28,
                          fg_color="#E2E8F0", hover_color="#CBD5E1", text_color="#1E293B",
                          font=(FONT, 10),
                          command=lambda k=key: self.open_folder(k)).pack(side="left")

        actions = ctk.CTkFrame(top, fg_color="transparent")
        actions.pack(fill="x", padx=24, pady=(4, 18))
        ctk.CTkButton(actions, text="检查安装状态", height=34,
                      fg_color="#EFF6FF", hover_color="#DBEAFE", text_color="#2563EB",
                      font=(FONT, 11), command=self.check_paths).pack(side="left", padx=(0, 8))
        ctk.CTkButton(actions, text="恢复默认路径", height=34,
                      fg_color="#FFF7ED", hover_color="#FFEDD5", text_color="#C2410C",
                      font=(FONT, 11), command=self.restore_defaults).pack(side="left", padx=(0, 8))
        ctk.CTkButton(actions, text="保存并关闭", height=34,
                      fg_color="#2563EB", hover_color="#1D4ED8", text_color="white",
                      font=(FONT, 11, "bold"), command=self.save_and_close).pack(side="right")

        self.check_paths()

    def browse_path(self, key, filt):
        from tkinter import filedialog
        path = filedialog.askopenfilename(title="选择程序文件", filetypes=[(filt, "*.*")])
        if path:
            self.path_vars[key].set(path)
            self.path_status[key].configure(text="已选择（未保存）", text_color="#F59E0B")

    def open_folder(self, key):
        path = Path(self.path_vars[key].get())
        target = path if path.is_dir() else path.parent
        if target.exists():
            subprocess.Popen(["explorer", str(target)])
        else:
            self.status.set(f"文件夹不存在：{target}")

    def check_paths(self):
        for key, _label, _filt in PATH_FIELDS:
            value = Path(self.path_vars[key].get())
            ok = value.exists()
            self.path_status[key].configure(
                text=("✓ 可用" if ok else "✗ 不存在"),
                text_color=("#16A34A" if ok else "#DC2626"))

    def restore_defaults(self):
        for key, _label, _filt in PATH_FIELDS:
            relatives = relative_candidates().get(key, ())
            fallback = next((path for path in relatives if path.exists()), None)
            fallback = fallback or FIXED.get(key)
            self.path_vars[key].set(str(fallback or ""))
        self.status.set("已恢复默认路径，点击「保存并关闭」生效")
        self.check_paths()

    def save_and_close(self):
        for key, _label, _filt in PATH_FIELDS:
            value = self.path_vars[key].get().strip()
            if value:
                self.settings[key] = value
            else:
                self.settings.pop(key, None)
        self.save_settings()
        self.refresh_cards()
        self.status.set("路径设置已保存")
        if self.settings_window is not None:
            self.settings_window.destroy()
            self.settings_window = None

    # -------------------------------------------------------------------- misc
    def close(self):
        self.save_settings()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


def selftest():
    """Headless checks for portable path discovery and bundled resources."""
    import tempfile

    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)})

    check("英文品牌名称已生效", APP == "Paowang Design Studio", APP)

    with tempfile.TemporaryDirectory(prefix="paowang_toolbox_") as td:
        package = Path(td) / "炮王电商设计工具" / "程序"
        toolbox = package / "炮王电商设计工具箱"
        cutout = package / "炮王专业抠图"
        psd = package / "PSD一键转PNG工具"
        runtime = cutout / "runtime"
        runtime.mkdir(parents=True)
        psd.mkdir(parents=True)
        toolbox.mkdir(parents=True)
        for path in (runtime / "pythonw.exe", cutout / "app.py",
                     psd / "PSDTool.exe"):
            path.write_bytes(b"test")
        candidates = relative_candidates(toolbox)
        check("移动盘符后自动识别中文抠图目录",
              runtime / "pythonw.exe" in candidates["cutout_py"]
              and cutout / "app.py" in candidates["cutout_app"])
        check("移动盘符后自动识别 PSD 导图目录",
              psd / "PSDTool.exe" in candidates["psd"])
        frozen_root = toolbox / "发行版" / "炮王电商设计工具箱"
        frozen_candidates = relative_candidates(frozen_root)
        check("冻结版嵌套目录仍能回溯程序根目录",
              runtime / "pythonw.exe" in frozen_candidates["cutout_py"]
              and psd / "PSDTool.exe" in frozen_candidates["psd"])

    for kind in ("cutout", "layers", "sparkles"):
        image = vector_icon(kind, "white")
        check(f"{kind} 矢量图标可生成", image.size == (160, 160), image.size)

    current = relative_candidates()
    check("当前电脑能定位抠图运行环境",
          any(path.exists() for path in current["cutout_py"]))
    check("当前电脑能定位抠图主程序",
          any(path.exists() for path in current["cutout_app"]))
    check("当前电脑能定位 PSD 导图程序",
          any(path.exists() for path in current["psd"]))
    check("当前电脑能定位高清放大程序",
          any(path.exists() for path in current["upscale"]))

    result = {
        "selftest": "PASS" if all(item["ok"] for item in checks) else "FAIL",
        "version": APP_VERSION,
        "checks": checks,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["selftest"] == "PASS" else 1


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        raise SystemExit(selftest())
    configure_windows_identity()
    if ensure_single_instance():
        Toolbox().run()
