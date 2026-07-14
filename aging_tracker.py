import random
from datetime import datetime, timedelta

random.seed(5)

REPORT_DATE = datetime(2026, 7, 10)
OWNERS = ["A. Sharma", "R. Iyer", "K. Menon", "S. Rao", "P. Nair"]
ESCALATION_THRESHOLD_DAYS = 3

def build_chase_log(days_open, owner):
    log = [f"Day 0: Item identified, assigned to {owner}"]
    if days_open >= 1:
        log.append("Day 1: Query sent to custodian requesting clarification")
    if days_open >= 2:
        log.append("Day 2: No response - follow-up email sent")
    if days_open >= 3:
        log.append("Day 3: Escalated to Settlements Manager")
    if days_open >= 4:
        log.append(f"Day {days_open}: Awaiting custodian resolution - still open")
    return " | ".join(log)

def determine_status(days_open, resolve_roll):
    if days_open >= 1 and resolve_roll < 55:
        return "Resolved"
    if days_open >= ESCALATION_THRESHOLD_DAYS:
        return "Escalated"
    if days_open >= 1:
        return "Chased - Awaiting Response"
    return "Open - New"

def enrich_with_aging(open_items):
    for i, item in enumerate(open_items):
        days_ago = random.randint(0, 5)
        date_detected = REPORT_DATE - timedelta(days=days_ago)
        days_open = (REPORT_DATE - date_detected).days
        owner = OWNERS[i % len(OWNERS)]

        resolve_roll = (i * 41 + days_open * 7) % 100
        status = determine_status(days_open, resolve_roll)
        escalation_required = (status != "Resolved") and (days_open >= ESCALATION_THRESHOLD_DAYS)

        item["date_detected"] = date_detected.strftime("%Y-%m-%d")
        item["days_open"] = days_open
        item["owner"] = owner
        item["status"] = status
        item["chase_log"] = build_chase_log(days_open, owner)
        item["escalation_required"] = escalation_required

    return open_items

if __name__ == "__main__":
    from matching_engine import match_trades
    internal, open_items, matched_count = match_trades()
    open_items = enrich_with_aging(open_items)

    print(f"{'Trade ID':<10} {'Days Open':>9} {'Status':<26} {'Owner':<12} {'Escalate':>9}")
    print("-" * 75)
    for item in sorted(open_items, key=lambda x: x["days_open"], reverse=True)[:10]:
        print(f"{item['trade_id']:<10} {item['days_open']:>9} {item['status']:<26} "
              f"{item['owner']:<12} {str(item['escalation_required']):>9}")