import os


class FileAgent:

    def __init__(self):

        self.search_paths = [
            os.path.expanduser("~/Documents"),
            os.path.expanduser("~/Downloads"),
            os.path.expanduser("~/Desktop")
        ]

    def search_file(self, filename):

        results = []

        for base in self.search_paths:

            if not os.path.exists(base):
                continue

            for root, dirs, files in os.walk(base):

                for file in files:

                    if filename.lower() in file.lower():

                        results.append(os.path.join(root, file))

        return results