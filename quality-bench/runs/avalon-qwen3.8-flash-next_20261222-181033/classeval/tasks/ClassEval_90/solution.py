class URLHandler:
    """
    The class supports to handle URLs, including extracting the scheme, host, path, query parameters, and fragment.
    """

    def __init__(self, url):
        """
        Initialize URLHandler's URL
        """
        self.url = url

    def _split(self):
        """Split the url into (rest, scheme, host)."""
        url = str(self.url)
        if '://' in url:
            scheme, rest = url.split('://', 1)
        else:
            scheme, rest = '', url

        for index, character in enumerate(rest):
            if character in '/?#':
                return rest[index:], scheme, rest[:index]
        return '', scheme, rest

    def get_scheme(self):
        """
        get the scheme of the URL
        :return: string, If successful, return the scheme of the URL
        >>> urlhandler = URLHandler("https://www.baidu.com/s?wd=aaa&rsv_spt=1#page")
        >>> urlhandler.get_scheme()
        'https'
        """
        _, scheme, _ = self._split()
        return scheme

    def get_host(self):
        """
        Get the second part of the URL, which is the host domain name
        :return: string, If successful, return the host domain name of the URL
        >>> urlhandler = URLHandler("https://www.baidu.com/s?wd=aaa&rsv_spt=1#page")
        >>> urlhandler.get_host()
        'www.baidu.com'
        """
        _, _, host = self._split()
        return host

    def get_path(self):
        """
        Get the third part of the URL, which is the address of the resource
        :return: string, If successful, return the address of the resource of the URL
        >>> urlhandler = URLHandler("https://www.baidu.com/s?wd=aaa&rsv_spt=1#page")
        >>> urlhandler.get_path()
        '/s?wd=aaa&rsv_spt=1#page'
        """
        path, _, _ = self._split()
        return path

    def get_query_params(self):
        """
        Get the request parameters for the URL
        :return: dict, If successful, return the request parameters of the URL
        >>> urlhandler = URLHandler("https://www.baidu.com/s?wd=aaa&rsv_spt=1#page")
        >>> urlhandler.get_query_params()
        {'wd': 'aaa', 'rsv_spt': '1'}
        """
        path, _, _ = self._split()
        if '?' not in path:
            return {}
        query = path.split('?', 1)[1]
        query = query.split('#', 1)[0]
        params = {}
        if not query:
            return params
        for pair in query.split('&'):
            if not pair:
                continue
            if '=' in pair:
                key, value = pair.split('=', 1)
            else:
                key, value = pair, ''
            params[key] = value
        return params

    def get_fragment(self):
        """
        Get the fragment after '#' in the URL
        :return: string, If successful, return the fragment after '#' of the URL
        >>> urlhandler = URLHandler("https://www.baidu.com/s?wd=aaa&rsv_spt=1#page")
        >>> urlhandler.get_fragment()
        'page'
        """
        url = str(self.url)
        if '#' not in url:
            return ''
        return url.split('#', 1)[1]
