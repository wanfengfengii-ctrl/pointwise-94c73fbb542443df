from threading import Lock
from .gates import Gates
from .ledger import Ledger
from .meter import Meter
from .pages import ModePages


class Machine:
    def __init__(self, root, side):
        root.mkdir(parents=True, exist_ok=True)
        self.ledger = Ledger(root)
        self.pages = ModePages(root, 'OPEN' if side == 'old' else 'WAIT')
        self.admission = Lock()
        self.gates = Gates()
        self.meter = Meter()
        self.meter.start()
