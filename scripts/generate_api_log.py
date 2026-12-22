
"""Generate API request/response logs with measured response times."""

import json
import time
import urllib.error
import urllib.request
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]
API_URL = "http://127.0.0.1:8000"

results = []


def send_request(endpoint, payload):
    """Send a JSON POST request and record its response and duration."""

    url = API_URL + endpoint
    body = json.dumps(payload, default=str).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    start = time.perf_counter()

    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            status = response.status
            response_body = response.read().decode("utf-8")

    except urllib.error.HTTPError as error:
        status = error.code
        response_body = error.read().decode("utf-8")

    except Exception as error:
        raise RuntimeError(
            f"Request to {endpoint} failed: {error}"
        ) from error

    elapsed_ms = (time.perf_counter() - start) * 1000

    result = {
        "endpoint": endpoint,
        "request": payload,
        "status": status,
        "response": json.loads(response_body),
        "time_ms": round(elapsed_ms, 3),
    }

    results.append(result)

    print(
        f"{endpoint}: HTTP {status} | "
        f"{elapsed_ms:.2f} ms"
    )

    return result


def measure_benchmark(n_single=100, n_parity=20):
    """Time predict_one and predict_batch, and check that they agree."""
    import sys
    import tempfile
    sys.path.insert(0, str(BASE_DIR))
    from src.predict import predict_one, predict_batch

    data_path = BASE_DIR / "data" / "processed" / "orders_clean.csv"
    orders = pd.read_csv(data_path)
    records = [orders.iloc[i].to_dict() for i in range(n_single)]
    predict_one(records[0])  # warm-up call, so model loading is not timed

    start = time.perf_counter()
    single = [predict_one(r)["refund_probability"] for r in records]
    single_total = time.perf_counter() - start

    with tempfile.TemporaryDirectory() as tmp:
        start = time.perf_counter()
        batch = predict_batch(str(data_path), str(Path(tmp) / "batch.csv"))
        batch_total = time.perf_counter() - start

    parity = max(abs(single[i] - float(batch["refund_probability"].iloc[i]))
                 for i in range(n_parity))
    single_ms = single_total / n_single * 1000
    batch_ms = batch_total / len(orders) * 1000
    return {"n_single": n_single, "n_parity": n_parity, "n_batch": len(orders),
            "single_total": single_total, "single_ms": single_ms,
            "batch_total": batch_total, "batch_ms": batch_ms,
            "parity": parity, "ratio": single_ms / batch_ms}


def benchmark_lines(m):
    """Format the measured benchmark as markdown lines for docs/api_log.md."""
    matched = "All matched within 1e-9." if m["parity"] < 1e-9 else "They did NOT all match within 1e-9."
    return [
        "## Batch vs real-time prediction benchmark",
        "",
        "Measured by `measure_benchmark()` in `scripts/generate_api_log.py`, after one warm-up call so model loading is not timed.",
        "",
        "| Measurement | Result |",
        "|---|---:|",
        f"| Individual predictions | {m['n_single']} |",
        f"| Total time for individual predictions | {m['single_total']:.4f} seconds |",
        f"| Average individual prediction | {m['single_ms']:.3f} ms |",
        f"| Batch size | {m['n_batch']:,} orders |",
        f"| Total batch prediction time | {m['batch_total']:.4f} seconds |",
        f"| Average batch time per order | {m['batch_ms']:.4f} ms |",
        f"| {m['n_parity']}-order parity maximum difference | {m['parity']:.2g} |",
        "| Parity tolerance | 1e-9 |",
        "",
        f"The first {m['n_parity']} batch probabilities were compared against individual predictions before any CSV was written. {matched}",
        "",
        f"Real-time (`predict_one`, about {m['single_ms']:.1f} ms) suits the live paths: a customer typing in chat through `/ask`, where the agent's `predict_refund_risk` tool needs one order's risk inside the reply, and a care agent checking one order through `/predict-risk`.",
        f"Batch (`predict_batch`, {m['batch_ms']:.4f} ms per order) suits work that is not waiting on a customer: a nightly list of yesterday's high-risk orders for the care team to contact proactively, and daily monitoring of the risk-score distribution and the share flagged high risk.",
        f"Batch is about {m['ratio']:,.0f} times cheaper per order because the features and the model run once on the whole file as one vectorised pass, instead of once per request.",
        "Real-time is still needed for chat, because a customer cannot wait for a nightly job.",
        "",
    ]


def main():
    """Run three requests for each POST endpoint."""

    # ------------------------------------------
    # Prepare real order records
    # ------------------------------------------

    orders = pd.read_csv(
        BASE_DIR / "data/processed/orders_clean.csv"
    )

    order_payloads = []

    for index in [0, 1]:
        row = orders.iloc[index].to_dict()
        row.pop("refund_requested", None)
        order_payloads.append(row)

    # ------------------------------------------
    # 1. Refund risk prediction
    # ------------------------------------------

    print("\nPREDICT-RISK TESTS")

    send_request("/predict-risk", order_payloads[0])
    send_request("/predict-risk", order_payloads[1])

    send_request(
        "/predict-risk",
        {
            "order_id": "ORD001627",
            "customer_id": "C0878",
        },
    )

    # ------------------------------------------
    # 2. Ticket triage
    # ------------------------------------------

    print("\nTRIAGE TESTS")

    send_request(
        "/triage",
        {
            "ticket_text": (
                "My order has not arrived and it is very late"
            )
        },
    )

    send_request(
        "/triage",
        {
            "ticket_text": (
                "The food I received was cold and poor quality"
            )
        },
    )

    send_request(
        "/triage",
        {
            "ticket_text": "   "
        },
    )

    # ------------------------------------------
    # 3. Customer support agent
    # ------------------------------------------

    print("\nASK TESTS")

    session_id = "api-log-session-001"

    send_request(
        "/ask",
        {
            "message": "My order ORD000266 was very late.",
            "session_id": session_id,
        },
    )

    send_request(
        "/ask",
        {
            "message": (
                "Will I get any compensation for that order?"
            ),
            "session_id": session_id,
        },
    )

    send_request(
        "/ask",
        {
            "message": "   ",
            "session_id": session_id,
        },
    )

    # ------------------------------------------
    # Generate Markdown report
    # ------------------------------------------

    output = [
        "# API Request and Response Log",
        "",
        "## Server startup",
        "",
        "Exact command used:",
        "",
        "```bash",
        "python -m uvicorn app:app --host 127.0.0.1 --port 8000",
        "```",
        "",
        "Server address: `http://127.0.0.1:8000`",
        "",
        "## POST endpoint tests",
        "",
        "All request and response pairs below were captured "
        "from actual local API calls. Response times include "
        "the HTTP round trip.",
        "",
    ]

    for endpoint in ["/predict-risk", "/triage", "/ask"]:
        output.extend([
            f"### {endpoint}",
            "",
        ])

        endpoint_results = [
            item for item in results
            if item["endpoint"] == endpoint
        ]

        for number, item in enumerate(endpoint_results, start=1):
            output.extend([
                f"#### Request {number}",
                "",
                f"- HTTP status: **{item['status']}**",
                f"- Response time: **{item['time_ms']:.3f} ms**",
                "",
                "**Request JSON**",
                "",
                "```json",
                json.dumps(item["request"], indent=2, ensure_ascii=False),
                "```",
                "",
                "**Response JSON**",
                "",
                "```json",
                json.dumps(item["response"], indent=2, ensure_ascii=False),
                "```",
                "",
            ])

    # ------------------------------------------
    # Batch vs real-time benchmark
    # ------------------------------------------

    output.extend(benchmark_lines(measure_benchmark()))

    docs_dir = BASE_DIR / "docs"
    docs_dir.mkdir(exist_ok=True)

    output_file = docs_dir / "api_log.md"
    output_file.write_text("\n".join(output), encoding="utf-8")

    print("\nAPI LOG GENERATED")
    print(f"Saved to: {output_file}")
    print(f"Total requests recorded: {len(results)}")


if __name__ == "__main__":
    main()
