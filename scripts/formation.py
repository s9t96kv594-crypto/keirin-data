"""3連単フォーメーション展開と仮想購入額計算。

例: "23-23-456" は同一車番の重複を除外し、
2-3-4/5/6 と 3-2-4/5/6 の計6点に展開する。
予測モデルや的中確率を生成するものではない。
"""
from itertools import product
import re


def parse_formation(spec: str) -> tuple[list[int], list[int], list[int]]:
    """Parse a three-position formation such as '23-23-456'."""
    if not isinstance(spec, str):
        raise TypeError("formation must be a string")
    parts = spec.strip().split("-")
    if len(parts) != 3:
        raise ValueError("formation must have exactly three positions")
    positions = []
    for part in parts:
        if not part or not re.fullmatch(r"[1-9]+", part):
            raise ValueError(f"invalid position: {part!r}")
        nums = [int(ch) for ch in part]
        if len(nums) != len(set(nums)):
            raise ValueError(f"duplicate car number in position: {part!r}")
        positions.append(nums)
    return positions[0], positions[1], positions[2]


def expand_formation(spec: str) -> list[str]:
    """Return unique valid trifecta tickets in stable order."""
    first, second, third = parse_formation(spec)
    tickets = []
    for a, b, c in product(first, second, third):
        if len({a, b, c}) == 3:
            tickets.append(f"{a}-{b}-{c}")
    return tickets


def summarize_formation(spec: str, stake_per_ticket_yen: int = 100) -> dict:
    """Return auditable tickets, point count, and total virtual stake."""
    if not isinstance(stake_per_ticket_yen, int) or stake_per_ticket_yen <= 0:
        raise ValueError("stake_per_ticket_yen must be a positive integer")
    tickets = expand_formation(spec)
    return {
        "formation": spec,
        "tickets": tickets,
        "ticket_count": len(tickets),
        "stake_per_ticket_yen": stake_per_ticket_yen,
        "total_stake_yen": len(tickets) * stake_per_ticket_yen,
    }
