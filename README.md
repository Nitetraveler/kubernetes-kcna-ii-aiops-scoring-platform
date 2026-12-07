# Kubernetes and Cloud Native Associates II

## Operating a Cloud-Native AIOps Scoring Platform on Kubernetes

![Kubernetes](https://img.shields.io/badge/Kubernetes-v1.30.0-326CE5)
![Ubuntu](https://img.shields.io/badge/Ubuntu-24.04_LTS-E95420)
![Main Tasks](https://img.shields.io/badge/Functional_Tasks-8%2F8-success)
![Graphics](https://img.shields.io/badge/Engineering_Graphics-30-success)
![Load Requests](https://img.shields.io/badge/Successful_Load_Requests-5678-blue)
![Security](https://img.shields.io/badge/Pod_Security-Restricted-success)
![Prometheus](https://img.shields.io/badge/Prometheus-v2.53.0-E6522C)
![Author](https://img.shields.io/badge/Author-Tariq_Hussain-navy)

**Author:** Tariq Hussain
**Completion date:** December 7, 2026
**Environment:** Ubuntu 24.04 LTS
**Domain:** AIOps, Kubernetes, DevOps, SRE and Cloud-Native Engineering

## Executive Summary

This project demonstrates the deployment, operation, security,
scaling and monitoring of a production-style anomaly-scoring
platform on a local multi-node Kubernetes cluster.

The implementation includes application containerization,
namespace governance, multi-zone scheduling, persistent Redis
storage, rolling delivery, rollback, network isolation,
least-privilege access control and metrics-driven autoscaling.

Prometheus discovers scorer pods through the Kubernetes API
and evaluates application alert rules. Controlled monitoring
faults demonstrate live alert firing and automatic recovery.

## Platform Architecture

![Platform Architecture](portfolio/01-platform-architecture.png)

## Verified Engineering Results

| Measurement | Observed Result |
|---|---|
| Main functional tasks | 8/8 |
| Kubernetes nodes | 3/3 Ready |
| Kubernetes version | 1.30.0 |
| Scorer release | 1.1.0 |
| Availability zones | 2 logical zones |
| Baseline scorer replicas | 3 |
| Maximum observed replicas | 6 |
| Recovered scorer replicas | 3 |
| Successful load requests | 5,678 |
| Peak observed HPA CPU utilization | 337% |
| HPA CPU utilization target | 60% |
| Redis PVC | 256 MiB |
| Persistent scoring counter | 7 |
| Healthy scorer scrape targets | 3 |
| ScorerDown alerts tested | 3 |
| Remaining ScorerDown alerts | 0 |
| Observed alert recovery | 11 seconds |
| Engineering graphics | 30 |

CPU utilization is measured relative to requested container CPU,
not total host CPU capacity.

## Laboratory Tasks

| Task | Engineering Objective | Functional Status |
|---|---|---|
| 1 | Container image and multi-zone cluster | PASS |
| 2 | Governed namespace and deployment | PASS |
| 3 | Scheduling, Jobs and CronJobs | PASS |
| 4 | Rolling updates, rollback and PDB | PASS |
| 5 | Stateful Redis and persistent storage | PASS |
| 6 | Ingress and NetworkPolicies | PASS |
| 7 | RBAC and Pod Security Admission | PASS |
| 8 | Autoscaling, Prometheus and alerting | PASS |

## Autoscaling Performance

![HPA Scale Up](portfolio/21-hpa-scale-up.png)

![CPU Utilization](portfolio/22-hpa-cpu-utilization.png)

![Load Workers](portfolio/23-load-workers.png)

![Autoscaling Lifecycle](portfolio/24-autoscaling-lifecycle.png)

## Security Architecture

![Network Security](portfolio/16-network-security.png)

![RBAC](portfolio/18-rbac-security.png)

![Pod Security](portfolio/19-pod-security.png)

## Observability and Incident Recovery

![Monitoring Architecture](portfolio/27-monitoring-architecture.png)

![Alert Lifecycle](portfolio/26-alert-lifecycle.png)

The controlled fault removed Prometheus scraping permission.
Three ScorerDown alerts fired while the application maintained
three Ready replicas.

Restoring the NetworkPolicy recovered all scrape targets and
automatically resolved the alerts.

## Repository Structure

    app/            Python application and Dockerfile
    k8s/            Kubernetes configuration manifests
    evidence/       Execution records and measurements
    portfolio/      30 engineering graphics
    docs/           Technical documentation
    tools/          Portfolio and validation utilities
    challenge/      Challenge status documentation
    kind-config.yaml

## Technology Stack

- Ubuntu 24.04 LTS
- Docker Engine
- Kubernetes and kind
- Calico CNI
- Python 3.12
- Redis
- ingress-nginx
- Metrics Server
- Horizontal Pod Autoscaler
- Prometheus
- Kubernetes RBAC
- Pod Security Admission
- Matplotlib and NumPy

## Technical Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Reproduction Guide](docs/REPRODUCTION.md)
- [Security](docs/SECURITY.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)
- [Validation](docs/VALIDATION.md)
- [Portfolio Gallery](docs/PORTFOLIO.md)
- [Challenge Status](challenge/README.md)

## Validation

    bash tools/validate-lab.sh

The supplied validator checks the demonstrated live platform.
It is an independent engineering acceptance validator, not
the original training provider's grading script.

## Engineering Summary

![Engineering Summary](portfolio/30-engineering-summary.png)

## Scope and Limitations

The eight main tasks were functionally demonstrated in a local
laboratory environment. The original challenge instructions
and official grading validator were unavailable for verification.

The platform uses logical availability zones on one Ubuntu host.
It is a production-style learning environment, not a claim of
production certification or physical multi-zone resilience.

## Author

**Tariq Hussain**

AIOps | Cloud-Native Engineering | Kubernetes | DevOps |
Platform Engineering | Observability | Infrastructure Security

GitHub: https://github.com/Nitetraveler
