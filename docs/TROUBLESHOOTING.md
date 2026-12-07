# Troubleshooting and Recovery

Author: Tariq Hussain

## Readiness and Deployment Faults

Use Kubernetes events, pod descriptions, container logs,
EndpointSlices and rollout status to diagnose deployment faults.

## Prometheus Image Import Failure

The initial kind image import failed with a missing
containerd content digest.

The AMD64 image was exported explicitly using Docker save
and imported directly into the containerd image store
on all three kind nodes.

All nodes and existing workloads remained operational.

## APT Repository Conflict

Duplicate Docker repository configurations referenced
different Signed-By keyring files.

The duplicate lab-created docker.list was backed up and
disabled, preserving the original provider docker.sources.

APT functionality was restored without restarting Docker.

## Resource Constraints

The laboratory host had approximately 3.7 GiB RAM.
A temporary 2 GiB swap file was enabled for memory safety.

Prometheus used bounded resource requests and limits.

## Monitoring Fault Recovery

The Prometheus-specific NetworkPolicy was temporarily
removed to produce scrape failures.

Three ScorerDown alerts fired.

Restoring the policy recovered three healthy targets
and resolved all ScorerDown alerts.
