import requests
import json

class NewsAPI:
    KEY = "api_live_fej07McCAWfOoXV4npTvCSoQUc6sW0TPsiV8D26xanmBiFTnyaxSqFI3xwXF"
    url = "https://api.apitube.io/v1/news/everything"

    def __init__(self):
        """Stores the APITube News API URL and API key."""
        self.api_url = self.url
        self.api_key = self.KEY

    def __str__(self):
        """Returns a short description of this NewsAPI object."""
        return f"NewsAPI using {self.api_url}"

    def get(self, filters):
        """Searches APITube with the given filters (English news from the last 3 days) and returns the list of articles, or an empty list if the request fails."""
        filters["published_at.start"] = "NOW-5DAYS"
        filters["language.code"] = "en"
        filters["per_page"] = 10

        headers = {"X-API-Key": self.api_key}
        response = requests.get(self.api_url, headers=headers, params=filters)

        if response.status_code !=200:
            return []

        data = response.json()
        return data["results"]

    def get_company_news(self, name):
        """Returns news articles about the given company. If the API doesn't recognize the company name, searches for it in headlines instead."""
        articles = self.get({"organization.name" : name})
        if len(articles) == 0:
            articles = self.get({"title" : name})
        return articles

    def get_sector_news(self, sector):
        """Returns news articles with the sector name in the headline."""
        return self.get({"title" : sector})

    def get_synonym_news(self, synonyms):
        """Returns news articles with any of the given synonyms in the headline."""
        articles = []
        for word in synonyms:
            results = self.get({"title" : word})
            for article in results:
                articles.append(article)
        return articles

    def get_score(self, articles):
        """Returns the average sentiment score of the articles, from -1 (negative) to +1 (positive), or 0 if there are no articles."""
        if len(articles) == 0:
            return 0

        total = 0
        count = 0
        for article in articles:
            score = article["sentiment"]["overall"]["score"]
            if score is not None:
                total = total + score
                count = count + 1

        if count == 0:
            return 0
        return total / count
