from pathlib import Path
import json
import re
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
E = ROOT / "evidence"
D = E / "portfolio-data"
OUT = ROOT / "portfolio"
OUT.mkdir(exist_ok=True)

AUTHOR = "Tariq Hussain"
NAVY = "#10243A"
BLUE = "#2878B5"
GREEN = "#15966F"
ORANGE = "#E6A23C"
RED = "#D65353"
GRAY = "#64748B"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.facecolor": "#F8FAFC",
    "axes.facecolor": "#F8FAFC",
    "text.color": NAVY,
    "axes.labelcolor": NAVY,
})

def load(name):
    return json.loads((D / name).read_text())

def evidence(name):
    return json.loads((E / name).read_text())

def base(title, subtitle):
    fig, ax = plt.subplots(figsize=(13, 7.5))
    fig.subplots_adjust(
        left=.12, right=.93,
        top=.79, bottom=.18
    )
    fig.text(.07, .94, title,
             fontsize=23, weight="bold")
    fig.text(.07, .885, subtitle,
             fontsize=11, color=GRAY)
    fig.text(.07, .045,
             f"Author: {AUTHOR} | KCNA II | 07 Dec 2026",
             fontsize=10, color=GRAY)
    return fig, ax

def save(fig, number, name):
    path = OUT / f"{number:02d}-{name}.png"
    fig.savefig(path, dpi=180,
                bbox_inches="tight", pad_inches=.25)
    plt.close(fig)
    print(f"PASS: {path.name}")

def bars(n, name, title, labels, values,
         unit="", subtitle="Verified execution evidence"):
    fig, ax = base(title, subtitle)
    colors = [BLUE, GREEN, ORANGE, GRAY, RED]
    rectangles = ax.bar(
        labels, values,
        color=[colors[i % len(colors)]
               for i in range(len(values))],
        width=.58
    )
    ax.bar_label(rectangles, padding=5, fontsize=11)
    ax.set_ylabel(unit)
    ax.set_ylim(0, max(max(values) * 1.24, 1))
    ax.grid(axis="y", alpha=.16)
    ax.set_axisbelow(True)
    if len(labels) > 4:
        ax.tick_params(axis="x", rotation=18)
    save(fig, n, name)

def diagram(n, name, title, rows,
            subtitle="Platform configuration and engineering design"):
    fig, ax = base(title, subtitle)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    height = min(.16, .65 / len(rows))

    for i, (heading, detail) in enumerate(rows):
        y = .96 - (i + 1) * (.88 / len(rows))
        patch = FancyBboxPatch(
            (.04, y), .92, height,
            boxstyle="round,pad=0.012",
            facecolor="#EAF2F8",
            edgecolor=BLUE,
            linewidth=1.3
        )
        ax.add_patch(patch)
        ax.text(.075, y + height*.65,
                heading, fontsize=13, weight="bold")
        ax.text(.075, y + height*.25,
                detail, fontsize=10)

    save(fig, n, name)

nodes = load("nodes.json")["items"]
pods = load("pods.json")["items"]
jobs = load("jobs.json")["items"]
hpa = load("hpa.json")["items"][0]
scorer = load("scorer.json")

ready = scorer["status"]["readyReplicas"]

node_names = [
    x["metadata"]["name"].replace("aiops-", "")
    for x in nodes
]

node_ready = [
    int(any(c["type"] == "Ready" and c["status"] == "True"
            for c in x["status"]["conditions"]))
    for x in nodes
]

redis_counter = int(
    (D / "redis-counter.txt").read_text().strip()
)

load_counts = []

for i in range(1, 4):
    content = (E / f"task8-load-{i}.log").read_text()
    load_counts.append(
        int(re.search(r"Successful load requests:\s*(\d+)",
                      content).group(1))
    )

samples = []

for line in (E / "task8-hpa-samples.log").read_text().splitlines():
    match = re.search(
        r"(\d\d:\d\d:\d\d)\s+CPU=(\d+)%"
        r"\s+current=(\d+)\s+desired=(\d+)\s+ready=(\d+)",
        line
    )
    if match:
        samples.append(
            (match[1], *map(int, match.groups()[1:]))
        )

assert samples, "HPA sample evidence not parsed"

firing = evidence("task8-alerts-firing.json")
recovered = evidence("task8-alerts-recovered.json")

firing_count = sum(
    a["labels"]["alertname"] == "ScorerDown"
    and a["state"] == "firing"
    for a in firing["data"]["alerts"]
)

recovered_count = sum(
    a["labels"]["alertname"] == "ScorerDown"
    for a in recovered["data"]["alerts"]
)

targets = evidence("task8-targets-recovered.json")
healthy_targets = sum(
    t["labels"].get("job") == "scorer"
    and t["health"] == "up"
    for t in targets["data"]["activeTargets"]
)

diagram(1, "platform-architecture",
        "Cloud-Native AIOps Platform", [
    ("Ingress layer", "ingress-nginx | Controlled HTTP access"),
    ("Application layer", "Scorer deployment | Kubernetes Service"),
    ("Data layer", "Redis StatefulSet | Persistent storage"),
    ("Observability layer", "Metrics server | HPA | Prometheus")
])

bars(2, "cluster-readiness",
     "Kubernetes Cluster Readiness",
     node_names, node_ready, "Ready status")

diagram(3, "multi-zone-topology",
        "Multi-Zone Cluster Topology", [
    (x["metadata"]["name"],
     "Zone: " + x["metadata"]["labels"].get(
         "topology.kubernetes.io/zone", "control plane"))
    for x in nodes
])

diagram(4, "namespace-governance",
        "Namespace Governance", [
    ("aiops", "ResourceQuota | LimitRange | Restricted PSA"),
    ("aiops-test", "Controlled application test clients"),
    ("monitoring", "Restricted Prometheus deployment"),
    ("ingress-nginx", "Ingress controller")
])

diagram(5, "container-delivery",
        "Container Delivery Architecture", [
    ("Source", "Python anomaly scoring service"),
    ("Container", "Non-root application runtime"),
    ("Distribution", "Local image import into kind nodes"),
    ("Deployment", scorer["spec"]["template"]["spec"]
                         ["containers"][0]["image"])
])

usage = [
    line.split()
    for line in (D / "node-usage.txt").read_text().splitlines()
]

bars(6, "node-cpu",
     "Node CPU Consumption",
     [r[0].replace("aiops-", "") for r in usage],
     [int(r[1].rstrip("m")) for r in usage],
     "Millicores")

bars(7, "node-memory",
     "Node Memory Consumption",
     [r[0].replace("aiops-", "") for r in usage],
     [int(r[3].rstrip("Mi")) for r in usage],
     "MiB")

pod_usage = [
    line.split()
    for line in (D / "pod-usage.txt").read_text().splitlines()
]

pod_labels = [
    "Redis" if r[0].startswith("redis")
    else "Scorer " + r[0].split("-")[-1]
    for r in pod_usage
]

bars(8, "pod-cpu",
     "Workload CPU Consumption",
     pod_labels,
     [int(r[1].rstrip("m")) for r in pod_usage],
     "Millicores")

bars(9, "pod-memory",
     "Workload Memory Consumption",
     pod_labels,
     [int(r[2].rstrip("Mi")) for r in pod_usage],
     "MiB")

bars(10, "batch-completion",
     "Batch Job Completion",
     [j["metadata"]["name"] for j in jobs],
     [j.get("status", {}).get("succeeded", 0)
      for j in jobs],
     "Completed executions")

diagram(11, "rolling-delivery",
        "Rolling Update and Rollback", [
    ("Initial release", "aiops/scorer:1.0.0"),
    ("Updated release", "aiops/scorer:1.1.0"),
    ("Fault diagnosis", "Deployment readiness and rollout evidence"),
    ("Recovery", "Validated final deployment")
])

bars(12, "deployment-availability",
     "Deployment Availability",
     ["Desired", "Ready", "Available"],
     [scorer["spec"]["replicas"],
      ready,
      scorer["status"]["availableReplicas"]],
     "Replicas")

diagram(13, "redis-persistence",
        "Stateful Redis Architecture", [
    ("Scorer", "Application increments shared counter"),
    ("Headless Service", "Stable Redis network identity"),
    ("StatefulSet", "Redis pod with persistent storage"),
    ("Persistent data", f"Verified counter: {redis_counter}")
])

bars(14, "persistent-counter",
     "Persistent Scoring Counter",
     ["Redis scored_total"],
     [redis_counter], "Stored count")

diagram(15, "disruption-protection",
        "Availability and Disruption Protection", [
    ("PDB", "Minimum available scorer replicas: 2"),
    ("Deployment", f"Current Ready replicas: {ready}"),
    ("Scheduler", "Multi-node placement"),
    ("Recovery", "Readiness and rollout validation")
])

diagram(16, "network-security",
        "NetworkPolicy Security Model", [
    ("Default deny", "Restrict unsolicited ingress"),
    ("Ingress controller", "Authorized scorer access"),
    ("Prometheus", "Authorized metrics scraping"),
    ("Redis", "Scorer-authorized data access")
])

diagram(17, "network-policy-inventory",
        "Active NetworkPolicy Inventory", [
    (p["metadata"]["name"],
     str(p["spec"]["podSelector"].get(
         "matchLabels", "All pods")))
    for p in load("networkpolicy.json")["items"]
])

diagram(18, "rbac-security",
        "Least-Privilege Access Control", [
    ("ServiceAccount", "Dedicated workload identity"),
    ("Role", "Scoped Kubernetes permissions"),
    ("RoleBinding", "Namespace-specific authorization"),
    ("Prometheus discovery", "Pod get, list and watch")
])

diagram(19, "pod-security",
        "Restricted Pod Security", [
    ("Non-root execution", "Numeric runtime user"),
    ("Privilege escalation", "Disabled"),
    ("Linux capabilities", "Drop ALL"),
    ("Seccomp", "RuntimeDefault")
])

diagram(20, "secret-management",
        "Configuration and Secret Management", [
    ("ConfigMap", "Non-sensitive runtime configuration"),
    ("Secret", "API authentication credential"),
    ("Downward API", "Pod and node identity"),
    ("Repository safety", "Exclude live credentials")
])

fig, ax = base(
    "Horizontal Pod Autoscaler",
    "Recorded scale-up measurements"
)
ax.plot([s[0] for s in samples],
        [s[2] for s in samples],
        "o-", label="Current", color=BLUE)
ax.plot([s[0] for s in samples],
        [s[3] for s in samples],
        "s--", label="Desired", color=ORANGE)
ax.plot([s[0] for s in samples],
        [s[4] for s in samples],
        "^-", label="Ready", color=GREEN)
ax.set_ylabel("Replicas")
ax.legend()
ax.grid(alpha=.2)
ax.tick_params(axis="x", rotation=20)
save(fig, 21, "hpa-scale-up")

fig, ax = base(
    "CPU Load and Autoscaling Threshold",
    "Actual HPA utilization samples"
)
ax.plot([s[0] for s in samples],
        [s[1] for s in samples],
        "o-", color=RED, linewidth=2)
ax.axhline(
    hpa["spec"]["metrics"][0]["resource"]["target"]
       ["averageUtilization"],
    linestyle="--", color=GREEN,
    label="HPA CPU target"
)
ax.set_ylabel("Requested CPU utilization (%)")
ax.legend()
ax.grid(alpha=.2)
ax.tick_params(axis="x", rotation=20)
save(fig, 22, "hpa-cpu-utilization")

bars(23, "load-workers",
     "Successful Load Requests by Worker",
     ["Worker 1", "Worker 2", "Worker 3"],
     load_counts, "Successful requests")

bars(24, "autoscaling-lifecycle",
     "Autoscaling Lifecycle",
     ["Baseline", "Observed peak", "Recovered"],
     [samples[0][4],
      max(s[4] for s in samples),
      ready], "Ready replicas")

bars(25, "prometheus-targets",
     "Prometheus Target Recovery",
     ["Healthy scorer targets"],
     [healthy_targets], "Targets")

bars(26, "alert-lifecycle",
     "Critical Alert Lifecycle",
     ["Firing", "After recovery"],
     [firing_count, recovered_count],
     "ScorerDown alerts")

diagram(27, "monitoring-architecture",
        "Prometheus Monitoring Architecture", [
    ("Kubernetes API", "Namespace-scoped pod discovery"),
    ("Prometheus", "10-second scrape interval"),
    ("Scorer metrics", "HTTP requests, latency and anomalies"),
    ("Alert evaluation", "ScorerDown and application rules")
])

mem = (D / "memory.txt").read_text().splitlines()
ram = next(x.split() for x in mem if x.startswith("Mem:"))
swap = next(x.split() for x in mem if x.startswith("Swap:"))

bars(28, "memory-safety",
     "Host Memory Safety",
     ["Total RAM", "Available RAM",
      "Total swap", "Free swap"],
     [int(ram[1]), int(ram[-1]),
      int(swap[1]), int(swap[3])],
     "MiB")

disk = (D / "disk.txt").read_text().splitlines()[-1].split()

bars(29, "disk-capacity",
     "Host Disk Capacity",
     ["Total", "Used", "Available"],
     [int(disk[i].rstrip("M"))
      for i in [1, 2, 3]],
     "MiB")

diagram(30, "engineering-summary",
        "KCNA II Engineering Summary", [
    ("Infrastructure", f"{sum(node_ready)}/3 nodes Ready"),
    ("Application", f"{ready} Ready scorer replicas"),
    ("Performance", f"{sum(load_counts):,} successful load requests"),
    ("Observability", f"{healthy_targets} healthy scorer targets"),
    ("Recovery", f"{firing_count} firing alerts; "
                 f"{recovered_count} remaining")
], subtitle="Verified main lab outcomes; original grading pending")

print("==============================================")
print(" ALL 30 ENGINEERING GRAPHICS GENERATED")
print(f" Author: {AUTHOR}")
print("==============================================")
