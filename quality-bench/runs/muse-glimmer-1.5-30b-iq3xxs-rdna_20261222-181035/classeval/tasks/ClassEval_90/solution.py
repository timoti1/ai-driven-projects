
class URLHandler:
    def __init__(self, url): self.url=url
    def get_scheme(self): return self.url.split('://',1)[0] if '://' in self.url else ''
    def get_host(self):
        rest=self.url.split('://',1)[-1] if '://' in self.url else self.url
        return rest.split('/')[0].split('?')[0].split('#')[0]
    def get_path(self):
        rest=self.url.split('://',1)[-1] if '://' in self.url else self.url
        idx=rest.find('/')
        return rest[idx:] if idx>=0 else ''
    def get_query_params(self):
        if '?' not in self.url: return {}
        q=self.url.split('?',1)[1].split('#',1)[0]
        return dict(p.split('=',1) for p in q.split('&') if '=' in p)
    def get_fragment(self):
        return self.url.split('#',1)[1] if '#' in self.url else ''
