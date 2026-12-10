from .database import connect, insert_rows
from .merge import batches


def compact(store, gate):
    # The receipt key is immutable. Readers pin the hot view before the archive.
    with store.maintenance:
        source = connect(store.hot)
        target = connect(store.archive)
        try:
            cursor = source.execute('SELECT * FROM shots ORDER BY id')
            for block in batches(cursor, 64):
                insert_rows(target, block)
                gate.hit('compact.write')
            with store.change:
                hot = connect(store.hot)
                try:
                    hot.execute('ATTACH DATABASE ? AS sealed', (str(store.archive),))
                    hot.execute('DELETE FROM main.shots WHERE id IN (SELECT id FROM sealed.shots)')
                finally:
                    hot.close()
        finally:
            target.close()
            source.close()
