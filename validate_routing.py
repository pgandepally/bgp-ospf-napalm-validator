#!/usr/bin/env python3
"""
BGP/OSPF State Validator
Pulls live BGP neighbor state via NAPALM and compares it against expected_state.yaml.
Exits with code 1 if any check fails, so it can gate a CI/CD pipeline.

Usage:
    python validate_routing.py
"""

import os
import sys
import yaml
from napalm import get_network_driver


def load_yaml(path):
    with open(path, "r") as f:
        return yaml.safe_load(f)


def resolve_password(device):
    password = device.get("password", "")
    if password.startswith("${") and password.endswith("}"):
        env_var = password[2:-1]
        password = os.environ.get(env_var, "")
    device["password"] = password
    return device


def validate_device(device, expected_neighbors):
    hostname = device["hostname"]
    driver_cls = get_network_driver(device["driver"])
    driver = driver_cls(
        hostname=device["ip"],
        username=device["username"],
        password=device["password"],
        optional_args={"timeout": 15},
    )

    results = []
    try:
        driver.open()
        bgp_neighbors = driver.get_bgp_neighbors()
        driver.close()
    except Exception as e:
        print(f"{hostname}: ERROR connecting - {e}")
        return [False]

    # get_bgp_neighbors returns data keyed by VRF, default vrf is 'global'
    live_neighbors = bgp_neighbors.get("global", {}).get("peers", {})

    print(f"\n{hostname}:")
    for expected in expected_neighbors:
        neighbor_ip = expected["neighbor"]
        expected_state = expected["expected_state"]
        live = live_neighbors.get(neighbor_ip)

        if live is None:
            print(f"  BGP neighbor {neighbor_ip} (AS {expected['remote_as']})  ... FAIL (neighbor not found)")
            results.append(False)
            continue

        actual_state = "Established" if live.get("is_up") else "Idle"
        passed = actual_state == expected_state
        status = "PASS" if passed else "FAIL"
        print(f"  BGP neighbor {neighbor_ip} (AS {expected['remote_as']})  ... {status} "
              f"({'state: ' + actual_state if passed else f'expected {expected_state}, got {actual_state}'})")
        results.append(passed)

    return results


def main():
    devices = [resolve_password(d) for d in load_yaml("devices.yaml")["devices"]]
    expected = load_yaml("expected_state.yaml")["expected_bgp"]

    print("Validating routing state against expected_state.yaml...")

    all_results = []
    for device in devices:
        hostname = device["hostname"]
        expected_neighbors = expected.get(hostname, [])
        results = validate_device(device, expected_neighbors)
        all_results.extend(results)

    passed = sum(1 for r in all_results if r)
    failed = sum(1 for r in all_results if not r)

    print(f"\nResult: {passed} passed, {failed} failed")

    if failed > 0:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
