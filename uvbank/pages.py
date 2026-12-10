import os
import struct
import zlib
from threading import Lock

SIZE = 4096
TAGS = {'OPEN': 1, 'WAIT': 2, 'MOVED': 3}


def encode(mode):
    body = bytes([TAGS[mode]]) + bytes(SIZE - 5)
    return body + struct.pack('>I', zlib.crc32(body))


class ModePages:
    def __init__(self, root, initial):
        self.path = root / 'shift.pages'
        self.lock = Lock()
        self.mode = initial
        self.path.touch(exist_ok=True)
        known = {encode(name): name for name in TAGS}
        with self.path.open('r+b') as file:
            while True:
                start = file.tell()
                page = file.read(SIZE)
                if not page:
                    break
                if page not in known:
                    file.truncate(start)
                    file.flush()
                    os.fsync(file.fileno())
                    break
                self.mode = known[page]

    def save(self, mode, gate):
        page = encode(mode)
        with self.lock, self.path.open('ab', buffering=0) as file:
            if self.mode == mode:
                return
            for start in (0, SIZE // 2):
                part = page[start:start + SIZE // 2]
                if file.write(part) != len(part):
                    raise OSError('short local write')
                os.fsync(file.fileno())
                if mode == 'OPEN':
                    gate.hit('activate.half' if start == 0 else 'activate.full')
            self.mode = mode
