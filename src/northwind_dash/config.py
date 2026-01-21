from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    data_raw_dir: Path = Path(os.getenv("DATA_RAW_DIR", "data/raw"))
    data_processed_dir: Path = Path(os.getenv("DATA_PROCESSED_DIR", "data/processed"))
    fact_sales_parquet: str = os.getenv("FACT_SALES_PARQUET", "fact_sales.parquet")

    dash_debug: bool = os.getenv("DASH_DEBUG", "0") == "1"
    dash_port: int = int(os.getenv("DASH_PORT", "8050"))


settings = Settings()