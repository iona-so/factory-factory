from collections import defaultdict

from tally.models import Entry


def summarize(entries: list[Entry], rates: dict[str, float]) -> dict[str, tuple[int, float]]:
    """Return {client: (minutes, amount)} sorted by client name."""
    minutes: dict[str, int] = defaultdict(int)
    for entry in entries:
        minutes[entry.client] += entry.minutes
    out = {}
    for client in sorted(minutes):
        rate = rates.get(client, 0)
        out[client] = (minutes[client], round(minutes[client] / 60 * rate, 2))
    return out


def format_report(summary: dict[str, tuple[int, float]]) -> str:
    lines = []
    total_minutes, total_amount = 0, 0.0
    for client, (mins, amount) in summary.items():
        lines.append(f"{client:<12} {mins // 60:>3}h{mins % 60:02d}m  {amount:>10.2f}")
        total_minutes += mins
        total_amount += amount
    lines.append(f"{'TOTAL':<12} {total_minutes // 60:>3}h{total_minutes % 60:02d}m  {total_amount:>10.2f}")
    return "\n".join(lines)
