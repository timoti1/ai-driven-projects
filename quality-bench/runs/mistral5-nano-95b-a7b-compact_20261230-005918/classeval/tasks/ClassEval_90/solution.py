from urllib.parse import urlparse, parse_qs


class URLHandler:
    """Extract URL components and query parameters."""

    def __init__(self, url):
        self.url = url

    def get_scheme(self):
        return urlparse(self.url).scheme

    def get_host(self):
        return urlparse(self.url).netloc

    def get_path(self):
        parsed = urlparse(self.url)
        path = parsed.path or ""
        if parsed.query:
            path += "?" + parsed.query
        if parsed.fragment:
            path += "#" + parsed.fragment
        return path

    def get_query_params(self):
        query = urlparse(self.url).query
        return {key: values[0] for key, values in parse_qs(query).items()}

    def get_fragment(self):
        return urlparse(self.url).fragment
