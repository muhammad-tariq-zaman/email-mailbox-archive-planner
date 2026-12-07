# email-mailbox-archive-planner

Plan mailbox archiving from a CSV: mailboxes with 1024 MB or 5000 items older than the archive policy are ARCHIVE NOW, anything older is PLAN, the rest NONE, with the projected size after archiving.

Sample input is included (sample-mailboxes.csv).

## How to run

```sh
python3 main.py sample-mailboxes.csv
```

## Example output

```
Mailbox archive plan: 6 mailboxes
support@company.local: 51200 MB total, 2048 MB reclaimable -> 49152 MB after archive - ARCHIVE NOW (2048 MB in 6400 items older than policy)
hr@company.local: 51200 MB total, 1536 MB reclaimable -> 49664 MB after archive - ARCHIVE NOW (1536 MB in 5200 items older than policy)
sales@company.local: 25600 MB total, 640 MB reclaimable -> 24960 MB after archive - PLAN (640 MB in 1200 items older than policy)
finance@company.local: 20480 MB total, 128 MB reclaimable -> 20352 MB after archive - PLAN (128 MB in 300 items older than policy)
admin@company.local: 10240 MB total, 12 MB reclaimable -> 10228 MB after archive - PLAN (12 MB in 50 items older than policy)
info@company.local: 10240 MB total, 0 MB reclaimable -> 10240 MB after archive - NONE (nothing older than the archive policy)
2 archive now, 3 plan, 1 none. Total reclaimable: 4364 MB.
```

Standard library only. Run the tests with `python3 -m unittest discover`.
