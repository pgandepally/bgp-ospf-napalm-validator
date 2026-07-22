# BGP/OSPF State Validator (NAPALM)

Uses NAPALM's standardized, multi-vendor "getters" to pull live BGP neighbor and interface state from network devices, compares it against an expected-state YAML file, and reports PASS/FAIL per device. This is a pre-deployment / post-change validation tool — the automated version of manually running `show ip bgp summary` and eyeballing it.

## Why this project exists

The most dangerous automation mistake is pushing a change and assuming it worked. This tool encodes the exact validation checks an experienced engineer would run by hand after a change window, so they run automatically and consistently every time.

## What it demonstrates

- NAPALM's vendor-agnostic getters (`get_bgp_neighbors`, `get_facts`, `get_interfaces`)
- Comparing live device state against a declared expected state (the "intent" model)
- Clear PASS/FAIL reporting suitable for CI/CD pipeline gating (see project 8)
- Multi-vendor support without vendor-specific parsing code

## Tech stack

Python 3.10+, NAPALM, PyYAML

## Project structure

```
06-bgp-ospf-napalm-validator/
├── validate_routing.py
├── devices.yaml
├── expected_state.yaml
└── requirements.txt
```

## Setup

```bash
pip install -r requirements.txt
```

## Usage

```bash
python validate_routing.py
```

## Sample output

```
Validating routing state against expected_state.yaml...

core-rtr01:
  BGP neighbor 10.1.1.2 (AS 65001)  ... PASS (state: Established)
  BGP neighbor 10.1.1.6 (AS 65002)  ... FAIL (expected Established, got Idle)

edge-rtr02:
  BGP neighbor 10.2.1.2 (AS 65003)  ... PASS (state: Established)

Result: 2 passed, 1 failed
Exit code: 1 (use this in CI/CD to block a deployment on failure)
```

## Possible extensions

- Add OSPF neighbor and interface up/down checks using the same PASS/FAIL pattern
- Have this script return a proper CI exit code so it can gate the pipeline in project 8
- Compare against a "pre-change" snapshot instead of a static file, to specifically validate that a change didn't break anything that was previously working
