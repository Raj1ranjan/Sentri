from duckduckgo_search import DDGS


class WebSearchTool:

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