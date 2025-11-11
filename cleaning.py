import pandas as pd

CATEGORY_MAP = {
    "elec": "Electronics",
    "electronics": "Electronics",
    "groceries": "Groceries",
    "home & kitchen": "Home & Kitchen",
    "fashion": "Fashion",
    "toys": "Toys",
}

def normalize_categories(df: pd.DataFrame, col: str = "category") -> pd.DataFrame:
    df = df.copy()
    df[col] = (
        df[col]
        .astype(str)
        .str.strip()
        .str.lower()
        .map(lambda x: CATEGORY_MAP.get(x, x.title()))
    )
    return df

def coerce_numeric(df: pd.DataFrame, cols: list[str], *, fill_with=None) -> pd.DataFrame:
    df = df.copy()
    for c in cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")
        if fill_with is not None:
            df[c] = df[c].fillna(fill_with)
    return df

def drop_bad_rows(df: pd.DataFrame, rules: dict[str, str]) -> pd.DataFrame:
    df = df.copy()
    keep = pd.Series([True] * len(df), index=df.index)
    for col, rule in rules.items():
        if "between" in rule:
            parts = rule.replace("between", "").split("and")
            lo = float(parts[0])
            hi = float(parts[1])
            keep &= df[col].between(lo, hi)
        elif ">=" in rule:
            val = float(rule.split(">=")[1])
            keep &= df[col] >= val
        elif ">" in rule:
            val = float(rule.split(">")[1])
            keep &= df[col] > val
        elif "<=" in rule:
            val = float(rule.split("<=")[1])
            keep &= df[col] <= val
        elif "<" in rule:
            val = float(rule.split("<")[1])
            keep &= df[col] < val
    return df[keep].reset_index(drop=True)