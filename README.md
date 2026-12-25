# Zippto Night Owl: should a grocery app deliver at night?

SQL analysis for India AI Open, Round 2 (Data Analyst). Zippto is a 10-minute grocery app that launched midnight-to-4 AM delivery and waived the fee for a random half of users.

## Findings
- Night orders lose ₹21.52 each, while day orders earn ₹97.17.
- Free delivery lifts night orders by 14.85%, but lowers contribution per user.
- Recommendation: end the waiver, keep Bengaluru nights, watch Mumbai, and scale down Gurugram and Hyderabad.

## What I handled
Duplicate rows (3,702), mixed UTC and IST timestamps, different city spellings, test orders, refunds stored as negative rows, and store-nights with no orders.

## Files
| File | What it has |
|---|---|
| `zippto_mysql.sql` | Cleaning and all 12 queries (MySQL 8) |
| `answer_table.md` | Each answer with its query |
| `decision_memo.md` | Recommendation with reasoning |

## How to run
The dataset is not included. Put the files in `C:/zippto/` (or edit the paths), enable `local_infile`, and run the script.
