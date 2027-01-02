import json
import os


class CookiesUtil:
    """
    This is a class as utility for managing and manipulating Cookies, including methods for retrieving, saving, and setting Cookies data.
    """

    def __init__(self, cookies_file):
        """
        Initializes the CookiesUtil with the specified cookies file.
        :param cookies_file: The cookies file to use, str.
        """
        self.cookies_file = cookies_file
        self.cookies = None

    def get_cookies(self, reponse):
        """
        Gets the cookies from the specified response,and save it to cookies_file.
        :param reponse: The response to get cookies from, dict.
        >>> cookies_util = CookiesUtil('cookies.json')
        >>> cookies_util.get_cookies({'cookies': {'key1': 'value1', 'key2': 'value2'}})
        >>> cookies_util.cookies
        {'key1': 'value1', 'key2': 'value2'}

        """
        cookies = {}
        if reponse is None:
            cookies = {}
        elif isinstance(reponse, dict):
            cookies = reponse.get('cookies', {})
            if cookies is None:
                cookies = {}
        else:
            jar = getattr(reponse, 'cookies', None)
            if isinstance(jar, dict):
                cookies = jar
            elif jar is not None and hasattr(jar, 'items'):
                cookies = {k: v for k, v in jar.items()}
            elif jar is not None and hasattr(jar, 'get_dict'):
                cookies = jar.get_dict()
        self.cookies = dict(cookies) if isinstance(cookies, dict) else cookies
        self._save_cookies()
        return None

    def load_cookies(self):
        """
        Loads the cookies from the cookies_file to the cookies data.
        :return: The cookies data, dict.
        >>> cookies_util = CookiesUtil('cookies.json')
        >>> cookies_util.load_cookies()
        {'key1': 'value1', 'key2': 'value2'}

        """
        try:
            with open(self.cookies_file, 'r') as f:
                data = json.load(f)
            if data is None:
                data = {}
            self.cookies = data
            return data
        except (OSError, ValueError):
            self.cookies = {}
            return {}

    def _save_cookies(self):
        """
        Saves the cookies to the cookies_file, and returns True if successful, False otherwise.
        :return: True if successful, False otherwise.
        >>> cookies_util = CookiesUtil('cookies.json')
        >>> cookies_util.cookies = {'key1': 'value1', 'key2': 'value2'}
        >>> cookies_util._save_cookies()
        True

        """
        try:
            directory = os.path.dirname(os.path.abspath(self.cookies_file))
            if directory and not os.path.isdir(directory):
                os.makedirs(directory, exist_ok=True)
            with open(self.cookies_file, 'w') as f:
                json.dump(self.cookies if self.cookies is not None else {}, f)
            return True
        except (OSError, TypeError, ValueError):
            return False
