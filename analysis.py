# Evaluation of width and hydraulic diameter models for silicon etch depth.
"""Reproduce the UDRIE comparison offline. All dimensions are in micrometers."""
import csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"
OUT.mkdir(exist_ok=True)
with (ROOT / "observations.csv").open(encoding="utf8") as f:
    records = list(csv.DictReader(f))
data = {r["id"]: r for r in records}
assert len(records) == len(data) == 30
assert all(None not in r and r["process"] == "ramped" for r in records)
for r in records:
    if r["source"] == "Fig 7":
        assert r["role"] == "excluded" and r["time_min"] == ">130"
        assert round(5+(int(r["x_px"])-153.5)*100/429) == int(r["width_or_diameter_um"])
        assert round(450+(365-int(r["y_px"]))*350/320) == int(r["depth_um"])

def effective(r, model):
    """Use Dh/2 so the long-slot limit is exactly width."""
    w = float(r["width_or_diameter_um"])
    if model == "width" or r["shape"] == "long":
        return w
    if r["shape"] == "hole":
        return w/2
    assert r["shape"] == "rectangle"
    length = float(r["length_um"])
    return w*length/(w+length)

# A 150-minute fit exists only if the caption and text of Fig. 4 are correct.
train = [r for r in records if r["role"] == "conditional_fit"]
assert len(train) == 6 and all(r["source"] == "Fig 4" and r["shape"] == "long"
                               and r["relation"] == "point" for r in train)
w = np.array([effective(r,"width") for r in train])
z = np.array([float(r["depth_um"]) for r in train])
assert np.array_equal(w,[effective(r,"Dh") for r in train])
X = np.column_stack([np.ones(len(w)), np.log(w)])
pinv = np.linalg.pinv(X)
coef = pinv @ z
assert coef[1] > 0
print("Intercept, log slope", coef, "training RMSE", np.sqrt(np.mean((X@coef-z)**2)))

ids = ["T15","H15","H25","R8"]
models = ["width","Dh"]
assert not set(ids).intersection(r["id"] for r in train)
p = {}
rows = []
for key in ids:
    r = data[key]
    for model in models:
        v = effective(r,model)
        features = np.array([1., np.log(v)])
        pred = p[key,model] = float(features @ coef)
        # Exact worst case for independently perturbed labels under linear OLS.
        half = np.abs(features @ pinv) @ np.array([float(t["reading_halfwidth_um"]) for t in train])
        extrap = not w.min() <= v <= w.max()
        err = ""
        if r["relation"] == "point":
            err = round(pred-float(r["depth_um"]),3)
            check = "point"
        elif r["relation"] == ">":
            check = "above_threshold" if pred > float(r["depth_um"]) else "at_or_below_threshold"
        else:
            assert r["relation"] == "deeper_than"
            check = "correct_order" if pred > p[r["reference"],model] else "wrong_order"
        rows.append([key,model,round(v,4),extrap,round(pred,3),round(half,3),err,check])
        print(rows[-1])
with (OUT/"predictions.csv").open("w",newline="",encoding="utf8") as f:
    wr = csv.writer(f,lineterminator="\n")
    wr.writerow("id model effective_um extrapolation predicted_um label_sensitivity_um signed_error_um check".split())
    wr.writerows(rows)

assert data["T15"]["relation"] == data["H25"]["relation"] == ">"
hole = float(data["H15"]["depth_um"])
gap = float(data["T15"]["depth_um"])-hole
assert gap == 107 and not data["R8"]["depth_um"]
assert all(p["R8",m] < p["H15",m] for m in models)
assert p["T15","width"] == p["H15","width"]
print("Reported trench minus hole exceeds", gap, "um at printed values")
for m in models:
    print(m, "rectangle minus hole", round(p["R8",m]-p["H15",m],2))
# Alternative interpolation only for inputs bracketed by the trench observations.
print("Linear interpolation for H15 using Dh/2",np.interp(effective(data["H15"],"Dh"),w,z))

navy,blue,orange = "#152f45","#007a78","#ba501e"
fig,ax = plt.subplots(figsize=(10,5.35))
fig.subplots_adjust(left=.224,right=.966,top=.736,bottom=.255)
fig.text(.036,.911,"Feature Geometry and Silicon Etch Depth",weight="bold",color=navy,size=19)
fig.text(.036,.845,"Ramped silicon DRIE   /   150 min assumed for Fig. 4   /   Nominal mask dimensions",color=navy,size=11)
ax.set(xlim=(390,608),ylim=(-.55,3.55),xticks=range(400,601,25))
ax.set_yticks([3,2,1,0],["15 µm long trench","15 µm hole","25 µm hole","8 × 50 µm trench"])
ax.set_xlabel("Depth (µm)",labelpad=8)
ax.tick_params(length=0,pad=8,colors=navy)
ax.grid(axis="x",color="#e2e9ee")
for spine in ax.spines.values():
    spine.set_visible(False)
for i,key in enumerate(ids):
    y = 3-i
    r = data[key]
    if i%2==0:
        ax.axhspan(y-.48,y+.48,color="#f3f7f9",zorder=-2)
    q = float(r["depth_um"] or hole)
    if r["relation"] == "point":
        ax.plot(q,y,"o",color=navy,ms=7)
        ax.text(q-3,y,"413",ha="right",va="center",color=navy,weight="bold")
    else:
        ax.annotate("",xy=(q+13,y),xytext=(q,y),arrowprops=dict(arrowstyle="->",color=navy,lw=1.6))
        ax.plot(q,y,"o",color=navy,mfc="white",ms=5)
        ax.text(q-3,y,">"+str(int(q)) if key!="R8" else "Deeper",ha="right",va="center",color=navy)
    for m,dy,color,marker in zip(models,[.26,-.26],[orange,blue],["s","D"]):
        val = p[key,m]
        ax.plot(val,y+dy,marker,color=color,ms=6)
        extra = effective(r,m)>w.max()
        ax.text(val+3,y+dy,f"{val:.1f}"+("*" if extra else ""),va="center",color=color,fontsize=9)
handles = [Line2D([],[],marker=k,color=c,ls="",label=s) for k,c,s in
           [("o",navy,"Reported depth"),("s",orange,"Width only"),("D",blue,"Hydraulic diameter")]]
fig.legend(handles=handles,loc="upper left",bbox_to_anchor=(.025,.817),ncol=3,frameon=False,fontsize=10)
fig.text(.04,.112,"Open arrows mark lower limits. The short trench is reported only as deeper than the 15 µm hole.",size=10,color=navy)
fig.text(.04,.055,"* Outside the 2–10 µm calibration range. Figure 4 gives conflicting times of 150 and 180 min.",size=10,color=navy)
fig.savefig(OUT/"depth.png",dpi=190)
plt.close(fig)
