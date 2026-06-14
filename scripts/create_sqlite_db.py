import sqlite3
from pathlib import Path

DB_PATH = Path("data/financial.db")
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.executescript("""
CREATE TABLE IF NOT EXISTS companies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticker TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    sector TEXT,
    hq_country TEXT
);

CREATE TABLE IF NOT EXISTS quarterly_revenue (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER REFERENCES companies(id),
    fiscal_year INTEGER NOT NULL,
    fiscal_quarter TEXT NOT NULL,
    total_revenue_bn REAL,
    yoy_growth_pct REAL,
    net_income_bn REAL,
    operating_income_bn REAL,
    gross_margin_pct REAL
);

CREATE TABLE IF NOT EXISTS revenue_segments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER REFERENCES companies(id),
    fiscal_year INTEGER NOT NULL,
    fiscal_quarter TEXT NOT NULL,
    segment_name TEXT NOT NULL,
    segment_type TEXT,
    revenue_bn REAL,
    yoy_growth_pct REAL
);

CREATE TABLE IF NOT EXISTS annual_summary (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER REFERENCES companies(id),
    fiscal_year INTEGER NOT NULL,
    total_revenue_bn REAL,
    net_income_bn REAL,
    rd_expense_bn REAL,
    capex_bn REAL,
    employees_thousands REAL,
    market_cap_bn REAL
);
""")

companies = [
    ("AAPL",  "Apple Inc.",            "Technology",     "USA"),
    ("MSFT",  "Microsoft Corporation", "Technology",     "USA"),
    ("AMZN",  "Amazon.com Inc.",       "Technology",     "USA"),
    ("NVDA",  "NVIDIA Corporation",    "Semiconductors", "USA"),
    ("TSLA",  "Tesla Inc.",            "Automotive",     "USA"),
    ("META",  "Meta Platforms Inc.",   "Technology",     "USA"),
    ("GOOGL", "Alphabet Inc.",         "Technology",     "USA"),
    ("JPM",   "JPMorgan Chase",        "Finance",        "USA"),
]
cur.executemany(
    "INSERT OR IGNORE INTO companies (ticker, name, sector, hq_country) VALUES (?,?,?,?)",
    companies
)

def cid(ticker):
    return cur.execute("SELECT id FROM companies WHERE ticker=?", (ticker,)).fetchone()[0]

quarterly = [
    (cid("AAPL"), 2023, "Q1", 117.15, -5.5,  29.96, 36.02, 42.96),
    (cid("AAPL"), 2023, "Q2", 94.84,  -3.0,  24.16, 28.32, 44.13),
    (cid("AAPL"), 2023, "Q3", 81.80,  -1.4,  19.88, 23.75, 44.50),
    (cid("AAPL"), 2023, "Q4", 89.50,   2.1,  22.96, 27.80, 45.20),
    (cid("MSFT"), 2023, "Q3", 52.86,   7.1,  18.30, 22.35, 68.70),
    (cid("MSFT"), 2023, "Q4", 56.19,   8.3,  20.08, 24.25, 69.40),
    (cid("AMZN"), 2023, "Q1", 127.36,  9.4,   3.17,  4.77, 47.80),
    (cid("AMZN"), 2023, "Q2", 134.38, 10.9,   6.75,  7.68, 49.50),
    (cid("NVDA"), 2024, "Q1", 7.19,  122.4,   2.04,  2.14, 64.60),
    (cid("TSLA"), 2023, "Q3", 23.35,   8.8,   1.85,  1.76, 17.90),
    (cid("META"), 2023, "Q2", 31.99,  11.0,   7.79,  9.39, 79.80),
    (cid("GOOGL"),2023, "Q3", 76.69,  11.0,  19.69, 21.34, 55.20),
    (cid("JPM"),  2023, "Q3", 42.67,  21.0,  13.15, 16.20, 0.00),
]
cur.executemany(
    "INSERT OR IGNORE INTO quarterly_revenue (company_id,fiscal_year,fiscal_quarter,total_revenue_bn,yoy_growth_pct,net_income_bn,operating_income_bn,gross_margin_pct) VALUES (?,?,?,?,?,?,?,?)",
    quarterly
)

segments = [
    (cid("AAPL"), 2023, "Q3", "iPhone",                    "hardware", 39.67, -2.4),
    (cid("AAPL"), 2023, "Q3", "Mac",                       "hardware",  6.84, -7.3),
    (cid("AAPL"), 2023, "Q3", "iPad",                      "hardware",  5.79, 19.9),
    (cid("AAPL"), 2023, "Q3", "Wearables Home Accessories", "hardware",  8.28, -2.5),
    (cid("AAPL"), 2023, "Q3", "Services",                  "services", 21.21,  8.2),
    (cid("AAPL"), 2023, "Q4", "iPhone",                    "hardware", 43.81,  2.8),
    (cid("AAPL"), 2023, "Q4", "Mac",                       "hardware",  7.61, 34.0),
    (cid("AAPL"), 2023, "Q4", "iPad",                      "hardware",  6.44,-10.0),
    (cid("AAPL"), 2023, "Q4", "Wearables Home Accessories", "hardware",  8.28, -3.4),
    (cid("AAPL"), 2023, "Q4", "Services",                  "services", 22.31, 16.3),
    (cid("MSFT"), 2023, "Q4", "Intelligent Cloud",         "cloud",    24.09, 19.0),
    (cid("MSFT"), 2023, "Q4", "Productivity Business",     "software", 18.29, 10.4),
    (cid("MSFT"), 2023, "Q4", "More Personal Computing",   "hardware", 13.91, -4.4),
    (cid("AMZN"), 2023, "Q2", "AWS",                       "cloud",    22.08, 12.2),
    (cid("AMZN"), 2023, "Q2", "North America",             "ecommerce",82.55, 11.3),
    (cid("AMZN"), 2023, "Q2", "Advertising",               "ads",      10.68, 22.1),
    (cid("NVDA"), 2024, "Q1", "Data Center",               "hardware",  4.28, 55.0),
    (cid("NVDA"), 2024, "Q1", "Gaming",                    "hardware",  2.24, 11.0),
    (cid("TSLA"), 2023, "Q3", "Automotive Revenue",        "hardware", 19.63,  5.0),
    (cid("TSLA"), 2023, "Q3", "Energy Storage",            "hardware",  1.56, 40.0),
    (cid("META"), 2023, "Q2", "Family of Apps",            "ads",      31.74, 12.3),
    (cid("META"), 2023, "Q2", "Reality Labs",              "hardware",  0.28,-39.4),
    (cid("GOOGL"),2023, "Q3", "Google Search",             "ads",      44.03, 11.0),
    (cid("GOOGL"),2023, "Q3", "Google Cloud",              "cloud",     8.41, 22.5),
    (cid("GOOGL"),2023, "Q3", "YouTube Ads",               "ads",       7.95, 12.5),
]
cur.executemany(
    "INSERT OR IGNORE INTO revenue_segments (company_id,fiscal_year,fiscal_quarter,segment_name,segment_type,revenue_bn,yoy_growth_pct) VALUES (?,?,?,?,?,?,?)",
    segments
)

annual = [
    (cid("AAPL"),  2023, 383.29, 97.00, 29.92, 10.96, 161.0, 2990.0),
    (cid("MSFT"),  2023, 211.92, 72.36, 27.20, 28.11, 221.0, 2500.0),
    (cid("AMZN"),  2023, 574.79, 30.43, 85.62, 52.73,1525.0, 1560.0),
    (cid("TSLA"),  2023,  96.77,  9.96,  3.97,  8.90, 140.5,  790.0),
    (cid("META"),  2023, 134.90, 39.10, 35.34, 28.10,  67.3, 1310.0),
    (cid("GOOGL"), 2023, 307.39, 73.80, 45.43, 32.25, 182.5, 1750.0),
    (cid("JPM"),   2023, 177.56, 49.55,  0.00, 14.57, 309.9,  490.0),
]
cur.executemany(
    "INSERT OR IGNORE INTO annual_summary (company_id,fiscal_year,total_revenue_bn,net_income_bn,rd_expense_bn,capex_bn,employees_thousands,market_cap_bn) VALUES (?,?,?,?,?,?,?,?)",
    annual
)

conn.commit()
conn.close()
print("Database created at data/financial.db")
print("Tables: companies, quarterly_revenue, revenue_segments, annual_summary")