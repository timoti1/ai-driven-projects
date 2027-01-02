
class CamelCaseMap:
    def __init__(self): self._data={}
    def __getitem__(self, key): return self._data[self._convert_key(key)]
    def __setitem__(self, key, value): self._data[self._convert_key(key)]=value
    def __delitem__(self, key): del self._data[self._convert_key(key)]
    def __iter__(self): return iter(self._data)
    def __len__(self): return len(self._data)
    def __contains__(self, key): return self._convert_key(key) in self._data
    def _convert_key(self, key): return self._to_camel_case(key)
    @staticmethod
    def _to_camel_case(key):
        parts=str(key).split('_')
        return parts[0]+''.join(p.capitalize() for p in parts[1:])
