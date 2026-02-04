#!/usr/bin/env python3
import subprocess
import tkinter as tk
from tkinter import ttk, colorchooser

EFFECTS = ["solid", "blink", "cycle", "wave", "pulse", "lightning"]

def clamp(v: int) -> int:
    return 0 if v < 0 else 255 if v > 255 else v

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("QuadCast RGB")
        self.resizable(False, False)

        # default state
        self.rgb = (255, 0, 0)
        self.brightness = tk.IntVar(value=100)
        self.effect = tk.StringVar(value="solid")
        self.status = tk.StringVar(value="")

        pad_x = 12

        frm = ttk.Frame(self)
        frm.pack(fill="both", expand=True, padx=pad_x, pady=12)

        # --- Color ---
        ttk.Label(frm, text="Barva").pack(anchor="w")
        row_color = ttk.Frame(frm)
        row_color.pack(fill="x", pady=(6, 12))

        self.preview = tk.Canvas(row_color, width=40, height=24, highlightthickness=1, highlightbackground="#aaa")
        self.preview.pack(side="left")
        ttk.Button(row_color, text="Vybrat…", command=self.pick_color).pack(side="left", padx=(10, 0))
        self._update_preview()

        # --- Brightness ---
        ttk.Label(frm, text="Jas (%)").pack(anchor="w")
        row_b = ttk.Frame(frm)
        row_b.pack(fill="x", pady=(6, 12))

        self.scale = ttk.Scale(
            row_b,
            from_=0, to=100,
            orient="horizontal",
            command=self._on_brightness
        )
        self.scale.pack(side="left", fill="x", expand=True)
        self.scale.set(self.brightness.get())

        self.brightness_label = ttk.Label(row_b, text=str(self.brightness.get()), width=4, anchor="e")
        self.brightness_label.pack(side="left", padx=(10, 0))

        # --- Effect ---
        ttk.Label(frm, text="Efekt").pack(anchor="w")
        self.combo = ttk.Combobox(frm, values=EFFECTS, textvariable=self.effect, state="readonly")
        self.combo.pack(fill="x", pady=(6, 12))

        # --- Apply ---
        ttk.Button(frm, text="Nastavit", command=self.apply).pack(fill="x")

        # --- Status ---
        ttk.Label(frm, textvariable=self.status).pack(anchor="w", pady=(10, 0))

    def _on_brightness(self, v):
        v = int(float(v))
        self.brightness.set(v)
        if hasattr(self, "brightness_label"):
            self.brightness_label.config(text=str(v))
        self._update_preview()

    def pick_color(self):
        (rgb, _hex) = colorchooser.askcolor(color=self._rgb_to_hex(self.rgb), parent=self)
        if rgb:
            self.rgb = (int(rgb[0]), int(rgb[1]), int(rgb[2]))
            self._update_preview()

    def _rgb_to_hex(self, rgb):
        r, g, b = rgb
        return f"#{clamp(r):02x}{clamp(g):02x}{clamp(b):02x}"

    def _effective_hex(self):
        r, g, b = self.rgb
        br = self.brightness.get() / 100.0
        r = int(r * br)
        g = int(g * br)
        b = int(b * br)
        return f"{clamp(r):02x}{clamp(g):02x}{clamp(b):02x}"

    def _update_preview(self):
        hex6 = self._effective_hex()
        self.preview.delete("all")
        self.preview.create_rectangle(0, 0, 40, 24, fill=f"#{hex6}", outline="")

    def apply(self):
        effect = self.effect.get()
        hex6 = self._effective_hex()

        cmd = f'./quadcastrgb {effect} {hex6} & sleep 0.3 && pkill -f quadcastrgb'
        try:
            subprocess.run(cmd, shell=True, check=False)
            self.status.set(f"Nastaveno: {effect} #{hex6}")
        except Exception as e:
            self.status.set(f"Chyba: {e}")

if __name__ == "__main__":
    app = App()
    app.mainloop()
