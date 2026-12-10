from contextlib import ExitStack
from .quorum import Votes
from .wire import Channel


def copy_ledger(old, new):
    """Relay every ledger page reachable on the old pair to the new pair.

    Each source machine is scanned with a live keyset cursor and each page is
    installed verbatim on every destination machine.  Installation is
    idempotent (primary key + ``INSERT OR IGNORE``), so overlapping source
    replicas and a retried handover after a killed confirmation page never
    double-count an exposure.

    Sources are drained one machine at a time and a fresh page is fetched
    only after the previous page has been installed.  The handover's write
    pause sits inside the first destination install; exposures confirmed
    during that pause are therefore committed before later pages are
    queried and are carried across as well.
    """
    with Votes(old.paths) as source:
        for ch in source.channels:
            ch.call('scan')
        source.unlock()
        with ExitStack() as stack:
            destinations = []
            for path in new.paths:
                channel = Channel(path)
                stack.callback(channel.close)
                destinations.append(channel)
            for src in source.channels:
                while True:
                    block = src.call('scan_next')
                    if not block:
                        break
                    for dst in destinations:
                        dst.call('install', block)
