# Security Engineering

Author: Tariq Hussain

Implemented security controls:

- Non-root scorer containers.
- Restricted Pod Security Admission.
- Least-privilege RBAC.
- Default-deny ingress NetworkPolicy.
- Explicit scorer-to-Redis access.
- Explicit ingress controller access.
- Explicit Prometheus scraping access.
- Kubernetes Secret-based API authentication.
- Restricted Prometheus container capabilities.
- RuntimeDefault seccomp for restricted workloads.
- Credential exclusion from public GitHub submission.

Live tokens, private keys, kubeconfig credentials and
Kubernetes Secret values must not be published.

The monitoring fault exercise restored the original
scraping permission after observing alert firing.
