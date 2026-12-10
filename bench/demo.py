import sys
from .incident import delta, split
from .load import load
from .reopen import reopen
from .rig import Rig


def main(mode):
    with Rig() as rig:
        if mode == 'handover':
            return split(rig)
        if mode in ('half', 'reopen'):
            reopen(rig, 'half' if mode == 'half' else 'full')
        elif mode == 'delta':
            delta(rig)
        elif mode == 'load':
            load(rig)
        else:
            raise ValueError(mode)
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1]))
