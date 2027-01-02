class ArgumentParser:
    """
    This is a class for parsing command line arguments to a dictionary.
    """

    def __init__(self):
        """
        Initialize the fields.
        """
        self.arguments = {}
        self.required = set()
        self.types = {}

    def parse_arguments(self, command_string):
        """
        Parses the given command line argument string and stores the parsed
        result in the arguments dictionary using _convert_type.
        Returns (True, None) on success or (False, missing_args) otherwise.
        """
        tokens = command_string.split()
        if tokens and not tokens[0].startswith('-'):
            tokens = tokens[1:]
        i = 0
        while i < len(tokens):
            token = tokens[i]
            if token.startswith('-'):
                name = token.lstrip('-')
                if '=' in name:
                    name, value = name.split('=', 1)
                    value = self._convert_type(name, value)
                else:
                    if i + 1 < len(tokens) and not tokens[i + 1].startswith('-'):
                        value = tokens[i + 1]
                        i += 1
                        value = self._convert_type(name, value)
                    else:
                        value = True
                self.arguments[name] = value
            i += 1
        missing = self.required - set(self.arguments.keys())
        if missing:
            return False, missing
        return True, None

    def get_argument(self, key):
        """
        Retrieves the value of the specified argument, or None if missing.
        """
        return self.arguments.get(key)

    def add_argument(self, arg, required=False, arg_type=str):
        """
        Adds an argument to self.types and self.required.
        """
        self.types[arg] = arg_type
        if required:
            self.required.add(arg)

    def _convert_type(self, arg, value):
        """
        Try to convert the type of input value by searching in self.types.
        """
        arg_type = self.types.get(arg)
        if arg_type is None:
            return value
        try:
            if arg_type == int or arg_type == 'int':
                return int(value)
            if arg_type == float or arg_type == 'float':
                return float(value)
            if arg_type == bool or arg_type == 'bool':
                return bool(value)
            if arg_type == str or arg_type == 'str':
                return str(value)
            return arg_type(value)
        except (TypeError, ValueError):
            return value