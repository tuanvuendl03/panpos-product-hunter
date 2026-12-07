# -*- coding: utf-8 -*-
"""Database management for Laos Ads Web MVP.

Extends existing SQLite database with test queue, test batches, ads metrics, and winner tracking.
Reuses existing products, product_scores, and Pancake warehouse tables.
"""

import sqlite3
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from laos_ads.config import DATABASE_PATH


class WebDatabase:
    """Manages web operations tables while respecting existing tables."""

    def __init__(self, db_path=DATABASE_PATH):
        self.db_path = str(db_path)
        self._init_web_tables()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_web_tables(self):
        """Create tables required for web MVP if they don't already exist."""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # 1. Test Queue Table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS web_test_queue (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER,
                product_name TEXT NOT NULL,
                sku TEXT,
                category TEXT,
                price_lak REAL,
                dna_score REAL,
                dna_match_pct REAL,
                novelty_score REAL,
                risk_level TEXT,
                added_at TEXT
            )
            """)

            # 2. Test Batches Table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS web_test_batches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                batch_name TEXT NOT NULL,
                budget_per_day_usd REAL DEFAULT 10.0,
                duration_days INTEGER DEFAULT 3,
                target_market TEXT DEFAULT 'Laos',
                notes TEXT,
                status TEXT DEFAULT 'RUNNING',
                created_at TEXT
            )
            """)

            # 3. Test Batch Products
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS web_test_products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                batch_id INTEGER,
                product_id INTEGER,
                product_name TEXT NOT NULL,
                sku TEXT,
                category TEXT,
                dna_score REAL,
                dna_match_pct REAL,
                price_lak REAL,
                status TEXT DEFAULT 'IN_TEST', -- 'IN_TEST', 'WINNER', 'CONTINUE', 'KILL'
                created_at TEXT,
                FOREIGN KEY (batch_id) REFERENCES web_test_batches(id) ON DELETE CASCADE
            )
            """)

            # 4. Ads Metrics Table (Target C proxy)
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS web_ads_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                test_product_id INTEGER UNIQUE,
                spend_usd REAL DEFAULT 0.0,
                impressions INTEGER DEFAULT 0,
                clicks INTEGER DEFAULT 0,
                conversations INTEGER DEFAULT 0,
                purchases INTEGER DEFAULT 0,
                revenue_lak REAL DEFAULT 0.0,
                ctr REAL DEFAULT 0.0,
                cpc REAL DEFAULT 0.0,
                cpa REAL DEFAULT 0.0,
                roas REAL DEFAULT 0.0,
                updated_at TEXT,
                FOREIGN KEY (test_product_id) REFERENCES web_test_products(id) ON DELETE CASCADE
            )
            """)

            # 5. Winners Archive Table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS web_winners (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                test_product_id INTEGER,
                batch_id INTEGER,
                product_name TEXT NOT NULL,
                sku TEXT,
                category TEXT,
                dna_score REAL,
                dna_rating TEXT,
                actual_spend_usd REAL DEFAULT 0.0,
                actual_ctr REAL DEFAULT 0.0,
                actual_cpa REAL DEFAULT 0.0,
                actual_roas REAL DEFAULT 0.0,
                actual_orders INTEGER DEFAULT 0,
                actual_delivery_rate REAL DEFAULT 0.0,
                actual_return_rate REAL DEFAULT 0.0,
                prediction_alignment TEXT,
                winner_date TEXT
            )
            """)
            conn.commit()

    # --- Test Queue Operations ---

    def get_queue(self) -> List[Dict[str, Any]]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute("SELECT * FROM web_test_queue ORDER BY id DESC").fetchall()
            return [dict(r) for r in rows]

    def add_to_queue(self, item: Dict[str, Any]) -> int:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            # Avoid duplicate product_name in queue
            existing = cursor.execute("SELECT id FROM web_test_queue WHERE product_name = ?", (item.get("product_name"),)).fetchone()
            if existing:
                return existing["id"]

            cursor.execute("""
            INSERT INTO web_test_queue (
                product_id, product_name, sku, category, price_lak,
                dna_score, dna_match_pct, novelty_score, risk_level, added_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                item.get("product_id"),
                item.get("product_name", "Unknown Product"),
                item.get("sku", ""),
                item.get("category", "General"),
                item.get("price_lak", 0.0),
                item.get("dna_score", 0.0),
                item.get("dna_match_pct", 0.0),
                item.get("novelty_score", 0.0),
                item.get("risk_level", "LOW"),
                datetime.now(timezone.utc).isoformat()
            ))
            conn.commit()
            return cursor.lastrowid

    def remove_from_queue(self, queue_id: int) -> bool:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM web_test_queue WHERE id = ?", (queue_id,))
            conn.commit()
            return cursor.rowcount > 0

    def clear_queue(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM web_test_queue")
            conn.commit()

    # --- Test Batches Operations ---

    def create_batch(self, batch_data: Dict[str, Any], products: List[Dict[str, Any]]) -> int:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            now = datetime.now(timezone.utc).isoformat()
            cursor.execute("""
            INSERT INTO web_test_batches (
                batch_name, budget_per_day_usd, duration_days, target_market, notes, status, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                batch_data.get("batch_name", f"Test Batch {now[:10]}"),
                batch_data.get("budget_per_day_usd", 10.0),
                batch_data.get("duration_days", 3),
                batch_data.get("target_market", "Laos"),
                batch_data.get("notes", ""),
                "RUNNING",
                now
            ))
            batch_id = cursor.lastrowid

            for p in products:
                cursor.execute("""
                INSERT INTO web_test_products (
                    batch_id, product_id, product_name, sku, category,
                    dna_score, dna_match_pct, price_lak, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'IN_TEST', ?)
                """, (
                    batch_id,
                    p.get("product_id"),
                    p.get("product_name"),
                    p.get("sku", ""),
                    p.get("category", "General"),
                    p.get("dna_score", 0.0),
                    p.get("dna_match_pct", 0.0),
                    p.get("price_lak", 0.0),
                    now
                ))
                test_prod_id = cursor.lastrowid

                # Initialize empty ads metrics row
                cursor.execute("""
                INSERT INTO web_ads_metrics (
                    test_product_id, spend_usd, impressions, clicks, conversations,
                    purchases, revenue_lak, ctr, cpc, cpa, roas, updated_at
                ) VALUES (?, 0.0, 0, 0, 0, 0, 0.0, 0.0, 0.0, 0.0, 0.0, ?)
                """, (test_prod_id, now))

            conn.commit()
            return batch_id

    def count_queue_items(self) -> int:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            return cursor.execute("SELECT count(*) FROM web_test_queue").fetchone()[0]

    def count_active_batches(self) -> int:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            return cursor.execute("SELECT count(*) FROM web_test_batches WHERE status IN ('RUNNING', 'DRAFT')").fetchone()[0]

    def count_winners(self) -> int:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            return cursor.execute("SELECT count(*) FROM web_winners").fetchone()[0]

    def list_batches(self) -> List[Dict[str, Any]]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute("SELECT * FROM web_test_batches ORDER BY id DESC").fetchall()
            batches = []
            for r in rows:
                b = dict(r)
                prod_count = cursor.execute("SELECT count(*) FROM web_test_products WHERE batch_id = ?", (b["id"],)).fetchone()[0]
                b["product_count"] = prod_count
                batches.append(b)
            return batches

    def get_batch_detail(self, batch_id: int) -> Optional[Dict[str, Any]]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            batch_row = cursor.execute("SELECT * FROM web_test_batches WHERE id = ?", (batch_id,)).fetchone()
            if not batch_row:
                return None
            batch = dict(batch_row)

            # Get products in batch with metrics
            prods = cursor.execute("""
            SELECT p.*, m.spend_usd, m.impressions, m.clicks, m.conversations, m.purchases,
                   m.revenue_lak, m.ctr, m.cpc, m.cpa, m.roas, m.updated_at as metrics_updated_at
            FROM web_test_products p
            LEFT JOIN web_ads_metrics m ON p.id = m.test_product_id
            WHERE p.batch_id = ?
            ORDER BY p.id ASC
            """, (batch_id,)).fetchall()

            batch["products"] = [dict(p) for p in prods]
            return batch

    def update_product_metrics(self, test_product_id: int, metrics: Dict[str, Any]) -> bool:
        spend = float(metrics.get("spend_usd", 0.0))
        impressions = int(metrics.get("impressions", 0))
        clicks = int(metrics.get("clicks", 0))
        conversations = int(metrics.get("conversations", 0))
        purchases = int(metrics.get("purchases", 0))
        revenue = float(metrics.get("revenue_lak", 0.0))

        # Safe calculated metrics (calculated value takes precedence over zero division)
        ctr = (clicks / impressions * 100.0) if impressions > 0 else 0.0
        cpc = (spend / clicks) if clicks > 0 else 0.0
        cpa = (spend / purchases) if purchases > 0 else 0.0
        # ROAS = Revenue (USD approx) / Spend, or Revenue LAK / (Spend * 22,500 LAK)
        spend_lak = spend * 22500.0
        roas = (revenue / spend_lak) if spend_lak > 0 and revenue > 0 else (revenue / spend if spend > 0 and revenue < 1000 else 0.0)

        now = datetime.now(timezone.utc).isoformat()
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            INSERT INTO web_ads_metrics (
                test_product_id, spend_usd, impressions, clicks, conversations,
                purchases, revenue_lak, ctr, cpc, cpa, roas, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(test_product_id) DO UPDATE SET
                spend_usd = excluded.spend_usd,
                impressions = excluded.impressions,
                clicks = excluded.clicks,
                conversations = excluded.conversations,
                purchases = excluded.purchases,
                revenue_lak = excluded.revenue_lak,
                ctr = excluded.ctr,
                cpc = excluded.cpc,
                cpa = excluded.cpa,
                roas = excluded.roas,
                updated_at = excluded.updated_at
            """, (
                test_product_id, spend, impressions, clicks, conversations,
                purchases, revenue, round(ctr, 2), round(cpc, 2), round(cpa, 2), round(roas, 2), now
            ))
            conn.commit()
            return True

    def mark_product_status(self, test_product_id: int, status: str) -> bool:
        """Mark status as WINNER, CONTINUE, or KILL. If WINNER, copy to web_winners."""
        now = datetime.now(timezone.utc).isoformat()
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE web_test_products SET status = ? WHERE id = ?", (status, test_product_id))
            
            if status == "WINNER":
                # Fetch product & metrics
                row = cursor.execute("""
                SELECT p.*, m.spend_usd, m.ctr, m.cpa, m.roas, m.purchases
                FROM web_test_products p
                LEFT JOIN web_ads_metrics m ON p.id = m.test_product_id
                WHERE p.id = ?
                """, (test_product_id,)).fetchone()
                
                if row:
                    p = dict(row)
                    dna_score = p.get("dna_score", 0.0)
                    rating = "HIGH" if dna_score >= 8.0 else ("MEDIUM" if dna_score >= 6.5 else "LOW")
                    roas = p.get("roas", 0.0) or 0.0
                    
                    # Compute prediction alignment
                    if dna_score >= 8.0 and roas >= 2.0:
                        alignment = "Strong Alignment"
                    elif dna_score >= 7.0 and roas >= 1.5:
                        alignment = "Moderate Alignment"
                    else:
                        alignment = "Uncertain / Early Data"

                    cursor.execute("""
                    INSERT INTO web_winners (
                        test_product_id, batch_id, product_name, sku, category,
                        dna_score, dna_rating, actual_spend_usd, actual_ctr, actual_cpa,
                        actual_roas, actual_orders, actual_delivery_rate, actual_return_rate,
                        prediction_alignment, winner_date
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        test_product_id,
                        p.get("batch_id"),
                        p.get("product_name"),
                        p.get("sku", ""),
                        p.get("category", "General"),
                        dna_score,
                        rating,
                        p.get("spend_usd", 0.0) or 0.0,
                        p.get("ctr", 0.0) or 0.0,
                        p.get("cpa", 0.0) or 0.0,
                        roas,
                        p.get("purchases", 0) or 0,
                        80.0,  # Target delivery benchmark
                        5.0,   # Low return rate target
                        alignment,
                        now
                    ))
            conn.commit()
            return True

    # --- Winners Archive ---

    def list_winners(self) -> List[Dict[str, Any]]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute("SELECT * FROM web_winners ORDER BY id DESC").fetchall()
            return [dict(r) for r in rows]
