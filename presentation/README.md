# Golden Path SRE — Storm Load-Test Presentation

This directory contains the editable PowerPoint source generator for the storm load-test review.

## Build locally

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r presentation/requirements.txt
python presentation/build_deck.py
```

The deck is written to `presentation/dist/golden-path-sre-storm-review.pptx`.

## Build with GitHub Actions

Run **Build SRE PowerPoint** from the Actions tab using **Run workflow**. The generated PowerPoint is uploaded as the `golden-path-sre-storm-review` artifact.

## Evidence and interpretation

The deck uses the storm run discussed on 9 December 2026:

- 66,236 HTTP requests, approximately 91.99 requests/second.
- 69.25% good requests (45,873 / 66,234 SLI samples), against a 99.85% target.
- 30.69% HTTP request failures.
- p95 39.54 ms; p99 165.56 ms; maximum 2.23 s.
- 13,584 client retries; 33 dropped iterations.
- A 60-second synthetic venue-capacity outage was injected.

The SLI is client-side: a sample is good when the response status is below 500 and duration is below 300 ms. A circuit breaker can protect the downstream dependency while still returning fast 503 responses to callers; those responses remain bad for the availability SLI.

The 9 December run is kept distinct from the older 24 November run documented in `docs/retry-storm.md`. Do not combine their measurements.

The test ran on a constrained single-node K3s lab. It demonstrates failure behaviour and observability, not production capacity. A host reboot was observed during subsequent investigation; its cause was not established and it is not attributed to the storm without further evidence.
