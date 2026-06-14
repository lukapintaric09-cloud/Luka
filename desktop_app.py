#!/usr/bin/env python3
import json
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

from app import export_cutlist, load_catalog, load_order

ROOT = Path(__file__).parent


class MiniERPDesktop(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Mini ERP Desktop")
        self.geometry("1200x760")

        self.kerf_var = tk.StringVar(value="3.2")
        self.last_csv_path = ROOT / "output" / "cutlist.csv"

        self._build_ui()
        self._load_defaults()

    def _build_ui(self) -> None:
        container = ttk.Frame(self, padding=12)
        container.pack(fill="both", expand=True)

        top = ttk.Frame(container)
        top.pack(fill="x")

        ttk.Label(top, text="Kerf/Fuga (mm):").pack(side="left")
        ttk.Entry(top, textvariable=self.kerf_var, width=10).pack(side="left", padx=8)
        ttk.Button(top, text="Generiraj", command=self.generate).pack(side="left", padx=6)
        ttk.Button(top, text="Spremi CSV kao...", command=self.save_csv_as).pack(side="left", padx=6)

        panes = ttk.Panedwindow(container, orient="horizontal")
        panes.pack(fill="both", expand=True, pady=(10, 0))

        left = ttk.Frame(panes)
        right = ttk.Frame(panes)
        panes.add(left, weight=1)
        panes.add(right, weight=1)

        ttk.Label(left, text="Katalog JSON").pack(anchor="w")
        self.catalog_text = tk.Text(left, wrap="none", height=18)
        self.catalog_text.pack(fill="both", expand=True)

        ttk.Label(left, text="Narudžba JSON").pack(anchor="w", pady=(8, 0))
        self.order_text = tk.Text(left, wrap="none", height=14)
        self.order_text.pack(fill="both", expand=True)

        ttk.Label(right, text="Krojna lista").pack(anchor="w")
        cols = ("supplier", "code", "name", "material", "thickness", "qty", "width", "height", "net", "gross", "edge", "price")
        self.tree = ttk.Treeview(right, columns=cols, show="headings")
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=100, anchor="w")
        self.tree.pack(fill="both", expand=True)

        self.status = ttk.Label(container, text="Spremno.")
        self.status.pack(anchor="w", pady=(8, 0))

    def _load_defaults(self) -> None:
        self.catalog_text.delete("1.0", tk.END)
        self.order_text.delete("1.0", tk.END)
        self.catalog_text.insert("1.0", (ROOT / "data" / "catalog.json").read_text(encoding="utf-8"))
        self.order_text.insert("1.0", (ROOT / "data" / "order_example.json").read_text(encoding="utf-8"))

    def generate(self) -> None:
        try:
            kerf = float(self.kerf_var.get())
            catalog_json = json.loads(self.catalog_text.get("1.0", tk.END))
            order_json = json.loads(self.order_text.get("1.0", tk.END))

            tmp_catalog = ROOT / "output" / "_desktop_catalog.json"
            tmp_order = ROOT / "output" / "_desktop_order.json"
            tmp_catalog.parent.mkdir(parents=True, exist_ok=True)
            tmp_catalog.write_text(json.dumps(catalog_json, ensure_ascii=False), encoding="utf-8")
            tmp_order.write_text(json.dumps(order_json, ensure_ascii=False), encoding="utf-8")

            export_cutlist(load_catalog(tmp_catalog), load_order(tmp_order), kerf, self.last_csv_path)
            self._load_table_from_csv(self.last_csv_path)
            self.status.config(text=f"Generirano: {self.last_csv_path}")
        except Exception as exc:
            messagebox.showerror("Greška", str(exc))
            self.status.config(text=f"Greška: {exc}")

    def _load_table_from_csv(self, path: Path) -> None:
        for row in self.tree.get_children():
            self.tree.delete(row)

        lines = [ln.strip() for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        for ln in lines[1:]:
            self.tree.insert("", "end", values=ln.split(","))

    def save_csv_as(self) -> None:
        if not self.last_csv_path.exists():
            messagebox.showinfo("Info", "Prvo klikni Generiraj.")
            return
        save_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if not save_path:
            return
        Path(save_path).write_text(self.last_csv_path.read_text(encoding="utf-8"), encoding="utf-8")
        self.status.config(text=f"Spremljeno: {save_path}")


def main() -> None:
    app = MiniERPDesktop()
    app.mainloop()


if __name__ == "__main__":
    main()
run
