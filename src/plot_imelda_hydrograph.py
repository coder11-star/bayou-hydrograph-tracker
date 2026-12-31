from datetime import datetime
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import requests


def fetch_usgs_gage_height(site_code, start_dt, end_dt):
    """Fetch 15-min gage height (parameterCd=00065, in feet) from USGS NWIS."""
    url = "https://waterservices.usgs.gov/nwis/iv/"
    params = {
        "format": "json",
        "sites": site_code,
        "startDT": start_dt,
        "endDT": end_dt,
        "parameterCd": "00060",  # Gage height (ft); use "00060" for discharge (cfs)
        "siteStatus": "all",
    }
    resp = requests.get(url, params=params, timeout=60)
    resp.raise_for_status()
    data = resp.json()

    values = data["value"]["timeSeries"][0]["values"][0]["value"]
    times = [
        datetime.fromisoformat(v["dateTime"].replace("Z", "+00:00"))
        for v in values
    ]
    heights = [float(v["value"]) for v in values]
    return times, heights


# Tropical Storm Imelda window (Sep 17 - Sep 23, 2019)
start = "2019-09-17T00:00Z"
end = "2019-09-23T00:00Z"

print("Downloading USGS gage height for Buffalo Bayou (Imelda)...")
t_up, h_up = fetch_usgs_gage_height("08072600", start, end)
t_dn, h_dn = fetch_usgs_gage_height("08073600", start, end)

# Plot
fig, ax = plt.subplots(figsize=(12, 6))
ax.plot(
    t_up,
    h_up,
    label="Upstream: near Addicks (08072600)",
    color="#1f77b4",
    linewidth=2,
)
ax.plot(
    t_dn,
    h_dn,
    label="Downstream: W Belt Dr (08073600)",
    color="#d62728",
    linewidth=2,
)

ax.set_title(
    "Tropical Storm Imelda Storm Hydrograph — Buffalo Bayou (Sep 2019)",
    fontsize=14,
)
ax.set_ylabel("Discharge (cfs)")
ax.set_xlabel("Date (UTC)")
ax.grid(True, linestyle="--", alpha=0.5)
ax.legend()

ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
plt.xticks(rotation=30)
plt.tight_layout()

plt.savefig("assets/imelda_hydrograph.png", dpi=200)
print("Saved chart to assets/imelda_hydrograph.png!")
