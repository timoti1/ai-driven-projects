import urllib.parse


class URLHandler:
    def __init__(self, url):
        self.url = url

    def get_scheme(self):
        return self.url.split(':', 1)[0] if ':' in self.url else None

    def get_host(self):
        remainder = self.url.split('://', 1)[1] if '://' in self.url else self.url
        return remainder.split('/', 1)[0].split('?', 1)[0].split('#', 1)[0]

    def get_path(self):
        if '://' not in self.url:
            return None
        remainder = self.url.split('://', 1)[1]
        if '/' not in remainder:
            return ''
        return '/' + remainder.split('/', 1)[1]

    def get_query_params(self):
        query = self.url.split('?', 1)[1].split('#', 1)[0] if '?' in self.url else ''
        parsed = urllib.parse.parse_qs(query)
        return {key: values[0] if len(values) == 1 else values for key, values in parsed.items()}

    def get_fragment(self):
        return self.url.split('#', 1)[1] if '#' in self.url else None
