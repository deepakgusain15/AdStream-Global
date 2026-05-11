import requests
import re
import time

def fetch_trending_ads():
    print(" DRAGON CRAWLER: Fetching Latest Ads from Cloud...")
    search_url = "https://www.youtube.com/results?search_query=official+brand+ads+commercial+2026"
    
    try:
        response = requests.get(search_url)
        video_ids = re.findall(r"watch\?v=(\S{11})", response.text)
        
        unique_ads = list(set(video_ids))
        
        print(f" Success: {len(unique_ads)} New Ads Synced to Dragon Node.")
        return unique_ads
    except Exception as e:
        print(f" Crawler Error: {e}")
        return []

if __name__ == "__main__":
    ads = fetch_trending_ads()
    print("Top 5 Ad IDs:", ads[:5])