import subprocess

def open_app(app_name):
    apps = {
        "browser": ["brave-browser"],
        "brave": ["brave-browser"],
        "firefox": ["firefox"],
        "vscode": ["code"],
        "terminal": ["konsole"],
        "files": ["dolphin"]
    }

    if app_name in apps:
        subprocess.Popen(apps[app_name])
        return f"Opening {app_name}."

    return "I don't know that app yet."
