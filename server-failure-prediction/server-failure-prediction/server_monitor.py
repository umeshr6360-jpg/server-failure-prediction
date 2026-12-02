"""
server_monitor.py  (Module 1: Server Monitoring)
------------------------------------------------
Collects server performance numbers.

Two sources:
  1. get_real_metrics()       -> reads the REAL machine using psutil
  2. generate_sample_metrics() -> creates SIMULATED readings (works anywhere)

Every function returns a dictionary with the same keys:
    cpu_usage, ram_usage, disk_usage, network_usage, response_time_ms
"""
import random
import time
from datetime import datetime

try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:          # the project still works without psutil
    PSUTIL_AVAILABLE = False

FEATURES = ["cpu_usage", "ram_usage", "disk_usage", "network_usage", "response_time_ms"]

# Failure types the "Simulate Failure" button can create
FAILURE_TYPES = ["Random", "CPU overload", "Memory overload", "Disk full", "Full crash"]


def _clip(value, low=0.0, high=100.0):
    return max(low, min(high, value))


def _estimate_response_time(cpu, ram):
    """A simple formula: busier server = slower response."""
    stress = max(cpu, ram) / 100
    return round(80 + 900 * stress ** 3 + random.uniform(-20, 20), 0)


def get_real_metrics():
    """Read real CPU, RAM, disk and network usage of this machine."""
    if not PSUTIL_AVAILABLE:
        raise RuntimeError("psutil is not installed. Run: pip install psutil")
    try:
        cpu = psutil.cpu_percent(interval=0.5)
        ram = psutil.virtual_memory().percent
        disk = psutil.disk_usage("/").percent
        before = psutil.net_io_counters()
        time.sleep(0.5)
        after = psutil.net_io_counters()
        bytes_moved = (after.bytes_sent + after.bytes_recv) - (before.bytes_sent + before.bytes_recv)
        mbps = bytes_moved * 8 / 1_000_000 / 0.5          # megabits per second
        return {
            "cpu_usage": round(cpu, 1),
            "ram_usage": round(ram, 1),
            "disk_usage": round(disk, 1),
            "network_usage": round(_clip(mbps), 1),
            "response_time_ms": _estimate_response_time(cpu, ram),
        }
    except Exception as err:       # error handling: never crash the dashboard
        raise RuntimeError(f"Could not read real metrics: {err}")


def generate_sample_metrics(mode="healthy"):
    """
    Create one simulated reading.
    mode: 'healthy', 'warning' or 'critical'
    """
    if mode == "critical":
        cpu = random.uniform(91, 99)
        ram = random.uniform(92, 99)
        disk = random.uniform(70, 97)
    elif mode == "warning":
        cpu = random.uniform(72, 88)
        ram = random.uniform(65, 90)
        disk = random.uniform(60, 90)
    else:
        cpu = random.uniform(15, 55)
        ram = random.uniform(30, 62)
        disk = random.uniform(30, 70)
    net = random.uniform(5, 55)
    return {
        "cpu_usage": round(cpu, 1),
        "ram_usage": round(ram, 1),
        "disk_usage": round(disk, 1),
        "network_usage": round(net, 1),
        "response_time_ms": _estimate_response_time(cpu, ram),
    }


def next_healthy_reading(previous=None):
    """A small random step from the previous reading (looks like live data)."""
    if previous is None:
        return generate_sample_metrics("healthy")
    cpu = _clip(previous["cpu_usage"] + random.uniform(-8, 8), 5, 60)
    ram = _clip(previous["ram_usage"] + random.uniform(-4, 4), 20, 65)
    disk = _clip(previous["disk_usage"] + random.uniform(-0.5, 0.5), 20, 75)
    net = _clip(previous["network_usage"] + random.uniform(-10, 10), 2, 60)
    return {
        "cpu_usage": round(cpu, 1),
        "ram_usage": round(ram, 1),
        "disk_usage": round(disk, 1),
        "network_usage": round(net, 1),
        "response_time_ms": _estimate_response_time(cpu, ram),
    }


def simulate_failure(current, failure_type="Random"):
    """Push the current reading into a failure state (used by the red button)."""
    m = dict(current)
    if failure_type == "Random":
        failure_type = random.choice(["CPU overload", "Memory overload", "Disk full"])

    if failure_type == "CPU overload":
        m["cpu_usage"] = round(random.uniform(93, 99), 1)
    elif failure_type == "Memory overload":
        m["ram_usage"] = round(random.uniform(94, 99), 1)
    elif failure_type == "Disk full":
        m["disk_usage"] = round(random.uniform(96, 99.5), 1)
    elif failure_type == "Full crash":
        m["cpu_usage"] = round(random.uniform(95, 100), 1)
        m["ram_usage"] = round(random.uniform(95, 100), 1)
        m["disk_usage"] = round(random.uniform(96, 100), 1)
        m["network_usage"] = round(random.uniform(85, 100), 1)

    m["response_time_ms"] = round(_estimate_response_time(m["cpu_usage"], m["ram_usage"]) + random.uniform(200, 500), 0)
    return m


def timestamp():
    return datetime.now().strftime("%H:%M:%S")
