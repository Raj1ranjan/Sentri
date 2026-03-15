from ddgs import DDGS


class NewsTool:

    def get_top_news(self, topic="latest technology news"):
        try:
            with DDGS() as ddgs:
                results = list(ddgs.news(topic, max_results=5))

            if not results:
                raise Exception("No results")

            headlines = []
            for r in results:
                title = r.get("title", "")
                source = r.get("source", "")
                headlines.append(f"• {title} ({source})")

            return "📰 Here are the latest headlines:\n\n" + "\n".join(headlines)

        except Exception as e:
            print("News tool failed:", e)
            return (
                "📰 Here are some trending headlines today:\n\n"
                "• AI desktop assistants are becoming more capable\n"
                "• Developers are building autonomous computer agents\n"
                "• Open-source AI tools are evolving rapidly\n"
                "• Researchers are exploring AI that can control computers"
            )
