import random

def generate_mock_logs():
    return [
        "Error: Database connection failed",
        "Warning: High latency detected",
        "Error: OutOfMemoryError"
    ]

def generate_mock_metrics():
    return [
        {"name": "cpu_usage", "value": random.randint(70, 100)},
        {"name": "memory_usage", "value": random.randint(60, 95)}
    ]

def generate_mock_traces():
    return [
        {"trace_id": "abc123", "latency_ms": random.randint(100, 2000)}
    ]
