import subprocess
import sys
import tempfile
import time
from pathlib import Path
from uvbank.bank import Cabinet
from uvbank.wire import request


class Rig:
    def __init__(self):
        self.temp = tempfile.TemporaryDirectory(prefix='uv-', dir='/tmp')
        self.root = Path(self.temp.name)
        self.procs = {}

    def address(self, i):
        return str(self.root / ('line%d' % i))

    def start(self):
        for i in range(6):
            address = Path(self.address(i))
            if address.exists():
                address.unlink()
            argv = [sys.executable, '-m', 'uvbank.node', str(self.root / ('machine%d' % i)), str(address), 'old' if i < 3 else 'new']
            self.procs[i] = subprocess.Popen(argv)
        for i, proc in self.procs.items():
            deadline = time.monotonic() + 30
            while True:
                if proc.poll() is not None:
                    raise RuntimeError('machine failed to start: %d' % i)
                try:
                    request(self.address(i), 'mode')
                    break
                except (FileNotFoundError, ConnectionRefusedError):
                    if time.monotonic() > deadline:
                        raise TimeoutError('socket startup')
                    time.sleep(0.02)

    def stop(self):
        for proc in self.procs.values():
            if proc.poll() is None:
                proc.kill()
        for proc in self.procs.values():
            proc.wait(timeout=15)
        self.procs.clear()

    def cabinet(self, side, pair=(0, 1)):
        offset = 0 if side == 'old' else 3
        return Cabinet([self.address(offset + n) for n in pair], side)

    def call(self, i, op, *args):
        return request(self.address(i), op, *args)

    def __enter__(self):
        try:
            self.start()
        except BaseException:
            self.__exit__()
            raise
        return self

    def __exit__(self, *exc):
        self.stop()
        self.temp.cleanup()
