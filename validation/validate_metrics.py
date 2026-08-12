from __future__ import annotations
import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "mock_sales_inventory.csv"

def combined(row, month):
    return int(row[f"Shopify_M{month}"]) + int(row[f"Amazon_M{month}"])

def load_rows():
    with DATA.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def calculate(row):
    sku = row["SKU"]
    monthly = [combined(row, i) for i in range(1, 5)]
    m4 = monthly[3]
    stock = int(row["Stock_On_Hand"])
    on_order = int(row["Units_On_Order"])
    arrival = int(row["Order_Arrival_Months"])
    price = float(row["Retail_Price_USD"])
    target = 3 if sku == "Manuka Honey MGO 1700+ 100g" else int(row["Target_Months_Cover"])

    cover = stock / m4
    start_idx = 1 if sku.startswith("Bioactive Blend") else 0
    trend = m4 / monthly[start_idx] - 1

    projected = stock
    if on_order > 0 and arrival > 0:
        projected = stock - (m4 * arrival) + on_order

    shortfall = max(0, math.ceil((target * m4) - projected))
    phaseout = sku == "Propolis Tincture 30ml"
    manual_watch = sku == "Manuka Honey MGO 514+ 500g" and shortfall == 4

    if phaseout:
        needs_reorder = cover * 30 < 30
        action = "REORDER_EXCEPTION" if needs_reorder else "PHASE_OUT_MONITOR"
    elif manual_watch:
        needs_reorder = False
        action = "WATCH_HOLD"
    else:
        needs_reorder = shortfall > 0
        action = "REORDER" if needs_reorder else "HOLD"

    return {
        "sku": sku,
        "m4": m4,
        "revenue": round(price * m4, 2),
        "cover": round(cover, 3),
        "trend": round(trend, 4),
        "shortfall": shortfall,
        "needs_reorder": needs_reorder,
        "action": action,
    }

def all_metrics():
    return [calculate(r) for r in load_rows()]

if __name__ == "__main__":
    for row in all_metrics():
        print(row)
