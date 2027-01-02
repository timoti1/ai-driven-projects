class CamelCaseMap:
    """A dictionary whose underscore keys are exposed in camelCase."""

    def __init__(self):
        self._data = {}

    def __getitem__(self, key):
        return self._data[self._convert_key(key)]

    def __setitem__(self, key, value):
        self._data[self._convert_key(key)] = value

    def __delitem__(self, key):
        del self._data[self._convert_key(key)]

    def __iter__(self):
        return iter(self._data)

    def __len__(self):
        return len(self._data)

    def __contains__(self, key):
        return self._convert_key(key) in self._data

    def _convert_key(self, key):
        return self._to_camel_case(key)

    @staticmethod
    def _to_camel_case(key):
        parts = key.split("_")
        if not parts:
            return key
        return parts[0] + "".join(part[:1].upper() + part[1:] for part in parts[1:])
