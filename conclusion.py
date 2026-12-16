# Generation of the silicon etch geometry research note.
"""Generate the one-page research note after analysis.py."""
import csv
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
from reportlab.lib.colors import HexColor

root = Path(__file__).resolve().parent
with (root/"results/predictions.csv").open(encoding="utf8") as f:
    p = {(r["id"],r["model"]):float(r["predicted_um"]) for r in csv.DictReader(f)}
a,b = p["H15","width"],p["H15","Dh"]
c = Canvas(str(root/"conclusion.pdf"),pagesize=(612,792),invariant=1)
c.setTitle("Depth transfer in ramped silicon DRIE")
c.setAuthor("Michael Lotwin")
ink,teal,gray = "#152F45","#006F6B","#40586B"
def line(x,y,s,size=10.7,font="Helvetica",color=ink):
    c.setFillColor(HexColor(color))
    c.setFont(font,size)
    assert c.stringWidth(s,font,size) <= 574-x
    c.drawString(x,y,s)
def paragraph(y,title,s):
    line(42,y,title,12,"Helvetica-Bold",teal)
    y -= 19
    for t in simpleSplit(s,"Helvetica",10.7,526):
        line(42,y,t)
        y -= 15
    return y-15

line(42,754,"PROCESS ENGINEERING    /    SILICON DRIE                                      RESEARCH NOTE     01",10,"Helvetica-Bold",teal)
line(42,716,"Feature Geometry and Silicon Etch Depth",25,"Helvetica-Bold")
y=paragraph(684,"A same-width comparison rules out a universal width curve",
    "At 150 min with ramped parameters, a 15 µm trench exceeded 520 µm in depth. The 15 µm hole reached 413 µm (p. 702 and Fig. 8). The gap exceeds 107 µm at the printed values. Any width-only rule predicts a tie. The paper does not establish identical surroundings or a common wafer, so this difference cannot be assigned to opening shape alone.")
y=paragraph(y,"A conditional fit reduces one error",
    "The six 2-10 µm long trenches in Fig. 4 define a log-linear depth curve. Its caption and text give 150 min, but the image says 180 min. The estimates below assume 150 min. If the image is correct, the paper provides no matched calibration curve. The separate 1 mm wafer series in Fig. 7 ran for >130 min.")
y -= 7
c.setFillColor(HexColor("#EAF2F4"))
c.rect(42,y-64,528,83,stroke=0,fill=1)
for i,row in enumerate([("Opening","Reported","Width only","Hydraulic"),
    ("15 µm hole","413",f"{a:.1f}*",f"{b:.1f}"),
    ("25 µm hole",">500",f"{p['H25','width']:.1f}*",f"{p['H25','Dh']:.1f}*"),
    ("8 × 50 µm trench","Deeper than 15 µm hole",f"{p['R8','width']:.1f}",f"{p['R8','Dh']:.1f}")]):
    for x,t in zip([52,206,390,485],row):
        line(x,y-18*i,t,10,"Helvetica-Bold" if not i else "Helvetica")
line(42,y-79,"Depths in µm.  * Extrapolation. The 580.2 µm projection exceeds the 550 µm wafer thickness.",9.6,"Helvetica",gray)
y=paragraph(y-105,"Both models reverse the short-trench ordering",
    f"Hydraulic diameter reduces the 15 µm hole overprediction from {a-413:.1f} to {b-413:.1f} µm. Only one hole has a numerical depth. For the 25 µm hole, a lower bound cannot establish an error. For the rectangle, half the hydraulic diameter is 6.90 µm versus 7.50 µm for the smaller hole. Both increasing curves put the rectangle shallower, opposite the reported order. This rank failure is independent of the fitted slope magnitude.")
y=paragraph(y,"A controlled test of shape and loading",
    "Cross a 15 µm hole, a 15 × 50 µm slot, a 15 × 1200 µm trench and the 8 × 50 µm rectangle with 5% and 15% exposed area in 2 mm square cells. Adjust dummy openings for each target. Randomize cells within wafer-position blocks, measure mask dimensions and section through feature centers after one ramped run. Use a thick wafer to avoid breakthrough.")
y=paragraph(y,"Decision criterion",
    "If equal-width depth differences lie within a predeclared ±10 µm equivalence margin at both loadings while changing fill shifts depth materially, reject a practically important shape effect at this scale. A persistent deeper 8 × 50 µm rectangle at equal fill rejects the monotone hydraulic rule specifically.")
assert y>44,y
line(42,38,"Tang, Sandoughsaz & Najafi   /   IEEE MEMS 2017, pp. 700-703   /   Figs. 4, 6-8 and p. 702",9.4,"Helvetica",gray)
c.linkURL("https://engineering.purdue.edu/oxidemems/conferences/mems2017/PDFs/Papers/pg0700.pdf",(42,33,550,50))
c.save()
