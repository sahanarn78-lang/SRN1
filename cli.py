import argparse
from pathlib import Path
import pandas as pd
from .io_ops import read_csv_safe
from .cleaning import normalize_categories, coerce_numeric, drop_bad_rows
from .transform import conform_types, add_revenue, merge_sales_returns
from .report import build_weekly_tables, export_excel, export_csvs
from .viz import plot_revenue_by_store, plot_category_share
from .utils import ensure_dir, last_complete_week, to_datetime, timer

@timer
def run_pipeline(data_dir: str, out_dir: str | None, start_date: str | None, end_date: str | None, export: str, figures: bool):
    data_dir = Path(data_dir)
    if not data_dir.exists():
        raise FileNotFoundError(f"Data dir not found: {data_dir}")

    sales = read_csv_safe(data_dir / "sales.csv", ["date","store_id","product_id","category","qty","unit_price","discount_pct"])
    returns = read_csv_safe(data_dir / "returns.csv", ["date","store_id","product_id","qty_returned","reason"])
    stores = read_csv_safe(data_dir / "stores.csv", ["store_id","city","region","opened_on"])

    # Dates
    sales = to_datetime(sales, "date")
    returns = to_datetime(returns, "date")
    stores = to_datetime(stores, "opened_on")

    # Filter to requested week (default last complete week)
    if not (start_date and end_date):
        start_date, end_date = last_complete_week()
    mask = (sales["date"] >= pd.to_datetime(start_date)) & (sales["date"] <= pd.to_datetime(end_date))
    sales = sales.loc[mask].reset_index(drop=True)

    # Cleaning
    sales = normalize_categories(sales, "category")
    sales = coerce_numeric(sales, ["qty","unit_price","discount_pct"], fill_with=None)
    returns = coerce_numeric(returns, ["qty_returned"], fill_with=0)

    sales = drop_bad_rows(sales, {
        "qty": ">= 1",
        "unit_price": ">= 0",
        "discount_pct": "between 0 and 1"
    })

    # Transform
    sales = add_revenue(sales)
    merged = merge_sales_returns(sales, returns)
    merged = conform_types(merged)

    # Output directory
    out_dir = out_dir or f"./reports/{start_date}_to_{end_date}"
    out_dir = ensure_dir(out_dir)
    figs_dir = ensure_dir(Path(out_dir) / "figures")

    # Tables
    tables = build_weekly_tables(merged)

    # Export
    if export in ("excel","both"):
        export_excel(tables, Path(out_dir) / "weekly_report.xlsx")
    if export in ("csv","both"):
        export_csvs(tables, Path(out_dir))

    # Figures
    if figures:
        plot_revenue_by_store(merged, Path(figs_dir) / "revenue_by_store.png")
        plot_category_share(merged, Path(figs_dir) / "category_share.png")

    print(f"Done. Outputs at: {out_dir}")

def main():
    ap = argparse.ArgumentParser(description="Retail Pulse Weekly Pipeline")
    ap.add_argument("--data-dir", default="./data/raw")
    ap.add_argument("--start-date")
    ap.add_argument("--end-date")
    ap.add_argument("--out-dir")
    ap.add_argument("--export", choices=["excel","csv","both"], default="both")
    ap.add_argument("--figures", action="store_true")
    args = ap.parse_args()

    run_pipeline(
        data_dir=args.data_dir,
        out_dir=args.out_dir,
        start_date=args.start_date,
        end_date=args.end_date,
        export=args.export,
        figures=args.figures
    )

if __name__ == "__main__":
    main()