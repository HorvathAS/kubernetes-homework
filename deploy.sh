#!/usr/bin/env bash
set -euo pipefail

NAMESPACE="${NAMESPACE:-lu04et}"
RELEASE_NAME="${RELEASE_NAME:-webapp}"
CHART_PATH="${CHART_PATH:-./helm/webapp}"

if ! command -v helm >/dev/null 2>&1; then
  echo "Error: helm is not installed." >&2
  exit 1
fi

helm upgrade --install "$RELEASE_NAME" "$CHART_PATH" \
  --namespace "$NAMESPACE" \
  --create-namespace

helm status "$RELEASE_NAME" -n "$NAMESPACE"
