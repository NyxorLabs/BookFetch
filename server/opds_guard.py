"""Process-local OPDS admission protection, independent of credentials and downloads."""
import math
import threading
import time
from contextlib import contextmanager


class CircuitOpen(Exception):
    def __init__(self, retry_after):
        self.retry_after = retry_after


class _State:
    def __init__(self, now):
        self.failures = 0
        self.last = now
        self.until = 0
        self.probe = False
        self.epoch = 0
        self.active = 0


class Circuit:
    def __init__(self, threshold=3, pause=30, window=120, clock=time.monotonic):
        self.threshold = threshold
        self.pause = pause
        self.window = window
        self.clock = clock
        self.lock = threading.Lock()
        self.states = {}

    def enter(self, host):
        with self.lock:
            now = self.clock()
            for key, state in list(self.states.items()):
                if not state.active and now-state.last >= self.window and now >= state.until:
                    del self.states[key]
            state = self.states.get(host)
            if state is None:
                if len(self.states) >= 256:
                    raise CircuitOpen(1)
                state = self.states[host] = _State(now)
            if state.until:
                if now < state.until or state.probe:
                    raise CircuitOpen(max(1, math.ceil(state.until-now)))
                state.probe = True
                probe = True
            else:
                probe = False
                if now-state.last >= self.window:
                    state.failures = 0
            state.active += 1
            return state, state.epoch, probe

    def finish(self, host, ticket, outcome):
        with self.lock:
            state, epoch, probe = ticket
            state.active -= 1
            now = self.clock()
            # Late results of pre-open requests must not close a newer circuit.
            if epoch != state.epoch:
                return
            if probe:
                state.probe = False
                if outcome == "failure":
                    state.until = now+self.pause
                    state.last = now
                elif outcome == "success":
                    state.until = 0
                    state.failures = 0
                    state.last = now
                return
            if outcome == "failure":
                if now-state.last >= self.window:
                    state.failures = 0
                state.failures += 1
                state.last = now
                if state.failures >= self.threshold:
                    state.until = now+self.pause
                    state.epoch += 1
            elif outcome == "success":
                state.failures = 0
                state.last = now
            if not state.active and not state.failures and not state.until:
                self.states.pop(host, None)


class Flights:
    """Serialize identical anonymous feed misses; reuse only HTTP-permitted cache."""
    def __init__(self):
        self.lock = threading.Lock()
        self.active = {}

    @contextmanager
    def hold(self, key, remaining, waiting):
        if key is None:
            yield
            return
        while True:
            remaining()
            with self.lock:
                event = self.active.get(key)
                if event is None:
                    event = self.active[key] = threading.Event()
                    break
            waiting()
            event.wait(min(.2, remaining()))
        try:
            yield
        finally:
            with self.lock:
                del self.active[key]
                event.set()


CIRCUIT = Circuit()
FLIGHTS = Flights()
