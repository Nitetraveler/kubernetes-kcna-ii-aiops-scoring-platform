# Platform Architecture

Author: Tariq Hussain

## Infrastructure

The platform operates on a three-node kind Kubernetes cluster:
one control-plane node and two worker nodes.

Worker nodes represent logical zone-a and zone-b.

Calico provides container networking and NetworkPolicy enforcement.

## Application

The Python scorer exposes health, readiness, anomaly scoring,
CPU load generation and Prometheus metrics endpoints.

Two container releases support rolling deployment and rollback.

## Persistence

Redis operates as a StatefulSet with a headless Service
and a 256 MiB PersistentVolumeClaim.

## Governance

ResourceQuota, LimitRange, ConfigMaps, Secrets and scheduling
constraints govern the application namespace.

## Availability

Readiness probes, rolling updates, topology-aware scheduling,
PodDisruptionBudget and HPA provide availability controls.

## Observability

Metrics Server supplies CPU utilization data to HPA.

Prometheus uses namespace-scoped Kubernetes pod discovery
to scrape scorer metrics and evaluate alert rules.

See the portfolio directory for architecture diagrams.
