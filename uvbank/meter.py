import tracemalloc


class Meter:
    def start(self):
        if not tracemalloc.is_tracing():
            tracemalloc.start()
        self.base = tracemalloc.get_traced_memory()[0]
        tracemalloc.reset_peak()

    def peak(self):
        return max(0, tracemalloc.get_traced_memory()[1] - self.base)
