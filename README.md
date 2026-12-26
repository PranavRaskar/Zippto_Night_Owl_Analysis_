# Zippto Night Owl: are late-night orders making or losing money?

Data Analyst project using Python, SQL and Streamlit.

**Live dashboard:** https://zipto-night-owl-analysis.streamlit.app/

## Business question
Zippto started delivering from 00:00 to 04:00 in four cities (Bengaluru, Mumbai, Gurugram, Hyderabad), and waived the delivery fee for a random half of users. The CFO says night delivery burns cash; the Growth team says it builds a habit. What should Zippto do?

## Key findings
| | Night | Day |
|---|---|---|
| Margin per order | **-Rs 21.52** | +Rs 97.17 |
| Average order value | Rs 475.08 | Rs 575.30 |
| On-time | 80.31% | 66.58% |

- Night lost about **Rs 631,513** in 8 weeks. A night order earns Rs 48.71 before store cost, but each store needs about **47** night orders a night to cover its Rs 2,300 and gets about **33**.
- **Hyderabad (-Rs 52.14)** and **Gurugram (-Rs 50.65)** are weakest; Bengaluru and Mumbai are close to break-even.
- **85.7%** of night customers order again at night, but day-time ordering did not rise and night demand is flat.
- **Free delivery** raised night orders per user by **14.9%**, but brought no new night customers, faded to about zero by week 8, and lowered profit per user by Rs 7.47.

**Recommendation:** do not scale night delivery or free delivery as they are. Pause night in Gurugram and Hyderabad. Test 2 night stores per city in Bengaluru and Mumbai for 4 weeks.

## Project files
| File | Purpose |
|---|---|
| `Zippto_Night_Owl_Analysis.ipynb` | Full analysis: cleaning, EDA, unit economics, experiment, recommendations |
| `report/Zippto_Night_Owl_Report.pdf` | Written report (also as .docx) |
| `report/Zippto_CFO_Memo.pdf` | One-page CFO memo (also as .docx) |
| `analysis_queries.sql`, `run_sql.py` | SQL for the 12 questions and a script to run it |
| `app.py` | Streamlit dashboard |
| `dashboard_orders.csv`, `dashboard_users.csv`, `answer_table.csv`, `audit_table.csv` | Cleaned data saved by the notebook, read by the dashboard |
| `charts/` | Charts used in the report |

## Method
- **Data cleaning:** 13 city spellings mapped to 4; 102,224 UTC timestamps converted to IST; 3,702 duplicate order IDs removed; test and cancelled orders removed; refunds linked to their original orders. 340,249 raw rows became **316,981** delivered orders.
- **Margin:** 22% of (GMV - discount) + delivery fee, minus rider cost, Rs 7 packaging and night store cost (16 stores x 56 nights x Rs 2,300 = Rs 2,060,800).
- **Experiment:** compared per assigned user (42,000 users) with 95% ranges, balance checks and weekly lift.

## Run it yourself
1. Put the dataset in a folder named `data_raw/` (needed only to re-run the notebook).
2. `pip install -r requirements.txt`
3. Run the notebook with **Restart Kernel and Run All**.
4. `python run_sql.py` runs the SQL queries; `streamlit run app.py` starts the dashboard.

**Tools:** Python (pandas, NumPy, Matplotlib, Seaborn), SQLite, Streamlit.
