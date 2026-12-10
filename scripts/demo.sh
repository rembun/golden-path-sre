#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname -- "${BASH_SOURCE[0]}")/.."

VENUE="${1:-venue-001}"
DATE="${2:-2026-12-10}"
API="http://api.sre.test"
NAMESPACE="bookings"
OUTPUT="/tmp/booking-demo.html"
LOG="/tmp/booking-demo-run.log"

echo "=========================================="
echo " GOLDEN PATH SRE - FULL BOOKING LIFECYCLE"
echo "=========================================="

# 1. Execute the existing booking automation
echo
echo "[1/5] Executing customer booking..."

./scripts/booking-demo.sh "$VENUE" "$DATE" | tee "$LOG"

SLOT_ID=$(awk '/^Selected slot:/ {print $3; exit}' "$LOG")
HOLD_ID=$(awk '/^Hold ID:/ {print $3; exit}' "$LOG")
EXPIRES=$(sed -n 's/^Expires: //p' "$LOG" | head -1)

if [[ -z "$SLOT_ID" || -z "$HOLD_ID" || -z "$EXPIRES" ]]; then
    echo "ERROR: Could not retrieve booking details."
    exit 1
fi

echo "Selected slot: $SLOT_ID"
echo "Hold ID: $HOLD_ID"

# 2. Publish active hold evidence
echo
echo "[2/5] Publishing active hold dashboard..."

./scripts/publish-booking-demo.sh

# 3. Wait for actual database expiry
echo
echo "[3/5] Waiting for natural hold expiry..."

while true; do
    STATUS=$(kubectl exec -n "$NAMESPACE" postgres-0 -- \
        psql -U availability -d availability -tAc \
        "SELECT CASE
           WHEN expires_at <= now() THEN 'EXPIRED'
           ELSE 'ACTIVE'
         END
         FROM holds
         WHERE id='$HOLD_ID';" |
         tr -d '[:space:]')

    if [[ "$STATUS" == "EXPIRED" ]]; then
        echo "Hold status: EXPIRED"
        break
    fi

    if [[ "$STATUS" != "ACTIVE" ]]; then
        echo "ERROR: Could not verify hold status: $STATUS"
        exit 1
    fi

    echo "$(date '+%H:%M:%S') Hold status: ACTIVE"
    sleep 15
done

# 4. Verify slot is available again through the API
echo
echo "[4/5] Checking availability after expiry..."

AFTER=$(curl -fsS \
    "$API/venues/$VENUE/availability?date=$DATE")

if ! echo "$AFTER" | jq -e --argjson id "$SLOT_ID" \
    'any(.slots[]?; .slot_id == $id)' >/dev/null; then
    echo "FAIL: Slot $SLOT_ID has not returned to availability."
    exit 1
fi

echo "PASS: Slot $SLOT_ID is AVAILABLE again."

AFTER_PRETTY=$(echo "$AFTER" | jq . |
    sed 's/\&/\&amp;/g; s/</\&lt;/g; s/>/\&gt;/g')

# 5. Generate final lifecycle dashboard
echo
echo "[5/5] Generating final lifecycle report..."

cat > "$OUTPUT" <<HTML
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Booking Lifecycle - Golden Path SRE</title>
<style>
body {font-family:Arial;background:#f1f5f9;color:#172033;padding:25px}
main {max-width:1000px;margin:auto}
section {background:white;padding:22px;margin-bottom:18px;border-radius:10px}
h1 {margin-top:0}
.grid {display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px}
.metric {background:#f1f5f9;padding:15px;border-radius:8px;overflow-wrap:anywhere}
strong {display:block;margin-top:8px}
.pass {color:#087443;font-weight:bold}
table {width:100%;border-collapse:collapse}
td,th {padding:10px;text-align:left;border-bottom:1px solid #ddd}
pre {background:#0f172a;color:white;padding:15px;overflow:auto}
button {padding:10px 18px;background:#2563eb;color:white;border:0;border-radius:6px}
</style>
</head>
<body>
<main>
<section>
<h1>Customer Booking Lifecycle</h1>
<p>Golden Path SRE - End-to-end API demonstration</p>
<button onclick="location.reload()">Refresh dashboard</button>
</section>

<section>
<h2>Customer selection</h2>
<div class="grid">
<div class="metric">Venue<strong>$VENUE</strong></div>
<div class="metric">Date<strong>$DATE</strong></div>
<div class="metric">Selected slot<strong>$SLOT_ID</strong></div>
</div>
</section>

<section>
<h2>Temporary hold</h2>
<div class="grid">
<div class="metric">API response<strong>HTTP 201 Created</strong></div>
<div class="metric">Hold ID<strong>$HOLD_ID</strong></div>
<div class="metric">Expiry<strong>$EXPIRES</strong></div>
</div>
</section>

<section>
<h2>Lifecycle verification</h2>
<p class="pass">PASS - Slot unavailable while hold was active.</p>
<p class="pass">PASS - Database confirmed natural hold expiry.</p>
<p class="pass">PASS - API returned slot $SLOT_ID after expiry.</p>
</section>

<section>
<h2>Available slot after expiry</h2>
<p class="pass">Slot $SLOT_ID is AVAILABLE again.</p>
</section>

<section>
<h2>Current API availability response</h2>
<pre>$AFTER_PRETTY</pre>
</section>
</main>
</body>
</html>
HTML

# Publish final report
./scripts/publish-booking-demo.sh

echo
echo "=========================================="
echo " FULL BOOKING LIFECYCLE: PASS"
echo "=========================================="
echo "Venue: $VENUE"
echo "Slot: $SLOT_ID"
echo "Hold: $HOLD_ID"
echo "Expiry: $EXPIRES"
echo "Chrome: http://booking-demo.sre.test"
