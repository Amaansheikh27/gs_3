import csv
import random
from datetime import datetime, timedelta

random.seed(21)

SECURITIES = ["RELIANCE", "TCS", "INFY", "HDFCBANK", "ICICIBANK", "SBIN", "ITC", "LT"]
NUM_TRADES = 350
MISMATCH_RATE = 0.09
MISSING_RATE = 0.05

def business_days_after(start_date, n):
    d = start_date
    added = 0
    while added < n:
        d += timedelta(days=1)
        if d.weekday() < 5:
            added += 1
    return d

def generate_internal_ledger():
    trades = []
    base_date = datetime(2026, 6, 1)
    for i in range(1, NUM_TRADES + 1):
        trade_id = f"TRD{i:05d}"
        trade_date = base_date + timedelta(days=random.randint(0, 30))
        settlement_date = business_days_after(trade_date, 1)
        trades.append({
            "trade_id": trade_id,
            "security": random.choice(SECURITIES),
            "settlement_date": settlement_date.strftime("%Y-%m-%d"),
            "quantity": random.choice([100, 250, 500, 1000, 2500, 5000]),
            "amount": round(random.uniform(50000, 2000000), 2),
        })
    return trades

def generate_custodian_statement(internal_trades):
    custodian_records = []
    for trade in internal_trades:
        roll = random.random()
        if roll < MISSING_RATE:
            continue
        record = {
            "trade_id": trade["trade_id"],
            "security": trade["security"],
            "settlement_date": trade["settlement_date"],
            "quantity": trade["quantity"],
            "amount": trade["amount"],
        }
        if roll < MISSING_RATE + MISMATCH_RATE:
            if random.random() < 0.5:
                record["quantity"] = trade["quantity"] - random.choice([10, 50, 100])
            else:
                record["amount"] = round(trade["amount"] + random.choice([-2500, 1800, 5000]), 2)
        custodian_records.append(record)
    return custodian_records

def write_csv(records, path):
    fieldnames = list(records[0].keys())
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)
    print(f"Wrote {len(records)} records to {path}")

if __name__ == "__main__":
    internal = generate_internal_ledger()
    custodian = generate_custodian_statement(internal)
    write_csv(internal, "internal_ledger.csv")
    write_csv(custodian, "custodian_statement.csv")