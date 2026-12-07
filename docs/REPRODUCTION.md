# Reproduction Guide

Author: Tariq Hussain

## Prerequisites

Ubuntu 24.04 LTS, Docker, kind, kubectl, curl, jq and Git.

The original environment recommends at least 4 CPUs,
8 GB RAM and 20 GB free disk space.

## Build Application Images

    cd app
    docker build --build-arg APP_VERSION=1.0.0 -t aiops/scorer:1.0.0 .
    docker build --build-arg APP_VERSION=1.1.0 -t aiops/scorer:1.1.0 .
    cd ..

## Create Cluster

    kind create cluster --config kind-config.yaml
    kubectl apply --server-side -f k8s/calico.yaml
    kubectl wait --for=condition=Ready nodes --all --timeout=300s

Label the worker nodes with the two logical availability zones.

Load both scorer images into the kind cluster.

## Deploy Platform

Review the numbered manifests in k8s/ individually.

Create the governed namespace, configuration and runtime
Secret before deploying the scorer.

Use a newly generated local API credential and the
Secret name and key expected by the scorer manifest.

The directory contains patch manifests and exercise
resources; do not blindly apply the entire directory.

Follow the recorded task evidence to reproduce scheduling,
batch jobs, rollout, persistence and security exercises.

Install the supplied ingress and metrics-server manifests,
then configure HPA and Prometheus.

## Validate

    bash tools/validate-lab.sh

## Generate Portfolio

Install the following packages in a Python virtual environment:

    pip install matplotlib==3.9.2 numpy==1.26.4 pillow==11.3.0

    python tools/generate_portfolio.py

The portfolio generator reads the saved engineering evidence.
