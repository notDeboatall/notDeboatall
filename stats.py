import re, datetime as dt, urllib.request

USER = "notDeboatall"
html = urllib.request.urlopen(f"https://github.com/users/{USER}/contributions").read().decode()

cells = {i: (d, int(l)) for d, i, l in re.findall(r'data-date="([\d-]+)" id="([\w-]+)" data-level="(\d)"', html)}
days = {}
for i, text in re.findall(r'<tool-tip[^>]*for="(contribution-day-component[\w-]+)"[^>]*>([^<]*)<', html):
    n = re.match(r"\s*(\d+)", text)
    date, level = cells[i]
    days[dt.date.fromisoformat(date)] = (int(n[1]) if n else 0, level)
if len(days) < 300:
    raise SystemExit("GitHub page format changed; keeping the old stats.svg")

order = sorted(days)
total = sum(c for c, _ in days.values())
active = sum(c > 0 for c, _ in days.values())
best = run = 0
for d in order:
    run = run + 1 if days[d][0] else 0
    best = max(best, run)
# An empty today does not break the streak yet
now, d = 0, order[-1]
if not days[d][0]:
    d -= dt.timedelta(1)
while d in days and days[d][0]:
    now, d = now + 1, d - dt.timedelta(1)

colors = ["#1C2140", "#3B3F8F", "#5B8CFF", "#4CC9F0", "#FFD23F"]
start = order[0] - dt.timedelta((order[0].weekday() + 1) % 7)
grid = "".join(
    f'<rect x="{33 + (d - start).days // 7 * 15.7:.1f}" y="{118 + (d - start).days % 7 * 15}" '
    f'width="12" height="12" rx="2" fill="{colors[days[d][1]]}"><title>{days[d][0]} contribution{"" if days[d][0] == 1 else "s"} on {d:%d %b %Y}</title></rect>' for d in order)
tiles = [(total, "contributions", "#FF9F45"), (active, "active days", "#6EE7A0"),
         (now, "day current streak", "#4CC9F0"), (best, "day best streak", "#E879F9")]
top = "".join(
    f'<text x="{138 + i * 208}" y="56" font-size="36" fill="{c}">{v}</text>'
    f'<text x="{138 + i * 208}" y="82" font-size="14" fill="#B8C2E0">{label}</text>'
    for i, (v, label, c) in enumerate(tiles))

open("stats.svg", "w").write(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 252" role="img" '
    f'aria-label="{total} contributions in the last year">'
    f'<style>text{{font-family:\'Courier New\',Consolas,monospace;font-weight:700;text-anchor:middle}}</style>'
    f'<rect width="900" height="252" rx="18" fill="#0D1021"/>{top}{grid}'
    f'<text x="450" y="241" font-size="12" fill="#8089AD">public contributions, last 12 months, updated {order[-1]:%d %b %Y}</text></svg>')
print(total, active, now, best)
