import socketserver
import sys
from pathlib import Path
from .machine import Machine
from .session import Session
from .wire import receive, send


class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        session = Session(self.server.machine)
        try:
            while True:
                try:
                    op, *args = receive(self.rfile)
                except (ConnectionError, EOFError):
                    break
                try:
                    reply = [True, session.run(op, args)]
                except Exception as exc:
                    reply = [False, repr(exc)]
                send(self.wfile, reply)
                del args, reply
        finally:
            session.close()


class Server(socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
    daemon_threads = True


def main():
    root, address, side = sys.argv[1:]
    machine = Machine(Path(root), side)
    with Server(address, Handler) as server:
        server.machine = machine
        server.serve_forever()


if __name__ == '__main__':
    main()
