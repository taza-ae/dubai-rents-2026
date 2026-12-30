"""Monthly fixed effects after removing project × bedroom means. MIT · Taza Research."""
import math
from collections import defaultdict

MONTHS = [f"{year}-{month:02}" for year in (2024, 2025, 2026) for month in range(1, 13)]
LIMITS = (0, 10, 15, 21)  # 0 is the full month sample, which ends in November.
SERIES = ("new", "renew")


class IndexInput:
    def __init__(self):
        self.groups = {(s, k): defaultdict(dict) for s in SERIES for k in LIMITS}

    def add(self, start, new, group, rent):
        series = "new" if new else "renew"
        day = int(start[8:10])
        month = (int(start[:4]) - 2024) * 12 + int(start[5:7]) - 1
        value = math.log(rent)
        for limit in LIMITS:
            if (limit and day <= limit) or (not limit and month < 35):
                cells = self.groups[series, limit][group]
                count, total = cells.get(month, (0, 0.0))
                cells[month] = (count + 1, total + value)


def solve(matrix, rhs):
    """Small dense linear system, with partial pivoting."""
    augmented = [row[:] + [value] for row, value in zip(matrix, rhs)]
    size = len(rhs)
    for i in range(size):
        best = max(range(i, size), key=lambda k: abs(augmented[k][i]))
        augmented[i], augmented[best] = augmented[best], augmented[i]
        pivot = augmented[i]
        if abs(pivot[i]) < 1e-9:
            raise ValueError("Disconnected months in the rental index. Check the archive parts.")
        for row in augmented[i+1:]:
            ratio = row[i] / pivot[i]
            for j in range(i, size + 1):
                row[j] -= ratio * pivot[j]
    values = [0.0] * size
    for i in reversed(range(size)):
        row = augmented[i]
        values[i] = (row[-1] - sum(row[j] * values[j] for j in range(i+1, size))) / row[i]
    return values


def fit(groups, months):
    # For a group with monthly counts c, the de-meaned design contributes
    # diag(c) - outer(c, c) / sum(c). Single-month groups have no effect.
    matrix = [[0.0] * months for _ in range(months)]
    rhs = [0.0] * months
    counts = [0] * months
    for cells in groups.values():
        if len(cells) < 2:
            continue
        n = sum(c for c, _ in cells.values())
        mean = sum(y for _, y in cells.values()) / n
        for i, (ci, total) in cells.items():
            counts[i] += ci
            rhs[i] += total - ci * mean
            matrix[i][i] += ci
            for j, (cj, _) in cells.items():
                matrix[i][j] -= ci * cj / n
    # Fix Jan 2024 at zero to identify changes, then rebase for display.
    effects = [0.0] + solve([row[1:] for row in matrix[1:]], rhs[1:])
    return effects, counts


def level(result, positions):
    effects, counts = result
    n = sum(counts[i] for i in positions)
    return sum(counts[i] * effects[i] for i in positions) / n, n


def monthly(fitted, limit):
    rows = []
    for i, month in enumerate(MONTHS if limit else MONTHS[:-1]):
        row = {"month": month}
        for series in SERIES:
            result = fitted[series, limit]
            base, _ = level(result, (23, 24, 25))  # Dec 2025 to Feb 2026
            # The release stored seven decimals before rendering the five-decimal CSV.
            stored = float(f"{100 * math.exp(result[0][i] - base):.7f}")
            row[series + "_index"] = f"{stored:.5f}"
            row[series + "_observations"] = result[1][i]
        rows.append(row)
    return rows


def comparisons(fitted):
    periods = []
    for year in (2026, 2025, 2024):
        start = (year - 2024) * 12 + 5
        periods.append((0, f"Jun-Aug {year}", f"Sep-Nov {year}",
                        range(start, start+3), range(start+3, start+6)))
    periods.extend([
        (0, "Dec 2025-Feb 2026", "Sep-Nov 2026", range(23, 26), range(32, 35)),
        (0, "Sep-Nov 2025", "Sep-Nov 2026", range(20, 23), range(32, 35)),
        (0, "Aug 2026", "Nov 2026", [31], [34]),
        (0, "Oct 2026", "Nov 2026", [33], [34]),
    ])
    periods.extend((k, "Nov 2026", "Dec 2026", [34], [35]) for k in LIMITS if k)
    rows = []
    for series in SERIES:
        for limit, earlier, later, a, b in periods:
            x, n = level(fitted[series, limit], a)
            y, m = level(fitted[series, limit], b)
            rows.append({"series": series, "period": f"first {limit} days" if limit else "full",
                         "from": earlier, "to": later, "pct_change": round(100 * math.expm1(y-x), 3),
                         "earlier_observations": n, "later_observations": m})
    return rows


def index_tables(data):
    fitted = {key: fit(groups, 36 if key[1] else 35) for key, groups in data.groups.items()}
    full = monthly(fitted, 0)
    changes = []
    for older, later in zip(full, full[12:]):
        row = {"month": later["month"]}
        for series in SERIES:
            key = series + "_index"
            row["taza_" + series + "_yoy_pct"] = round(
                (float(later[key]) / float(older[key]) - 1) * 100, 3)
        changes.append(row)
    return {"indices.csv": full, "first-21-days.csv": monthly(fitted, 21),
            "rent-indices.csv": changes,
            "comparisons.csv": comparisons(fitted)}
