import requests

# Your NewsAPI Key
NEWS_API_KEY = "ceb5860e1ed94c44b653fe21bd755bb0" 

def get_latest_news():
    """Fetches the top 3 news headlines for India."""
    url = f"https://newsapi.org/v2/top-headlines?country=in&apiKey={NEWS_API_KEY}"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            articles = response.json().get('articles', [])[:3]
            if not articles:
                return "I couldn't find any news articles right now."
            
            headlines = [article['title'] for article in articles]
            return "Here is the latest news: " + ". ".join(headlines)
        else:
            return "I couldn't fetch the news right now. The server returned an error."
    except Exception as e:
        return "An error occurred while trying to connect to the news server."