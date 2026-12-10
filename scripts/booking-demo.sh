#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname -- "${BASH_SOURCE[0]}")/.."

API="http://api.sre.test"
VENUE="${1:-venue-001}"
DATE="${2:-2026-12-10}"
OUTPUT="/tmp/booking-demo.html"

echo "======================================"
echo " CUSTOMER BOOKING LIFECYCLE DEMO"
echo "======================================"
echo "Venue: $VENUE"
echo "Date : $DATE"

# 1. Retrieve available slots
echo
echo "[1/4] Retrieving available slots..."

BEFORE=$(curl -fsS "$API/venues/$VENUE/availability?date=$DATE")

echo "$BEFORE" | jq '.slots'

SLOT_ID=$(echo "$BEFORE" | jq -r '.slots[0].slot_id // empty')

if [[ -z "$SLOT_ID" ]]; then
    echo "No available slots found."
    exit 1
fi

echo "Selected slot: $SLOT_ID"

# 2. Create temporary hold
echo
echo "[2/4] Creating temporary hold..."

HOLD_FILE=$(mktemp)
trap 'rm -f "$HOLD_FILE"' EXIT

HTTP_STATUS=$(curl -sS \
    -o "$HOLD_FILE" \
    -w '%{http_code}' \
    -X POST "$API/venues/$VENUE/holds" \
    -H "Content-Type: application/json" \
    -d "{\"slot_id\":$SLOT_ID}")

HOLD=$(cat "$HOLD_FILE")

if [[ "$HTTP_STATUS" != "201" ]]; then
    echo "Hold creation failed. HTTP $HTTP_STATUS"
    echo "$HOLD"
    exit 1
fi

HOLD_ID=$(echo "$HOLD" | jq -r '.hold_id')
EXPIRES=$(echo "$HOLD" | jq -r '.expires_at')

echo "HTTP status: $HTTP_STATUS"
echo "Hold ID: $HOLD_ID"
echo "Expires: $EXPIRES"

# 3. Verify slot is no longer available
echo
echo "[3/4] Verifying availability..."

AFTER=$(curl -fsS "$API/venues/$VENUE/availability?date=$DATE")

if echo "$AFTER" | jq -e --argjson id "$SLOT_ID" \
    'any(.slots[]?; .slot_id == $id)' >/dev/null; then
    VERIFICATION="FAIL"
    echo "ERROR: Selected slot is still available."
else
    VERIFICATION="PASS"
    echo "PASS: Selected slot is no longer available."
fi

# 4. Generate browser dashboard
echo
echo "[4/4] Generating HTML dashboard..."

SLOT_ROWS=$(echo "$AFTER" | jq -r '
    .slots[] |
    "<tr><td>\(.slot_id)</td><td>\(.starts_at)</td><td>\(.ends_at)</td><td>AVAILABLE</td></tr>"
')

if [[ -z "$SLOT_ROWS" ]]; then
    SLOT_ROWS='<tr><td colspan="4">No available slots</td></tr>'
fi

AFTER_PRETTY=$(echo "$AFTER" | jq . | \
    sed 's/\&/\&amp;/g; s/</\&lt;/g; s/>/\&gt;/g')

cat > "$OUTPUT" <<HTML
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Customer Booking Lifecycle</title>
<style>
body { font-family: Arial, sans-serif; background:#f1f5f9; color:#172033; margin:0; padding:30px; }
main { max-width:1100px; margin:auto; }
header, section { background:white; padding:24px; margin-bottom:20px; border-radius:12px; }
h1 { margin-top:0; }
.grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:15px; }
.metric { background:#f1f5f9; padding:16px; border-radius:8px; }
.metric strong { display:block; margin-top:8px; overflow-wrap:anywhere; }
.status { color:#087443; font-weight:bold; }
table { width:100%; border-collapse:collapse; font-size:14px; }
th,td { text-align:left; padding:11px; border-bottom:1px solid #e2e8f0; }
th { background:#f1f5f9; }
pre { white-space:pre-wrap; overflow-wrap:anywhere; background:#0f172a; color:#e2e8f0; padding:16px; border-radius:8px; }
button { padding:10px 18px; border:0; border-radius:7px; cursor:pointer; background:#2563eb; color:white; }
</style>
</head>
<body>
<main>
<header>
<h1>Customer Booking Lifecycle</h1>
<p>Golden Path SRE — Live API demonstration</p>
<button onclick="location.reload()">Refresh dashboard</button>
</header>

<section>
<h2>Customer selection</h2>
<div class="grid">
<div class="metric">Venue<strong>$VENUE</strong></div>
<div class="metric">Booking date<strong>$DATE</strong></div>
<div class="metric">Selected slot<strong>$SLOT_ID</strong></div>
</div>
</section>

<section>
<h2>Temporary hold confirmation</h2>
<div class="grid">
<div class="metric">HTTP response<strong>$HTTP_STATUS — Created</strong></div>
<div class="metric">Hold ID<strong>$HOLD_ID</strong></div>
<div class="metric">Expiry<strong>$EXPIRES</strong></div>
</div>
</section>

<section>
<h2>Availability verification</h2>
<p class="status">$VERIFICATION — Selected slot is no longer available.</p>
<p>The API was queried again after the hold was created.</p>
</section>

<section>
<h2>Remaining available slots</h2>
<table>
<thead><tr><th>Slot ID</th><th>Starts</th><th>Ends</th><th>Status</th></tr></thead>
<tbody>
$SLOT_ROWS
</tbody>
</table>
</section>

<section>
<h2>Raw API response after hold</h2>
<pre>$AFTER_PRETTY</pre>
</section>
</main>
</body>
</html>
HTML

echo "Dashboard generated: $OUTPUT"
echo
echo "Booking lifecycle result: $VERIFICATION"

if [[ "$VERIFICATION" != "PASS" ]]; then
    exit 1
fi
