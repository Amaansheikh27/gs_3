import csv

def load_csv(path):
    with open(path, "r") as f:
        return list(csv.DictReader(f))

def index_by_trade_id(records):
    return {r["trade_id"]: r for r in records}

def match_trades(internal_path="internal_ledger.csv", custodian_path="custodian_statement.csv"):
    internal = load_csv(internal_path)
    custodian_index = index_by_trade_id(load_csv(custodian_path))

    open_items = []
    matched_count = 0

    for trade in internal:
        trade_id = trade["trade_id"]
        custodian_record = custodian_index.get(trade_id)

        if custodian_record is None:
            open_items.append({
                "trade_id": trade_id,
                "security": trade["security"],
                "settlement_date": trade["settlement_date"],
                "issue_type": "MISSING_CUSTODIAN_CONFIRMATION",
                "detail": "No matching record found in custodian statement",
                "amount": float(trade["amount"]),
            })
            continue

        qty_internal = int(trade["quantity"])
        qty_custodian = int(custodian_record["quantity"])
        amt_internal = float(trade["amount"])
        amt_custodian = float(custodian_record["amount"])

        if qty_internal != qty_custodian:
            open_items.append({
                "trade_id": trade_id,
                "security": trade["security"],
                "settlement_date": trade["settlement_date"],
                "issue_type": "QUANTITY_MISMATCH",
                "detail": f"Internal qty {qty_internal} vs Custodian qty {qty_custodian}",
                "amount": amt_internal,
            })
        elif abs(amt_internal - amt_custodian) > 0.01:
            open_items.append({
                "trade_id": trade_id,
                "security": trade["security"],
                "settlement_date": trade["settlement_date"],
                "issue_type": "AMOUNT_MISMATCH",
                "detail": f"Internal amount {amt_internal:,.2f} vs Custodian amount {amt_custodian:,.2f}",
                "amount": abs(amt_internal - amt_custodian),
            })
        else:
            matched_count += 1

    return internal, open_items, matched_count

if __name__ == "__main__":
    internal, open_items, matched_count = match_trades()
    print(f"Total trades: {len(internal)}")
    print(f"Cleanly matched: {matched_count}")
    print(f"Open items requiring action: {len(open_items)}")