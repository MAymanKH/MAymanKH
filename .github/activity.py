"""Plot the last 12 complete calendar months and total contributions on the public profile."""
import re
from datetime import date, timedelta
from pathlib import Path
from urllib.request import urlopen

START_YEAR = 2021
FONT = "ui-monospace, 'SFMono-Regular', Menlo, Monaco, Consolas, 'Liberation Mono', monospace"


def contributions(year):
    url = f"https://github.com/users/MAymanKH/contributions?from={year}-01-01&to={year}-12-31"
    with urlopen(url, timeout=30) as response:
        calendar = response.read().decode()

    dates = re.findall(r'data-date="([0-9-]+)"[^>]* id="([^"]+)"', calendar)
    counts = dict(re.findall(r'<tool-tip [^>]*for="([^"]+)"[^>]*>(No|[0-9,]+) contributions? on ', calendar))
    return {
        date.fromisoformat(day): int(counts[key].replace(",", "").replace("No", "0"))
        for day, key in dates if key in counts
    }


today = date.today()
stop = today.replace(day=1)
start = stop.replace(year=stop.year - 1)

days = {}
for year in range(min(START_YEAR, start.year), today.year + 1):
    calendar = contributions(year)
    last_day = min(today - timedelta(days=1), date(year, 12, 31))
    expected = (last_day - date(year, 1, 1)).days + 1
    if sum(d.year == year and d <= last_day for d in calendar) != expected:
        raise ValueError(f"Incomplete GitHub contribution calendar for {year}")
    days.update(calendar)

total_contributions = sum(days.values())
active_days = [d for d, count in days.items() if count > 0]
first_active = min(active_days) if active_days else start

months = {}
day = start
while day < stop:
    month = day.replace(day=1)
    months[month] = months.get(month, 0) + days[day]
    day += timedelta(days=1)

W, H = 640, 174
DIV_X = 166
X0, X_STEP = 220, 36
X_END = X0 + 11 * X_STEP
BASE_Y = 140
STEP_Y = 23

totals = list(months.values())
step = max(10, ((max(totals) + 39) // 40) * 10)
points = [(X0 + i * X_STEP, BASE_Y - round(total * STEP_Y / step)) for i, total in enumerate(totals)]
line = " ".join(f"{x},{y}" for x, y in points)
date_range = f"{start:%b %Y} – {max(months):%b %Y}"

svg = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="GitHub activity ({date_range}): {total_contributions:,} total contributions since {first_active:%b %Y}">',
    '  <title>Public GitHub activity</title>',
    f'  <rect x="1" y="1" width="{W-2}" height="{H-2}" fill="#171427" stroke="#77536e" stroke-width="2"/>',
    f'  <line x1="{DIV_X}" y1="16" x2="{DIV_X}" y2="{H-16}" stroke="#342845" stroke-width="1"/>',
    f'  <g font-family="{FONT}" text-anchor="middle">',
    f'    <text x="{DIV_X//2}" y="78" fill="#9decda" font-size="25" font-weight="700">{total_contributions:,}</text>',
    f'    <text x="{DIV_X//2}" y="98" fill="#f5a9b8" font-size="11.5">Total contributions</text>',
    f'    <text x="{DIV_X//2}" y="114" fill="#bfb0ee" font-size="10.5">{first_active:%b %Y} – {today:%b %Y}</text>',
    '  </g>',
    f'  <g font-family="{FONT}" font-size="11" fill="#bfb0ee">',
    f'    <text x="184" y="26" fill="#9decda" font-weight="700" font-size="13">Monthly contributions</text>',
    f'    <text x="{W-18}" y="26" text-anchor="end" font-size="11">{date_range}</text>',
]

for i in range(5):
    y = BASE_Y - i * STEP_Y
    stroke = "#473755" if i == 0 else "#2d2340"
    svg.append(f'    <path d="M214 {y}H{W-18}" stroke="{stroke}"/>')
    svg.append(f'    <text x="208" y="{y + 4}" text-anchor="end" font-size="10.5">{i * step}</text>')

svg.append(f'    <polygon points="{X0},{BASE_Y} {line} {X_END},{BASE_Y}" fill="#9decda" opacity=".1"/>')
svg.append(f'    <polyline points="{line}" fill="none" stroke="#9decda" stroke-width="2.2"/>')

for (month, count), (x, y) in zip(months.items(), points):
    svg.append(f'    <text x="{x}" y="{y - 11}" font-size="10" text-anchor="middle" fill="#e6edf3" stroke="#171427" stroke-width="3" paint-order="stroke">{count}</text>')
    svg.append(f'    <rect x="{x - 3}" y="{y - 3}" width="6" height="6" fill="#f5a9b8"/>')
    svg.append(f'    <text x="{x}" y="159" text-anchor="middle" font-size="10.5">{month:%b}</text>')

svg.append('  </g>\n</svg>\n')
Path("assets/activity.svg").write_text("\n".join(svg))
