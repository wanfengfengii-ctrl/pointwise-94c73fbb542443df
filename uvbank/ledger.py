from threading import Lock
from .database import connect, initialize, insert_rows
from .exposure import validate
from .reader import Reader
from .scan import CopyScanner


class Ledger:
    def __init__(self, root):
        self.hot = root / 'incoming.db'
        self.archive = root / 'archive.db'
        self.change = Lock()
        self.maintenance = Lock()
        for path in (self.hot, self.archive):
            initialize(path)

    def append(self, rows):
        rows = [validate(row) for row in rows]
        with self.change:
            db = connect(self.hot)
            try:
                insert_rows(db, rows)
            finally:
                db.close()

    def snapshot(self):
        with self.change:
            return Reader((self.hot, self.archive))

    def scan(self):
        return CopyScanner(self.hot, self.archive)
