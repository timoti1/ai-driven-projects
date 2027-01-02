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
        Adds a segment to the list of segments.
        """
        self.segments.append(segment)

    def parse(self, path, charset):
        """
        Parses a given path string and populates the list of segments.
        """
        fixed = self.fix_path(path)
        if charset:
            try:
                fixed = urllib.parse.unquote(fixed, encoding=charset)
            except (LookupError, TypeError):
                pass
        self.segments = fixed.split('/') if fixed else []

    @staticmethod
    def fix_path(path):
        """
        Fixes the given path string by removing leading and trailing slashes.
        """
        return path.strip('/')