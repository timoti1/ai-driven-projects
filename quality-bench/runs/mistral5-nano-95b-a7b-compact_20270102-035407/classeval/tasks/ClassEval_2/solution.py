class ArgumentParser:
    def __init__(self):
        self.arguments = {}
        self.required = set()
        self.types = {}

    def parse_arguments(self, command_string):
        tokens = command_string.split()
        index = 2 if len(tokens) >= 2 else 0
        self.arguments = {}
        while index < len(tokens):
            token = tokens[index]
            if '=' in token and token.lstrip('-'):
                arg, value = token.lstrip('-').split('=', 1)
                self.arguments[arg] = self._convert_type(arg, value)
            elif token.startswith('-') and token.lstrip('-'):
                arg = token.lstrip('-')
                if index + 1 < len(tokens) and not tokens[index + 1].startswith('-'):
                    value = tokens[index + 1]
                    self.arguments[arg] = self._convert_type(arg, value)
                    index += 1
                else:
                    self.arguments[arg] = True
            index += 1
        missing = self.required - self.arguments.keys()
        if missing:
            return False, missing
        return True, None

    def get_argument(self, key):
        return self.arguments.get(key)

    def add_argument(self, arg, required=False, arg_type=str):
        arg = arg.lstrip('-')
        self.types[arg] = arg_type
        if required:
            self.required.add(arg)

    def _convert_type(self, arg, value):
        arg_type = self.types.get(arg)
        if arg_type is None:
            return value
        if isinstance(arg_type, str):
            arg_type = {'str': str, 'int': int, 'float': float, 'bool': bool}.get(arg_type)
        if arg_type is None:
            return value
        try:
            if arg_type is bool:
                return value.lower() in ('true', '1', 'yes')
            return arg_type(value)
        except (ValueError, TypeError):
            return value
