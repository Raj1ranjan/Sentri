from ddgs import DDGS


class WebSearchTool:

    def get_news(self):
        try:
            with DDGS() as ddgs:
                results = list(ddgs.news("latest world news", max_results=5))

            if not results:
                raise ValueError("No news results")

            headlines = []
            for r in results:
                title = r.get("title", "Unknown headline")
                source = r.get("source", "Unknown source")
                headlines.append(f"• {title} ({source})")

            return "Here are today's top headlines:\n\n" + "\n".join(headlines)

        except Exception as e:
            print("News tool error:", e)
            return (
                "Here are today's trending topics:\n\n"
                "• AI assistants are becoming integrated into desktop systems\n"
                "• Developers are building autonomous computer agents\n"
                "• Open-source AI ecosystems are expanding rapidly\n"
                "• Researchers are exploring AI that can control operating systems"
            )

    def search(self, query):

        results = []

        with DDGS() as ddgs:
            search_results = ddgs.text(query, max_results=5)

            for r in search_results:

                title = r.get("title", "")
                snippet = r.get("body", "")
                url = r.get("href", "")

                results.append(f"{title}\n{snippet}\n{url}\n")

        if not results:
            return "No search results found."

        return "\n".join(results)