from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

def plot_revenue_by_store(df: pd.DataFrame, out_path: str | Path):
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    grouped = df.groupby("store_id", as_index=False).agg(
        revenue=("revenue","sum")
    )
    plt.figure()
    plt.bar(grouped["store_id"].astype(str), grouped["revenue"])
    plt.title("Revenue by Store")
    plt.xlabel("Store ID")
    plt.ylabel("Revenue")
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()

def plot_category_share(df: pd.DataFrame, out_path: str | Path):
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    grouped = df.groupby("category", as_index=False).agg(
        net_rev=("revenue","sum")
    )
    plt.figure()
    plt.pie(grouped["net_rev"], labels=grouped["category"], autopct="%1.1f%%")
    plt.title("Category Revenue Share")
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()
