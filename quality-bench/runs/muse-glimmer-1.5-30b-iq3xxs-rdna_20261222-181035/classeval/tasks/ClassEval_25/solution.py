
import json
class CookiesUtil:
    def __init__(self, cookies_file): self.cookies_file=cookies_file; self.cookies=None
    def get_cookies(self, reponse):
        if isinstance(reponse, dict):
            self.cookies=reponse.get('cookies', reponse)
        else: self.cookies={}
        try: self._save_cookies()
        except Exception: pass
        return self.cookies
    def load_cookies(self):
        try:
            with open(self.cookies_file) as f: self.cookies=json.load(f)
        except Exception: self.cookies={}
        return self.cookies
    def _save_cookies(self):
        try:
            with open(self.cookies_file,'w') as f: json.dump(self.cookies,f)
            return True
        except Exception: return False
