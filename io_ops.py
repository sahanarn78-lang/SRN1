from pathlib import Path
from typing import Union, List, Dict
import pandas as pd


def read_csv_safe(path: Union[str, Path], required_cols: List[str]) -> pd.DataFrame:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"CSV not found: {p}")
    df = pd.read_csv(p, dtype=str)  # read as string first to control types later
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns in {p.name}: {missing}")
    return df


def write_excel(tables: Dict[str, pd.DataFrame], out_path: Union[str, Path]):
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(out_path) as xw:
        for name, d in tables.items():
            d.to_excel(xw, sheet_name=name, index=False)


def write_csvs(tables: Dict[str, pd.DataFrame], out_dir: Union[str, Path]):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, d in tables.items():
        d.to_csv(out_dir / f"{name}.csv", index=False)
