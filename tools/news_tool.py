import feedparser


class NewsTool:

    def get_top_news(self, topic=None):
        """
        Fetch top news from Google News RSS
        """

        if topic:
            url = f"https://news.google.com/rss/search?q={topic}&hl=en-IN&gl=IN&ceid=IN:en"
        else:
            url = "https://news.google.com/rss?hl=en-IN&gl=IN&ceid=IN:en"

        feed = feedparser.parse(url)

        headlines = []

        for entry in feed.entries[:5]:
            headlines.append({
                "title": entry.title,
                "link": entry.link
            })

        return headlines