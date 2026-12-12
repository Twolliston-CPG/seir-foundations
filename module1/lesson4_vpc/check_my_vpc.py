#!/usr/bin/env python3
"""BAM_7.1 — Validate your VPC subnet plan.

Checks:
  1. All subnets fit inside the VPC CIDR
  2. All subnets start on a valid boundary for their prefix length
  3. No two subnets overlap each other

Prints PLAN OK when all checks pass.
Prints OVERLAPS lines for every pair of overlapping subnets.

Usage:
    python3 check_my_vpc.py          # validate the plan as written
    python3 check_my_vpc.py --break  # deliberately introduce an overlap to demo OVERLAPS output
"""

import ipaddress
import sys

# ── Your VPC plan ─────────────────────────────────────────────────────────────

VPC_CIDR = "10.167.0.0/16"

SUBNETS = [
    # tier        name                  cidr                  az
    ("public",   "balerica-public-a",  "10.167.1.0/24",  "us-east-1a"),
    ("public",   "balerica-public-b",  "10.167.2.0/24",  "us-east-1b"),
    ("public",   "balerica-public-c",  "10.167.3.0/24",  "us-east-1c"),
    ("private1", "balerica-private1-a","10.167.11.0/24", "us-east-1a"),
    ("private1", "balerica-private1-b","10.167.12.0/24", "us-east-1b"),
    ("private1", "balerica-private1-c","10.167.13.0/24", "us-east-1c"),
    ("private2", "balerica-private2-a","10.167.21.0/24", "us-east-1a"),
    ("private2", "balerica-private2-b","10.167.22.0/24", "us-east-1b"),
    ("private2", "balerica-private2-c","10.167.23.0/24", "us-east-1c"),
]

# ── Deliberate break for --break flag ─────────────────────────────────────────

BROKEN_SUBNETS = [
    ("public",   "balerica-public-a",  "10.167.1.0/24",  "us-east-1a"),
    ("public",   "balerica-public-b",  "10.167.2.0/24",  "us-east-1b"),
    ("public",   "balerica-public-c",  "10.167.3.0/24",  "us-east-1c"),
    ("private1", "balerica-private1-a","10.167.11.0/24", "us-east-1a"),
    ("private1", "balerica-private1-b","10.167.12.0/24", "us-east-1b"),
    ("private1", "balerica-private1-c","10.167.13.0/24", "us-east-1c"),
    ("private2", "balerica-private2-a","10.167.21.0/24", "us-east-1a"),
    ("private2", "balerica-private2-b","10.167.22.0/24", "us-east-1b"),
    # deliberately overlaps private2-a (10.167.21.0/24 and 10.167.21.0/25 share addresses)
    ("private2", "balerica-private2-c","10.167.21.0/25", "us-east-1c"),
]

# ── Validation logic ──────────────────────────────────────────────────────────

def check(subnets, vpc_cidr):
    vpc = ipaddress.IPv4Network(vpc_cidr, strict=True)
    parsed = []
    errors = []
    overlaps = []

    print(f"VPC:  {vpc_cidr}")
    print(f"      {vpc.network_address} – {vpc.broadcast_address}")
    print(f"      {vpc.num_addresses:,} total addresses")
    print()

    # Parse and check each subnet
    for tier, name, cidr, az in subnets:
        try:
            net = ipaddress.IPv4Network(cidr, strict=True)
        except ValueError as e:
            errors.append(f"INVALID CIDR  {name}: {cidr} — {e}")
            continue

        inside = net.subnet_of(vpc)
        prefix = net.prefixlen
        # boundary check: network address integer must be a multiple of block size
        block_size = net.num_addresses
        boundary_ok = (int(net.network_address) % block_size) == 0

        aws_usable = net.num_addresses - 5
        status = "OK" if inside and boundary_ok else "FAIL"

        print(f"  [{status}] {name:25s}  {cidr:18s}  {az}  "
              f"({aws_usable} AWS-usable)")

        if not inside:
            errors.append(f"OUT OF VPC    {name}: {cidr} is outside {vpc_cidr}")
        if not boundary_ok:
            errors.append(f"BAD BOUNDARY  {name}: {cidr} does not start on a /{prefix} boundary")

        parsed.append((name, cidr, net))

    print()

    # Check every pair for overlap
    for i in range(len(parsed)):
        for j in range(i + 1, len(parsed)):
            name_a, cidr_a, net_a = parsed[i]
            name_b, cidr_b, net_b = parsed[j]
            if net_a.overlaps(net_b):
                line = (f"OVERLAPS  {name_a} ({cidr_a})  ↔  {name_b} ({cidr_b})")
                overlaps.append(line)

    if overlaps:
        for line in overlaps:
            print(line)
        print()

    if errors:
        for e in errors:
            print(e)
        print()

    if not errors and not overlaps:
        print("PLAN OK — all subnets are inside the VPC, on valid boundaries, and non-overlapping.")
    else:
        print(f"PLAN FAILED — {len(errors)} error(s), {len(overlaps)} overlap(s).")


# ── Entry point ───────────────────────────────────────────────────────────────

def main():
    broken = "--break" in sys.argv
    if broken:
        print("=== DELIBERATE BREAK MODE — introducing an overlap ===")
        print()
        check(BROKEN_SUBNETS, VPC_CIDR)
    else:
        check(SUBNETS, VPC_CIDR)


if __name__ == "__main__":
    main()
