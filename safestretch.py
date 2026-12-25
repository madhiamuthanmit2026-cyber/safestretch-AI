"""SafeStretch AI prototype: rule-based speed-risk score per 100 m segment."""
import json, pandas as pd, numpy as np

cfg = json.load(open("config.json"))
W, B = cfg["weights"], cfg["bands"]
seg = pd.read_csv("data/segments.csv")
rec = pd.read_csv("data/speed_records.csv")

CTX_SCORE = {"village_entry": 1.0, "curve": 0.8, "junction": 0.7, "": 0.1}
FIX = {"village_entry": "Review village-entry warning sign; consider rumble strips",
       "curve": "Review chevrons and curve warning signs",
       "junction": "Review junction signs and approach markings",
       "": "Monitor"}

def score_segment(s):
    d = rec[rec.segment_id == s.segment_id]
    lim = s.speed_limit
    p85 = np.percentile(d.speed_kmh, 85)
    over = (d.speed_kmh > lim).mean()
    excess = min(1, max(0, p85 - lim) / 30)
    speed_excess = 0.5 * excess + 0.5 * over
    braking = min(1, d.harsh_brake.mean() / 0.3)
    context = CTX_SCORE.get(s.context if isinstance(s.context, str) else "", 0.1)
    day = d[d.period == "day"].speed_kmh.mean()
    night = d[d.period == "night"].speed_kmh.mean()
    night_gap = min(1, max(0, night - day) / 10)
    risk = 100 * (W["speed_excess"] * speed_excess + W["braking"] * braking
                  + W["road_context"] * context + W["night_gap"] * night_gap)
    band = "High" if risk >= B["high"] else "Moderate" if risk >= B["moderate"] else "Low"
    reasons = []
    if p85 > lim: reasons.append(f"85th-percentile speed {p85:.0f} km/h vs limit {lim}")
    if over > 0.5: reasons.append(f"{over:.0%} of vehicles over limit")
    if braking > 0.5: reasons.append("frequent harsh braking")
    if s.context == s.context and s.context: reasons.append(s.context.replace("_", " "))
    if night_gap > 0.5: reasons.append("faster at night")
    action = FIX.get(s.context if isinstance(s.context, str) else "", "Monitor") if band != "Low" else "Monitor"
    return pd.Series(dict(p85=round(p85, 1), pct_over=round(over, 2), risk=round(risk, 1),
                          band=band, reasons="; ".join(reasons), action=action))

out = pd.concat([seg, seg.apply(score_segment, axis=1)], axis=1)
out.to_csv("results.csv", index=False)
print(out[["segment_id", "context", "speed_limit", "p85", "pct_over", "risk", "band", "action"]]
      .sort_values("risk", ascending=False).to_string(index=False))

color = {"High": "red", "Moderate": "orange", "Low": "green"}
marks = "".join(
    f"L.circleMarker([{r.lat},{r.lon}],{{radius:11,color:'{color[r.band]}',fillOpacity:.8}}).addTo(m)"
    f".bindPopup(`<b>Segment {r.segment_id}: {r.band} ({r.risk})</b><br>{r.reasons}<br><i>Suggested review:</i> {r.action}`);\n"
    for r in out.itertuples())
html = f"""<html><head><meta charset=utf-8><title>SafeStretch AI</title>
<link rel=stylesheet href=https://unpkg.com/leaflet/dist/leaflet.css>
<script src=https://unpkg.com/leaflet/dist/leaflet.js></script></head><body style=margin:0>
<div style="padding:8px;font:14px sans-serif">SafeStretch AI - SIMULATED sample data. Scores are illustrative; authorities verify on site.</div>
<div id=map style="height:90vh"></div><script>
var m=L.map('map').setView([{out.lat.mean()},{out.lon.mean()}],16);
L.tileLayer('https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png',{{attribution:'OpenStreetMap contributors'}}).addTo(m);
{marks}</script></body></html>"""
open("dashboard.html", "w").write(html)
print("Wrote results.csv and dashboard.html")
