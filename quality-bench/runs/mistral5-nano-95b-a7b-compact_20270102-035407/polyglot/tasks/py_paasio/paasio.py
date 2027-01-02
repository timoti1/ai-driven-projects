import io


class MeteredFile(io.BufferedRandom):
    """A buffered random file which counts completed read/write operations."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._read_bytes = 0
        self._read_ops = 0
        self._write_bytes = 0
        self._write_ops = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def __iter__(self):
        return self

    def __next__(self):
        line = self.readline()
        if line == b"" or line == "":
            raise StopIteration
        return line

    def _count_read(self, data):
        self._read_bytes += len(data)
        self._read_ops += 1
        return data

    def read(self, size=-1):
        return self._count_read(super().read(size))

    def readline(self, size=-1):
        return self._count_read(super().readline(size))

    @property
    def read_bytes(self):
        return self._read_bytes

    @property
    def read_ops(self):
        return self._read_ops

    def write(self, b):
        result = super().write(b)
        self._write_bytes += len(b) if result is None else result
        self._write_ops += 1
        return result

    @property
    def write_bytes(self):
        return self._write_bytes

    @property
    def write_ops(self):
        return self._write_ops


class MeteredSocket:
    """Delegate socket operations while counting transferred data."""

    def __init__(self, socket):
        self.socket = socket
        self._recv_bytes = 0
        self._recv_ops = 0
        self._send_bytes = 0
        self._send_ops = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.socket.close()

    def recv(self, bufsize, flags=0):
        data = self.socket.recv(bufsize, flags)
        self._recv_bytes += len(data)
        self._recv_ops += 1
        return data

    @property
    def recv_bytes(self):
        return self._recv_bytes

    @property
    def recv_ops(self):
        return self._recv_ops

    def send(self, data, flags=0):
        result = self.socket.send(data, flags)
        self._send_bytes += len(data) if result is None else result
        self._send_ops += 1
        return result

    @property
    def send_bytes(self):
        return self._send_bytes

    @property
    def send_ops(self):
        return self._send_ops
