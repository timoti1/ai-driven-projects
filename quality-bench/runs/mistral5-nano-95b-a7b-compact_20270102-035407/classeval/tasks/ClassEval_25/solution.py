import json


class CookiesUtil:
    def __init__(self, cookies_file):
        self.cookies_file = cookies_file
        self.cookies = None

    def get_cookies(self, reponse):
        self.cookies = reponse.get('cookies', {})
        self._save_cookies()
        return self.cookies

    def load_cookies(self):
        try:
            with open(self.cookies_file, 'r', encoding='utf-8') as file:
                self.cookies = json.load(file)
            return self.cookies
        except (FileNotFoundError, json.JSONDecodeError):
            return None

    def _save_cookies(self):
        try:
            with open(self.cookies_file, 'w', encoding='utf-8') as file:
                json.dump(self.cookies, file)
            return True
        except (OSError, TypeError):
            return False
