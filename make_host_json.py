#!/usr/bin/env python3
"""Generate host.json with real machine/cloud identity for Go2Links."""
import json
import os
import platform
import socket
from datetime import datetime, timezone
from pathlib import Path


def read_text(path):
    try:
        return Path(path).read_text(encoding="utf-8", errors="ignore").strip().replace("\x00", "")
    except OSError:
        return ""


def detect_provider():
    """Detect cloud provider or Raspberry Pi from local DMI / device-tree files."""
    # Raspberry Pi / ARM SBC device-tree model
    dt_model = read_text("/proc/device-tree/model")
    if dt_model:
        return dt_model

    # Cloud VMs via DMI vendor/product strings (no network calls needed)
    vendor = read_text("/sys/class/dmi/id/sys_vendor").lower()
    product = read_text("/sys/class/dmi/id/product_name").lower()
    board = read_text("/sys/class/dmi/id/board_vendor").lower()
    combined = f"{vendor} {product} {board}"

    if "google" in combined:
        return "GCP"
    if "oracle" in combined or "oci" in combined:
        return "Oracle Cloud"
    if "amazon" in combined or "ec2" in combined:
        return "AWS"
    if "microsoft" in combined:
        return "Azure"
    if "digitalocean" in combined:
        return "DigitalOcean"
    if "vmware" in combined:
        return "VMware VM"
    if "qemu" in combined or "kvm" in combined:
        return "KVM/QEMU VM"

    return platform.system() or "unknown"


def main():
    out_dir = Path(os.path.dirname(os.path.abspath(__file__)))
    out_path = out_dir / "host.json"

    data = {
        "hostname": socket.gethostname(),
        "provider": detect_provider(),
        "arch": platform.machine(),
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    }

    out_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_path}: {data['provider']} · {data['hostname']}")


if __name__ == "__main__":
    main()
