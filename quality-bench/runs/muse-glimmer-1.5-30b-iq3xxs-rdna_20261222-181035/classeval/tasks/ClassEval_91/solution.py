
import urllib.parse
class UrlPath:
    def __init__(self): self.segments=[]; self.with_end_tag=False
    def add(self, segment): self.segments.append(segment)
    def parse(self, path, charset):
        self.segments=[urllib.parse.unquote(s, encoding=charset or 'utf-8') for s in path.strip('/').split('/') if s]
        self.with_end_tag=path.endswith('/')
    @staticmethod
    def fix_path(path): return path.strip('/')
