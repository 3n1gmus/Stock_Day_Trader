import yfinance as yf
import pandas_ta as ta
import pandas as pd
from notifier import UnifiedNotifier

# --- USER SETTINGS ---
INVESTMENT_AMOUNT = 50.0  # Set this to your current budget ($25, $50, etc.)
MIN_PRICE = 10.0          # Avoid penny stocks
MAX_PRICE = INVESTMENT_AMOUNT # Ensure at least 1 share fits budget

def get_dynamic_watchlist():
    """Scrapes the 25 most active stocks on the market."""
    try:
        url = "https://finance.yahoo.com/most-active"
        # Yahoo requires a User-Agent header to allow scraping
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers)
        tables = pd.read_html(response.text)
        df = tables[0]
        # Filter by your variable budget and high volume
        filtered = df[(df['Price (Intraday)'] >= MIN_PRICE) & 
                      (df['Price (Intraday)'] <= MAX_PRICE)]
        return filtered['Symbol'].tolist()
    except Exception as e:
        print(f"Scrape failed, using fallback list. Error: {e}")
        return ["PLTR", "SOFI", "F", "AAL", "CCL", "HOOD", "BAC", "PFE"]

def run_bot():
    notifier = UnifiedNotifier()
    watchlist = get_dynamic_watchlist()
    
    for ticker in watchlist:
        df = yf.download(ticker, period="60d", interval="1h", progress=False)
        if len(df) < 200: continue

        # Technical Indicators
        df['EMA_200'] = ta.ema(df['Close'], length=200)
        df['ATR'] = ta.atr(df['High'], df['Low'], df['Close'], length=14)
        macd = ta.macd(df['Close'])
        df['MACD'] = macd['MACD_12_26_9']
        df['MACD_Sig'] = macd['MACDs_12_26_9']

        # Signal Logic
        last = df.iloc[-1]
        prev = df.iloc[-2]
        price = last['Close']

        # Condition: Price > 200 EMA AND MACD Cross Up
        if price > last['EMA_200'] and prev['MACD'] < prev['MACD_Sig'] and last['MACD'] > last['MACD_Sig']:
            qty = int(INVESTMENT_AMOUNT // price)
            if qty < 1: continue

            atr = last['ATR']
            stop_loss = price - (atr * 2)
            target = price + (atr * 3)

            msg = (f"🟢 **BUY SIGNAL: {ticker}**\n"
                   f"💰 Allocation: ${INVESTMENT_AMOUNT} | Buy: {qty} Shares\n"
                   f"📍 Entry: ${price:.2f}\n"
                   f"🛑 Stop Loss: ${stop_loss:.2f}\n"
                   f"🎯 Target: ${target:.2f}\n"
                   f"━━━━━━━━━━━━━━━━━━")
            # notifier.broadcast(msg) # Uncomment to send to all platforms

if __name__ == "__main__":
    import requests
    run_bot()