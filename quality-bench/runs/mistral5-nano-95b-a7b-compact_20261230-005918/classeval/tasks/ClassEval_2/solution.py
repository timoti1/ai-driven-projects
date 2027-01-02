import shlex


class ArgumentParser:
    """Parse command-line options into a dictionary."""

    def __init__(self):
        self.arguments = {}
        self.required = set()
        self.types = {}

    def parse_arguments(self, command_string):
        tokens = shlex.split(command_string)
        index = 1
        while index < len(tokens):
            token = tokens[index]
            if not token.startswith("-") or token == "-":
                index += 1
                continue
            option = token.lstrip("-")
            if "=" in option:
                name, value = option.split("=", 1)
                self.arguments[name] = self._convert_type(name, value)
                index += 1
                continue
            name = option
            if index + 1 < len(tokens) and not tokens[index + 1].startswith("-"):
                value = tokens[index + 1]
                self.arguments[name] = self._convert_type(name, value)
                index += 2
            else:
                self.arguments[name] = True
                index += 1
        missing = self.required.difference(self.arguments)
        if missing:
            return False, missing
        return True, None

    def get_argument(self, key):
        return self.arguments.get(key)

    def add_argument(self, arg, required=False, arg_type=str):
        self.types[arg] = arg_type
        if required:
            self.required.add(arg)

    def _convert_type(self, arg, value):
        argument_type = self.types.get(arg, str)
        if isinstance(argument_type, str):
            names = {"int": int, "float": float, "bool": bool, "str": str}
            argument_type = names.get(argument_type, str)
        if argument_type is bool:
            if isinstance(value, str):
                return value.lower() in ("true", "1", "yes", "on")
            return bool(value)
        try:
            return argument_type(value)
        except (TypeError, ValueError):
            return value
