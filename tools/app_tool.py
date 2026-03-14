import subprocess


class AppTool:

    def __init__(self):

        # Known applications
        self.apps = {
            "firefox": "firefox",
            "chrome": "google-chrome",
            "browser": "firefox",
            "vscode": "code",
            "code": "code",
            "terminal": "konsole",
            "files": "nautilus",
            "file manager": "nautilus",
            "calculator": "gnome-calculator"
        }

    def execute(self, user_input: str):

        text = user_input.lower()

        for app_name, command in self.apps.items():

            if app_name in text:

                try:
                    subprocess.Popen([command])
                    return f"🖥 Opening {app_name}, sir."

                except Exception:
                    return f"⚠️ I couldn't open {app_name}."

        return "⚠️ I couldn't identify which application to open."