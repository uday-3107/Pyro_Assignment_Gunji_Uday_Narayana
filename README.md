# Pyro Internship Assignment: SS7 / Telecom Signalling

**Name:** Gunji Uday Narayana
**Roll No:** 23PT1A0533

Answers to the Pyro (Smart Falcon) technical assignment on SS7 / MAP signalling, SQL analysis of OTA delivery data, and Python.

## Contents

| File | What it is |
| --- | --- |
| `Pyro_Assignment_Answers.pdf` | Full answers to Parts A-E: theory, call-flow diagrams, queries with output screenshots, code with output, and the thinking question |
| `ota_analysis.sql` | MySQL 8 queries for Q8-Q11 (create/load table, delivery time per TIMSI, slot distribution, undelivered TIMSIs) |
| `ota_analysis.py` | Python for Q13-Q14 (slot table, bar chart, TBCD encode/decode) |
| `ota_report_sample.csv` | Sample data supplied with the assignment |
| `ota_slots.png` | Bar chart produced by `ota_analysis.py` |

## How to run

**SQL** (tested on MySQL 8.4.11): run `ota_analysis.sql` in a MySQL 8 client. It creates `OTA_REPORT`, loads the sample rows, then runs the queries for Q9-Q11.

**Python** (needs Python 3, pandas, matplotlib):

```
pip install pandas matplotlib
python ota_analysis.py
```

This prints the delivery-time table and slot table, lists undelivered TIMSIs, saves `ota_slots.png`, and runs the TBCD tests (`TBCD tests passed`).

## Results on the sample data

| Slot | TIMSIs | % | Cumulative % |
| --- | --- | --- | --- |
| 0-5 min | 3 | 42.86 | 42.86 |
| 5-10 min | 1 | 14.29 | 57.14 |
| 10-15 min | 1 | 14.29 | 71.43 |
| 15-60 min | 1 | 14.29 | 85.71 |
| over 60 min | 1 | 14.29 | 100.00 |

Undelivered: `001010000000008` (FAILED, MDT is NULL).

## Assumptions and edge cases

- Delivery time = first `CDT` to last `MDT` per TIMSI, using only DELIVERED rows with a non-NULL `MDT`.
- Percentages use the 7 delivered TIMSIs as the base.
- Slots are `[low, high)`, so exactly 5:00 falls in 5-10 min and exactly 60:00 in "over 60 min".
- The failed row has a NULL `MDT`, and several TIMSIs have two messages, so aggregation is per TIMSI, not per row.
- The code also handles bad or empty timestamps (`errors="coerce"`) and a TIMSI with mixed delivered/failed messages.
- In the Q7 flow, how the OTA platform learns about the attach is not specified in the assignment, so the diagram marks it as an assumption.

## Sources and tools

- Google search / reading on SS7, MAP, SIGTRAN and Global Title; MySQL 8 documentation; YouTube videos (links are listed in the PDF).
- Claude (AI assistant) was used for explanations and for first drafts of the SQL, Python and Mermaid code. I ran, tested and rewrote them, and wrote the final answers myself.
- Tools: OneCompiler (MySQL 8.4.11), VS Code, mermaid.live.
