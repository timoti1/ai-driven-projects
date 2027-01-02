import json
import os


class CookiesUtil:
    """Load, save, and update cookies stored as JSON."""

    def __init__(self, cookies_file):
        self.cookies_file = cookies_file
        self.cookies = None

    def get_cookies(self, reponse):
        cookies = reponse.get("cookies", {}) if isinstance(reponse, dict) else {}
        self.cookies = cookies
        return self._save_cookies()

    def load_cookies(self):
        try:
            with open(self.cookies_file, "r", encoding="utf-8") as file:
                self.cookies = json.load(file)
            return self.cookies
        except (OSError, ValueError, TypeError):
            return None

    def _save_cookies(self):
        if self.cookies is None:
            return False
        try:
            with open(self.cookies_file, "w", encoding="utf-8") as file:
                json.dump(self.cookies, file)
            return True
        except (OSError, TypeError, ValueError):
            return False
