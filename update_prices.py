import sqlite3
import yfinance as yf
from datetime import datetime

def update_db():
    # --- Settings ---
    DB_NAME = "diesel_prices.db"
    EXCISE = 0.526
    MARGIN = 0.22
    AUD_USD = 0.69  # You can also fetch this live via yfinance 'AUDUSD=X'
    
    # 1. Fetch Market Data
    ticker = yf.Ticker("HO=F")
    hist = ticker.history(period="1d")
    if hist.empty: return
    
    usd_gal = hist['Close'].iloc[-1]
    fob_aud_l = (usd_gal / AUD_USD) / 3.785
    est_pump = (fob_aud_l + EXCISE + MARGIN) * 1.1
    date_str = datetime.now().strftime('%Y-%m-%d')

    # 2. Connect to SQLite
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Create table if it doesn't exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS prices (
            date TEXT PRIMARY KEY,
            fob_price REAL,
            pump_price REAL
        )
    ''')

    # Insert or Replace data for today
    cursor.execute('''
        INSERT OR REPLACE INTO prices (date, fob_price, pump_price)
        VALUES (?, ?, ?)
    ''', (date_str, round(fob_aud_l, 3), round(est_pump, 2)))

    conn.commit()
    conn.close()
    print(f"Updated {date_str}: ${est_pump}/L")

if __name__ == "__main__":
    update_db()
