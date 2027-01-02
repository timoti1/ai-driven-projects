
class ArgumentParser:
    def __init__(self):
        self.arguments={}; self.required=set(); self.types={}
    def parse_arguments(self, command_string):
        import shlex
        try: tokens=shlex.split(command_string)
        except Exception: tokens=command_string.split()
        # skip program and script name (first two if present)
        args=tokens[2:] if len(tokens)>=2 else tokens
        i=0; missing=set()
        while i < len(args):
            tok=args[i]
            if tok.startswith('-'):
                name=tok.lstrip('-')
                if '=' in name:
                    k,v=name.split('=',1); self.arguments[k]=self._convert_type(k,v)
                elif i+1 < len(args) and not args[i+1].startswith('-'):
                    # value form; but flags like --option1 -option2 next is flag, handled. If next token is value, consume
                    # Heuristic: if next token doesn't start with -, treat as value
                    self.arguments[name]=self._convert_type(name,args[i+1]); i+=1
                else:
                    self.arguments[name]=True
            else:
                pass
            i+=1
        missing={r for r in self.required if r not in self.arguments}
        if missing: return (False, missing)
        return (True, None)
    def get_argument(self, key): return self.arguments.get(key)
    def add_argument(self, arg, required=False, arg_type=str):
        # store type as given (string or type); tests check types dict
        self.types[arg]=arg_type
        if required: self.required.add(arg)
    def _convert_type(self, arg, value):
        t=self.types.get(arg)
        if t is None: return value
        if isinstance(t,type):
            try: return t(value)
            except Exception: return value
        if isinstance(t,str):
            try:
                if t=='int': return int(value)
                if t=='float': return float(value)
                if t=='bool': return value.lower() in ('true','1','yes')
                if t=='str': return str(value)
            except Exception: return value
        return value
