"""Plan mailbox archiving from a CSV.

Usage: python3 main.py sample-mailboxes.csv
The CSV holds: mailbox, total_mb, items, older_items, older_size_mb,
where older_items / older_size_mb are the items and size older than
the mailbox archive policy. A mailbox is ARCHIVE NOW when 1024 MB or
more, or 5000 items or more, are older than the policy; PLAN when
anything is older than the policy; NONE when nothing is. The
projected size after archiving is total minus the older size.
Mailboxes are listed largest reclaimable size first. Rows with
non-numeric values are reported and skipped.
"""
import argparse
import csv
import sys

ARCHIVE_NOW_MB = 1024
ARCHIVE_NOW_ITEMS = 5000


def load_mailboxes(path):
    boxes = []
    skipped = 0
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                total = int(row["total_mb"])
                items = int(row["items"])
                older_items = int(row["older_items"])
                older_mb = int(row["older_size_mb"])
            except (KeyError, TypeError, ValueError):
                skipped += 1
                continue
            boxes.append({
                "mailbox": row["mailbox"], "total": total, "items": items,
                "older_items": older_items, "older_mb": older_mb,
            })
    return boxes, skipped


def verdict(box):
    if (box["older_mb"] >= ARCHIVE_NOW_MB
            or box["older_items"] >= ARCHIVE_NOW_ITEMS):
        return ("ARCHIVE NOW",
                f"{box['older_mb']} MB in {box['older_items']} items "
                "older than policy")
    if box["older_mb"] > 0 or box["older_items"] > 0:
        return ("PLAN",
                f"{box['older_mb']} MB in {box['older_items']} items "
                "older than policy")
    return ("NONE", "nothing older than the archive policy")


def projected_size(box):
    return box["total"] - box["older_mb"]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", help="mailboxes CSV file")
    args = parser.parse_args(argv)
    boxes, skipped = load_mailboxes(args.path)
    results = [(b, *verdict(b)) for b in boxes]
    results.sort(key=lambda r: (-r[0]["older_mb"], r[0]["mailbox"]))
    print(f"Mailbox archive plan: {len(results)} mailboxes")
    for box, label, detail in results:
        print(f"{box['mailbox']}: {box['total']} MB total, "
              f"{box['older_mb']} MB reclaimable -> "
              f"{projected_size(box)} MB after archive - {label} ({detail})")
    counts = {v: sum(1 for _, label, _ in results if label == v)
              for v in ("ARCHIVE NOW", "PLAN", "NONE")}
    total = sum(b["older_mb"] for b in boxes)
    print(f"{counts['ARCHIVE NOW']} archive now, {counts['PLAN']} plan, "
          f"{counts['NONE']} none. Total reclaimable: {total} MB.")
    if skipped:
        print(f"Skipped {skipped} row(s) with unreadable values.",
              file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
