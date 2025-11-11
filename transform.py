import pandas as pd

def conform_types(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    if "category" in df.columns:
        df["category"] = df["category"].astype("string")
    return df

def add_revenue(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["revenue"] = df["qty"] * df["unit_price"] * (1 - df["discount_pct"])
    return df

def merge_sales_returns(sales_df: pd.DataFrame, returns_df: pd.DataFrame) -> pd.DataFrame:
    on_cols = ["date", "store_id", "product_id"]
    out = sales_df.merge(returns_df, on=on_cols, how="left", suffixes=("", "_ret"))
    out["qty_returned"] = out["qty_returned"].fillna(0)
    return out