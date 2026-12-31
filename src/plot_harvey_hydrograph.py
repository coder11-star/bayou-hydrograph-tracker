import time
from datetime import datetime
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import requests


def fetch_usgs_discharge(site_code, start_dt, end_dt):
    """Fetch 15-min discharge (parameterCd=00060, in cfs) from USGS NWIS."""
    url = "https://waterservices.usgs.gov/nwis/iv/"
    params = {
        "format": "json",
        "sites": site_code,
        "startDT": start_dt,
        "endDT": end_dt,
        "parameterCd": "00060",  # Discharge (cfs)
        "siteStatus": "all",
    }

    for attempt in range(1, 6):
        try:
            resp = requests.get(url, params=params, timeout=60)
            resp.raise_for_status()
            data = resp.json()
            break
        except requests.exceptions.RequestException as e:
            if attempt == 5:
                raise
            print(f"Attempt {attempt} failed ({e}). Retrying in 3s...")
            time.sleep(3)

    values = data["value"]["timeSeries"][0]["values"][0]["value"]
    times = [
        datetime.fromisoformat(v["dateTime"].replace("Z", "+00:00"))
        for v in values
    ]
    discharges = [float(v["value"]) for v in values]
    return times, discharges


# Hurricane Harvey window (Aug 25 - Sep 2, 2017)
start = "2017-08-25T00:00Z"
end = "2017-09-02T00:00Z"

print("Downloading USGS discharge for Buffalo Bayou (Harvey)...")
t_up, q_up = fetch_usgs_discharge("08072600", start, end)
t_dn, q_dn = fetch_usgs_discharge("08073600", start, end)

# Plot
fig, ax = plt.subplots(figsize=(12, 6))
ax.plot(
    t_up,
    q_up,
    label="Upstream: near Addicks (08072600)",
    color="#1f77b4",
    linewidth=2,
)
ax.plot(
    t_dn,
    q_dn,
    label="Downstream: W Belt Dr (08073600)",
    color="#d62728",
    linewidth=2,
)

ax.set_title(
    "Hurricane Harvey Storm Hydrograph — Buffalo Bayou (Aug 2017)",
    fontsize=14,
)
ax.set_ylabel("Discharge (cfs)")
ax.set_xlabel("Date (UTC)")
ax.grid(True, linestyle="--", alpha=0.5)
ax.legend()

ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
plt.xticks(rotation=30)
plt.tight_layout()

plt.savefig("assets/harvey_hydrograph.png", dpi=200)
print("Saved chart to assets/harvey_hydrograph.png!")
