from .quorum import Votes
from .transfer import copy_ledger


def persist_mode(cabinet, mode):
    """Durably write the role page on every reached machine of a cabinet.

    The page writer is idempotent: a machine that already recovered the
    target page from disk skips the write, so a retried handover converges
    after a killed half/full confirmation page.
    """
    with Votes(cabinet.paths) as votes:
        for ch in votes.channels:
            ch.call('save', mode)


def handover(old, new):
    """Perform or retry the one old-cabinet -> new-cabinet shift.

    Ordering is chosen so the incident cannot recur:

    1. Relay the old pair's whole ledger (live pages, so exposures accepted
       during a copy pause are included) to every new machine.  Installs are
       idempotent and each machine keeps its own durable SQLite ledger.
    2. Fence every reached old machine with a durable ``MOVED`` page.  From
       then on a submit to any old pair containing a fenced machine is
       rejected as ``MOVED`` by the cabinet gate.
    3. Activate every reached new machine with a durable ``OPEN`` page.

    Every phase is safe to repeat with the same directories and addresses;
    a process killed while a confirmation page is only half written or fully
    synced but unacknowledged is simply retried after the machines reopen.
    """
    if min(len(old.paths), len(new.paths)) < 2:
        return 'UNAVAILABLE'
    copy_ledger(old, new)
    persist_mode(old, 'MOVED')
    persist_mode(new, 'OPEN')
    return 'OK'
