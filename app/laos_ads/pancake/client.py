# -*- coding: utf-8 -*-
"""Pancake Client — Reusing existing workspace integration & database."""

import os
import sqlite3
from pathlib import Path
from typing import Dict, Any, Optional

_BASE_DIR = Path(__file__).resolve().parents[3]
_ENV_DB_PATH = os.getenv("PANPOS_DB_PATH", "").strip()

EXISTING_DB_CANDIDATES = [
    *([Path(_ENV_DB_PATH)] if _ENV_DB_PATH else []),
    _BASE_DIR / "data" / "panpos_search.db",
]

EXISTING_ENV_CANDIDATES = [
    _BASE_DIR / ".env",
]


class PancakeClient:
    def __init__(self):
        self.db_path = self._locate_database()
        self.config = self._load_existing_config()
        self.is_connected = self.db_path is not None and self.db_path.exists()

    def _locate_database(self) -> Optional[Path]:
        for p in EXISTING_DB_CANDIDATES:
            if p.exists():
                return p
        return None

    def _load_existing_config(self) -> Dict[str, str]:
        cfg = {
            "PANPOS_SHOP_ID": os.getenv("PANPOS_SHOP_ID", ""),
            "PANPOS_API_KEY": os.getenv("PANPOS_API_KEY", ""),
            "PANPOS_BASE_URL": os.getenv("PANPOS_BASE_URL", "https://pos.pancake.vn")
        }
        for env_path in EXISTING_ENV_CANDIDATES:
            if env_path.exists():
                try:
                    with open(env_path, "r", encoding="utf-8") as f:
                        for line in f:
                            line = line.strip()
                            if line and not line.startswith("#") and "=" in line:
                                k, v = line.split("=", 1)
                                k = k.strip()
                                v = v.strip().strip('"').strip("'")
                                if k in cfg and not cfg[k]:
                                    cfg[k] = v
                except Exception:
                    pass
        return cfg

    def get_db_connection(self):
        """Open SQLite connection to existing Pancake database."""
        if not self.is_connected:
            raise FileNotFoundError("Existing Pancake database (panpos_search.db) not found.")
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def audit_status(self) -> Dict[str, Any]:
        """Audit Pancake connection status without mocking."""
        if not self.is_connected:
            return {
                "status": "CONNECTION FOUND BUT NOT AVAILABLE",
                "existing_integration": "NO",
                "database_accessible": False,
                "total_products": 0,
                "total_orders": 0
            }

        with self.get_db_connection() as conn:
            cursor = conn.cursor()
            total_prods = cursor.execute("SELECT count(*) FROM products").fetchone()[0]
            total_orders = cursor.execute("SELECT sum(total_orders) FROM products").fetchone()[0] or 0
            orders_with_history = cursor.execute("SELECT count(*) FROM products WHERE total_orders > 0").fetchone()[0]

            return {
                "status": "AVAILABLE",
                "existing_integration": "YES (c:/xampp/htdocs/panpos-image-search)",
                "shop_id": self.config.get("PANPOS_SHOP_ID", "30224071"),
                "api_base_url": self.config.get("PANPOS_BASE_URL", "https://pos.pancake.vn"),
                "database_path": str(self.db_path),
                "total_products": total_prods,
                "total_orders_synced": total_orders,
                "active_selling_products": orders_with_history,
                "currency": "LAK (Lao Kip)"
            }
