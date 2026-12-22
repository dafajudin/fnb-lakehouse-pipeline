import argparse
import csv
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

from faker import Faker

fake = Faker("id_ID")
random.seed(42)

# Konfigurasi folder output
BASE_OUTPUT = Path("data/raw")
MASTER_DIR = BASE_OUTPUT / "master"
DAILY_DIR = BASE_OUTPUT / "daily"
SETTLEMENT_DIR = BASE_OUTPUT / "settlement"

for d in (MASTER_DIR, DAILY_DIR, SETTLEMENT_DIR):
    d.mkdir(parents=True, exist_ok=True)


def generate_master_data():
    """Generate master data statis (outlets, menus, promos)."""
    outlets = [
        {"outlet_id": "OUT-01", "outlet_name": "Warung Nusantara - Tebet", "brand_name": "Warung Nusantara", "city": "Jakarta Selatan", "opened_date": "2023-01-15", "is_active": True},
        {"outlet_id": "OUT-02", "outlet_name": "Warung Nusantara - Kemang", "brand_name": "Warung Nusantara", "city": "Jakarta Selatan", "opened_date": "2023-06-01", "is_active": True},
        {"outlet_id": "OUT-03", "outlet_name": "Kopi Senja - Cipayung", "brand_name": "Kopi Senja", "city": "Jakarta Timur", "opened_date": "2024-02-10", "is_active": True},
        {"outlet_id": "OUT-04", "outlet_name": "Kopi Senja - Depok", "brand_name": "Kopi Senja", "city": "Depok", "opened_date": "2024-08-20", "is_active": True},
        {"outlet_id": "OUT-05", "outlet_name": "Bakso Mantap - Bekasi", "brand_name": "Bakso Mantap", "city": "Bekasi", "opened_date": "2025-01-05", "is_active": True},
    ]

    menus = [
        {"menu_id": "MN-01", "menu_name": "Nasi Goreng Spesial", "category": "Makanan", "selling_price": 32000, "cogs": 14000, "is_active": True},
        {"menu_id": "MN-02", "menu_name": "Ayam Geprek Sambal Matah", "category": "Makanan", "selling_price": 28000, "cogs": 12500, "is_active": True},
        {"menu_id": "MN-03", "menu_name": "Mie Tek-Tek Kuah", "category": "Makanan", "selling_price": 26000, "cogs": 11000, "is_active": True},
        {"menu_id": "MN-04", "menu_name": "Bakso Urat Jumbo", "category": "Makanan", "selling_price": 30000, "cogs": 13500, "is_active": True},
        {"menu_id": "MN-05", "menu_name": "Es Kopi Susu Gula Aren", "category": "Minuman", "selling_price": 22000, "cogs": 7500, "is_active": True},
        {"menu_id": "MN-06", "menu_name": "Es Teh Manis Jumbo", "category": "Minuman", "selling_price": 10000, "cogs": 2500, "is_active": True},
        {"menu_id": "MN-07", "menu_name": "Paket Hemat Kenyang", "category": "Paket", "selling_price": 45000, "cogs": 19000, "is_active": True},
    ]

    promos = [
        {
            "promo_id": "PRM-HEMAT20",
            "promo_name": "Diskon Gajian 20%",
            "discount_type": "PERCENT",
            "discount_value": 20,
            "min_spend": 50000,
            "start_date": "2026-12-01",
            "end_date": "2026-12-31",
            "applicable_channels": ["gofood", "grabfood", "shopeefood"],
        },
        {
            "promo_id": "PRM-POTONG10K",
            "promo_name": "Potongan Dine-In 10rb",
            "discount_type": "FIXED",
            "discount_value": 10000,
            "min_spend": 60000,
            "start_date": "2026-12-01",
            "end_date": "2026-12-31",
            "applicable_channels": ["dine_in", "takeaway"],
        },
    ]

    # Simpan outlets CSV
    with open(MASTER_DIR / "dim_outlets.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=outlets[0].keys())
        writer.writeheader()
        writer.writerows(outlets)

    # Simpan menus CSV
    with open(MASTER_DIR / "dim_menus.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=menus[0].keys())
        writer.writeheader()
        writer.writerows(menus)

    # Simpan promos JSON
    with open(MASTER_DIR / "dim_promos.json", "w", encoding="utf-8") as f:
        json.dump(promos, f, indent=2)

    return outlets, menus, promos


def dirty_channel(clean_channel: str) -> str:
    """Sengaja bikin format channel tidak konsisten (~10% kasus)."""
    if random.random() > 0.10:
        return clean_channel
    variants = {
        "gofood": ["GoFood", "GF", "gofood "],
        "grabfood": ["GrabFood", "Grab", "grabfood "],
        "shopeefood": ["ShopeeFood", "SPF", "shopeefood "],
        "dine_in": ["Dine In", "Dine-In", "DI"],
        "takeaway": ["Take Away", "TA", "takeaway "],
    }
    return random.choice(variants[clean_channel])


def generate_daily_batch(run_date_str: str, outlets, menus, promos, num_orders=120):
    """Generate orders, order_items, dan delivery_settlement untuk satu tanggal."""
    run_date = datetime.strptime(run_date_str, "%Y-%m-%d")
    is_weekend = run_date.weekday() >= 5
    if is_weekend:
        num_orders = int(num_orders * 1.4)  # Weekend lebih ramai 40%

    clean_channels = ["dine_in", "takeaway", "gofood", "grabfood", "shopeefood"]
    channel_weights = [0.25, 0.15, 0.25, 0.20, 0.15]
    commission_rates = {"gofood": 0.20, "grabfood": 0.22, "shopeefood": 0.18}
    payments = ["qris", "cash", "debit", "ewallet"]

    orders = []
    order_items = []
    settlements = []

    for i in range(1, num_orders + 1):
        order_id = f"ORD-{run_date.strftime('%Y%m%d')}-{i:04d}"
        outlet = random.choice(outlets)
        clean_ch = random.choices(clean_channels, weights=channel_weights, k=1)[0]

        # Jam ramai makan siang (12-13) & malam (18-20)
        hour = random.choices(
            [10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21],
            weights=[3, 6, 15, 12, 5, 4, 4, 8, 14, 15, 10, 4],
            k=1,
        )[0]
        minute = random.randint(0, 59)
        second = random.randint(0, 59)

        # Simulasi late-arriving data (~3% transaksi berasal dari hari kemarin)
        order_dt = run_date.replace(hour=hour, minute=minute, second=second)
        if random.random() < 0.03:
            order_dt -= timedelta(days=1)

        status = random.choices(["completed", "cancelled", "refunded"], weights=[92, 5, 3], k=1)[0]

        # Pilih item (1 - 4 jenis menu per order)
        selected_menus = random.sample(menus, k=random.randint(1, 3))
        gross_amount = 0
        current_items = []
        for idx, menu in enumerate(selected_menus, start=1):
            qty = random.randint(1, 3)
            line_total = menu["selling_price"] * qty
            gross_amount += line_total
            current_items.append({
                "order_item_id": f"{order_id}-I{idx}",
                "order_id": order_id,
                "menu_id": menu["menu_id"],
                "qty": qty,
                "unit_price": menu["selling_price"],
                "discount_amount": 0,
            })

        # Terapkan promo jika memenuhi syarat
        applied_promo = None
        discount_total = 0
        eligible = [p for p in promos if clean_ch in p["applicable_channels"] and gross_amount >= p["min_spend"]]
        if eligible and random.random() < 0.45:
            p = random.choice(eligible)
            applied_promo = p["promo_id"]
            if p["discount_type"] == "PERCENT":
                discount_total = int(gross_amount * (p["discount_value"] / 100))
            else:
                discount_total = p["discount_value"]
            current_items[0]["discount_amount"] = discount_total

        # Dirty data: kadang promo_id berupa string kosong ""
        if applied_promo is None and random.random() < 0.10:
            applied_promo = ""

        orders.append({
            "order_id": order_id,
            "outlet_id": outlet["outlet_id"],
            "order_timestamp": order_dt.strftime("%Y-%m-%d %H:%M:%S"),
            "channel": dirty_channel(clean_ch),
            "promo_id": applied_promo,
            "status": status,
            "payment_method": random.choice(payments),
            "batch_date": run_date_str,
        })
        order_items.extend(current_items)

        # Jika online delivery & completed, buat data settlement
        if clean_ch in commission_rates and status == "completed":
            net_after_discount = max(0, gross_amount - discount_total)
            fee = int(net_after_discount * commission_rates[clean_ch])
            settlements.append({
                "order_id": order_id,
                "channel": clean_ch,
                "gross_amount": net_after_discount,
                "commission_fee": fee,
                "net_payout": net_after_discount - fee,
                "settled_at": (run_date + timedelta(days=2)).strftime("%Y-%m-%d"),
            })

    # Sengaja selipkan duplikat order (~3%) untuk uji deduplication di Silver layer
    if orders:
        dup_count = max(1, int(len(orders) * 0.03))
        orders.extend(random.sample(orders, k=dup_count))

    # Simpan file batch harian
    orders_path = DAILY_DIR / f"orders_{run_date_str}.json"
    items_path = DAILY_DIR / f"order_items_{run_date_str}.json"
    settle_path = SETTLEMENT_DIR / f"delivery_settlement_{run_date_str}.csv"

    with open(orders_path, "w", encoding="utf-8") as f:
        json.dump(orders, f, indent=2)

    with open(items_path, "w", encoding="utf-8") as f:
        json.dump(order_items, f, indent=2)

    if settlements:
        with open(settle_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=settlements[0].keys())
            writer.writeheader()
            writer.writerows(settlements)

    print(f"[OK] {run_date_str} -> orders: {len(orders)}, items: {len(order_items)}, settlements: {len(settlements)}")


def main():
    parser = argparse.ArgumentParser(description="Generate synthetic F&B data.")
    parser.add_argument("--date", type=str, required=True, help="Tanggal batch (YYYY-MM-DD)")
    parser.add_argument("--days", type=int, default=1, help="Jumlah hari ke belakang yang ingin di-generate")
    parser.add_argument("--orders", type=int, default=120, help="Rata-rata order per hari")
    args = parser.parse_args()

    outlets, menus, promos = generate_master_data()
    end_date = datetime.strptime(args.date, "%Y-%m-%d")

    for offset in range(args.days - 1, -1, -1):
        target_date = (end_date - timedelta(days=offset)).strftime("%Y-%m-%d")
        generate_daily_batch(target_date, outlets, menus, promos, num_orders=args.orders)


if __name__ == "__main__":
    main()