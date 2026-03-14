from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtCore import QUrl


class BrowserPanel(QWebEngineView):

    def __init__(self):
        super().__init__()

        # default homepage
        self.load(QUrl("https://duckduckgo.com"))

    def open_url(self, url: str):

        if not url.startswith("http"):
            url = "https://" + url

        self.load(QUrl(url))

    def search(self, query: str):

        search_url = f"https://duckduckgo.com/?q={query}"
        self.load(QUrl(search_url))