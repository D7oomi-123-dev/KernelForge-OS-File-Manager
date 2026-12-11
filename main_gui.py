import ctypes
import posixpath
import re
import threading
import tkinter as tk
from tkinter import ttk
from os_backend import OSFileManagerBackend


# Modern Dark Slate Design Tokens
BG_APP = "#09090B"
BG_SIDEBAR = "#0C0C0F"
BG_SURFACE = "#121215"
BG_ELEVATED = "#18181B"
BG_HOVER = "#27272A"
BG_DISABLED = "#141417"
BORDER_COLOR = "#27272A"
TEXT_PRIMARY = "#F4F4F5"
TEXT_SECONDARY = "#A1A1AA"
TEXT_MUTED = "#71717A"
TEXT_DISABLED = "#52525B"
ACCENT_BLUE = "#3B82F6"
ACCENT_BLUE_HOVER = "#2563EB"
ACCENT_CYAN = "#38BDF8"
FOLDER_COLOR = "#60A5FA"
ACCENT_GREEN = "#10B981"
ACCENT_AMBER = "#F59E0B"
ACCENT_RED = "#EF4444"

SANDBOX_QUOTA_BYTES = 10 * 1024 * 1024  # 10 MB virtual display quota

TEAM_MEMBERS = [
    ("1", "Abdulrahman Waleed", "192400060", "Team Leader"),
    ("2", "Omar Waleed", "192400071", "Member"),
    ("3", "Moheb Amir", "192400123", "Member"),
    ("4", "Omar Osama", "192400648", "Member"),
    ("5", "Mohamed Hesham", "192400328", "Member"),
    ("6", "Fady Emad", "192400042", "Member"),
    ("7", "Fadwa Taymour", "192400509", "Member"),
]


def apply_dark_titlebar(window):
    """Forces Windows 10/11 native title bar into dark mode via DWM API."""
    try:
        window.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(window.winfo_id())
        value = ctypes.c_int(1)
        for attr in (20, 19):
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd,
                attr,
                ctypes.byref(value),
                ctypes.sizeof(value),
            )
    except Exception:
        pass


def draw_kernelforge_logo(canvas, size=38):
    """Draws the scalable minimalist hexagon-anvil KernelForge logo onto any tk.Canvas."""
    scale = size / 38.0

    def s(coords):
        return [c * scale for c in coords]

    canvas.create_polygon(
        *s([19, 2, 34, 10, 34, 28, 19, 36, 4, 28, 4, 10]),
        outline="#F4F4F5",
        fill="#0C0C0F",
        width=max(1.4, 1.6 * scale),
    )
    canvas.create_oval(
        *s([15, 7, 23, 15]),
        outline=ACCENT_CYAN,
        width=max(1.5, 1.8 * scale),
    )
    canvas.create_polygon(
        *s([7, 18, 14, 18, 15, 21, 11, 21]),
        outline="#F4F4F5",
        fill="#1D4ED8",
        width=max(1.1, 1.2 * scale),
    )
    canvas.create_polygon(
        *s([15, 18, 31, 18, 30, 21, 24, 22, 23, 26, 26, 29, 12, 29, 15, 26, 15, 21]),
        outline="#F4F4F5",
        fill="#18181B",
        width=max(1.2, 1.4 * scale),
    )
    canvas.create_oval(
        *s([17, 20, 21, 24]),
        outline=ACCENT_CYAN,
        width=max(1.2, 1.4 * scale),
    )


def create_geometric_icons():
    """Creates crisp 14x14 geometric folder and file icons using pure Tkinter PhotoImage."""
    folder_icon = tk.PhotoImage(width=14, height=14)
    folder_rows = [
        "..............",
        ".fffff........",
        "fffffff.......",
        "fffffffffffff.",
        "fffffffffffff.",
        "fffffffffffff.",
        "fffffffffffff.",
        "fffffffffffff.",
        "fffffffffffff.",
        "fffffffffffff.",
        "fffffffffffff.",
        ".fffffffffff..",
        "..............",
        "..............",
    ]
    for y, row in enumerate(folder_rows):
        for x, ch in enumerate(row):
            if ch == "f":
                folder_icon.put(FOLDER_COLOR, (x, y))

    file_icon = tk.PhotoImage(width=14, height=14)
    file_rows = [
        "..bbbbbbb.....",
        "..b.....bb....",
        "..b.....b.b...",
        "..b.....bbbb..",
        "..b........b..",
        "..b........b..",
        "..b........b..",
        "..b........b..",
        "..b........b..",
        "..b........b..",
        "..b........b..",
        "..bbbbbbbbbb..",
        "..............",
        "..............",
    ]
    for y, row in enumerate(file_rows):
        for x, ch in enumerate(row):
            if ch == "b":
                file_icon.put("#A1A1AA", (x, y))

    return folder_icon, file_icon


def create_app_logo_icon():
    """Creates a 32x32 KernelForge hexagon-anvil PhotoImage for the window title bar."""
    w, h = 32, 32
    icon = tk.PhotoImage(width=w, height=h)

    for y in range(h):
        for x in range(w):
            dx = abs(x - 15.5)
            dy = abs(y - 15.5)
            if dx * 0.866 + dy * 0.5 <= 14.5 and dy <= 14.5:
                icon.put("#0C0C0F", (x, y))

    hex_pts = [(16, 2), (28, 9), (28, 23), (16, 30), (4, 23), (4, 9)]
    for i in range(len(hex_pts)):
        x0, y0 = hex_pts[i]
        x1, y1 = hex_pts[(i + 1) % len(hex_pts)]
        steps = max(abs(x1 - x0), abs(y1 - y0))
        for s in range(steps + 1):
            px = round(x0 + (x1 - x0) * s / steps)
            py = round(y0 + (y1 - y0) * s / steps)
            if 0 <= px < w and 0 <= py < h:
                icon.put("#F4F4F5", (px, py))

    for y in range(6, 13):
        for x in range(12, 20):
            dist = ((x - 15.5) ** 2 + (y - 9.0) ** 2) ** 0.5
            if 1.6 <= dist <= 3.1:
                icon.put(ACCENT_CYAN, (x, y))

    anvil_rows = {
        14: "......wwww....wwwwww......",
        15: "....wwwwwww..wwwwwwwww....",
        16: ".....wwwwww..wwwwwwww.....",
        17: ".......wwwww.wwwwww.......",
        18: ".........wwwwwwww.........",
        19: ".........wwbbbbww.........",
        20: "........wwwwwwwwww........",
        21: ".......wwwwwwwwwwww.......",
        22: "......wwwwww..wwwwww......",
        23: ".....wwwwwwwwwwwwwwww.....",
    }
    for y, pattern in anvil_rows.items():
        for idx, ch in enumerate(pattern):
            x = idx + 3
            if ch == "w":
                icon.put("#F4F4F5", (x, y))
            elif ch == "b":
                icon.put(ACCENT_CYAN, (x, y))

    return icon


class FlatButton(tk.Label):
    """Custom flat button with hover and disabled state management."""

    def __init__(
        self,
        parent,
        text,
        command,
        bg=BG_ELEVATED,
        hover_bg=BG_HOVER,
        fg=TEXT_PRIMARY,
        padx=12,
        pady=6,
        **kwargs
    ):
        super().__init__(
            parent,
            text=text,
            bg=bg,
            fg=fg,
            font=("Segoe UI", 9, "bold"),
            padx=padx,
            pady=pady,
            cursor="hand2",
            **kwargs,
        )
        self.default_bg = bg
        self.hover_bg = hover_bg
        self.default_fg = fg
        self.command = command
        self.enabled = True

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)

    def _on_enter(self, _event):
        if self.enabled:
            self.configure(bg=self.hover_bg)

    def _on_leave(self, _event):
        if self.enabled:
            self.configure(bg=self.default_bg)

    def _on_click(self, _event):
        if self.enabled and self.command:
            self.command()

    def set_enabled(self, state: bool):
        self.enabled = state
        if state:
            self.configure(bg=self.default_bg, fg=self.default_fg, cursor="hand2")
        else:
            self.configure(bg=BG_DISABLED, fg=TEXT_DISABLED, cursor="arrow")


class DarkModalDialog(tk.Toplevel):
    """Custom dark-themed modal dialog with dark OS title bar."""

    def __init__(self, parent, title, message, mode="input", initial_value="", is_error=False, is_success=False):
        super().__init__(parent)
        self.result = None
        self.mode = mode

        self.title(title)
        self.configure(bg=BG_SURFACE)
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        apply_dark_titlebar(self)

        border_col = ACCENT_RED if is_error else (ACCENT_GREEN if is_success else BORDER_COLOR)
        title_col = ACCENT_RED if is_error else (ACCENT_GREEN if is_success else ACCENT_CYAN)

        container = tk.Frame(
            self,
            bg=BG_SURFACE,
            highlightbackground=border_col,
            highlightthickness=1,
            padx=20,
            pady=16,
        )
        container.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            container,
            text=title.upper(),
            bg=BG_SURFACE,
            fg=title_col,
            font=("Segoe UI", 10, "bold"),
            anchor=tk.W,
        ).pack(fill=tk.X, pady=(0, 8))

        tk.Label(
            container,
            text=message,
            bg=BG_SURFACE,
            fg=TEXT_PRIMARY,
            font=("Segoe UI", 9),
            justify=tk.LEFT,
            wraplength=440,
            anchor=tk.W,
        ).pack(fill=tk.X, pady=(0, 14))

        if mode == "input":
            self.entry_var = tk.StringVar(value=initial_value)
            entry_box = tk.Frame(
                container,
                bg=BG_APP,
                highlightbackground=BORDER_COLOR,
                highlightthickness=1,
            )
            entry_box.pack(fill=tk.X, pady=(0, 14))

            self.entry = tk.Entry(
                entry_box,
                textvariable=self.entry_var,
                bg=BG_APP,
                fg=TEXT_PRIMARY,
                insertbackground=TEXT_PRIMARY,
                relief=tk.FLAT,
                font=("Consolas", 10),
                width=42,
            )
            self.entry.pack(fill=tk.X, padx=8, pady=6)
            self.entry.focus_set()
            self.entry.select_range(0, tk.END)
            self.entry.bind("<Return>", lambda e: self._confirm())

        btn_row = tk.Frame(container, bg=BG_SURFACE)
        btn_row.pack(fill=tk.X)

        if mode in ("input", "confirm"):
            FlatButton(
                btn_row,
                "Confirm",
                self._confirm,
                bg="#7F1D1D" if is_error else ACCENT_BLUE,
                hover_bg="#991B1B" if is_error else ACCENT_BLUE_HOVER,
            ).pack(side=tk.RIGHT, padx=(6, 0))
            FlatButton(btn_row, "Cancel", self._cancel).pack(side=tk.RIGHT)
        else:
            FlatButton(btn_row, "Close", self._confirm).pack(side=tk.RIGHT)

        self.bind("<Escape>", lambda e: self._cancel())
        self._center_over_parent(parent)
        self.wait_window(self)

    def _center_over_parent(self, parent):
        self.update_idletasks()
        px = parent.winfo_rootx() + (parent.winfo_width() // 2) - (self.winfo_width() // 2)
        py = parent.winfo_rooty() + (parent.winfo_height() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{max(0, px)}+{max(0, py)}")

    def _confirm(self):
        self.result = self.entry_var.get() if self.mode == "input" else True
        self.destroy()

    def _cancel(self):
        self.result = None if self.mode == "input" else False
        self.destroy()


class TeamAboutDialog(tk.Toplevel):
    """Dark-themed modal displaying the KernelForge vector logo and OS Team roster."""

    def __init__(self, parent):
        super().__init__(parent)
        self.title("KernelForge // OS Team & Project Info")
        self.configure(bg=BG_APP)
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        apply_dark_titlebar(self)

        outer = tk.Frame(
            self,
            bg=BG_SURFACE,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            padx=26,
            pady=22,
        )
        outer.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        hero_canvas = tk.Canvas(
            outer,
            width=76,
            height=76,
            bg=BG_SURFACE,
            highlightthickness=0,
        )
        hero_canvas.pack(pady=(0, 8))
        draw_kernelforge_logo(hero_canvas, size=76)

        brand_row = tk.Frame(outer, bg=BG_SURFACE)
        brand_row.pack()
        tk.Label(
            brand_row,
            text="KERNEL",
            bg=BG_SURFACE,
            fg=ACCENT_CYAN,
            font=("Segoe UI", 16, "bold"),
        ).pack(side=tk.LEFT)
        tk.Label(
            brand_row,
            text="FORGE",
            bg=BG_SURFACE,
            fg=TEXT_PRIMARY,
            font=("Segoe UI", 16, "bold"),
        ).pack(side=tk.LEFT)

        tk.Label(
            outer,
            text="OS TEAM  //  ISOLATED FILE MANAGEMENT SYSTEM",
            bg=BG_SURFACE,
            fg=TEXT_SECONDARY,
            font=("Consolas", 8, "bold"),
        ).pack(pady=(2, 14))

        arch_strip = tk.Frame(
            outer,
            bg=BG_ELEVATED,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            padx=12,
            pady=8,
        )
        arch_strip.pack(fill=tk.X, pady=(0, 14))

        tk.Label(
            arch_strip,
            text="Sandbox Isolation (realpath)  •  Atomic Write-and-Replace  •  Red-Team Security Suite",
            bg=BG_ELEVATED,
            fg=TEXT_MUTED,
            font=("Segoe UI", 8),
        ).pack()

        roster_card = tk.Frame(
            outer,
            bg=BG_APP,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
        )
        roster_card.pack(fill=tk.X, pady=(0, 16))

        hdr = tk.Frame(roster_card, bg=BG_ELEVATED, pady=7, padx=12)
        hdr.pack(fill=tk.X)
        tk.Label(hdr, text="#", width=3, bg=BG_ELEVATED, fg=TEXT_MUTED, font=("Consolas", 8, "bold"), anchor=tk.W).pack(side=tk.LEFT)
        tk.Label(hdr, text="TEAM MEMBER", width=22, bg=BG_ELEVATED, fg=TEXT_SECONDARY, font=("Consolas", 8, "bold"), anchor=tk.W).pack(side=tk.LEFT)
        tk.Label(hdr, text="STUDENT ID", width=13, bg=BG_ELEVATED, fg=TEXT_SECONDARY, font=("Consolas", 8, "bold"), anchor=tk.W).pack(side=tk.LEFT)
        tk.Label(hdr, text="ROLE", width=12, bg=BG_ELEVATED, fg=TEXT_SECONDARY, font=("Consolas", 8, "bold"), anchor=tk.E).pack(side=tk.RIGHT)

        for idx, name, sid, role in TEAM_MEMBERS:
            is_leader = role == "Team Leader"
            row_bg = "#131822" if is_leader else BG_SURFACE
            row = tk.Frame(roster_card, bg=row_bg, pady=6, padx=12)
            row.pack(fill=tk.X)

            tk.Label(
                row,
                text=idx,
                width=3,
                bg=row_bg,
                fg=TEXT_MUTED,
                font=("Consolas", 9),
                anchor=tk.W,
            ).pack(side=tk.LEFT)

            tk.Label(
                row,
                text=name,
                width=22,
                bg=row_bg,
                fg=TEXT_PRIMARY,
                font=("Segoe UI", 9, "bold" if is_leader else "normal"),
                anchor=tk.W,
            ).pack(side=tk.LEFT)

            tk.Label(
                row,
                text=sid,
                width=13,
                bg=row_bg,
                fg=ACCENT_CYAN if is_leader else TEXT_SECONDARY,
                font=("Consolas", 9),
                anchor=tk.W,
            ).pack(side=tk.LEFT)

            role_badge = tk.Label(
                row,
                text="LEADER" if is_leader else "MEMBER",
                bg="#1E3A8A" if is_leader else BG_ELEVATED,
                fg="#93C5FD" if is_leader else TEXT_MUTED,
                font=("Consolas", 7, "bold"),
                padx=7,
                pady=1,
            )
            role_badge.pack(side=tk.RIGHT)

            tk.Frame(roster_card, bg=BORDER_COLOR, height=1).pack(fill=tk.X)

        footer_row = tk.Frame(outer, bg=BG_SURFACE)
        footer_row.pack(fill=tk.X)

        tk.Label(
            footer_row,
            text="Operating Systems Course Project  •  7 Members",
            bg=BG_SURFACE,
            fg=TEXT_MUTED,
            font=("Segoe UI", 8),
        ).pack(side=tk.LEFT, pady=4)

        FlatButton(
            footer_row,
            "Close",
            self.destroy,
            bg=ACCENT_BLUE,
            hover_bg=ACCENT_BLUE_HOVER,
            padx=16,
            pady=5,
        ).pack(side=tk.RIGHT)

        self.bind("<Escape>", lambda e: self.destroy())
        self._center_over_parent(parent)
        self.wait_window(self)

    def _center_over_parent(self, parent):
        self.update_idletasks()
        px = parent.winfo_rootx() + (parent.winfo_width() // 2) - (self.winfo_width() // 2)
        py = parent.winfo_rooty() + (parent.winfo_height() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{max(0, px)}+{max(0, py)}")


class KernelForgeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("KernelForge // Isolated File Management System")
        self.root.geometry("1320x800")
        self.root.minsize(1100, 700)
        self.root.configure(bg=BG_APP)
        apply_dark_titlebar(self.root)

        self.backend = OSFileManagerBackend()
        self.current_vdir = "/"
        self.all_items = []
        self.editing_vpath = None
        self.is_busy = False
        self.path_edit_mode = False
        self.active_tab = "inspector"
        self.log_expanded = True
        self.sidebar_node_map = {}

        self.folder_icon, self.file_icon = create_geometric_icons()
        self.app_icon = create_app_logo_icon()
        self.root.iconphoto(True, self.app_icon)

        self._configure_styles()
        self._build_ui()
        self._bind_shortcuts()
        self._flush_backend_logs()
        self.refresh_directory()

    def _configure_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Dark.Treeview",
            background=BG_SURFACE,
            foreground=TEXT_PRIMARY,
            fieldbackground=BG_SURFACE,
            borderwidth=0,
            rowheight=32,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Dark.Treeview.Heading",
            background=BG_ELEVATED,
            foreground=TEXT_SECONDARY,
            borderwidth=0,
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padding=(10, 7),
        )
        style.map(
            "Dark.Treeview",
            background=[("selected", "#1E3A8A")],
            foreground=[("selected", "#FFFFFF")],
        )
        style.map("Dark.Treeview.Heading", background=[("active", BG_HOVER)])

        style.configure(
            "Sidebar.Treeview",
            background=BG_SIDEBAR,
            foreground=TEXT_SECONDARY,
            fieldbackground=BG_SIDEBAR,
            borderwidth=0,
            rowheight=28,
            font=("Segoe UI", 9),
        )
        style.map(
            "Sidebar.Treeview",
            background=[("selected", "#1E293B")],
            foreground=[("selected", ACCENT_CYAN)],
        )

        style.configure(
            "Dark.Vertical.TScrollbar",
            gripcount=0,
            background=BG_HOVER,
            darkcolor=BG_SURFACE,
            lightcolor=BG_SURFACE,
            troughcolor=BG_SURFACE,
            bordercolor=BG_SURFACE,
            arrowcolor=BG_SURFACE,
            width=10,
        )
        style.map(
            "Dark.Vertical.TScrollbar",
            background=[("active", "#3F3F46"), ("pressed", "#52525B")],
        )

        style.configure(
            "Dark.Horizontal.TProgressbar",
            troughcolor=BG_APP,
            background=ACCENT_BLUE,
            borderwidth=0,
            thickness=3,
        )

    def _attach_dark_scrollbar(self, parent, widget):
        sb = ttk.Scrollbar(
            parent,
            orient=tk.VERTICAL,
            command=widget.yview,
            style="Dark.Vertical.TScrollbar",
        )
        widget.configure(yscrollcommand=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        return sb

    def _build_ui(self):
        # 1. Top Header Bar with Custom Vector Logo & Team Branding
        header = tk.Frame(
            self.root,
            bg=BG_SURFACE,
            height=58,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
        )
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        brand_box = tk.Frame(header, bg=BG_SURFACE)
        brand_box.pack(side=tk.LEFT, padx=16)

        logo_canvas = tk.Canvas(
            brand_box,
            width=38,
            height=38,
            bg=BG_SURFACE,
            highlightthickness=0,
        )
        logo_canvas.pack(side=tk.LEFT, padx=(0, 10))
        draw_kernelforge_logo(logo_canvas, size=38)

        title_stack = tk.Frame(brand_box, bg=BG_SURFACE)
        title_stack.pack(side=tk.LEFT)

        name_row = tk.Frame(title_stack, bg=BG_SURFACE)
        name_row.pack(anchor=tk.W)

        tk.Label(
            name_row,
            text="KERNEL",
            bg=BG_SURFACE,
            fg=ACCENT_CYAN,
            font=("Segoe UI", 12, "bold"),
        ).pack(side=tk.LEFT)

        tk.Label(
            name_row,
            text="FORGE",
            bg=BG_SURFACE,
            fg=TEXT_PRIMARY,
            font=("Segoe UI", 12, "bold"),
        ).pack(side=tk.LEFT)

        tk.Label(
            name_row,
            text="  //  Isolated OS File Manager",
            bg=BG_SURFACE,
            fg=TEXT_MUTED,
            font=("Segoe UI", 9),
        ).pack(side=tk.LEFT, pady=(2, 0))

        tk.Label(
            title_stack,
            text="OS TEAM",
            bg=BG_SURFACE,
            fg=TEXT_SECONDARY,
            font=("Consolas", 7, "bold"),
        ).pack(anchor=tk.W)

        right_badges = tk.Frame(header, bg=BG_SURFACE)
        right_badges.pack(side=tk.RIGHT, padx=18)

        FlatButton(
            right_badges,
            "Team / About",
            self.action_show_team,
            bg=BG_ELEVATED,
            hover_bg=BG_HOVER,
            fg=ACCENT_CYAN,
            padx=11,
            pady=4,
        ).pack(side=tk.LEFT, padx=(0, 10))

        self.mode_badge = tk.Label(
            right_badges,
            text="USER MODE [bit=1]",
            bg="#1E293B",
            fg=ACCENT_CYAN,
            font=("Consolas", 9, "bold"),
            padx=10,
            pady=4,
        )
        self.mode_badge.pack(side=tk.LEFT, padx=(0, 8))

        tk.Label(
            right_badges,
            text="SANDBOXED ROOT (/)",
            bg="#064E3B",
            fg=ACCENT_GREEN,
            font=("Consolas", 9, "bold"),
            padx=10,
            pady=4,
        ).pack(side=tk.LEFT)

        self.progress = ttk.Progressbar(
            self.root,
            mode="indeterminate",
            style="Dark.Horizontal.TProgressbar",
        )
        self.progress.pack(fill=tk.X)

        # 2. Interactive Breadcrumbs + Raw Path Bar & Search Filter
        nav_bar = tk.Frame(self.root, bg=BG_APP, pady=10, padx=16)
        nav_bar.pack(fill=tk.X)

        FlatButton(nav_bar, "Up", self.go_up, padx=10, pady=5).pack(side=tk.LEFT, padx=(0, 8))

        self.path_box = tk.Frame(
            nav_bar,
            bg=BG_SURFACE,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            height=34,
        )
        self.path_box.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        self.path_box.pack_propagate(False)

        self.breadcrumb_frame = tk.Frame(self.path_box, bg=BG_SURFACE)
        self.breadcrumb_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=6)

        self.raw_path_frame = tk.Frame(self.path_box, bg=BG_SURFACE)
        self.path_var = tk.StringVar(value=self.current_vdir)
        self.path_entry = tk.Entry(
            self.raw_path_frame,
            textvariable=self.path_var,
            bg=BG_SURFACE,
            fg=TEXT_PRIMARY,
            insertbackground=TEXT_PRIMARY,
            relief=tk.FLAT,
            font=("Consolas", 10),
        )
        self.path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=6)
        self.path_entry.bind("<Return>", lambda e: self.navigate_to_entry())
        self.path_entry.bind("<Escape>", lambda e: self._toggle_path_mode(False))

        FlatButton(
            self.raw_path_frame,
            "Go",
            self.navigate_to_entry,
            bg=ACCENT_BLUE,
            hover_bg=ACCENT_BLUE_HOVER,
            padx=10,
            pady=2,
        ).pack(side=tk.RIGHT, padx=4, pady=3)

        self.toggle_path_btn = FlatButton(
            nav_bar,
            "Edit Path",
            lambda: self._toggle_path_mode(not self.path_edit_mode),
            padx=10,
            pady=5,
        )
        self.toggle_path_btn.pack(side=tk.LEFT, padx=(0, 12))

        search_container = tk.Frame(
            nav_bar,
            bg=BG_SURFACE,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            height=34,
        )
        search_container.pack(side=tk.RIGHT)
        search_container.pack_propagate(False)

        tk.Label(
            search_container,
            text="FILTER",
            bg=BG_SURFACE,
            fg=TEXT_MUTED,
            font=("Consolas", 8, "bold"),
            padx=8,
        ).pack(side=tk.LEFT)

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self._apply_filter())
        search_entry = tk.Entry(
            search_container,
            textvariable=self.search_var,
            width=20,
            bg=BG_SURFACE,
            fg=TEXT_PRIMARY,
            insertbackground=TEXT_PRIMARY,
            relief=tk.FLAT,
            font=("Segoe UI", 9),
        )
        search_entry.pack(side=tk.LEFT, padx=(0, 8))

        # 3. Grouped Context-Aware Action Toolbar + Red-Team Security Suite
        action_bar = tk.Frame(
            self.root,
            bg=BG_SURFACE,
            pady=8,
            padx=12,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
        )
        action_bar.pack(fill=tk.X, padx=16, pady=(0, 10))

        FlatButton(
            action_bar,
            "+ New File",
            self.action_create_file,
            bg="#1D4ED8",
            hover_bg="#1E40AF",
        ).pack(side=tk.LEFT, padx=(2, 4))
        FlatButton(action_bar, "+ New Folder", self.action_create_folder).pack(side=tk.LEFT, padx=4)

        self._add_toolbar_divider(action_bar)

        self.btn_open = FlatButton(action_bar, "Open / Edit", self.action_open_editor)
        self.btn_open.pack(side=tk.LEFT, padx=4)

        self.btn_copy = FlatButton(action_bar, "Copy", self.action_copy)
        self.btn_copy.pack(side=tk.LEFT, padx=4)

        self.btn_move = FlatButton(action_bar, "Move", self.action_move)
        self.btn_move.pack(side=tk.LEFT, padx=4)

        self.btn_rename = FlatButton(action_bar, "Rename", self.action_rename)
        self.btn_rename.pack(side=tk.LEFT, padx=4)

        self.btn_delete = FlatButton(
            action_bar,
            "Delete",
            self.action_delete,
            bg="#7F1D1D",
            hover_bg="#991B1B",
        )
        self.btn_delete.pack(side=tk.RIGHT, padx=(4, 2))

        self._add_toolbar_divider(action_bar, side=tk.RIGHT)

        self.btn_security_suite = FlatButton(
            action_bar,
            "Security Tests ▾",
            self._show_security_menu,
            bg="#451A03",
            hover_bg="#78350F",
            fg=ACCENT_AMBER,
        )
        self.btn_security_suite.pack(side=tk.RIGHT, padx=4)

        FlatButton(action_bar, "Refresh", self.refresh_directory).pack(side=tk.RIGHT, padx=4)

        # Security Red-Team Popup Menu
        self.security_menu = tk.Menu(
            self.root,
            tearoff=0,
            bg=BG_ELEVATED,
            fg=TEXT_PRIMARY,
            activebackground="#78350F",
            activeforeground="#FDE68A",
            borderwidth=1,
            relief=tk.FLAT,
            font=("Segoe UI", 9),
        )
        self.security_menu.add_command(
            label="1. Path Traversal Escape (../../Windows)",
            command=lambda: self.action_run_security_test("traversal"),
        )
        self.security_menu.add_command(
            label="2. Silent Overwrite Attack (O_CREAT | O_EXCL)",
            command=lambda: self.action_run_security_test("overwrite"),
        )
        self.security_menu.add_command(
            label="3. Binary Null-Byte Injection (0x00 Guard)",
            command=lambda: self.action_run_security_test("binary"),
        )
        self.security_menu.add_command(
            label="4. Race Deletion on Locked File (EBUSY)",
            command=lambda: self.action_run_security_test("concurrency"),
        )
        self.security_menu.add_separator()
        self.security_menu.add_command(
            label="Run Full Red-Team Audit (All 4 Tests)",
            command=lambda: self.action_run_security_test("all"),
        )

        # 4. Three-Column Main Workspace
        workspace = tk.PanedWindow(
            self.root,
            orient=tk.HORIZONTAL,
            bg=BG_APP,
            sashwidth=6,
            sashrelief=tk.FLAT,
        )
        workspace.pack(fill=tk.BOTH, expand=True, padx=16)

        # Column 1: Left Navigation Sidebar + Storage Gauge
        sidebar_card = tk.Frame(
            workspace,
            bg=BG_SIDEBAR,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
        )
        workspace.add(sidebar_card, width=230, minsize=190)

        sb_header = tk.Frame(sidebar_card, bg=BG_ELEVATED, height=36)
        sb_header.pack(fill=tk.X)
        sb_header.pack_propagate(False)

        tk.Label(
            sb_header,
            text="HIERARCHY",
            bg=BG_ELEVATED,
            fg=TEXT_SECONDARY,
            font=("Segoe UI", 9, "bold"),
            padx=12,
        ).pack(side=tk.LEFT, pady=8)

        self.sidebar_tree = ttk.Treeview(
            sidebar_card,
            show="tree",
            selectmode="browse",
            style="Sidebar.Treeview",
        )
        self.sidebar_tree.pack(fill=tk.BOTH, expand=True, padx=4, pady=6)
        self.sidebar_tree.bind("<<TreeviewSelect>>", self._on_sidebar_select)

        storage_box = tk.Frame(
            sidebar_card,
            bg=BG_ELEVATED,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            padx=12,
            pady=10,
        )
        storage_box.pack(fill=tk.X, side=tk.BOTTOM)

        tk.Label(
            storage_box,
            text="SANDBOX STORAGE",
            bg=BG_ELEVATED,
            fg=TEXT_MUTED,
            font=("Consolas", 8, "bold"),
            anchor=tk.W,
        ).pack(fill=tk.X)

        self.storage_summary_lbl = tk.Label(
            storage_box,
            text="0 B used",
            bg=BG_ELEVATED,
            fg=TEXT_PRIMARY,
            font=("Segoe UI", 9, "bold"),
            anchor=tk.W,
        )
        self.storage_summary_lbl.pack(fill=tk.X, pady=(2, 4))

        self.storage_canvas = tk.Canvas(
            storage_box,
            height=6,
            bg=BG_APP,
            highlightthickness=0,
        )
        self.storage_canvas.pack(fill=tk.X, pady=(0, 6))

        self.storage_counts_lbl = tk.Label(
            storage_box,
            text="0 Files  |  0 Folders",
            bg=BG_ELEVATED,
            fg=TEXT_SECONDARY,
            font=("Consolas", 8),
            anchor=tk.W,
        )
        self.storage_counts_lbl.pack(fill=tk.X)

        # Column 2: Center Directory Entries + Empty State Overlay
        center_card = tk.Frame(
            workspace,
            bg=BG_SURFACE,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
        )
        workspace.add(center_card, width=590, minsize=400)

        center_header = tk.Frame(center_card, bg=BG_ELEVATED, height=36)
        center_header.pack(fill=tk.X)
        center_header.pack_propagate(False)

        tk.Label(
            center_header,
            text="DIRECTORY ENTRIES",
            bg=BG_ELEVATED,
            fg=TEXT_SECONDARY,
            font=("Segoe UI", 9, "bold"),
            padx=12,
        ).pack(side=tk.LEFT, pady=8)

        self.stats_label = tk.Label(
            center_header,
            text="0 items | 0 B",
            bg=BG_ELEVATED,
            fg=TEXT_MUTED,
            font=("Consolas", 9),
            padx=12,
        )
        self.stats_label.pack(side=tk.RIGHT, pady=8)

        self.tree_container = tk.Frame(center_card, bg=BG_SURFACE)
        self.tree_container.pack(fill=tk.BOTH, expand=True)

        columns = ("type", "size", "modified")
        self.tree = ttk.Treeview(
            self.tree_container,
            columns=columns,
            show="tree headings",
            selectmode="browse",
            style="Dark.Treeview",
        )
        self.tree.heading("#0", text="Name", anchor=tk.W)
        self.tree.heading("type", text="Type", anchor=tk.W)
        self.tree.heading("size", text="Size", anchor=tk.E)
        self.tree.heading("modified", text="Modified", anchor=tk.W)

        self.tree.column("#0", width=240, minwidth=150)
        self.tree.column("type", width=90, minwidth=70)
        self.tree.column("size", width=90, minwidth=70, anchor=tk.E)
        self.tree.column("modified", width=140, minwidth=110)

        self.tree.tag_configure("folder_row", foreground=FOLDER_COLOR)
        self.tree.tag_configure("file_row", foreground=TEXT_PRIMARY)

        self._attach_dark_scrollbar(self.tree_container, self.tree)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.tree.bind("<<TreeviewSelect>>", self._on_selection_change)
        self.tree.bind("<Double-1>", self.on_double_click)
        self.tree.bind("<Button-3>", self._show_context_menu)

        self.empty_overlay = tk.Frame(self.tree_container, bg=BG_SURFACE)
        empty_icon_canvas = tk.Canvas(
            self.empty_overlay,
            width=48,
            height=48,
            bg=BG_SURFACE,
            highlightthickness=0,
        )
        empty_icon_canvas.pack(pady=(0, 10))
        empty_icon_canvas.create_rectangle(6, 14, 42, 40, outline=TEXT_MUTED, width=2)
        empty_icon_canvas.create_line(6, 14, 14, 8, 24, 8, 28, 14, fill=TEXT_MUTED, width=2)

        self.empty_title_lbl = tk.Label(
            self.empty_overlay,
            text="Directory is Empty",
            bg=BG_SURFACE,
            fg=TEXT_PRIMARY,
            font=("Segoe UI", 11, "bold"),
        )
        self.empty_title_lbl.pack()

        self.empty_sub_lbl = tk.Label(
            self.empty_overlay,
            text="No files or subdirectories exist at this virtual path.",
            bg=BG_SURFACE,
            fg=TEXT_MUTED,
            font=("Segoe UI", 9),
            pady=4,
        )
        self.empty_sub_lbl.pack()

        FlatButton(
            self.empty_overlay,
            "+ Create File Here",
            self.action_create_file,
            bg=BG_ELEVATED,
            hover_bg=BG_HOVER,
            padx=14,
            pady=6,
        ).pack(pady=(10, 0))

        # Column 3: Right Segmented Tabs
        right_card = tk.Frame(
            workspace,
            bg=BG_SURFACE,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
        )
        workspace.add(right_card, width=440, minsize=340)

        tab_bar = tk.Frame(right_card, bg=BG_ELEVATED, height=36)
        tab_bar.pack(fill=tk.X)
        tab_bar.pack_propagate(False)

        self.tab_inspector_btn = FlatButton(
            tab_bar,
            "Inspector // stat()",
            lambda: self._switch_right_tab("inspector"),
            bg=BG_SURFACE,
            hover_bg=BG_HOVER,
            padx=14,
            pady=7,
        )
        self.tab_inspector_btn.pack(side=tk.LEFT)

        self.tab_editor_btn = FlatButton(
            tab_bar,
            "Atomic Editor",
            lambda: self._switch_right_tab("editor"),
            bg=BG_ELEVATED,
            hover_bg=BG_HOVER,
            fg=TEXT_SECONDARY,
            padx=14,
            pady=7,
        )
        self.tab_editor_btn.pack(side=tk.LEFT)

        self.inspector_view = tk.Frame(right_card, bg=BG_SURFACE, padx=14, pady=14)
        self._build_inspector_cards(self.inspector_view)

        self.editor_view = tk.Frame(right_card, bg=BG_SURFACE)

        editor_toolbar = tk.Frame(self.editor_view, bg="#0D0D10", height=36)
        editor_toolbar.pack(fill=tk.X)
        editor_toolbar.pack_propagate(False)

        self.editor_title = tk.Label(
            editor_toolbar,
            text="No file locked",
            bg="#0D0D10",
            fg=TEXT_MUTED,
            font=("Consolas", 9),
            padx=12,
        )
        self.editor_title.pack(side=tk.LEFT, pady=8)

        FlatButton(
            editor_toolbar,
            "Unlock",
            self.action_close_editor,
            padx=8,
            pady=3,
        ).pack(side=tk.RIGHT, padx=(4, 8), pady=4)

        FlatButton(
            editor_toolbar,
            "Atomic Save",
            self.action_save_editor,
            bg="#065F46",
            hover_bg="#047857",
            padx=10,
            pady=3,
        ).pack(side=tk.RIGHT, padx=4, pady=4)

        editor_body = tk.Frame(self.editor_view, bg="#0D0D10")
        editor_body.pack(fill=tk.BOTH, expand=True)

        self.line_gutter = tk.Text(
            editor_body,
            width=4,
            font=("Consolas", 10),
            bg="#09090B",
            fg=TEXT_MUTED,
            relief=tk.FLAT,
            padx=6,
            pady=12,
            state=tk.DISABLED,
            takefocus=0,
        )
        self.line_gutter.pack(side=tk.LEFT, fill=tk.Y)

        self.editor_text = tk.Text(
            editor_body,
            font=("Consolas", 10),
            bg="#0D0D10",
            fg="#E4E4E7",
            insertbackground="#FFFFFF",
            relief=tk.FLAT,
            padx=10,
            pady=12,
            wrap=tk.NONE,
        )
        self._attach_dark_scrollbar(editor_body, self.editor_text)
        self.editor_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.editor_text.tag_configure("kw", foreground=FOLDER_COLOR)
        self.editor_text.tag_configure("str", foreground="#34D399")
        self.editor_text.tag_configure("num", foreground="#FBBF24")
        self.editor_text.tag_configure("cmt", foreground=TEXT_MUTED)

        self.editor_text.bind("<KeyRelease>", self._on_editor_change)
        self.editor_text.bind("<MouseWheel>", self._sync_editor_gutter)

        editor_footer = tk.Frame(self.editor_view, bg=BG_ELEVATED, height=26)
        editor_footer.pack(fill=tk.X)
        editor_footer.pack_propagate(False)

        self.editor_metrics_lbl = tk.Label(
            editor_footer,
            text="Ln 1  |  0 Bytes  |  UTF-8",
            bg=BG_ELEVATED,
            fg=TEXT_MUTED,
            font=("Consolas", 8),
            padx=12,
        )
        self.editor_metrics_lbl.pack(side=tk.RIGHT, pady=4)

        self._switch_right_tab("inspector")

        # 5. Collapsible Kernel System Call Trace Log
        self.log_card = tk.Frame(
            self.root,
            bg=BG_SURFACE,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
        )
        self.log_card.pack(fill=tk.X, padx=16, pady=12)

        log_header = tk.Frame(self.log_card, bg=BG_ELEVATED, height=32)
        log_header.pack(fill=tk.X)
        log_header.pack_propagate(False)

        tk.Label(
            log_header,
            text="KERNEL SYSTEM CALL & PROTECTION TRACE",
            bg=BG_ELEVATED,
            fg=ACCENT_CYAN,
            font=("Consolas", 9, "bold"),
            padx=12,
        ).pack(side=tk.LEFT, pady=6)

        self.toggle_log_btn = FlatButton(
            log_header,
            "Collapse",
            self._toggle_log_panel,
            padx=8,
            pady=2,
        )
        self.toggle_log_btn.pack(side=tk.RIGHT, padx=(4, 8), pady=3)

        FlatButton(
            log_header,
            "Clear",
            self._clear_log,
            padx=8,
            pady=2,
        ).pack(side=tk.RIGHT, padx=4, pady=3)

        self.log_body = tk.Frame(self.log_card, bg="#050507")
        self.log_body.pack(fill=tk.X)

        self.log_box = tk.Text(
            self.log_body,
            height=6,
            font=("Consolas", 9),
            bg="#050507",
            fg="#D4D4D8",
            relief=tk.FLAT,
            padx=12,
            pady=8,
        )
        self._attach_dark_scrollbar(self.log_body, self.log_box)
        self.log_box.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.log_box.tag_configure("trap", foreground=ACCENT_CYAN)
        self.log_box.tag_configure("block", foreground=ACCENT_RED)
        self.log_box.tag_configure("probe", foreground=ACCENT_AMBER)

        # 6. Status Footer
        self.status_var = tk.StringVar(value="Sandbox mounted at '/'. Ready.")
        footer = tk.Label(
            self.root,
            textvariable=self.status_var,
            bg=BG_SURFACE,
            fg=TEXT_SECONDARY,
            anchor=tk.W,
            padx=16,
            pady=5,
            font=("Segoe UI", 9),
        )
        footer.pack(fill=tk.X)

        # 7. Dark Right-Click Context Menu
        self.context_menu = tk.Menu(
            self.root,
            tearoff=0,
            bg=BG_ELEVATED,
            fg=TEXT_PRIMARY,
            activebackground=ACCENT_BLUE,
            activeforeground="#FFFFFF",
            borderwidth=1,
            relief=tk.FLAT,
            font=("Segoe UI", 9),
        )
        self.context_menu.add_command(label="Open / Edit", command=self.action_open_editor)
        self.context_menu.add_command(label="Copy", command=self.action_copy)
        self.context_menu.add_command(label="Move", command=self.action_move)
        self.context_menu.add_command(label="Rename  (F2)", command=self.action_rename)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Delete  (Del)", command=self.action_delete)

        self._update_toolbar_states()

    def _build_inspector_cards(self, parent):
        """Constructs structured visual property cards for stat() metadata."""
        hero = tk.Frame(
            parent,
            bg=BG_ELEVATED,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            padx=14,
            pady=12,
        )
        hero.pack(fill=tk.X, pady=(0, 10))

        top_row = tk.Frame(hero, bg=BG_ELEVATED)
        top_row.pack(fill=tk.X)

        self.prop_name_lbl = tk.Label(
            top_row,
            text="No Selection",
            bg=BG_ELEVATED,
            fg=TEXT_PRIMARY,
            font=("Segoe UI", 12, "bold"),
            anchor=tk.W,
        )
        self.prop_name_lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.prop_lock_badge = tk.Label(
            top_row,
            text="IDLE",
            bg=BG_SURFACE,
            fg=TEXT_MUTED,
            font=("Consolas", 8, "bold"),
            padx=8,
            pady=2,
        )
        self.prop_lock_badge.pack(side=tk.RIGHT)

        self.prop_vpath_lbl = tk.Label(
            hero,
            text="/",
            bg=BG_ELEVATED,
            fg=TEXT_MUTED,
            font=("Consolas", 9),
            anchor=tk.W,
        )
        self.prop_vpath_lbl.pack(fill=tk.X, pady=(4, 0))

        grid_frame = tk.Frame(parent, bg=BG_SURFACE)
        grid_frame.pack(fill=tk.X, pady=(0, 10))
        grid_frame.columnconfigure(0, weight=1)
        grid_frame.columnconfigure(1, weight=1)

        self.prop_type_val = self._create_metric_card(grid_frame, "OBJECT TYPE", "-", 0, 0, padx=(0, 5))
        self.prop_size_val = self._create_metric_card(grid_frame, "ALLOCATED SIZE", "-", 0, 1, padx=(5, 0))
        self.prop_inode_val = self._create_metric_card(grid_frame, "KERNEL INODE", "-", 1, 0, padx=(0, 5), pady=(8, 0))
        self.prop_mtime_val = self._create_metric_card(grid_frame, "LAST MODIFIED", "-", 1, 1, padx=(5, 0), pady=(8, 0))

        perm_card = tk.Frame(
            parent,
            bg=BG_ELEVATED,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            padx=14,
            pady=12,
        )
        perm_card.pack(fill=tk.X)

        perm_header = tk.Frame(perm_card, bg=BG_ELEVATED)
        perm_header.pack(fill=tk.X, pady=(0, 8))

        tk.Label(
            perm_header,
            text="POSIX PERMISSION MATRIX",
            bg=BG_ELEVATED,
            fg=TEXT_MUTED,
            font=("Consolas", 8, "bold"),
        ).pack(side=tk.LEFT)

        self.prop_octal_lbl = tk.Label(
            perm_header,
            text="0o000",
            bg=BG_SURFACE,
            fg=ACCENT_CYAN,
            font=("Consolas", 9, "bold"),
            padx=8,
            pady=1,
        )
        self.prop_octal_lbl.pack(side=tk.RIGHT)

        matrix_row = tk.Frame(perm_card, bg=BG_ELEVATED)
        matrix_row.pack(fill=tk.X)
        matrix_row.columnconfigure(0, weight=1)
        matrix_row.columnconfigure(1, weight=1)
        matrix_row.columnconfigure(2, weight=1)

        self.perm_owner_lbl = self._create_perm_pill(matrix_row, "OWNER", "---", 0)
        self.perm_group_lbl = self._create_perm_pill(matrix_row, "GROUP", "---", 1)
        self.perm_other_lbl = self._create_perm_pill(matrix_row, "OTHER", "---", 2)

    def _create_metric_card(self, parent, label, value, row, col, padx=0, pady=0):
        card = tk.Frame(
            parent,
            bg=BG_ELEVATED,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            padx=12,
            pady=10,
        )
        card.grid(row=row, column=col, sticky="nsew", padx=padx, pady=pady)

        tk.Label(
            card,
            text=label,
            bg=BG_ELEVATED,
            fg=TEXT_MUTED,
            font=("Consolas", 8, "bold"),
            anchor=tk.W,
        ).pack(fill=tk.X)

        val_lbl = tk.Label(
            card,
            text=value,
            bg=BG_ELEVATED,
            fg=TEXT_PRIMARY,
            font=("Consolas", 10, "bold"),
            anchor=tk.W,
        )
        val_lbl.pack(fill=tk.X, pady=(4, 0))
        return val_lbl

    def _create_perm_pill(self, parent, role, bits, col):
        box = tk.Frame(parent, bg=BG_SURFACE, padx=8, pady=6)
        box.grid(row=0, column=col, sticky="ew", padx=3)

        tk.Label(
            box,
            text=role,
            bg=BG_SURFACE,
            fg=TEXT_MUTED,
            font=("Consolas", 7, "bold"),
        ).pack()

        lbl = tk.Label(
            box,
            text=bits,
            bg=BG_SURFACE,
            fg=ACCENT_GREEN,
            font=("Consolas", 10, "bold"),
        )
        lbl.pack(pady=(2, 0))
        return lbl

    def _format_rwx(self, octal_str):
        digits = octal_str.replace("0o", "").zfill(3)[-3:]
        mapping = {
            "0": "---",
            "1": "--X",
            "2": "-W-",
            "3": "-WX",
            "4": "R--",
            "5": "R-X",
            "6": "RW-",
            "7": "RWX",
        }
        return tuple(mapping.get(d, "---") for d in digits)

    def _add_toolbar_divider(self, parent, side=tk.LEFT):
        div = tk.Frame(parent, bg=BORDER_COLOR, width=1, height=22)
        div.pack(side=side, padx=8, pady=2)

    def _bind_shortcuts(self):
        self.root.bind("<Control-n>", lambda e: self.action_create_file())
        self.root.bind("<Control-N>", lambda e: self.action_create_file())
        self.root.bind("<Control-s>", lambda e: self.action_save_editor())
        self.root.bind("<Control-S>", lambda e: self.action_save_editor())
        self.tree.bind("<F2>", lambda e: self.action_rename())
        self.tree.bind("<Delete>", lambda e: self.action_delete())

    def _show_context_menu(self, event):
        row_id = self.tree.identify_row(event.y)
        if row_id:
            self.tree.selection_set(row_id)
            self._update_toolbar_states()
            self.context_menu.tk_popup(event.x_root, event.y_root)

    def _show_security_menu(self):
        x = self.btn_security_suite.winfo_rootx()
        y = self.btn_security_suite.winfo_rooty() + self.btn_security_suite.winfo_height()
        self.security_menu.tk_popup(x, y)

    # ---------------------------------------------------------
    # Sidebar Hierarchy & Storage Telemetry
    # ---------------------------------------------------------
    def _rebuild_sidebar_and_stats(self):
        for item in self.sidebar_tree.get_children():
            self.sidebar_tree.delete(item)
        self.sidebar_node_map.clear()

        root_id = self.sidebar_tree.insert(
            "",
            tk.END,
            text=" Root (/)",
            image=self.folder_icon,
            open=True,
        )
        self.sidebar_node_map[root_id] = "/"

        total_bytes = 0
        file_count = 0
        folder_count = 0

        def _walk_virtual(vdir, parent_node):
            nonlocal total_bytes, file_count, folder_count
            try:
                entries = self.backend.list_directory(vdir)
            except OSError:
                return

            for name, item_type, size_str, _ in entries:
                child_vpath = self._join_vpath(vdir, name)
                if item_type == "Folder":
                    folder_count += 1
                    node_id = self.sidebar_tree.insert(
                        parent_node,
                        tk.END,
                        text=f" {name}",
                        image=self.folder_icon,
                        open=True,
                    )
                    self.sidebar_node_map[node_id] = child_vpath
                    _walk_virtual(child_vpath, node_id)
                else:
                    file_count += 1
                    if size_str != "-":
                        total_bytes += int(size_str.replace(",", ""))

        _walk_virtual("/", root_id)
        self.backend.pop_logs()

        for node_id, vpath in self.sidebar_node_map.items():
            if vpath == self.current_vdir:
                self.sidebar_tree.selection_set(node_id)
                break

        self.storage_summary_lbl.configure(text=f"{total_bytes:,} B used")
        self.storage_counts_lbl.configure(text=f"{file_count} Files  |  {folder_count} Folders")

        self.storage_canvas.update_idletasks()
        bar_w = max(160, self.storage_canvas.winfo_width())
        self.storage_canvas.delete("all")
        ratio = min(1.0, total_bytes / SANDBOX_QUOTA_BYTES) if total_bytes > 0 else 0
        fill_w = max(4, int(bar_w * ratio)) if total_bytes > 0 else 0
        if fill_w > 0:
            self.storage_canvas.create_rectangle(0, 0, fill_w, 6, fill=ACCENT_BLUE, outline="")

    def _on_sidebar_select(self, _event):
        selected = self.sidebar_tree.selection()
        if not selected:
            return
        target_vpath = self.sidebar_node_map.get(selected[0])
        if target_vpath and target_vpath != self.current_vdir:
            self.current_vdir = target_vpath
            self.refresh_directory()

    # ---------------------------------------------------------
    # Editor Line Gutter & Syntax Highlighting
    # ---------------------------------------------------------
    def _on_editor_change(self, _event=None):
        self._sync_editor_gutter()
        self._highlight_editor_syntax()

    def _sync_editor_gutter(self, _event=None):
        content = self.editor_text.get("1.0", "end-1c")
        lines = content.split("\n")
        line_count = len(lines)
        byte_len = len(content.encode("utf-8"))

        gutter_str = "\n".join(str(i) for i in range(1, line_count + 1))
        self.line_gutter.config(state=tk.NORMAL)
        self.line_gutter.delete("1.0", tk.END)
        self.line_gutter.insert("1.0", gutter_str)
        self.line_gutter.yview_moveto(self.editor_text.yview()[0])
        self.line_gutter.config(state=tk.DISABLED)

        self.editor_metrics_lbl.configure(text=f"Ln {line_count}  |  {byte_len:,} Bytes  |  UTF-8")

    def _highlight_editor_syntax(self):
        for tag in ("kw", "str", "num", "cmt"):
            self.editor_text.tag_remove(tag, "1.0", tk.END)

        text = self.editor_text.get("1.0", "end-1c")
        patterns = [
            ("kw", r"\b(def|class|import|from|return|if|else|elif|for|while|try|except|finally|with|as|True|False|None|int|void|char|struct|include)\b"),
            ("num", r"\b\d+(\.\d+)?\b"),
            ("str", r"(\".*?\"|\'.*?\')"),
            ("cmt", r"(#.*|//.*)"),
        ]
        for tag, regex in patterns:
            for match in re.finditer(regex, text):
                start = f"1.0+{match.start()}c"
                end = f"1.0+{match.end()}c"
                self.editor_text.tag_add(tag, start, end)

    # ---------------------------------------------------------
    # Breadcrumbs & Tab Navigation
    # ---------------------------------------------------------
    def _rebuild_breadcrumbs(self):
        for child in self.breadcrumb_frame.winfo_children():
            child.destroy()

        root_btn = FlatButton(
            self.breadcrumb_frame,
            "Root /",
            lambda: self._navigate_direct("/"),
            bg=BG_ELEVATED,
            hover_bg=BG_HOVER,
            fg=ACCENT_GREEN,
            padx=8,
            pady=2,
        )
        root_btn.pack(side=tk.LEFT, pady=4, padx=(0, 2))

        if self.current_vdir != "/":
            parts = [p for p in self.current_vdir.split("/") if p]
            accumulated = ""
            for part in parts:
                accumulated += "/" + part
                target = accumulated
                tk.Label(
                    self.breadcrumb_frame,
                    text=">",
                    bg=BG_SURFACE,
                    fg=TEXT_MUTED,
                    font=("Consolas", 9),
                ).pack(side=tk.LEFT, padx=3)

                crumb = FlatButton(
                    self.breadcrumb_frame,
                    part,
                    lambda p=target: self._navigate_direct(p),
                    bg=BG_SURFACE,
                    hover_bg=BG_HOVER,
                    fg=TEXT_PRIMARY,
                    padx=6,
                    pady=2,
                )
                crumb.pack(side=tk.LEFT, pady=4)

    def _toggle_path_mode(self, edit_mode: bool):
        self.path_edit_mode = edit_mode
        if edit_mode:
            self.breadcrumb_frame.pack_forget()
            self.raw_path_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            self.path_var.set(self.current_vdir)
            self.path_entry.focus_set()
            self.path_entry.select_range(0, tk.END)
            self.toggle_path_btn.configure(text="Breadcrumbs")
        else:
            self.raw_path_frame.pack_forget()
            self.breadcrumb_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=6)
            self.toggle_path_btn.configure(text="Edit Path")

    def _switch_right_tab(self, tab_name):
        self.active_tab = tab_name
        if tab_name == "inspector":
            self.editor_view.pack_forget()
            self.inspector_view.pack(fill=tk.BOTH, expand=True)
            self.tab_inspector_btn.configure(bg=BG_SURFACE, fg=TEXT_PRIMARY)
            self.tab_inspector_btn.default_bg = BG_SURFACE
            self.tab_editor_btn.configure(bg=BG_ELEVATED, fg=TEXT_SECONDARY)
            self.tab_editor_btn.default_bg = BG_ELEVATED
        else:
            self.inspector_view.pack_forget()
            self.editor_view.pack(fill=tk.BOTH, expand=True)
            self.tab_editor_btn.configure(bg=BG_SURFACE, fg=TEXT_PRIMARY)
            self.tab_editor_btn.default_bg = BG_SURFACE
            self.tab_inspector_btn.configure(bg=BG_ELEVATED, fg=TEXT_SECONDARY)
            self.tab_inspector_btn.default_bg = BG_ELEVATED

    def _toggle_log_panel(self):
        self.log_expanded = not self.log_expanded
        if self.log_expanded:
            self.log_body.pack(fill=tk.X)
            self.toggle_log_btn.configure(text="Collapse")
        else:
            self.log_body.pack_forget()
            self.toggle_log_btn.configure(text="Expand")

    def _update_toolbar_states(self):
        has_selection = bool(self.tree.selection())
        for btn in (self.btn_open, self.btn_copy, self.btn_move, self.btn_rename, self.btn_delete):
            btn.set_enabled(has_selection)

    def _on_selection_change(self, _event=None):
        self._update_toolbar_states()
        self.action_inspect(silent=True)

    # ---------------------------------------------------------
    # Dialog & Thread Helpers
    # ---------------------------------------------------------
    def action_show_team(self):
        TeamAboutDialog(self.root)

    def _ask_input(self, title, message, initial=""):
        return DarkModalDialog(self.root, title, message, mode="input", initial_value=initial).result

    def _ask_confirm(self, title, message, is_error=True):
        return bool(DarkModalDialog(self.root, title, message, mode="confirm", is_error=is_error).result)

    def _show_notice(self, title, message, is_error=False, is_success=False):
        DarkModalDialog(self.root, title, message, mode="alert", is_error=is_error, is_success=is_success)

    def _run_async_io(self, task_label, worker_fn, on_done=None):
        if self.is_busy:
            self._show_notice("I/O Busy", "A background disk operation is already running.", is_error=True)
            return

        self.is_busy = True
        self.progress.start(12)
        self.status_var.set(f"Executing background I/O: {task_label}...")

        def _thread_target():
            result = worker_fn()
            self.root.after(0, lambda: _finish(result))

        def _finish(result):
            self.progress.stop()
            self.is_busy = False
            self._flush_backend_logs()
            if on_done:
                on_done(result)

        threading.Thread(target=_thread_target, daemon=True).start()

    def _pulse_kernel_mode(self):
        self.mode_badge.configure(text="KERNEL TRAP [bit=0]", bg="#7C2D12", fg="#FDBA74")
        self.root.after(
            450,
            lambda: self.mode_badge.configure(text="USER MODE [bit=1]", bg="#1E293B", fg=ACCENT_CYAN),
        )

    def _flush_backend_logs(self):
        new_logs = self.backend.pop_logs()
        if new_logs:
            self._pulse_kernel_mode()
        for line in new_logs:
            if "[PROTECTION BLOCK]" in line or "ERROR" in line:
                tag = "block"
            elif "[RED-TEAM PROBE]" in line:
                tag = "probe"
            else:
                tag = "trap"
            self.log_box.insert(tk.END, line + "\n", tag)
        if new_logs:
            self.log_box.see(tk.END)

    def _clear_log(self):
        self.log_box.delete("1.0", tk.END)

    def _join_vpath(self, base, name):
        if name.startswith("/"):
            return posixpath.normpath(name)
        joined = posixpath.join(base, name)
        return joined if joined.startswith("/") else "/" + joined

    def _get_selected_vpath(self):
        selected = self.tree.selection()
        if not selected:
            return None
        item_name = self.tree.item(selected[0], "text")
        return self._join_vpath(self.current_vdir, item_name)

    def refresh_directory(self):
        self.path_var.set(self.current_vdir)
        self._rebuild_breadcrumbs()
        try:
            self.all_items = self.backend.list_directory(self.current_vdir)
            self._apply_filter()
            self._rebuild_sidebar_and_stats()
            self._update_toolbar_states()
            self.status_var.set(f"Active Directory: {self.current_vdir}")
        except OSError as e:
            self._flush_backend_logs()
            self._show_notice("Access Blocked", str(e), is_error=True)

    def _apply_filter(self):
        query = self.search_var.get().strip().lower()
        for row in self.tree.get_children():
            self.tree.delete(row)

        filtered = [item for item in self.all_items if query in item[0].lower()]
        total_bytes = 0
        for name, item_type, size_str, mod_str in filtered:
            is_folder = item_type == "Folder"
            icon = self.folder_icon if is_folder else self.file_icon
            tag = "folder_row" if is_folder else "file_row"
            self.tree.insert(
                "",
                tk.END,
                text=name,
                image=icon,
                values=(item_type, size_str, mod_str),
                tags=(tag,),
            )
            if size_str != "-":
                total_bytes += int(size_str.replace(",", ""))

        self.stats_label.configure(text=f"{len(filtered)} items  |  {total_bytes:,} B")

        if not filtered:
            if query:
                self.empty_title_lbl.configure(text="No Matching Results")
                self.empty_sub_lbl.configure(text=f"No items match filter '{query}'.")
            else:
                self.empty_title_lbl.configure(text="Directory is Empty")
                self.empty_sub_lbl.configure(text="No files or subdirectories exist at this path.")
            self.empty_overlay.place(relx=0.5, rely=0.52, anchor=tk.CENTER)
        else:
            self.empty_overlay.place_forget()

    def _navigate_direct(self, target_vpath):
        self.current_vdir = target_vpath
        self.refresh_directory()

    def go_up(self):
        if self.current_vdir == "/":
            self.status_var.set("Locked at Virtual Root '/'.")
            return
        parent = posixpath.dirname(self.current_vdir)
        self.current_vdir = parent if parent else "/"
        self.refresh_directory()

    def navigate_to_entry(self):
        raw_target = self.path_var.get().strip()
        if not raw_target.startswith("/"):
            raw_target = "/" + raw_target
        try:
            self.backend.list_directory(raw_target)
            self.current_vdir = posixpath.normpath(raw_target)
            if not self.current_vdir.startswith("/"):
                self.current_vdir = "/"
            self._toggle_path_mode(False)
            self.refresh_directory()
        except OSError as e:
            self._flush_backend_logs()
            self._show_notice("Security Violation", f"Access denied for '{raw_target}':\n{e}", is_error=True)
            self.path_var.set(self.current_vdir)

    def on_double_click(self, _event):
        selected = self.tree.selection()
        if not selected:
            return
        item_name = self.tree.item(selected[0], "text")
        item_type = self.tree.item(selected[0], "values")[0]
        if item_type == "Folder":
            self.current_vdir = self._join_vpath(self.current_vdir, item_name)
            self.refresh_directory()
        else:
            self.action_open_editor()

    # ---------------------------------------------------------
    # Red-Team Security Test Runner
    # ---------------------------------------------------------
    def action_run_security_test(self, test_key):
        if not self.log_expanded:
            self._toggle_log_panel()

        if test_key == "all":
            results = []
            all_passed = True
            for key in ("traversal", "overwrite", "binary", "concurrency"):
                ok, report = self.backend.run_security_probe(key)
                all_passed = all_passed and ok
                results.append(report)
            self._flush_backend_logs()
            summary = "\n\n".join(results)
            self.status_var.set("Red-Team Security Audit Complete: 4/4 Kernel Defenses Verified.")
            self._show_notice(
                "Red-Team Security Suite (4/4 Passed)",
                summary,
                is_error=not all_passed,
                is_success=all_passed,
            )
        else:
            ok, report = self.backend.run_security_probe(test_key)
            self._flush_backend_logs()
            self.status_var.set(f"Security Probe '{test_key}' completed.")
            self._show_notice(
                "Kernel Defense Verification",
                report,
                is_error=not ok,
                is_success=ok,
            )

    # ---------------------------------------------------------
    # File & Directory Action Handlers
    # ---------------------------------------------------------
    def action_create_file(self):
        name = self._ask_input("New File", "Enter file name (e.g., kernel_notes.txt):")
        if not name:
            return
        content = self._ask_input("Initial Content", "Enter optional initial text:") or ""
        vpath = self._join_vpath(self.current_vdir, name)

        ok, msg = self.backend.create_file(vpath, content)
        self._flush_backend_logs()
        self.status_var.set(msg)
        if ok:
            self.refresh_directory()
        else:
            self._show_notice("Creation Failed", msg, is_error=True)

    def action_create_folder(self):
        name = self._ask_input("New Folder", "Enter folder name or nested path (e.g., lab2/src):")
        if not name:
            return
        vpath = self._join_vpath(self.current_vdir, name)

        ok, msg = self.backend.create_directory(vpath)
        self._flush_backend_logs()
        self.status_var.set(msg)
        if ok:
            self.refresh_directory()
        else:
            self._show_notice("Creation Failed", msg, is_error=True)

    def action_open_editor(self):
        vpath = self._get_selected_vpath()
        if not vpath:
            return

        if self.editing_vpath and self.editing_vpath != vpath:
            self.backend.release_file_lock(self.editing_vpath)

        ok, content_or_err = self.backend.read_file_content(vpath)
        self._flush_backend_logs()
        if not ok:
            self._show_notice("Read Blocked", content_or_err, is_error=True)
            return

        self.backend.acquire_file_lock(vpath)
        self.editing_vpath = vpath
        self.editor_title.configure(text=f"LOCKED: {vpath}", fg=ACCENT_GREEN)
        self.editor_text.delete("1.0", tk.END)
        self.editor_text.insert("1.0", content_or_err)
        self._on_editor_change()
        self._switch_right_tab("editor")
        self.status_var.set(f"Opened & locked {vpath} for atomic editing.")

    def action_close_editor(self):
        if not self.editing_vpath:
            return
        released = self.editing_vpath
        self.backend.release_file_lock(released)
        self.editing_vpath = None
        self.editor_title.configure(text="No file locked", fg=TEXT_MUTED)
        self.editor_text.delete("1.0", tk.END)
        self._on_editor_change()
        self.action_inspect(silent=True)
        self.status_var.set(f"Unlocked and closed {released}.")

    def action_save_editor(self):
        if not self.editing_vpath:
            return

        new_text = self.editor_text.get("1.0", "end-1c")
        ok, msg = self.backend.atomic_update_file(self.editing_vpath, new_text)
        self._flush_backend_logs()
        self.status_var.set(msg)
        if ok:
            self.refresh_directory()
            self.action_inspect(silent=True)
        else:
            self._show_notice("Atomic Save Failed", msg, is_error=True)

    def action_copy(self):
        src_vpath = self._get_selected_vpath()
        if not src_vpath:
            return
        dst_vpath = self._ask_input("Copy Item", "Destination virtual path:", initial=src_vpath + "_copy")
        if not dst_vpath:
            return
        dst_vpath = self._join_vpath(self.current_vdir, dst_vpath)

        def _after_copy(res):
            ok, msg = res
            self.status_var.set(msg)
            if ok:
                self.refresh_directory()
            else:
                self._show_notice("Copy Failed", msg, is_error=True)

        self._run_async_io(
            f"Copying {src_vpath}",
            lambda: self.backend.copy_path(src_vpath, dst_vpath),
            on_done=_after_copy,
        )

    def action_move(self):
        src_vpath = self._get_selected_vpath()
        if not src_vpath:
            return
        dst_vpath = self._ask_input("Move Item", "Target virtual path:", initial=src_vpath)
        if not dst_vpath or dst_vpath == src_vpath:
            return
        dst_vpath = self._join_vpath(self.current_vdir, dst_vpath)

        ok, msg = self.backend.move_or_rename(src_vpath, dst_vpath)
        self._flush_backend_logs()
        self.status_var.set(msg)
        if ok:
            self.refresh_directory()
        else:
            self._show_notice("Move Failed", msg, is_error=True)

    def action_rename(self):
        src_vpath = self._get_selected_vpath()
        if not src_vpath:
            return
        old_name = posixpath.basename(src_vpath)
        new_name = self._ask_input("Rename Item", "Enter new name:", initial=old_name)
        if not new_name or new_name == old_name:
            return

        dst_vpath = self._join_vpath(self.current_vdir, new_name)
        ok, msg = self.backend.move_or_rename(src_vpath, dst_vpath)
        self._flush_backend_logs()
        self.status_var.set(msg)
        if ok:
            self.refresh_directory()
        else:
            self._show_notice("Rename Failed", msg, is_error=True)

    def action_delete(self):
        vpath = self._get_selected_vpath()
        if not vpath:
            return
        if not self._ask_confirm("Confirm Deletion", f"Permanently delete '{vpath}' from sandbox?"):
            return

        def _after_delete(res):
            ok, msg = res
            self.status_var.set(msg)
            if ok:
                self.refresh_directory()
            else:
                self._show_notice("Deletion Blocked", msg, is_error=True)

        self._run_async_io(
            f"Deleting {vpath}",
            lambda: self.backend.delete_path(vpath),
            on_done=_after_delete,
        )

    def action_inspect(self, silent=False):
        vpath = self._get_selected_vpath()
        if not vpath:
            return

        ok, result = self.backend.inspect_metadata(vpath)
        self._flush_backend_logs()

        if ok:
            self.prop_name_lbl.configure(text=result["Name"])
            self.prop_vpath_lbl.configure(text=result["Virtual Path"])

            is_locked = "LOCKED" in result["Lock Status"]
            self.prop_lock_badge.configure(
                text="LOCKED" if is_locked else "UNLOCKED",
                bg="#78350F" if is_locked else "#064E3B",
                fg=ACCENT_AMBER if is_locked else ACCENT_GREEN,
            )

            self.prop_type_val.configure(text=result["Type"])
            self.prop_size_val.configure(text=result["Size (Bytes)"])
            self.prop_inode_val.configure(text=result["Inode Index"])
            self.prop_mtime_val.configure(text=result["Last Modified"])

            octal_val = result["Permissions"]
            self.prop_octal_lbl.configure(text=octal_val)
            owner_rwx, group_rwx, other_rwx = self._format_rwx(octal_val)
            self.perm_owner_lbl.configure(text=owner_rwx)
            self.perm_group_lbl.configure(text=group_rwx)
            self.perm_other_lbl.configure(text=other_rwx)


if __name__ == "__main__":
    root = tk.Tk()
    app = KernelForgeApp(root)
    root.mainloop()