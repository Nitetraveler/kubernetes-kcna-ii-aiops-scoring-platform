#!/usr/bin/env bash

set -uo pipefail

PASS=0
FAIL=0

check() {
    local NAME="$1"
    shift

    if "$@" >/dev/null 2>&1; then
        printf 'PASS: %s\n' "$NAME"
        PASS=$((PASS+1))
    else
        printf 'FAIL: %s\n' "$NAME"
        FAIL=$((FAIL+1))
    fi
}

echo "=============================================="
echo " KCNA II ENGINEERING ACCEPTANCE VALIDATOR"
echo " Author: Tariq Hussain"
echo "=============================================="

check "Correct Kubernetes context" \
    bash -c 'test "$(kubectl config current-context)" = kind-aiops'

check "Three Kubernetes nodes Ready" \
    bash -c 'kubectl get nodes -o json |
    jq -e "[.items[] | select(any(.status.conditions[];
    .type==\"Ready\" and .status==\"True\"))] | length==3"'

check "Scorer deployment operational" \
    kubectl -n aiops rollout status deployment/scorer --timeout=60s

check "Scorer image version 1.1.0" \
    bash -c 'kubectl -n aiops get deployment scorer -o json |
    jq -e "any(.spec.template.spec.containers[];
    .image==\"aiops/scorer:1.1.0\")"'

check "Namespace resource quota" \
    kubectl -n aiops get resourcequota aiops-quota

check "Namespace limit range" \
    kubectl -n aiops get limitrange aiops-defaults

check "Model retraining completed" \
    bash -c 'test "$(kubectl -n aiops get job model-retrain \
    -o jsonpath="{.status.succeeded}")" = 3'

check "Manual drift check completed" \
    bash -c 'test "$(kubectl -n aiops get job drift-check-manual \
    -o jsonpath="{.status.succeeded}")" = 1'

check "Drift CronJob exists" \
    kubectl -n aiops get cronjob drift-check

check "PodDisruptionBudget exists" \
    kubectl -n aiops get pdb scorer-pdb

check "Redis StatefulSet Ready" \
    bash -c 'test "$(kubectl -n aiops get sts redis \
    -o jsonpath="{.status.readyReplicas}")" = 1'

check "Redis PVC Bound" \
    bash -c 'test "$(kubectl -n aiops get pvc data-redis-0 \
    -o jsonpath="{.status.phase}")" = Bound'

check "Redis persistent counter retained" \
    bash -c 'N=$(kubectl -n aiops exec redis-0 -- \
    redis-cli GET scored_total); test "$N" -ge 7'

check "Default deny ingress policy" \
    kubectl -n aiops get networkpolicy default-deny-ingress

check "Prometheus scrape permission" \
    kubectl -n aiops get networkpolicy allow-scorer-from-prometheus

check "Restricted Pod Security Admission" \
    bash -c 'kubectl get namespace aiops -o json |
    jq -e ".metadata.labels[
    \"pod-security.kubernetes.io/enforce\"]==\"restricted\""'

check "Metrics Server operational" \
    kubectl top nodes

check "HPA replica bounds" \
    bash -c 'kubectl -n aiops get hpa scorer -o json |
    jq -e ".spec.minReplicas==3 and .spec.maxReplicas==6"'

check "HPA CPU utilization target" \
    bash -c 'kubectl -n aiops get hpa scorer -o json |
    jq -e ".spec.metrics[0].resource.target.averageUtilization==60"'

check "Prometheus deployment operational" \
    kubectl -n monitoring rollout status deployment/prometheus --timeout=60s

check "Three healthy scorer scrape targets" \
    bash -c 'kubectl get --raw \
    /api/v1/namespaces/monitoring/services/prometheus:9090/proxy/api/v1/targets |
    jq -e "[.data.activeTargets[] |
    select(.labels.job==\"scorer\" and .health==\"up\")] | length>=3"'

check "No active ScorerDown alerts" \
    bash -c 'kubectl get --raw \
    /api/v1/namespaces/monitoring/services/prometheus:9090/proxy/api/v1/alerts |
    jq -e "[.data.alerts[] |
    select(.labels.alertname==\"ScorerDown\")] | length==0"'

check "All 30 engineering graphics" \
    bash -c 'test "$(find portfolio -maxdepth 1 -name "*.png" | wc -l)" -eq 30'

check "Professional README exists" \
    test -s README.md

echo "=============================================="
echo " PASSED: $PASS"
echo " FAILED: $FAIL"
echo "=============================================="

test "$FAIL" -eq 0
