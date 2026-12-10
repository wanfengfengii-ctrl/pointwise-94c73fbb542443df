import heapq
from itertools import islice

from .database import connect

PAGE_SIZE = 64


class CopyScanner:
    """Live, bounded keyset scan of one recording machine's two ledgers.

    A read ``Point`` pins one SQLite snapshot for its whole life so an
    earlier read point keeps its opening dose.  The handover copy is
    different: the transfer can be paused inside an install while new
    exposures are still confirmed on the old cabinet, so every page is a
    fresh keyset query instead of a long-lived cursor.  Rows committed
    during the pause are therefore reached by later pages.

    The hot and archive stores are merged page by page with a shared
    advancing key.  Compaction may leave the same id in both stores for a
    while; those duplicate copies are yielded again and are harmless because
    every install is ``INSERT OR IGNORE`` and the read merge deduplicates
    identical rows.  Only ``PAGE_SIZE`` rows are materialised per page, so
    a 32 MiB ledger stays streaming.
    """

    def __init__(self, hot, archive, page_size=PAGE_SIZE):
        self.page_size = page_size
        self.last_id = None
        self.hot = connect(hot)
        self.archive = connect(archive)

    def _page(self, db):
        if self.last_id is None:
            sql = 'SELECT id, coupon, power, seconds FROM shots ORDER BY id LIMIT ?'
            params = (self.page_size,)
        else:
            sql = ('SELECT id, coupon, power, seconds FROM shots '
                   'WHERE id > ? ORDER BY id LIMIT ?')
            params = (self.last_id, self.page_size)
        return [tuple(row) for row in db.execute(sql, params)]

    def next_batch(self):
        left = self._page(self.hot)
        right = self._page(self.archive)
        merged = heapq.merge(left, right, key=lambda row: row[0])
        batch = list(islice(merged, self.page_size))
        if batch:
            self.last_id = batch[-1][0]
        return batch

    def close(self):
        self.hot.close()
        self.archive.close()
