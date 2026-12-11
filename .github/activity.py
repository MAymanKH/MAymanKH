"""Plot the last 12 complete calendar months on the public profile."""
import re
from datetime import date, timedelta
from pathlib import Path
from urllib.request import urlopen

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


stop = date.today().replace(day=1)
start = stop.replace(year=stop.year - 1)
days = {}
for year in range(start.year, (stop - timedelta(days=1)).year + 1):
    days.update(contributions(year))

months = {}
day = start
while day < stop:
    month = day.replace(day=1)
    months[month] = months.get(month, 0) + days.get(day, 0)
    day += timedelta(days=1)

totals = list(months.values())
step = max(10, ((max(totals) + 39) // 40) * 10)
points = [(55 + i * 52, 167 - round(total * 32 / step)) for i, total in enumerate(totals)]
line = " ".join(f"{x},{y}" for x, y in points)
svg = ['''<svg xmlns="http://www.w3.org/2000/svg" width="652" height="206" viewBox="0 0 652 206">
  <title>Public GitHub contributions by month</title>
  <rect x="1" y="1" width="650" height="204" fill="#171427" stroke="#77536e" stroke-width="2"/>
  <g font-family="monospace" font-size="12" fill="#bfb0ee">
    <text x="18" y="23" fill="#9decda" font-weight="bold" font-size="14">Monthly contributions</text>''']
svg.append(f'    <text x="631" y="23" text-anchor="end">{start:%b %Y} – {max(months):%b %Y}</text>')
for i in range(5):
    y = 167 - i * 32
    svg.append(f'    <path d="M55 {y}H627" stroke="#473755"/>')
    svg.append(f'    <text x="43" y="{y+4}" text-anchor="end">{i*step}</text>')
svg.append(f'    <polygon points="55,167 {line} 627,167" fill="#9decda" opacity=".1"/>')
svg.append(f'    <polyline points="{line}" fill="none" stroke="#9decda" stroke-width="2.5"/>')
for month, (x, y) in zip(months, points):
    svg.append(f'    <rect x="{x-3}" y="{y-3}" width="6" height="6" fill="#f5a9b8"/>')
    svg.append(f'    <text x="{x}" y="188" text-anchor="middle">{month:%b}</text>')
svg.append("  </g>\n</svg>\n")
Path("assets/activity.svg").write_text("\n".join(svg))
