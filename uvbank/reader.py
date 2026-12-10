from contextlib import ExitStack
from .database import connect
from .merge import unique_rows


class Reader:
    def __init__(self, paths):
        self.stack = ExitStack()
        cursors = []
        try:
            for path in paths:
                db = connect(path)
                self.stack.callback(db.close)
                db.execute('BEGIN')
                cursor = db.execute('SELECT * FROM shots ORDER BY id')
                cursors.append(cursor)
            self.rows = unique_rows(cursors)
        except BaseException:
            self.close()
            raise

    def close(self):
        self.stack.close()
