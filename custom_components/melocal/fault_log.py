"""What to log when the Ecodan reports a fault."""

from __future__ import annotations


class FaultLog:
    """Remembers the last fault of one unit, to report each one once."""

    def __init__(self) -> None:
        self._last: bytes | None = None

    def update(self, frame: bytes, fault_code: str) -> str | None:
        """The text to log for a 0x03 frame, None if there is nothing new."""
        p = frame[5:-1]
        # The bytes the fault code is decoded from; the others may change meanwhile.
        fault = None if fault_code == "none" else p[2:6]
        if fault == self._last:
            return None
        self._last = fault
        if fault is None:
            return None
        # MELCloud's ErrorCode is made of the two letter indexes.
        melcloud = 1000000 + 32 * p[4] + p[5]
        return f"fault {fault_code} (0x03 frame: {frame.hex()}, MELCloud-style code: {melcloud})"
