import json
import socket


def send(stream, packet):
    data = json.dumps(packet, ensure_ascii=True, separators=(',', ':')).encode('ascii')
    stream.write(data + b'\n')
    stream.flush()


def receive(stream):
    line = stream.readline()
    if not line:
        raise EOFError('recording machine disconnected')
    return json.loads(line)


class Channel:
    def __init__(self, path):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            self.sock.connect(str(path))
            self.file = self.sock.makefile('rwb')
        except BaseException:
            self.sock.close()
            raise

    def call(self, op, *args):
        send(self.file, [op, *args])
        ok, result = receive(self.file)
        if not ok:
            raise RuntimeError(result)
        return result

    def close(self):
        try:
            self.file.close()
        finally:
            self.sock.close()


def request(path, op, *args):
    ch = Channel(path)
    try:
        return ch.call(op, *args)
    finally:
        ch.close()
