from pathlib import Path
import pandas as pd

def build_weekly_tables(df: pd.DataFrame) -> dict:
    overall = pd.DataFrame([{
        "gross_revenue": (df["qty"] * df["unit_price"] * (1 - df["discount_pct"])).sum(),
        "returns_value": (df.get("qty_returned", 0) * df["unit_price"]).sum(),
        "net_revenue": (df["qty"] * df["unit_price"] * (1 - df["discount_pct"])).sum() - (df.get("qty_returned", 0) * df["unit_price"]).sum()
    }])
    by_store = df.groupby("store_id", as_index=False).agg(
        gross=("revenue","sum"),
        qty=("qty","sum")
    )
    by_category = df.groupby("category", as_index=False).agg(
        gross=("revenue","sum"),
        qty=("qty","sum")
    )
    return {"overall": overall, "by_store": by_store, "by_category": by_category}

def export_excel(tables: dict, out_path: str | Path):
    from .io_ops import write_excel
    write_excel(tables, out_path)

def export_csvs(tables: dict, out_dir: str | Path):
    from .io_ops import write_csvs
    write_csvs(tables, out_dir)