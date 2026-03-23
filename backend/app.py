from flask import Flask, jsonify, request
import yfinance as yf
import pandas as pd
from newsapi import NewsApiClient
from textblob import TextBlob
from ta.momentum import RSIIndicator
from flask_cors import CORS

newsapi = NewsApiClient(api_key="d9a79dd7cfc44757beb812b505b16856")
app = Flask(__name__)
CORS(app)

watchlist = []

@app.route('/')
def home():
    return "Stock AI Backend Running 🚀"

# 📊 Get stock data
@app.route('/stock/<ticker>', methods=['GET'])
def get_stock(ticker):
    stock = yf.Ticker(ticker)
    data = stock.history(period="5d")

    if data.empty:
        return jsonify({"error": "Invalid ticker"}), 400

    latest_price = data['Close'].iloc[-1]
    prev_price = data['Close'].iloc[-2]

    change = latest_price - prev_price
    percent_change = (change / prev_price) * 100

    return jsonify({
        "ticker": ticker.upper(),
        "price": round(latest_price, 2),
        "change": round(change, 2),
        "percent_change": round(percent_change, 2)
    })

# ⭐ Add to watchlist
@app.route('/watchlist', methods=['POST'])
def add_watchlist():
    ticker = request.json.get("ticker")

    if ticker not in watchlist:
        watchlist.append(ticker)

    return jsonify({"watchlist": watchlist})

# 📋 Get watchlist
@app.route('/watchlist', methods=['GET'])
def get_watchlist():
    return jsonify({"watchlist": watchlist})

# 📈 Simple trend
@app.route('/trend/<ticker>', methods=['GET'])
def trend(ticker):
    stock = yf.Ticker(ticker)
    data = stock.history(period="1mo")

    if data.empty:
        return jsonify({"error": "Invalid ticker"}), 400

    avg_price = data['Close'].mean()
    latest_price = data['Close'].iloc[-1]

    trend = "UP" if latest_price > avg_price else "DOWN"

    return jsonify({
        "ticker": ticker.upper(),
        "trend": trend,
        "avg_price": round(avg_price, 2),
        "current_price": round(latest_price, 2)
    })

@app.route('/news/<ticker>', methods=['GET'])
def get_news(ticker):
    try:
        articles = newsapi.get_everything(q=ticker, language='en', sort_by='publishedAt', page_size=5)
        
        results = []
        sentiments = []

        for article in articles['articles']:
            title = article['title']
            description = article['description'] or ""

            text = title + " " + description

            analysis = TextBlob(text)
            polarity = analysis.sentiment.polarity

            sentiments.append(polarity)

            if polarity > 0:
                sentiment = "Positive"
            elif polarity < 0:
                sentiment = "Negative"
            else:
                sentiment = "Neutral"

            results.append({
                "title": title,
                "sentiment": sentiment,
                "score": round(polarity, 2)
            })

        # overall sentiment
        avg_sentiment = sum(sentiments) / len(sentiments) if sentiments else 0

        overall = "Positive" if avg_sentiment > 0 else "Negative" if avg_sentiment < 0 else "Neutral"

        return jsonify({
            "ticker": ticker.upper(),
            "overall_sentiment": overall,
            "sentiment_score": round(avg_sentiment, 2),
            "articles": results
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/predict/<ticker>', methods=['GET'])
def predict(ticker):
    try:
        # 📈 Trend
        stock = yf.Ticker(ticker)
        data = stock.history(period="1mo")
        rsi_indicator = RSIIndicator(close=data['Close'], window=14)
        rsi = rsi_indicator.rsi().iloc[-1]
        
        if rsi > 70:
            rsi_score = -1
        elif rsi < 30:
            rsi_score = 1
        else:
            rsi_score = 0

        if data.empty:
            return jsonify({"error": "Invalid ticker"}), 400

        avg_price = data['Close'].mean()
        latest_price = data['Close'].iloc[-1]

        trend_score = 1 if latest_price > avg_price else -1

        # 📰 Sentiment
        articles = newsapi.get_everything(q=ticker, language='en', page_size=5)

        sentiments = []
        for article in articles['articles']:
            text = (article['title'] or "") + " " + (article['description'] or "")
            polarity = TextBlob(text).sentiment.polarity
            sentiments.append(polarity)

        sentiment_score = sum(sentiments) / len(sentiments) if sentiments else 0

        # 🎯 Final Score
        final_score = (trend_score * 0.5 + sentiment_score * 0.3 + rsi_score * 0.2)
        
        if final_score > 0.2:
            decision = "BUY"
        elif final_score < -0.2:
            decision = "SELL"
        else:
            decision = "HOLD 😐"

        reasons = []

        # Trend explanation
        if trend_score == 1:
            reasons.append("Price is above monthly average (bullish trend)")
        else:
            reasons.append("Price is below monthly average (bearish trend)")

        # Sentiment explanation
        
        if rsi > 70:
            reasons.append("Stock is overbought (RSI > 70)")
        elif rsi < 30:
            reasons.append("Stock is oversold (RSI < 30)")
        else:
            reasons.append("RSI is neutral")
        
        if sentiment_score > 0:
            reasons.append("Recent news sentiment is positive")
        elif sentiment_score < 0:
            reasons.append("Recent news sentiment is negative")
        else:
                reasons.append("News sentiment is neutral")

        return jsonify({
            "ticker": ticker.upper(),
            "trend_score": trend_score,
            "sentiment_score": round(sentiment_score, 2),
            "final_score": round(final_score, 2),
            "decision": decision,
            "explanation": reasons,
            "rsi": round(rsi, 2)
        })

        

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    
@app.route('/history/<ticker>', methods=['GET'])
def history(ticker):
    stock = yf.Ticker(ticker)
    data = stock.history(period="1mo")

    if data.empty:
        return jsonify({"error": "Invalid ticker"}), 400

    result = []

    for date, row in data.iterrows():
        result.append({
            "date": str(date.date()),
            "price": round(row['Close'], 2)
        })

    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True)