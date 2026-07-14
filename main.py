import csv
from collections import Counter
from matching_engine import match_trades
from aging_tracker import enrich_with_aging

def write_open_items_report(open_items, path="daily_open_items.csv"):
    if not open_items:
        print("No open items to report.")
        return
    fieldnames = [
        "trade_id", "security", "settlement_date", "issue_type", "detail", "amount",
        "date_detected", "days_open", "status", "owner", "chase_log", "escalation_required",
    ]
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for item in open_items:
            writer.writerow({k: item[k] for k in fieldnames})
    print(f"Daily open items report written to {path}")

def print_summary(internal, open_items, matched_count):
    total = len(internal)
    print("=" * 60)
    print("DAILY SETTLEMENT OPEN-ITEMS SUMMARY")
    print("=" * 60)
    print(f"Total trades:            {total}")
    print(f"Cleanly matched:         {matched_count}")
    print(f"Open items:              {len(open_items)}")
    print(f"Match rate:              {matched_count/total*100:.1f}%")
    print()

    issue_counts = Counter(i["issue_type"] for i in open_items)
    print("Open items by issue type:")
    for issue, count in issue_counts.most_common():
        print(f"  {issue:<32} {count}")
    print()

    status_counts = Counter(i["status"] for i in open_items)
    print("Open items by status:")
    for status, count in status_counts.most_common():
        print(f"  {status:<28} {count}")
    print()

    escalations = [i for i in open_items if i["escalation_required"]]
    print(f"ESCALATIONS REQUIRED TODAY: {len(escalations)}")
    for item in sorted(escalations, key=lambda x: x["days_open"], reverse=True)[:5]:
        print(f"  {item['trade_id']} - {item['issue_type']} - open {item['days_open']}d - owner: {item['owner']}")
    print("=" * 60)

if __name__ == "__main__":
    internal, open_items, matched_count = match_trades()
    open_items = enrich_with_aging(open_items)

    print_summary(internal, open_items, matched_count)
    write_open_items_report(open_items)