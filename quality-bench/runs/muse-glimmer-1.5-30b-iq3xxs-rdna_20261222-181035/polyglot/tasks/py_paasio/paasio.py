
import io
class MeteredFile(io.BufferedRandom):
    def __init__(self, filename, mode='r+b', buffering=-1, **kw):
        super().__init__(filename, mode, buffering)
        self._read_bytes=0; self._read_ops=0; self._write_bytes=0; self._write_ops=0
    def __enter__(self): return super().__enter__()
    def __exit__(self, *a): return super().__exit__(*a)
    def __iter__(self):
        for line in super().__iter__():
            self._read_ops+=1; self._read_bytes+=len(line)
            yield line
    def __next__(self):
        line=super().__next__(); self._read_ops+=1; self._read_bytes+=len(line); return line
    def read(self, size=-1):
        data=super().read(size); self._read_ops+=1; self._read_bytes+=len(data); return data
    @property
    def read_bytes(self): return self._read_bytes
    @property
    def read_ops(self): return self._read_ops
    def write(self, b):
        n=super().write(b); self._write_ops+=1; self._write_bytes+=len(b); return n
    @property
    def write_bytes(self): return self._write_bytes
    @property
    def write_ops(self): return self._write_ops
class MeteredSocket:
    def __init__(self, socket):
        self._socket=socket; self._recv_bytes=0; self._recv_ops=0; self._send_bytes=0; self._send_ops=0
    def __enter__(self): return self._socket.__enter__()
    def __exit__(self, *a): return self._socket.__exit__(*a)
    def recv(self, bufsize, flags=0):
        data=self._socket.recv(bufsize, flags); self._recv_ops+=1; self._recv_bytes+=len(data); return data
    @property
    def recv_bytes(self): return self._recv_bytes
    @property
    def recv_ops(self): return self._recv_ops
    def send(self, data, flags=0):
        n=self._socket.send(data, flags); self._send_ops+=1; self._send_bytes+=len(data); return n
    @property
    def send_bytes(self): return self._send_bytes
    @property
    def send_ops(self): return self._send_ops
