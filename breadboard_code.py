import tkinter as tk
from tkinter import ttk
import math

BG = "#101827"
PANEL = "#1b2638"
BOARD = "#f0eee5"
TEXT = "#f5f7fb"
MUTED = "#9aa9bc"

LEG_COLOR = "#50565e"
LEG_WIDTH = 3

PIN_COLORS = {
    "1+": "#ffca28",
    "1-": "#ff8f00",
    "2+": "#42a5f5",
    "2-": "#1565c0",
    "W1": "#ef5350",
    "W2": "#ab47bc",
    "V+": "#f44336",
    "V-": "#26c6da",
    "GND": "#555555",
}

DEFAULT_WIRE = "#43d9a3"


class BreadboardEditor:

    def __init__(self, root):
        self.root = root
        root.title("Breadboard Studio - Analog Discovery 2")
        root.geometry("1450x850")
        root.minsize(1050, 650)
        root.configure(bg=BG)

        self.mode = "select"
        self.components = []
        self.wires = []
        self.holes = {}
        self.pins = {}

        self.pending = None
        self.selected = None
        self.dragging = False
        self.history = []
        self.mouse = (0, 0)

        self.make_ui()
        self.redraw()

    # =====================================
    # BRUGERFLADE
    # =====================================

    def make_ui(self):
        sidebar = tk.Frame(
            self.root, bg=PANEL, width=205
        )
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="BREADBOARD\nSTUDIO",
            font=("Arial", 17, "bold"),
            bg=PANEL,
            fg=TEXT,
            justify="left"
        ).pack(
            anchor="w",
            padx=18,
            pady=(22, 22)
        )

        self.mode_label = tk.Label(
            sidebar,
            text="Vælg et værktøj",
            bg=PANEL,
            fg=MUTED,
            wraplength=175
        )
        self.mode_label.pack(pady=(0, 12))

        tools = [
            ("↖  Vælg / flyt", "select"),
            ("〰  Ledning", "wire"),
            ("▭  Modstand", "resistor"),
            ("●  LED", "led"),
            ("▥  Kondensator", "capacitor"),
            ("✕  Slet", "delete"),
        ]

        for name, mode in tools:
            tk.Button(
                sidebar,
                text=name,
                command=lambda m=mode: self.set_mode(m),
                font=("Arial", 11),
                bg="#2b3b51",
                fg="white",
                activebackground="#405a79",
                activeforeground="white",
                relief="flat",
                anchor="w",
                padx=12,
                pady=10
            ).pack(
                fill="x",
                padx=12,
                pady=4
            )

        ttk.Separator(sidebar).pack(
            fill="x", padx=12, pady=18
        )

        tk.Button(
            sidebar,
            text="↶  Fortryd",
            command=self.undo,
            bg="#34465c",
            fg="white",
            relief="flat",
            pady=9
        ).pack(fill="x", padx=12, pady=4)

        tk.Button(
            sidebar,
            text="Ryd alt",
            command=self.clear_all,
            bg="#8e3442",
            fg="white",
            relief="flat",
            pady=9
        ).pack(fill="x", padx=12, pady=4)

        tk.Label(
            sidebar,
            text=(
                "BRUG\n\n"
                "Ledning:\n"
                "Klik på start og slut.\n\n"
                "Komponenter:\n"
                "Klik tæt på breadboardets huller.\n\n"
                "Flyt:\n"
                "Vælg / flyt og træk.\n\n"
                "Esc: Annuller\n"
                "Delete: Slet"
            ),
            bg=PANEL,
            fg=MUTED,
            justify="left",
            wraplength=175,
            font=("Arial", 10)
        ).pack(
            anchor="w",
            padx=16,
            pady=22
        )

        main = tk.Frame(self.root, bg=BG)
        main.pack(
            side="left",
            fill="both",
            expand=True
        )

        tk.Label(
            main,
            text="Breadboard + Analog Discovery 2",
            font=("Arial", 16, "bold"),
            fg=TEXT,
            bg=BG
        ).pack(
            anchor="w",
            padx=15,
            pady=12
        )

        self.status = tk.Label(
            main,
            text="Klar",
            bg=BG,
            fg=MUTED,
            anchor="w"
        )
        self.status.pack(
            side="bottom",
            fill="x",
            padx=15,
            pady=8
        )

        area = tk.Frame(main, bg=BG)
        area.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(
            area,
            bg="#152033",
            highlightthickness=0,
            scrollregion=(0, 0, 1370, 760)
        )

        hscroll = ttk.Scrollbar(
            area,
            orient="horizontal",
            command=self.canvas.xview
        )

        vscroll = ttk.Scrollbar(
            area,
            orient="vertical",
            command=self.canvas.yview
        )

        self.canvas.configure(
            xscrollcommand=hscroll.set,
            yscrollcommand=vscroll.set
        )

        hscroll.pack(side="bottom", fill="x")
        vscroll.pack(side="right", fill="y")

        self.canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        self.canvas.bind(
            "<Button-1>", self.on_click
        )
        self.canvas.bind(
            "<B1-Motion>", self.on_drag
        )
        self.canvas.bind(
            "<ButtonRelease-1>", self.on_release
        )
        self.canvas.bind(
            "<Motion>", self.on_motion
        )

        root = self.root
        root.bind("<Escape>", self.cancel)
        root.bind("<Delete>", self.delete_selected)
        root.bind("<Control-z>", lambda e: self.undo())

    def set_mode(self, mode):
        self.mode = mode
        self.pending = None
        self.selected = None
        self.mode_label.config(
            text="Værktøj: " + mode
        )
        self.redraw()

    def xy(self, event):
        return (
            self.canvas.canvasx(event.x),
            self.canvas.canvasy(event.y)
        )

    # =====================================
    # BREADBOARD
    # =====================================

    def draw_hole(self, x, y):
        self.canvas.create_oval(
            x - 4, y - 4,
            x + 4, y + 4,
            fill="#424950",
            outline="#c4c4be",
            tags="board"
        )

    def draw_board(self):
        c = self.canvas

        c.create_rectangle(
            25, 100, 825, 650,
            fill=BOARD,
            outline="#b9b8b1",
            width=3,
            tags="board"
        )

        c.create_text(
            425, 125,
            text="SOLDERLESS BREADBOARD",
            font=("Arial", 14, "bold"),
            fill="#646b72",
            tags="board"
        )

        self.holes.clear()

        x0 = 68
        step = 24

        rails = [
            (175, "+", "#d94848"),
            (199, "-", "#338bd0"),
            (565, "+", "#d94848"),
            (589, "-", "#338bd0")
        ]

        for y, label, color in rails:
            c.create_text(
                43, y,
                text=label,
                fill=color,
                font=("Arial", 12, "bold"),
                tags="board"
            )

            c.create_line(
                57, y - 13,
                790, y - 13,
                fill=color,
                width=2,
                tags="board"
            )

            for col in range(30):
                x = x0 + col * step
                key = ("rail", y, col)
                self.holes[key] = (x, y)
                self.draw_hole(x, y)

        top_rows = [
            265, 289, 313, 337, 361
        ]

        bottom_rows = [
            420, 444, 468, 492, 516
        ]

        for i, y in enumerate(top_rows):
            c.create_text(
                43, y,
                text="ABCDE"[i],
                fill="#65717c",
                tags="board"
            )

            for col in range(30):
                x = x0 + col * step
                self.holes[("top", i, col)] = (x, y)
                self.draw_hole(x, y)

        for i, y in enumerate(bottom_rows):
            c.create_text(
                43, y,
                text="FGHIJ"[i],
                fill="#65717c",
                tags="board"
            )

            for col in range(30):
                x = x0 + col * step
                self.holes[("bottom", i, col)] = (x, y)
                self.draw_hole(x, y)

        for col in range(30):
            x = x0 + col * step

            if (col + 1) % 5 == 0 or col == 0:
                c.create_text(
                    x, 241,
                    text=str(col + 1),
                    fill="#68747d",
                    font=("Arial", 8),
                    tags="board"
                )

                c.create_text(
                    x, 540,
                    text=str(col + 1),
                    fill="#68747d",
                    font=("Arial", 8),
                    tags="board"
                )

        c.create_rectangle(
            55, 385, 795, 395,
            fill="#d4d1c8",
            outline="",
            tags="board"
        )

    # =====================================
    # ANALOG DISCOVERY 2
    # =====================================

    def draw_ad2(self):
        c = self.canvas
        self.pins.clear()

        c.create_rectangle(
            875, 100, 1325, 650,
            fill="#24344a",
            outline="#536d89",
            width=3,
            tags="device"
        )

        c.create_rectangle(
            895, 120, 1305, 182,
            fill="#101b2b",
            outline="",
            tags="device"
        )

        c.create_text(
            1100, 145,
            text="ANALOG DISCOVERY 2",
            fill="white",
            font=("Arial", 17, "bold"),
            tags="device"
        )

        c.create_text(
            1100, 168,
            text="Digilent | Visual connection panel",
            fill="#a8b7c9",
            font=("Arial", 10),
            tags="device"
        )

        self.pin_group(
            "OSCILLOSCOPE",
            ["1+", "1-", "2+", "2-"],
            220
        )

        self.pin_group(
            "WAVEFORM GENERATOR",
            ["W1", "W2"],
            350
        )

        self.pin_group(
            "POWER / GROUND",
            ["V+", "V-", "GND"],
            480
        )

        c.create_text(
            1100, 622,
            text="Klik på en terminal for at starte en ledning",
            fill="#aebdd0",
            font=("Arial", 10),
            tags="device"
        )

    def pin_group(self, title, names, y):
        c = self.canvas

        c.create_text(
            905, y,
            text=title,
            fill="#dce6f4",
            anchor="w",
            font=("Arial", 11, "bold"),
            tags="device"
        )

        for i, name in enumerate(names):
            x = 935 + i * 95
            py = y + 55

            self.pins[name] = (x, py)

            c.create_text(
                x, py - 27,
                text=name,
                fill=PIN_COLORS[name],
                font=("Arial", 12, "bold"),
                tags="device"
            )

            c.create_oval(
                x - 12, py - 12,
                x + 12, py + 12,
                fill="#101722",
                outline=PIN_COLORS[name],
                width=3,
                tags="device"
            )

            c.create_oval(
                x - 4, py - 4,
                x + 4, py + 4,
                fill=PIN_COLORS[name],
                outline="",
                tags="device"
            )

    # =====================================
    # KOMPONENT-PLACERING
    # =====================================

    def nearest_component_position(self, x, y):
        """
        Find nærmeste par af huller med
        præcis 48 px afstand.

        Komponentens midte placeres mellem
        hullerne, så begge ben rammer.
        """

        best = None
        best_distance = 35

        for key, (hx, hy) in self.holes.items():

            if key[0] not in ("top", "bottom"):
                continue

            area, row, col = key

            if col > 27:
                continue

            next_key = (area, row, col + 2)

            if next_key not in self.holes:
                continue

            x2, y2 = self.holes[next_key]

            cx = (hx + x2) / 2
            cy = (hy + y2) / 2

            d = math.hypot(x - cx, y - cy)

            if d < best_distance:
                best_distance = d
                best = (cx, cy)

        return best

    # =====================================
    # TEGN KOMPONENTER
    # =====================================

    def draw_components(self):
        c = self.canvas

        for i, comp in enumerate(self.components):
            kind = comp["type"]
            x, y = comp["x"], comp["y"]

            tag = "component_" + str(i)

            # Benenes ender er x +/- 24
            # og rammer dermed to huller.

            if kind == "resistor":
                c.create_line(
                    x - 24, y,
                    x + 24, y,
                    fill=LEG_COLOR,
                    width=LEG_WIDTH,
                    tags=tag
                )

                c.create_rectangle(
                    x - 15, y - 8,
                    x + 15, y + 8,
                    fill="#d8b98d",
                    outline="#7a5d3c",
                    width=2,
                    tags=tag
                )

                for offset, color in [
                    (-10, "#8b4513"),
                    (-3, "#111111"),
                    (4, "#e53935"),
                    (11, "#d4af37")
                ]:
                    c.create_line(
                        x + offset, y - 7,
                        x + offset, y + 7,
                        fill=color,
                        width=3,
                        tags=tag
                    )

            elif kind == "led":
                c.create_line(
                    x - 24, y,
                    x + 24, y,
                    fill=LEG_COLOR,
                    width=LEG_WIDTH,
                    tags=tag
                )

                c.create_oval(
                    x - 12, y - 12,
                    x + 12, y + 12,
                    fill="#e74c3c",
                    outline="#ffb3aa",
                    width=2,
                    tags=tag
                )

                c.create_oval(
                    x - 7, y - 8,
                    x - 1, y - 2,
                    fill="#ffd6d1",
                    outline="",
                    tags=tag
                )

            elif kind == "capacitor":
                c.create_line(
                    x - 24, y,
                    x - 6, y,
                    fill=LEG_COLOR,
                    width=LEG_WIDTH,
                    tags=tag
                )

                c.create_line(
                    x + 6, y,
                    x + 24, y,
                    fill=LEG_COLOR,
                    width=LEG_WIDTH,
                    tags=tag
                )

                c.create_line(
                    x - 6, y - 15,
                    x - 6, y + 15,
                    fill="#318bb4",
                    width=4,
                    tags=tag
                )

                c.create_line(
                    x + 6, y - 15,
                    x + 6, y + 15,
                    fill="#318bb4",
                    width=4,
                    tags=tag
                )

            if self.selected == i:
                c.create_rectangle(
                    x - 31, y - 23,
                    x + 31, y + 23,
                    outline="#ffdf6b",
                    dash=(4, 3),
                    width=2,
                    tags=tag
                )

    # =====================================
    # LEDNINGER
    # =====================================

    def endpoint_position(self, endpoint):
        kind, key = endpoint

        if kind == "pin":
            return self.pins.get(key)

        if kind == "hole":
            return self.holes.get(key)

        return None

    def endpoint_color(self, endpoint):
        if endpoint[0] == "pin":
            return PIN_COLORS.get(endpoint[1])
        return None

    def wire_color(self, start, end):
        return (
            self.endpoint_color(start)
            or self.endpoint_color(end)
            or DEFAULT_WIRE
        )

    def draw_wires(self):
        c = self.canvas

        for wire in self.wires:
            p1 = self.endpoint_position(wire["start"])
            p2 = self.endpoint_position(wire["end"])

            if p1 is None or p2 is None:
                continue

            color = self.wire_color(
                wire["start"],
                wire["end"]
            )

            c.create_line(
                *p1, *p2,
                fill="#0c1420",
                width=4,
                tags="wire"
            )

            c.create_line(
                *p1, *p2,
                fill=color,
                width=2,
                capstyle=tk.ROUND,
                tags="wire"
            )

            for x, y in (p1, p2):
                c.create_oval(
                    x - 4, y - 4,
                    x + 4, y + 4,
                    fill=color,
                    outline="#101827",
                    tags="wire"
                )

        c.tag_raise("wire")

    def draw_pending(self):
        if self.pending is None:
            return

        p = self.endpoint_position(self.pending)

        if p is None:
            return

        x2, y2 = self.mouse

        color = (
            self.endpoint_color(self.pending)
            or DEFAULT_WIRE
        )

        self.canvas.create_line(
            p[0], p[1],
            x2, y2,
            fill=color,
            width=2,
            dash=(6, 4),
            tags="preview"
        )

    # =====================================
    # FIND HULLER / KOMPONENTER
    # =====================================

    def nearest_connection(self, x, y):
        best = None
        best_distance = 13

        for name, (px, py) in self.pins.items():
            d = math.hypot(x - px, y - py)

            if d < best_distance:
                best_distance = d
                best = ("pin", name)

        for key, (hx, hy) in self.holes.items():
            d = math.hypot(x - hx, y - hy)

            if d < best_distance:
                best_distance = d
                best = ("hole", key)

        return best

    def nearest_component(self, x, y):
        for i in range(len(self.components) - 1, -1, -1):
            comp = self.components[i]

            if (
                abs(x - comp["x"]) < 32
                and abs(y - comp["y"]) < 24
            ):
                return i

        return None

    # =====================================
    # MUS
    # =====================================

    def on_click(self, event):
        x, y = self.xy(event)

        if self.mode == "wire":
            endpoint = self.nearest_connection(x, y)

            if endpoint is None:
                self.status.config(
                    text="Klik på et hul eller en AD2-terminal."
                )
                return

            if self.pending is None:
                self.pending = endpoint
                self.status.config(
                    text="Vælg det andet endepunkt."
                )

            else:
                if endpoint != self.pending:
                    self.save_history()

                    self.wires.append({
                        "start": self.pending,
                        "end": endpoint
                    })

                    self.status.config(
                        text="Ledning tilføjet."
                    )

                self.pending = None

            self.redraw()
            return

        if self.mode in (
            "resistor", "led", "capacitor"
        ):
            position = self.nearest_component_position(
                x, y
            )

            if position is None:
                self.status.config(
                    text="Klik tættere på breadboardets huller."
                )
                return

            self.save_history()

            cx, cy = position

            self.components.append({
                "type": self.mode,
                "x": cx,
                "y": cy
            })

            self.redraw()
            return

        if self.mode == "select":
            self.selected = self.nearest_component(x, y)
            self.dragging = self.selected is not None

            if self.dragging:
                self.save_history()

            self.redraw()
            return

        if self.mode == "delete":
            index = self.nearest_component(x, y)

            if index is not None:
                self.save_history()
                del self.components[index]
                self.selected = None
                self.redraw()
                return

            for i in range(
                len(self.wires) - 1, -1, -1
            ):
                wire = self.wires[i]

                p1 = self.endpoint_position(
                    wire["start"]
                )
                p2 = self.endpoint_position(
                    wire["end"]
                )

                if p1 and p2:
                    d = self.point_line_distance(
                        x, y, p1, p2
                    )

                    if d < 7:
                        self.save_history()
                        del self.wires[i]
                        self.redraw()
                        return

    def on_drag(self, event):
        if (
            self.mode != "select"
            or not self.dragging
            or self.selected is None
        ):
            return

        x, y = self.xy(event)

        self.components[self.selected]["x"] = x
        self.components[self.selected]["y"] = y

        self.redraw()

    def on_release(self, event):
        if (
            self.mode == "select"
            and self.dragging
            and self.selected is not None
        ):
            x, y = self.xy(event)

            position = self.nearest_component_position(
                x, y
            )

            if position is not None:
                x, y = position

            self.components[self.selected]["x"] = x
            self.components[self.selected]["y"] = y

            self.redraw()

        self.dragging = False

    def on_motion(self, event):
        self.mouse = self.xy(event)

        if self.mode == "wire" and self.pending:
            self.redraw()

    # =====================================
    # AFSTAND TIL LEDNING
    # =====================================

    def point_line_distance(self, x, y, a, b):
        x1, y1 = a
        x2, y2 = b

        dx = x2 - x1
        dy = y2 - y1

        length_squared = dx * dx + dy * dy

        if length_squared == 0:
            return math.hypot(
                x - x1,
                y - y1
            )

        t = max(
            0,
            min(
                1,
                (
                    (x - x1) * dx
                    + (y - y1) * dy
                ) / length_squared
            )
        )

        px = x1 + t * dx
        py = y1 + t * dy

        return math.hypot(
            x - px,
            y - py
        )

    # =====================================
    # FORTRYD / SLET
    # =====================================

    def save_history(self):
        self.history.append((
            [dict(c) for c in self.components],
            [dict(w) for w in self.wires]
        ))

        if len(self.history) > 50:
            self.history.pop(0)

    def undo(self):
        if not self.history:
            return

        self.components, self.wires = (
            self.history.pop()
        )

        self.selected = None
        self.pending = None
        self.redraw()

    def clear_all(self):
        if not self.components and not self.wires:
            return

        self.save_history()
        self.components.clear()
        self.wires.clear()

        self.pending = None
        self.selected = None

        self.redraw()

    def delete_selected(self, event=None):
        if self.selected is not None:
            self.save_history()
            del self.components[self.selected]
            self.selected = None
            self.redraw()

    def cancel(self, event=None):
        self.pending = None
        self.dragging = False
        self.redraw()

    # =====================================
    # OPTEGNING
    # =====================================

    def redraw(self):
        self.canvas.delete("all")

        self.draw_board()
        self.draw_ad2()
        self.draw_components()
        self.draw_wires()
        self.draw_pending()


if __name__ == "__main__":
    root = tk.Tk()
    app = BreadboardEditor(root)
    root.mainloop()
