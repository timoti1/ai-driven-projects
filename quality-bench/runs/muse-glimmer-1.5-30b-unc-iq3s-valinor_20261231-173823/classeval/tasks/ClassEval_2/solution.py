class ArgumentParser:
    def __init__(self):
        self.arguments={}; self.required=set(); self.types={}
    def parse_arguments(self, command_string):
        self.arguments={}
        parts=command_string.split()
        i=2  # skip python script.py ? if parts[0]=='python' etc; but generic: start after first two if first is python
        # If format includes program, first two tokens are not flags; skip tokens not starting - until first flag
        idx=0
        while idx < len(parts) and not parts[idx].startswith('-'): idx+=1
        i=idx
        while i < len(parts):
            tok=parts[i]
            if tok.startswith('-'):
                name=tok.lstrip('-')
                if '=' in name:
                    k,v=name.split('=',1); self.arguments[k]=self._convert_type(k,v)
                else:
                    if i+1 < len(parts) and not parts[i+1].startswith('-'):
                        self.arguments[name]=self._convert_type(name, parts[i+1]); i+=1
                    else: self.arguments[name]=True
            i+=1
        missing={r for r in self.required if r not in self.arguments}
        return (False, missing) if missing else (True, None)
    def get_argument(self, key): return self.arguments.get(key)
    def add_argument(self, arg, required=False, arg_type=str):
        self.types[arg]=arg_type
        if required: self.required.add(arg)
    def _convert_type(self, arg, value):
        t=self.types.get(arg)
        if t is None: return value
        if isinstance(t,str):
            if t=='int':
                try: return int(value)
                except: return value
            if t=='float':
                try: return float(value)
                except: return value
            return value
        try: return t(value)
        except: return value
