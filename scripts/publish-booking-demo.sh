#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname -- "${BASH_SOURCE[0]}")/.."

NAMESPACE="bookings"
CONFIGMAP="booking-demo-page"
REPORT="/tmp/booking-demo.html"
HOST="booking-demo.sre.test"
INGRESS_IP="192.168.11.128"

echo "=========================================="
echo " PUBLISH BOOKING DEMO DASHBOARD"
echo "=========================================="

# 1. Check report
if [[ ! -s "$REPORT" ]]; then
    echo "ERROR: Report not found: $REPORT"
    echo "Run ./scripts/booking-demo.sh first."
    exit 1
fi

echo "[1/4] HTML report found."

# 2. Publish report to Kubernetes
echo "[2/4] Updating NGINX ConfigMap..."

kubectl create configmap "$CONFIGMAP" \
    -n "$NAMESPACE" \
    --from-file=index.html="$REPORT" \
    --dry-run=client -o yaml | kubectl apply -f -

# 3. Wait for ConfigMap volume propagation
echo "[3/4] Waiting for NGINX to receive the updated page..."

PUBLISHED=0

for attempt in $(seq 1 30); do
    if kubectl exec -n "$NAMESPACE" \
        deployment/booking-demo-nginx -- \
        grep -q "Customer Booking Lifecycle" \
        /usr/share/nginx/html/index.html; then
        PUBLISHED=1
        break
    fi
    sleep 2
done

if [[ "$PUBLISHED" -ne 1 ]]; then
    echo "ERROR: NGINX did not receive the updated report."
    exit 1
fi

# 4. Verify through Traefik
echo "[4/4] Testing dashboard through Ingress..."

if curl -fsS \
    -H "Host: $HOST" \
    "http://$INGRESS_IP/" |
    grep -q "Customer Booking Lifecycle"; then

    echo
    echo "=========================================="
    echo " DASHBOARD PUBLISHED SUCCESSFULLY"
    echo "=========================================="
    echo "Chrome URL: http://$HOST"
    echo "Ingress IP: $INGRESS_IP"
else
    echo "ERROR: Dashboard is not accessible through Ingress."
    exit 1
fi
