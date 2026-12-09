#!/usr/bin/env python3
"""Build an evidence-led SRE storm-test PowerPoint."""
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR

OUT = Path(__file__).parent / "dist" / "golden-path-sre-storm-review.pptx"
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

BG = RGBColor(11, 18, 32)
PANEL = RGBColor(22, 33, 52)
PANEL2 = RGBColor(28, 43, 65)
WHITE = RGBColor(239, 245, 250)
MUTED = RGBColor(160, 176, 195)
TEAL = RGBColor(48, 211, 190)
AMBER = RGBColor(255, 190, 92)
RED = RGBColor(255, 105, 117)
BLUE = RGBColor(105, 166, 255)
GREEN = RGBColor(112, 218, 153)

def rect(slide, x, y, w, h, fill=PANEL, line=None, radius=True):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = fill
    sh.line.fill.background() if line is None else None
    if line:
        sh.line.color.rgb = line; sh.line.width = Pt(1)
    if radius:
        sh.adjustments[0] = 0.12
    return sh

def textbox(slide, x, y, w, h, text, size=16, color=WHITE, bold=False,
            font="Aptos", align=None, valign=MSO_ANCHOR.TOP, margin=0.06):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame; tf.clear(); tf.word_wrap = True
    tf.margin_left = Inches(margin); tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin); tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]
    if align is not None: p.alignment = align
    p.space_after = Pt(0)
    r = p.add_run(); r.text = text
    r.font.name = font; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color
    return box

def line(slide, x1, y1, x2, y2, color=MUTED, width=1.5):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color; c.line.width = Pt(width)
    return c

def base(title, kicker="GOLDEN PATH SRE  /  STORM EXERCISE", subtitle=None):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid(); s.background.fill.fore_color.rgb = BG
    textbox(s, .55, .28, 12.2, .25, kicker, 9, TEAL, True)
    textbox(s, .55, .67, 12.2, .55, title, 27, WHITE, True)
    if subtitle: textbox(s, .58, 1.28, 12.0, .35, subtitle, 12, MUTED)
    line(s, .58, 7.08, 12.75, 7.08, PANEL2, 1)
    textbox(s, .6, 7.12, 8, .18, "Engineering review • 9 December 2026 • Lab evidence, not a production capacity claim", 8, MUTED)
    textbox(s, 12.15, 7.10, .55, .2, f"{len(prs.slides):02d}", 8, MUTED, align=PP_ALIGN.RIGHT)
    return s

def bullet_list(slide, x, y, w, items, size=15, gap=.55, color=WHITE):
    for i, item in enumerate(items):
        yy = y + i*gap
        rect(slide, x, yy+.09, .09, .09, TEAL, radius=False)
        textbox(slide, x+.22, yy, w-.22, gap-.05, item, size, color)

def metric(slide, x, y, w, label, value, note, accent=TEAL):
    rect(slide, x, y, w, 1.25)
    rect(slide, x, y, .06, 1.25, accent, radius=False)
    textbox(slide, x+.2, y+.12, w-.35, .22, label.upper(), 9, MUTED, True)
    textbox(slide, x+.2, y+.38, w-.35, .48, value, 25, accent, True)
    textbox(slide, x+.2, y+.91, w-.35, .22, note, 9, MUTED)

def node(slide, x, y, w, title, sub, accent=TEAL):
    rect(slide, x, y, w, .9, PANEL, accent)
    textbox(slide, x+.08, y+.12, w-.16, .28, title, 13, accent, True, align=PP_ALIGN.CENTER)
    textbox(slide, x+.08, y+.48, w-.16, .25, sub, 9, MUTED, align=PP_ALIGN.CENTER)

# 1 — cover
s = prs.slides.add_slide(prs.slide_layouts[6])
s.background.fill.solid(); s.background.fill.fore_color.rgb = BG
rect(s, 8.55, 0, 4.78, 7.5, PANEL, radius=False)
textbox(s, .8, .75, 6.8, .3, "GOLDEN PATH SRE  /  ENGINEERING REVIEW", 10, TEAL, True)
textbox(s, .8, 1.65, 7.3, 1.55, "When the dependency\\ngoes dark", 34, WHITE, True)
textbox(s, .85, 3.55, 6.9, .85, "Storm load-test results, SLO impact, Kubernetes response and the resilience lessons.", 18, MUTED)
textbox(s, .85, 5.65, 6.5, .3, "9 DECEMBER 2026  •  BOOKINGS AVAILABILITY API", 10, TEAL, True)
# decorative signal bars
for i, h in enumerate([.7, 1.25, .95, 2.05, 1.45, 2.75, 1.9, 3.4]):
    rect(s, 8.95+i*.48, 5.7-h, .22, h, TEAL if i in (0,1,2) else (RED if i in (4,5) else BLUE), radius=False)
textbox(s, 9.0, 1.0, 3.7, .5, "69.25%", 35, RED, True)
textbox(s, 9.05, 1.65, 3.5, .35, "good requests during storm", 13, WHITE)
textbox(s, 9.05, 2.55, 3.5, .3, "99.85% target", 15, TEAL, True)
textbox(s, 9.05, 3.05, 3.5, .8, "A fast failure is still a failure for the customer.", 16, WHITE)
line(s, .8, 7.08, 12.7, 7.08, PANEL2)
textbox(s, .8, 7.13, 8, .18, "Evidence-led review • synthetic dependency outage • constrained single-node lab", 8, MUTED)

# 2 — executive readout
s = base("Executive readout", subtitle="The service stayed relatively quick for many requests, but customer-visible availability missed the objective by a wide margin.")
metric(s,.65,1.9,2.85,"Good requests","69.25%","Target: 99.85%",RED)
metric(s,3.7,1.9,2.85,"HTTP failures","30.69%","k6 request failure rate",RED)
metric(s,6.75,1.9,2.85,"p95 latency","39.54 ms","p99: 165.56 ms",TEAL)
metric(s,9.8,1.9,2.85,"Client retries","13,584","Retries observed by k6",AMBER)
rect(s,.65,3.55,12,2.35,PANEL)
textbox(s,.95,3.82,11.3,.35,"What this means",17,TEAL,True)
bullet_list(s,1.0,4.35,11.0,[
 "Availability—not typical latency—was the dominant customer impact in this run.",
 "The circuit breaker limits dependency pressure, but fast 503 responses still count as bad SLI events.",
 "The run demonstrates failure behaviour and observability; it does not validate production peak capacity."
],14,.48)

# 3 — architecture
s = base("System under test", subtitle="A deliberately small service path with a synthetic downstream dependency and a full observability stack.")
node(s,.65,2.2,1.75,"k6 load","in-cluster job",AMBER)
node(s,2.85,2.2,2.05,"Availability API","FastAPI • 3–5 pods",TEAL)
node(s,5.45,2.2,1.9,"Circuit breaker","150 ms timeout",BLUE)
node(s,7.9,2.2,2.0,"Venue capacity","fake dependency",RED)
node(s,10.45,2.2,2.0,"PostgreSQL","holds + availability",GREEN)
for a,b in [(2.4,2.85),(4.9,5.45),(7.35,7.9)]:
    line(s,a,2.65,b,2.65,TEAL,2)
line(s,9.9,2.65,10.45,2.65,GREEN,2)
textbox(s,8.0,3.23,2.0,.25,"dependency calls",9,MUTED,align=PP_ALIGN.CENTER)
rect(s,.75,4.25,11.8,1.55,PANEL)
textbox(s,1.0,4.5,2.0,.3,"OBSERVABILITY",11,TEAL,True)
for i,(t,d) in enumerate([("Prometheus","metrics + SLO rules"),("Grafana","SLO dashboard"),("Alertmanager","burn-rate alerts"),("OTel + Tempo","traces")]):
    xx=3.0+i*2.25
    textbox(s,xx,4.45,2.0,.3,t,12,WHITE,True)
    textbox(s,xx,4.88,2.05,.35,d,9,MUTED)
textbox(s,.85,6.2,11.6,.35,"One K3s node • AlmaLinux • approximately 4–5 GiB RAM • synthetic capacity service",11,AMBER,True)

# 4 — experiment design
s = base("Storm scenario and test design", subtitle="The test injects a reproducible dependency outage while client traffic continues.")
phases=[("0–3 min","Normal traffic","~70 req/s baseline",TEAL),("3–4 min","Capacity outage","60 seconds • aggressive retries",RED),("4–12 min","Recovery","dependency restored; observe recovery",GREEN)]
for i,(t,h,d,c) in enumerate(phases):
    x=.8+i*4.1
    rect(s,x,2.0,3.65,1.55,PANEL,c)
    textbox(s,x+.2,2.2,3.2,.25,t,11,c,True)
    textbox(s,x+.2,2.62,3.2,.32,h,17,WHITE,True)
    textbox(s,x+.2,3.12,3.2,.28,d,10,MUTED)
    if i<2: line(s,x+3.7,2.78,x+4.0,2.78,c,2)
rect(s,.8,4.15,11.8,1.55,PANEL)
textbox(s,1.05,4.4,3,.3,"TEST MECHANICS",11,TEAL,True)
bullet_list(s,1.1,4.85,10.8,[
 "k6 constant-arrival traffic; the storm profile enables up to two immediate client retries on 5xx.",
 "SLI sample is good only when status is below 500 and response time is below 300 ms.",
 "Configured SLO threshold: 99.85% good requests."
],12,.38)

# 5 — outcome
s = base("Storm outcome: availability missed the SLO", subtitle="Client-side measurements from the 9 December 2026 storm run.")
metric(s,.7,1.9,2.8,"Total HTTP requests","66,236","~91.99 req/s",BLUE)
metric(s,3.65,1.9,2.8,"Good SLI samples","45,873","of 66,234",RED)
metric(s,6.6,1.9,2.8,"p99 latency","165.56 ms","maximum: 2.23 s",TEAL)
metric(s,9.55,1.9,2.8,"Dropped iterations","33","k6 could not start all",AMBER)
# horizontal bar target vs observed
textbox(s,.9,3.65,3.2,.3,"Good-request ratio",13,WHITE,True)
rect(s,.95,4.25,10.9,.42,PANEL2)
rect(s,.95,4.25,10.9*.6925,.42,RED,radius=False)
line(s,.95+10.9*.9985,4.1,.95+10.9*.9985,4.85,TEAL,2)
textbox(s,.95,4.85,3.2,.25,"Observed 69.25%",11,RED,True)
textbox(s,9.7,4.85,2.4,.25,"Target 99.85%",11,TEAL,True,align=PP_ALIGN.RIGHT)
textbox(s,.95,5.55,11,.5,"The run failed its configured SLO threshold. The low p95/p99 values do not cancel out failed requests.",14,WHITE,True)

# 6 — latency vs availability
s = base("Why latency alone gives the wrong impression", subtitle="Averages and percentiles describe response time for measured requests; they do not describe whether the request succeeded.")
# latency column cards
metric(s,.85,2.0,3.5,"p95","39.54 ms","95% completed within this",TEAL)
metric(s,4.9,2.0,3.5,"p99","165.56 ms","99% completed within this",TEAL)
metric(s,8.95,2.0,3.5,"max","2.23 s","long tail still present",AMBER)
rect(s,.85,3.8,11.6,1.65,PANEL)
textbox(s,1.15,4.08,2.2,.3,"AVAILABILITY",11,RED,True)
textbox(s,3.15,4.0,8.8,.85,"30.69% HTTP failures; only 69.25% of SLI samples were good.",20,WHITE,True)
textbox(s,.95,5.85,11.2,.45,"SRE lesson: always present success rate and latency together, segmented by endpoint and dependency outcome.",13,MUTED)

# 7 — retries and breaker
s = base("Retry amplification and the circuit breaker", subtitle="The design protects the dependency, but the customer still sees a failed availability request.")
rect(s,.75,1.95,5.55,3.45,PANEL)
textbox(s,1.05,2.22,4.9,.3,"CLIENT BEHAVIOUR",12,AMBER,True)
textbox(s,1.05,2.72,4.8,.7,"13,584",30,AMBER,True)
textbox(s,1.05,3.42,4.8,.35,"client retries recorded",13,WHITE)
bullet_list(s,1.1,4.0,4.8,["Immediate retries; no backoff or jitter.","Retry-After is ignored in this exercise."],12,.52)
rect(s,6.75,1.95,5.55,3.45,PANEL)
textbox(s,7.05,2.22,4.9,.3,"SERVER-SIDE PROTECTION",12,TEAL,True)
bullet_list(s,7.1,2.85,4.8,[
 "150 ms dependency timeout; no internal retry.",
 "Breaker opens after 5 consecutive failures.",
 "Open breaker returns fast 503 + Retry-After: 5.",
 "Half-open trial checks dependency recovery."
],12,.55)
textbox(s,.9,5.85,11.5,.55,"A circuit breaker is load shedding, not a substitute for a customer-facing fallback or a client retry policy.",15,WHITE,True)

# 8 — Kubernetes response
s = base("Kubernetes response and what it proves", subtitle="Observed configuration and runtime events from the lab; autoscaling is not the same as dependency resilience.")
metric(s,.75,1.9,2.75,"HPA minimum","3 pods","maximum: 5",BLUE)
metric(s,3.65,1.9,2.75,"CPU target","70%","of CPU request",TEAL)
metric(s,6.55,1.9,2.75,"Scale-up policy","+2 pods","per 60 seconds",AMBER)
metric(s,9.45,1.9,2.75,"Scale-down","300 s","stabilization window",GREEN)
rect(s,.8,3.55,11.7,2.15,PANEL)
textbox(s,1.1,3.82,10.8,.3,"Observed during investigation",14,TEAL,True)
bullet_list(s,1.15,4.28,10.8,[
 "HPA briefly scaled 3 → 4; the additional pod repeatedly failed readiness (connection refused / timeout).",
 "HPA later returned to 3 when CPU recommendations fell; this is not evidence of an OOM kill.",
 "A host reboot coincided with restarts across API and dependencies; the reboot cause was not established."
],12,.42)
textbox(s,.9,6.0,11.3,.4,"Interpretation: HPA reacted to CPU demand; it did not directly measure downstream health or protect a failed dependency.",12,AMBER,True)

# 9 — observability
s = base("Observability: connect customer impact to cause", subtitle="Use the SLO dashboard and traces to move from symptoms to dependency-level explanation.")
cols=[
("CUSTOMER SIGNAL","Good-request ratio • error ratio\np95 / p99 latency\ntraffic and request failures",RED),
("DEPENDENCY SIGNAL","capacity_requests_total by outcome\ncircuit state per pod\ntimeouts and circuit_open",AMBER),
("PLATFORM SIGNAL","HPA desired/current replicas\npod readiness and restarts\nnode CPU, memory and pressure",BLUE),
("ALERTING","5m + 1h burn-rate page\n30m + 6h burn-rate page\nrunbook linked from alert",TEAL)]
for i,(h,b,c) in enumerate(cols):
    x=.7+i*3.15
    rect(s,x,2.1,2.85,2.5,PANEL,c)
    textbox(s,x+.18,2.38,2.5,.3,h,10,c,True)
    textbox(s,x+.18,2.95,2.48,1.15,b,13,WHITE)
rect(s,.85,5.15,11.55,.75,PANEL2)
textbox(s,1.1,5.36,11.0,.3,"Prometheus → Grafana / Alertmanager  |  OpenTelemetry Collector → Tempo",13,WHITE,True,align=PP_ALIGN.CENTER)

# 10 — findings
s = base("Findings: what we know, and what we do not", subtitle="Keep observed facts separate from hypotheses. This is the difference between a useful post-incident review and speculation.")
rect(s,.75,1.95,5.65,3.8,PANEL,GREEN)
textbox(s,1.05,2.22,5.0,.3,"SUPPORTED BY EVIDENCE",12,GREEN,True)
bullet_list(s,1.1,2.8,4.95,[
 "Storm run failed the 99.85% good-request threshold.",
 "Current API health/readiness endpoints returned HTTP 200 after recovery.",
 "Host reboot and simultaneous container restarts were observed.",
 "One scale-up pod failed readiness during the observed HPA event."
],12,.65)
rect(s,6.85,1.95,5.65,3.8,PANEL,AMBER)
textbox(s,7.15,2.22,5.0,.3,"NOT YET ESTABLISHED",12,AMBER,True)
bullet_list(s,7.2,2.8,4.95,[
 "Root cause of the host reboot.",
 "Whether node resource pressure caused the reboot.",
 "Why the extra API pod did not become ready.",
 "Whether the same behaviour occurs on production-sized multi-node infrastructure."
],12,.65)
textbox(s,.9,6.1,11.5,.35,"Do not label the reboot as OOM or blame the storm without previous-boot and hypervisor evidence.",12,RED,True)

# 11 — remediation
s = base("Prioritised resilience improvements", subtitle="Address the customer retry pattern first, then validate dependency recovery and capacity on a representative platform.")
actions=[
("P0","Client retries","Exponential backoff + jitter; cap attempts; honour Retry-After.",RED),
("P0","Graceful degradation","Define product-approved fallback when live capacity is unavailable.",RED),
("P1","Dependency protection","Keep breaker; validate per-pod half-open behaviour and recovery under load.",AMBER),
("P1","Autoscaling signals","Keep CPU HPA; evaluate request/concurrency signals and startup/readiness time.",AMBER),
("P1","Test environment","Repeat on multi-node, adequately sized infrastructure; isolate load generator.",BLUE),
("P2","Incident evidence","Capture alert firing, traces, pod events, node journal and host/hypervisor logs.",TEAL)]
for i,(prio,title,desc,c) in enumerate(actions):
    y=1.85+i*.77
    rect(s,.85,y,.68,.45,c)
    textbox(s,.88,y+.1,.6,.2,prio,10,BG,True,align=PP_ALIGN.CENTER)
    textbox(s,1.75,y,2.4,.3,title,13,WHITE,True)
    textbox(s,4.0,y,8.1,.4,desc,11,MUTED)

# 12 — close
s = base("The SRE takeaway", subtitle="A resilient platform does more than keep pods running. It protects the customer journey when a dependency fails.")
rect(s,.85,1.95,11.55,1.2,PANEL)
textbox(s,1.2,2.22,10.8,.55,"Fast 503s protect the dependency—but they still spend the customer error budget.",21,TEAL,True,align=PP_ALIGN.CENTER)
bullet_list(s,1.3,3.65,10.7,[
 "Measure reliability from the customer request, not only pod health.",
 "Control retries at the client and enforce bounded work at every dependency.",
 "Use burn-rate alerts to page on sustained customer impact.",
 "Prove capacity on representative infrastructure before making production claims."
],15,.65)
textbox(s,1.2,6.45,10.8,.25,"Repository: github.com/rembun/golden-path-sre  •  docs/retry-storm.md  •  docs/runbooks/dependency-failure.md",9,MUTED)

OUT.parent.mkdir(parents=True, exist_ok=True)
prs.save(OUT)
print(f"Wrote {OUT} ({len(prs.slides)} slides)")
