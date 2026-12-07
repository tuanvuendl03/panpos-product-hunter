# -*- coding: utf-8 -*-
"""SQLite database management for Laos Ads Intelligence."""

import sqlite3
import json
from typing import List, Optional, Dict, Any
from datetime import datetime
from laos_ads.config import DATABASE_PATH
from laos_ads.models import Product, ProductScore, CompetitorInfo, CreativeConcept, CustomerInsight


class Database:
    def __init__(self, db_path=DATABASE_PATH):
        self.db_path = str(db_path)
        self._init_db()

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        """Initialize SQLite database tables with timestamps and relational structure."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # 1. Products Table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                name_lao TEXT,
                name_thai TEXT,
                name_chinese TEXT,
                category TEXT,
                supplier_price_cny REAL,
                estimated_lao_price_lak REAL,
                estimated_cost_lak REAL,
                estimated_margin_pct REAL,
                overall_score REAL DEFAULT 0.0,
                recommended_offer TEXT,
                recommended_ad_angle TEXT,
                recommendation TEXT,
                lao_primary_text TEXT,
                lao_headline TEXT,
                lao_cta TEXT,
                first_seen TEXT,
                last_seen TEXT,
                research_date TEXT
            )
            """)

            # 2. Product Scores Table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS product_scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER,
                demand_score REAL,
                competition_score REAL,
                laos_fit_score REAL,
                creative_score REAL,
                margin_score REAL,
                shipping_score REAL,
                impulse_buy_score REAL,
                overall_score REAL,
                created_at TEXT,
                FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
            )
            """)

            # 3. Product Sources & Media Table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS product_sources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER,
                platform TEXT,
                url TEXT,
                source_type TEXT, -- 'supplier', 'competitor', 'creative', 'review'
                created_at TEXT,
                FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
            )
            """)

            # 4. Competitors Table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS competitors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER,
                competitor_name TEXT,
                platform TEXT,
                price_lak REAL,
                offer TEXT,
                creative_type TEXT,
                hook TEXT,
                cta TEXT,
                customer_reaction TEXT,
                observed_weakness TEXT,
                observed_strength TEXT,
                source_url TEXT,
                created_at TEXT,
                FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
            )
            """)

            # 5. Creative Examples & Concepts Table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS creative_examples (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER,
                concept_number INTEGER,
                hook TEXT,
                problem TEXT,
                demonstration TEXT,
                benefits TEXT,
                proof TEXT,
                offer TEXT,
                cta TEXT,
                target_duration TEXT,
                visual_style TEXT,
                created_at TEXT,
                FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
            )
            """)

            # 6. Customer Insights Table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS customer_insights (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER,
                pain_points TEXT, -- JSON Array
                customer_questions TEXT, -- JSON Array
                price_sensitivity TEXT,
                delivery_concerns TEXT,
                cod_interest TEXT,
                size_concerns TEXT,
                color_preferences TEXT, -- JSON Array
                quality_concerns TEXT,
                trust_concerns TEXT,
                source TEXT,
                created_at TEXT,
                FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
            )
            """)

            # 7. Research Runs Table (History)
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS research_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_date TEXT,
                run_type TEXT, -- 'daily', 'manual', 'single_product'
                category_filter TEXT,
                products_analyzed INTEGER,
                top_products_count INTEGER,
                report_path_md TEXT,
                report_path_json TEXT,
                created_at TEXT
            )
            """)

            conn.commit()

    def save_product(self, p: Product) -> int:
        """Insert or update a product and its associated relational intelligence."""
        now = datetime.now().isoformat()
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Check if product exists by normalized name
            cursor.execute("SELECT id FROM products WHERE name = ?", (p.name,))
            row = cursor.fetchone()
            
            if row:
                product_id = row['id']
                cursor.execute("""
                UPDATE products SET
                    name_lao = ?, name_thai = ?, name_chinese = ?, category = ?,
                    supplier_price_cny = ?, estimated_lao_price_lak = ?, estimated_cost_lak = ?,
                    estimated_margin_pct = ?, overall_score = ?, recommended_offer = ?,
                    recommended_ad_angle = ?, recommendation = ?, lao_primary_text = ?,
                    lao_headline = ?, lao_cta = ?, last_seen = ?
                WHERE id = ?
                """, (
                    p.name_lao, p.name_thai, p.name_chinese, p.category,
                    p.supplier_price_cny, p.estimated_lao_price_lak, p.estimated_cost_lak,
                    p.estimated_margin_pct, p.scores.overall_score, p.recommended_offer,
                    p.recommended_ad_angle, p.recommendation, p.lao_primary_text,
                    p.lao_headline, p.lao_cta, now, product_id
                ))
            else:
                cursor.execute("""
                INSERT INTO products (
                    name, name_lao, name_thai, name_chinese, category,
                    supplier_price_cny, estimated_lao_price_lak, estimated_cost_lak,
                    estimated_margin_pct, overall_score, recommended_offer,
                    recommended_ad_angle, recommendation, lao_primary_text,
                    lao_headline, lao_cta, first_seen, last_seen, research_date
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    p.name, p.name_lao, p.name_thai, p.name_chinese, p.category,
                    p.supplier_price_cny, p.estimated_lao_price_lak, p.estimated_cost_lak,
                    p.estimated_margin_pct, p.scores.overall_score, p.recommended_offer,
                    p.recommended_ad_angle, p.recommendation, p.lao_primary_text,
                    p.lao_headline, p.lao_cta, now, now, p.research_date
                ))
                product_id = cursor.lastrowid

            # Save Scores
            cursor.execute("""
            INSERT INTO product_scores (
                product_id, demand_score, competition_score, laos_fit_score,
                creative_score, margin_score, shipping_score, impulse_buy_score,
                overall_score, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                product_id, p.scores.demand_score, p.scores.competition_score,
                p.scores.laos_fit_score, p.scores.creative_score, p.scores.margin_score,
                p.scores.shipping_score, p.scores.impulse_buy_score, p.scores.overall_score, now
            ))

            # Save Sources
            for url in p.source_urls:
                cursor.execute("""
                INSERT INTO product_sources (product_id, platform, url, source_type, created_at)
                VALUES (?, ?, ?, ?, ?)
                """, (product_id, "web", url, "general", now))

            # Save Creative Concepts
            cursor.execute("DELETE FROM creative_examples WHERE product_id = ?", (product_id,))
            for c in p.creative_concepts:
                cursor.execute("""
                INSERT INTO creative_examples (
                    product_id, concept_number, hook, problem, demonstration,
                    benefits, proof, offer, cta, target_duration, visual_style, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    product_id, c.concept_number, c.hook, c.problem, c.demonstration,
                    c.benefits, c.proof, c.offer, c.cta, c.target_duration, c.visual_style, now
                ))

            # Save Customer Insights
            cursor.execute("DELETE FROM customer_insights WHERE product_id = ?", (product_id,))
            ci = p.customer_insights
            cursor.execute("""
            INSERT INTO customer_insights (
                product_id, pain_points, customer_questions, price_sensitivity,
                delivery_concerns, cod_interest, size_concerns, color_preferences,
                quality_concerns, trust_concerns, source, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                product_id, json.dumps(ci.pain_points, ensure_ascii=False),
                json.dumps(ci.customer_questions, ensure_ascii=False), ci.price_sensitivity,
                ci.delivery_concerns, ci.cod_interest, ci.size_concerns,
                json.dumps(ci.color_preferences, ensure_ascii=False), ci.quality_concerns,
                ci.trust_concerns, ci.source, now
            ))

            conn.commit()
            return product_id

    def list_products(self, limit: int = 50, category: Optional[str] = None, min_score: float = 0.0) -> List[Dict[str, Any]]:
        """List products sorted by overall score descending."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            query = "SELECT * FROM products WHERE overall_score >= ?"
            params = [min_score]
            if category:
                query += " AND category = ?"
                params.append(category)
            query += " ORDER BY overall_score DESC LIMIT ?"
            params.append(limit)

            rows = cursor.execute(query, params).fetchall()
            return [dict(r) for r in rows]

    def record_research_run(self, run_type: str, category_filter: str, products_analyzed: int, top_count: int, md_path: str, json_path: str):
        now = datetime.now().isoformat()
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            INSERT INTO research_runs (
                run_date, run_type, category_filter, products_analyzed,
                top_products_count, report_path_md, report_path_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                datetime.now().strftime("%Y-%m-%d"), run_type, category_filter,
                products_analyzed, top_count, md_path, json_path, now
            ))
            conn.commit()
