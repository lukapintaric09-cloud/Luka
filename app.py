#!/usr/bin/env python3
import argparse
import csv
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List


@dataclass
class PanelPart:
    code: str
    name: str
    supplier: str
    material: str
    thickness_mm: float
    price_m2: float
    edge_options: List[str]


@dataclass
class CutItem:
    part_code: str
    width_mm: float
    height_mm: float
    qty: int
    edge_top: str
    edge_bottom: str
    edge_left: str
    edge_right: str


def load_catalog(path: Path) -> Dict[str, PanelPart]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    catalog: Dict[str, PanelPart] = {}
    for p in raw["parts"]:
        catalog[p["code"]] = PanelPart(
            code=p["code"],
            name=p["name"],
            supplier=p["supplier"],
            material=p["material"],
            thickness_mm=float(p["thickness_mm"]),
            price_m2=float(p["price_m2"]),
            edge_options=list(p["edge_options"]),
        )
    return catalog


def load_order(path: Path) -> List[CutItem]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [
        CutItem(
            part_code=i["part_code"],
            width_mm=float(i["width_mm"]),
            height_mm=float(i["height_mm"]),
            qty=int(i["qty"]),
            edge_top=i.get("edge_top", "none"),
            edge_bottom=i.get("edge_bottom", "none"),
            edge_left=i.get("edge_left", "none"),
            edge_right=i.get("edge_right", "none"),
        )
        for i in raw["items"]
    ]


def edge_length(item: CutItem) -> float:
    edge_map = {
        "top": item.edge_top,
        "bottom": item.edge_bottom,
        "left": item.edge_left,
        "right": item.edge_right,
    }
    total = 0.0
    for side, edge in edge_map.items():
        if edge == "none":
            continue
        total += item.width_mm if side in ("top", "bottom") else item.height_mm
    return total * item.qty


def export_cutlist(catalog: Dict[str, PanelPart], items: List[CutItem], kerf_mm: float, out_csv: Path) -> None:
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "supplier", "code", "name", "material", "thickness_mm", "qty",
            "width_mm", "height_mm", "net_area_m2", "gross_area_m2_with_kerf", "edge_length_mm", "price_est_eur"
        ])

        for i in items:
            if i.part_code not in catalog:
                raise ValueError(f"Nepoznat part_code: {i.part_code}")
            p = catalog[i.part_code]
            net_area_m2 = (i.width_mm * i.height_mm * i.qty) / 1_000_000
            gross_area_m2 = ((i.width_mm + kerf_mm) * (i.height_mm + kerf_mm) * i.qty) / 1_000_000
            edge_len = edge_length(i)
            price_est = round(gross_area_m2 * p.price_m2, 2)
            writer.writerow([
                p.supplier, p.code, p.name, p.material, p.thickness_mm, i.qty,
                i.width_mm, i.height_mm, round(net_area_m2, 4), round(gross_area_m2, 4), round(edge_len, 1), price_est
            ])


def main() -> None:
    parser = argparse.ArgumentParser(description="Mini ERP - krojna lista namještaja")
    parser.add_argument("--catalog", default="data/catalog.json", help="Putanja do kataloga dijelova")
    parser.add_argument("--order", default="data/order_example.json", help="Putanja do narudžbe")
    parser.add_argument("--kerf", type=float, default=3.2, help="Širina reza/fuga pile u mm")
    parser.add_argument("--out", default="output/cutlist.csv", help="Izlazni CSV")
    args = parser.parse_args()

    catalog = load_catalog(Path(args.catalog))
    order = load_order(Path(args.order))
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    export_cutlist(catalog, order, args.kerf, out_path)
    print(f"Krojna lista spremljena: {out_path}")


if __name__ == "__main__":
    main()
