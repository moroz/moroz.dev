#!/usr/bin/env python3
"""
Seed fictitious demo Albert Heijn vouchers and a Bonuskaart into a pulled
Code Share Android SQLite database (with valid EAN-13 check digits).
"""

import sqlite3
import sys


def ean13(prefix12: str) -> str:
    digits = [int(c) for c in prefix12]
    total = sum(d * (1 if i % 2 == 0 else 3) for i, d in enumerate(digits))
    return prefix12 + str((10 - (total % 10)) % 10)


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(f"Usage: {sys.argv[0]} <path/to/codeshare.db>")

    db_path = sys.argv[1]
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("DELETE FROM codes")
    cur.execute("DELETE FROM stores")

    cur.execute(
        """
        INSERT INTO stores (filiaal_nr, street, postcode, city, lat, lng)
        VALUES (4520, 'Grote Marktstraat 1', '2511 BG', 'Den Haag', 52.0764, 4.3125),
               (1408, 'Spui 60', '2511 BS', 'Den Haag', 52.0778, 4.3168)
        """
    )

    now = 1795858860000  # 2026-11-28 09:41 CET
    day = 86400 * 1000

    rows = [
        ("019ad000-0001-7000-8000-000000000001", "card", ean13("262000000001"), "ean13", "Bonuskaart", None, None, None, "unused", now - 5 * day, now - 5 * day, None, None, None, None),
        ("019ad000-0002-7000-8000-000000000002", "voucher", ean13("980000000011"), "ean13", None, 55, 4520, now - 1 * day, "unused", now - 1 * day, now - 1 * day, "albert_heijn", "Grote Marktstraat 1", "2511 BG", "Den Haag"),
        ("019ad000-0003-7000-8000-000000000003", "voucher", ean13("980000000022"), "ean13", None, 125, 4520, now - 2 * day, "unused", now - 2 * day, now - 2 * day, "albert_heijn", "Grote Marktstraat 1", "2511 BG", "Den Haag"),
        ("019ad000-0004-7000-8000-000000000004", "voucher", ean13("980000000033"), "ean13", None, 25, 4520, now - 4 * day, "rejected", now - 4 * day, now - 4 * day, "albert_heijn", "Grote Marktstraat 1", "2511 BG", "Den Haag"),
        ("019ad000-0005-7000-8000-000000000005", "voucher", ean13("980000000044"), "ean13", None, 90, 1408, now - 3 * day, "unused", now - 3 * day, now - 3 * day, "albert_heijn", "Spui 60", "2511 BS", "Den Haag"),
    ]
    cur.executemany(
        """
        INSERT INTO codes (
            id, kind, payload, symbology, label, amount_cents, filiaal_nr,
            issued_at, status, created_at, updated_at,
            store_chain, store_street, store_postcode, store_city
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        rows,
    )
    conn.commit()
    cur.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    conn.close()


if __name__ == "__main__":
    main()
