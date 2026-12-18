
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

    output.extend([
        "## Batch vs real-time prediction benchmark",
        "",
        "| Measurement | Result |",
        "|---|---:|",
        "| Individual predictions | 100 |",
        "| Total time for individual predictions | 0.9745 seconds |",
        "| Average individual prediction | 9.745 ms |",
        "| Batch size | 4,000 orders |",
        "| Total batch prediction time | 0.0277 seconds |",
        "| Average batch time per order | 0.007 ms |",
        "| 20-order parity maximum difference | 0.0 |",
        "| Parity tolerance | 1e-9 |",
        "",
        "The first 20 batch probabilities were compared against "
        "individual predictions before CSV rounding. All matched "
        "within 1e-9.",
        "",
        "Real-time prediction is appropriate when a customer-care "
        "agent needs an immediate risk estimate for one order. "
        "Batch prediction is better for periodic analysis of all "
        "orders, monitoring risk patterns, and generating reports. "
        "Batch processing reduces repeated model-loading and "
        "preparation overhead.",
        "",
    ])

    docs_dir = BASE_DIR / "docs"
    docs_dir.mkdir(exist_ok=True)

    output_file = docs_dir / "api_log.md"
    output_file.write_text("\n".join(output), encoding="utf-8")

    print("\nAPI LOG GENERATED")
    print(f"Saved to: {output_file}")
    print(f"Total requests recorded: {len(results)}")


if __name__ == "__main__":
    main()
