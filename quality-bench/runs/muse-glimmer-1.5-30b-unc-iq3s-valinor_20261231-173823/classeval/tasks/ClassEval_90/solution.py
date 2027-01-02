from urllib.parse import urlparse, parse_qs
class URLHandler:
    def __init__(self, url): self.url=url
    def get_scheme(self): return urlparse(self.url).scheme
    def get_host(self): return urlparse(self.url).netloc
    def get_path(self):
        p=urlparse(self.url); return p.path+('?'+p.query if p.query else '')+('#'+p.fragment if p.fragment else '')
    def get_query_params(self): return {k:v[0] for k,v in parse_qs(urlparse(self.url).query).items()}
    def get_fragment(self): return urlparse(self.url).fragment
