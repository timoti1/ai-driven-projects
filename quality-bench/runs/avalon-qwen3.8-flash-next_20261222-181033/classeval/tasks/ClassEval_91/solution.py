import urllib.parse


class UrlPath:
    """
    The class is a utility for encapsulating and manipulating the path component of a URL, including adding nodes, parsing path strings, and building path strings with optional encoding.
    """

    def __init__(self):
        """
        Initializes the UrlPath object with an empty list of segments and a flag indicating the presence of an end tag.
        """
        self.segments = []
        self.with_end_tag = False

    def add(self, segment):
        """
        Adds a segment to the list of segments in the UrlPath.
        :param segment: str, the segment to add.
        >>> url_path = UrlPath()
        >>> url_path.add('foo')
        >>> url_path.add('bar')
        >>> url_path.segments
        ['foo', 'bar']
        """
        self.segments.append(segment)
        return None

    def parse(self, path, charset='utf-8'):
        """
        Parses a given path string and populates the list of segments in the UrlPath.
        :param path: str, the path string to parse.
        :param charset: str, the character encoding of the path string.
        >>> url_path = UrlPath()
        >>> url_path.parse('/foo/bar/', 'utf-8')
        >>> url_path.segments
        ['foo', 'bar']
        """
        text = str(path)
        try:
            text = urllib.parse.unquote(text, encoding=charset or 'utf-8')
        except (LookupError, TypeError, ValueError):
            text = urllib.parse.unquote(text)

        self.with_end_tag = text.endswith('/')
        self.segments = [segment for segment in text.split('/') if segment]
        return None

    @staticmethod
    def fix_path(path):
        """
        Fixes the given path string by removing leading and trailing slashes.
        :param path: str, the path string to fix.
        :return: str, the fixed path string.
        >>> url_path = UrlPath()
        >>> url_path.fix_path('/foo/bar/')
        'foo/bar'
        """
        return str(path).strip('/')

    def build_path(self, charset=None, encoded=None):
        """Build the path string out of the segments, optionally percent-encoded."""
        segments = list(self.segments)
        if charset:
            segments = [urllib.parse.quote(str(segment), safe='', encoding=charset)
                        for segment in segments]
        path = '/'.join(str(segment) for segment in segments)
        if self.with_end_tag:
            path += '/'
        return '/' + path

    def __str__(self):
        return self.build_path()
