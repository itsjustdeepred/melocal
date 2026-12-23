"""Commands sent to the unit whose effect has not been seen in a reading yet."""

from __future__ import annotations

from typing import Any

# Seconds a command may take to show up in the readings before it counts as
# lost: an Ecodan can need around half a minute. Right after a Wi-Fi restart the
# adapter can answer a SET with 200 while the unit never applies it, so the
# reading has to be checked, not the HTTP reply.
VERIFY_TIME = 30
# Times a lost command is sent again before giving up.
RESENDS = 2


class PendingCommands:
    """The commands still to be confirmed, oldest first."""

    def __init__(self) -> None:
        self._commands: list[tuple[tuple[bytes, ...], dict[str, Any]]] = []
        self._deadline = 0.0
        self._resends = 0

    @property
    def expected(self) -> dict[str, Any]:
        """The values the unit should end up with."""
        return {k: v for _, values in self._commands for k, v in values.items()}

    def supersede(self, values: dict[str, Any]) -> None:
        """Forget the commands about something a newer one sets."""
        self._commands = [c for c in self._commands if not c[1].keys() & values.keys()]

    def add(self, packets: tuple[bytes, ...], values: dict[str, Any], now: float) -> None:
        self.supersede(values)
        self._commands.append((packets, values))
        self._deadline = now + VERIFY_TIME
        self._resends = RESENDS

    def wrong(self, data: dict[str, Any]) -> dict[str, Any]:
        """Compare with a reading: the expected values it does not show yet.

        The commands before the first unconfirmed one are done with. The ones
        after it stay, to be repeated in the same order if it has to be.
        """
        def confirmed(values: dict[str, Any]) -> bool:
            return all(data[k] == v for k, v in values.items() if k in data)

        while self._commands and confirmed(self._commands[0][1]):
            del self._commands[0]
        return {k: v for k, v in self.expected.items() if k in data and data[k] != v}

    def time_left(self, now: float) -> float:
        return self._deadline - now

    def take_resend(self, now: float) -> list[tuple[bytes, ...]]:
        """What to send again, in order; nothing left to try empties the list."""
        if not self._resends:
            self._commands.clear()
            return []
        self._resends -= 1
        self._deadline = now + VERIFY_TIME
        return [packets for packets, _ in self._commands]
