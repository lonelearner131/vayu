import os
import requests
import time
import feedparser

# 1. The Dynamic URL setup
BASE_URL = os.getenv("VAYU_API_URL", "http://127.0.0.1:8000")
TARGET_ENDPOINT = f"{BASE_URL}/api/v1/analyze-text" 

# 2. Google News RSS Feed
NEWS_URL = "https://news.google.com/rss/search?q=India+highway+(accident+OR+protest+OR+traffic+OR+weather)&hl=en-IN&gl=IN&ceid=IN:en"

def scan_live_internet():
    print(f"🎯 Target locked: {TARGET_ENDPOINT}")
    print("🌍 Scanning live internet for Indian logistics threats...")
    
    feed = feedparser.parse(NEWS_URL)
    
    if not feed.entries:
        print("No news found right now.")
        return

    for entry in feed.entries[:3]:
        headline = entry.title
        print(f"\n📰 Intercepted News: {headline}")
        print("🧠 Sending to VAYU Vertex AI for processing...")
        
        payload = {"text_feed": headline}
        
        try:
            # THIS IS THE CRITICAL FIX: We are forcing it to use TARGET_ENDPOINT
            response = requests.post(TARGET_ENDPOINT, json=payload)
            
            if response.status_code == 200:
                ai_decision = response.json()
                if ai_decision.get("threat_detected"):
                    print(f"🚨 AI DETECTED THREAT: {ai_decision['threat_type']} (Severity: {ai_decision['severity']})")
                    print("⚡ Pushed to Firebase! Check your Flutter Map!")
                else:
                    print("✅ AI determined this is not a logistics threat. Ignoring.")
            else:
                print(f"❌ API Error: Code: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"Connection failed. Error: {e}")
            
        time.sleep(2)

if __name__ == "__main__":
    scan_live_internet()