import pandas as pd

from pathlib import Path

def load_csv(path):
    if Path(path).exists():
        return pd.read_csv(path)
    return pd.DataFrame()

def append_csv(path, row: dict):
    df = load_csv(path)
    df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    df.to_csv(path, index=False)

