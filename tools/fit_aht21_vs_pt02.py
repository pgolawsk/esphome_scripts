#!/usr/bin/env python3
"""Fit AHT21 (esp32-36f, Salon flat) raw readings against the GZAIR PT02 reference (BACKLOG #89).

usage: python tools/fit_aht21_vs_pt02.py <pt02.csv> <esp.csv|prom> [grid_minutes=15] [test_days=2]

  pt02.csv   HA history export: entity_id,state,last_changed (ISO); temperature/humidity entity
             picked by 'temp' / 'humid' in entity_id. A wide CSV (time + temp/humid columns) also works.
  esp.csv    ts,raw_t,raw_rh,chip_t (unix s), or the word `prom` to fetch it from Prometheus
             (prometheus.lan:9090, 1-min step) over the PT02 span. Raw = published - firmware offsets
             (FW_T_OFFSET / FW_RH_OFFSET below; must match the firmware running in that span).

Needs numpy + pandas (not in the project .venv): e.g. `uv venv /tmp/fitvenv && uv pip install
--python /tmp/fitvenv/bin/python numpy pandas`.
Output: alignment stats, deviation breakdown (day / 3-h block / driver correlations), T and RH model
tables with chronological holdout (train first, test last `test_days`), paired grid CSV next to pt02.csv.
"""
import json
import sys
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd

PROM = "http://prometheus.lan:9090"
NODE = "esp32-36f"
FW_T_OFFSET, FW_RH_OFFSET = -3.3, 8.5  # temp_hum_aht2x offsets set by Pawelo 20260116 (pre aba04b4)

pt_path, esp_path = sys.argv[1], sys.argv[2]
GRID = int(sys.argv[3]) if len(sys.argv) > 3 else 15
TEST_DAYS = float(sys.argv[4]) if len(sys.argv) > 4 else 2


def es(t):
    return 6.112 * np.exp(17.62 * t / (243.12 + t))


# ---------- load PT02 ----------
pt = pd.read_csv(pt_path)
cols = {c.lower(): c for c in pt.columns}
if "entity_id" in cols and "state" in cols:
    tcol = cols.get("last_changed") or cols.get("last_updated") or cols.get("time")
    pt = pt.rename(columns={cols["entity_id"]: "entity_id", cols["state"]: "state", tcol: "time"})
    pt["state"] = pd.to_numeric(pt["state"], errors="coerce")
    pt["time"] = pd.to_datetime(pt["time"], utc=True, format="mixed")
    pt = pt.dropna(subset=["state"])
    ents = pt["entity_id"].unique()
    print("PT02 entities:", list(ents))
    et = [e for e in ents if "temp" in e.lower()]
    eh = [e for e in ents if "humid" in e.lower()]
    assert len(et) == 1 and len(eh) == 1, f"ambiguous entities t={et} h={eh}"
    series = {"ref_t": pt[pt.entity_id == et[0]], "ref_rh": pt[pt.entity_id == eh[0]]}
    series = {k: v.set_index("time")["state"].sort_index() for k, v in series.items()}
else:
    tcol = next(c for c in pt.columns if "time" in c.lower() or "date" in c.lower())
    pt[tcol] = pd.to_datetime(pt[tcol], utc=True, format="mixed")
    pt = pt.set_index(tcol).sort_index()
    ct = next(c for c in pt.columns if "temp" in c.lower())
    ch = next(c for c in pt.columns if "humid" in c.lower())
    series = {"ref_t": pd.to_numeric(pt[ct], errors="coerce").dropna(),
              "ref_rh": pd.to_numeric(pt[ch], errors="coerce").dropna()}

for k, s in series.items():
    dt = s.index.to_series().diff().dt.total_seconds().div(60)
    print(f"{k}: n={len(s)} {s.index[0]} .. {s.index[-1]}  step(min) median={dt.median():.1f} "
          f"p90={dt.quantile(.9):.1f} max={dt.max():.0f}  resolution={np.min(np.diff(np.unique(s.values))) if s.nunique()>1 else 'n/a'}")

# ---------- load ESP ----------
def prom_series(sid, start, end):
    out = {}
    t = start
    while t < end:
        t2 = min(t + 10000 * 60, end)
        q = urllib.parse.urlencode({"query": f'esphome_sensor_value{{exported_node="{NODE}",id="{sid}"}}',
                                    "start": t, "end": t2, "step": 60})
        r = json.load(urllib.request.urlopen(f"{PROM}/api/v1/query_range?{q}", timeout=60))["data"]["result"]
        if r:
            out.update({int(a): float(b) for a, b in r[0]["values"]})
        t = t2 + 60
    return pd.Series(out)


if esp_path == "prom":
    start = int(min(s.index[0] for s in series.values()).timestamp())
    end = int(max(s.index[-1] for s in series.values()).timestamp())
    esp = pd.DataFrame({"raw_t": prom_series("salon_temperature", start, end) - FW_T_OFFSET,
                        "raw_rh": prom_series("salon_humidity", start, end) - FW_RH_OFFSET,
                        "chip_t": prom_series(f"salon_{NODE}_temperature", start, end)}).dropna()
    esp.index = pd.to_datetime(esp.index, unit="s", utc=True)
    print(f"Prometheus {NODE}: {len(esp)} rows")
else:
    esp = pd.read_csv(esp_path)
    esp["time"] = pd.to_datetime(esp["ts"], unit="s", utc=True)
    esp = esp.set_index("time").drop(columns="ts").sort_index()


# ---------- align: step function (HA records on change) -> time-weighted mean per grid cell ----------
def step_mean(s, idx, maxgap_h=6):
    """time-weighted mean of forward-filled step series over grid cells; NaN if last update older than maxgap."""
    fine = pd.date_range(idx[0], idx[-1] + pd.Timedelta(minutes=GRID), freq="1min")
    ff = s.reindex(s.index.union(fine)).ffill().reindex(fine)
    last = pd.Series(s.index, index=s.index).reindex(s.index.union(fine)).ffill().reindex(fine)
    age = (fine.to_series() - last).dt.total_seconds() / 3600
    ff[age > maxgap_h] = np.nan
    return ff.resample(f"{GRID}min").mean().reindex(idx)


grid = esp.resample(f"{GRID}min").mean().dropna()
grid["ref_t"] = step_mean(series["ref_t"], grid.index)
grid["ref_rh"] = step_mean(series["ref_rh"], grid.index)
d = grid.dropna().copy()
print(f"\npaired grid cells ({GRID} min): {len(d)}  span {d.index[0]} .. {d.index[-1]}")

# lag check (sensor thermal lag vs reference)
for lag in [-3, -2, -1, 0, 1, 2, 3]:
    r = d["raw_t"].shift(lag).corr(d["ref_t"])
    rh = d["raw_rh"].shift(lag).corr(d["ref_rh"])
    print(f"lag {lag*GRID:+4d} min: corr T {r:.3f}  RH {rh:.3f}")

d["dT"] = d["raw_t"] - d["ref_t"]
d["dRH"] = d["raw_rh"] - d["ref_rh"]
d["ref_vp"] = d["ref_rh"] * es(d["ref_t"])
d["raw_vp"] = d["raw_rh"] * es(d["raw_t"])
d["hour"] = d.index.tz_convert("Europe/Warsaw").hour

print("\n=== raw deviations (raw - PT02) ===")
print(d[["dT", "dRH"]].describe().round(2).T[["count", "mean", "std", "min", "50%", "max"]])
print(f"vapour pressure ratio raw/ref: mean {np.mean(d.raw_vp/d.ref_vp):.3f} sd {np.std(d.raw_vp/d.ref_vp):.3f}")
print("\nby day (Warsaw):")
print(d.groupby(d.index.tz_convert("Europe/Warsaw").date)[["dT", "dRH", "ref_t", "ref_rh", "chip_t"]].agg(["mean", "std"]).round(2))
print("\nby 3-hour block:")
print(d.groupby(d.hour // 3 * 3)[["dT", "dRH", "chip_t"]].agg(["mean", "std"]).round(2))
print("\ncorrelations of dT / dRH with drivers:")
for c in ["ref_t", "raw_t", "chip_t", "ref_rh", "raw_rh", "hour"]:
    print(f"  {c:7s}: dT r={d.dT.corr(d[c]):+.2f}   dRH r={d.dRH.corr(d[c]):+.2f}")

# ---------- train / test split (chronological) ----------
cut = d.index[-1] - pd.Timedelta(days=TEST_DAYS)
tr, te = d[d.index <= cut], d[d.index > cut]
print(f"\ntrain n={len(tr)} (..{cut}), test n={len(te)}")


def lsq(X, y):
    return np.linalg.lstsq(X, y, rcond=None)[0]


def ones(df):
    return np.ones(len(df))


T_MODELS = {
    "T0 none (raw)": (lambda df: np.zeros((len(df), 0)), lambda df, b: df.raw_t.values),
    "T1 const offset": (lambda df: ones(df)[:, None], lambda df, b: df.raw_t.values + b[0]),
    "T2 linear raw_t": (lambda df: np.c_[df.raw_t, ones(df)], lambda df, b: b[0] * df.raw_t + b[1]),
    "T3 raw_t + chip_t": (lambda df: np.c_[df.raw_t, df.chip_t, ones(df)],
                          lambda df, b: b[0] * df.raw_t + b[1] * df.chip_t + b[2]),
    "T4 quad raw_t": (lambda df: np.c_[df.raw_t ** 2, df.raw_t, ones(df)],
                      lambda df, b: b[0] * df.raw_t ** 2 + b[1] * df.raw_t + b[2]),
}


def fit_T(name):
    Xf, pred = T_MODELS[name]
    if name.startswith("T0"):
        return np.array([]), pred
    if name.startswith("T1"):
        return np.array([np.mean(tr.ref_t - tr.raw_t)]), pred
    return lsq(Xf(tr), tr.ref_t.values), pred


def scores(y, p):
    e = np.asarray(p) - np.asarray(y)
    return np.sqrt(np.mean(e ** 2)), np.mean(np.abs(e)), np.mean(e)


print("\n=== Temperature models (holdout = last %g days) ===" % TEST_DAYS)
print(f"{'model':22s} {'train RMSE':>10s} {'test RMSE':>10s} {'test MAE':>9s} {'test bias':>9s}  coeffs")
tfits = {}
for n in T_MODELS:
    b, pred = fit_T(n)
    tfits[n] = (b, pred)
    r_tr = scores(tr.ref_t, pred(tr, b))
    r_te = scores(te.ref_t, pred(te, b))
    print(f"{n:22s} {r_tr[0]:10.3f} {r_te[0]:10.3f} {r_te[1]:9.3f} {r_te[2]:+9.3f}  {np.round(b,4).tolist()}")


def rh_models(tname):
    b_t, pred_t = tfits[tname]
    tc = lambda df: np.asarray(pred_t(df, b_t))
    vp = lambda df: df.raw_rh.values * es(df.raw_t.values) / es(tc(df))
    return {
        "H0 none (raw)": (None, lambda df, b: df.raw_rh.values),
        "H1 additive": ("const", lambda df, b: df.raw_rh.values + b[0]),
        "H2 linear raw_rh": (lambda df: np.c_[df.raw_rh, ones(df)], lambda df, b: b[0] * df.raw_rh + b[1]),
        "H3 lin raw_rh+raw_t": (lambda df: np.c_[df.raw_rh, df.raw_t, ones(df)],
                                lambda df, b: b[0] * df.raw_rh + b[1] * df.raw_t + b[2]),
        "H4 VP rescale": (None, lambda df, b: vp(df)),
        "H5 VP + offset": ("vpconst", lambda df, b: vp(df) + b[0]),
        "H6 VP * gain": ("vpgain", lambda df, b: vp(df) * b[0]),
    }, vp


for tname in [n for n in tfits if not n.startswith("T0")]:
    models, vp = rh_models(tname)
    print(f"\n=== RH models (VP rescale uses corrected T from '{tname}') ===")
    print(f"{'model':22s} {'train RMSE':>10s} {'test RMSE':>10s} {'test MAE':>9s} {'test bias':>9s}  coeffs")
    for n, (Xf, pred) in models.items():
        if Xf is None:
            b = np.array([])
        elif Xf == "const":
            b = np.array([np.mean(tr.ref_rh - tr.raw_rh)])
        elif Xf == "vpconst":
            b = np.array([np.mean(tr.ref_rh - vp(tr))])
        elif Xf == "vpgain":
            v = vp(tr)
            b = np.array([np.sum(v * tr.ref_rh) / np.sum(v * v)])
        else:
            b = lsq(Xf(tr), tr.ref_rh.values)
        r_tr = scores(tr.ref_rh, pred(tr, b))
        r_te = scores(te.ref_rh, pred(te, b))
        print(f"{n:22s} {r_tr[0]:10.3f} {r_te[0]:10.3f} {r_te[1]:9.3f} {r_te[2]:+9.3f}  {np.round(b,4).tolist()}")

# oracle: VP rescale using the true reference temperature (pure RH-sensing error)
o = d.raw_rh * es(d.raw_t) / es(d.ref_t)
print(f"\noracle VP rescale with PT02 T: RMSE {np.sqrt(np.mean((o-d.ref_rh)**2)):.3f} bias {np.mean(o-d.ref_rh):+.3f}")
d.to_csv(pt_path.rsplit(".", 1)[0] + f"_paired_{GRID}min.csv")
