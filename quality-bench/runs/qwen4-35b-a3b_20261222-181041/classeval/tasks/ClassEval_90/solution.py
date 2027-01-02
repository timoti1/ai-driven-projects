class URLHandler:
    """
    The class supports to handle URLs, including extracting the scheme, host, path, query parameters, and fragment.
    """

    def __init__(self, url):
        """
        Initialize URLHandler's URL.
        """
        self.url = url

    def get_scheme(self):
        """
        Get the scheme of the URL.
        """
        if '://' in self.url:
            return self.url.split('://', 1)[0]
        return ''

    def get_host(self):
        """
        Get the host domain name of the URL.
        """
        rest = self.url.split('://', 1)[1] if '://' in self.url else self.url
        return rest.split('/', 1)[0]

    def get_path(self):
        """
        Get the address of the resource (everything after the host).
        """
        rest = self.url.split('://', 1)[1] if '://' in self.url else self.url
        host = rest.split('/', 1)[0]
        return rest[len(host):]

    def get_query_params(self):
        """
        Get the request parameters of the URL as a dict.
        """
        path = self.get_path()
        if '?' not in path:
            return {}
        query = path.split('?', 1)[1]
        query = query.split('#', 1)[0]
        params = {}
        for pair in query.split('&'):
            if not pair:
                continue
            if '=' in pair:
                key, value = pair.split('=', 1)
                params[key] = value
            else:
                params[pair] = ''
        return params

    def get_fragment(self):
        """
        Get the fragment after '#' in the URL.
        """
        if '#' in self.url:
            return self.url.split('#', 1)[1]
        return ''