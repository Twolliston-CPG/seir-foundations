#!/usr/bin/env python3
"""BAM_7.6 — Create the SEIR-NetCode_TimWolliston Jira backlog from code.

Creates 1 epic and 13 tasks in a Jira project using the Jira Cloud REST API v3.
Run once. Prints each issue key and URL as it is created.

Usage:
    python vpc_to_jira.py

Requirements:
    pip install requests python-dotenv

.env keys used (same file as lesson3_Jira):
    JIRA_SITE_URL   — https://your-site.atlassian.net
    JIRA_EMAIL      — email you log into Atlassian with
    JIRA_API_TOKEN  — plain API token (not scoped)

The project key is hard-coded to SNC (SEIR-NetCode_TimWolliston).
Create the project manually in Jira before running this script.
"""

import os
import sys
from pathlib import Path
from urllib.parse import urlparse

import requests
from dotenv import load_dotenv

# Load .env from lesson3_Jira (one level up from lesson4_vpc)
_env_path = Path(__file__).parent.parent / "lesson3_Jira" / ".env"
if not _env_path.exists():
    _env_path = Path(__file__).parent / ".env"
load_dotenv(_env_path)

JIRA_SITE_URL   = os.getenv("JIRA_SITE_URL", "").rstrip("/")
JIRA_EMAIL      = os.getenv("JIRA_EMAIL", "")
JIRA_API_TOKEN  = os.getenv("JIRA_API_TOKEN", "")
PROJECT_KEY     = "SNC"
TIMEOUT         = 15

# ── backlog definition ──────────────────────────────────────────────────────

EPIC = {
    "summary": "Build Balerica VPC — us-east-1",
    "description": (
        "Build the full Balerica Bank network infrastructure in AWS us-east-1. "
        "Includes a custom VPC (10.167.0.0/16), 3 public subnets and 6 private "
        "subnets across 3 availability zones, an internet gateway, a public route "
        "table, and a private route table. Three EC2 instances will be launched in "
        "the public subnets to verify connectivity."
    ),
}

TASKS = [
    {
        "summary": "Create Balerica VPC (10.167.0.0/16)",
        "description": (
            "Create a custom VPC with CIDR block 10.167.0.0/16 in us-east-1. "
            "Enable DNS hostnames and DNS resolution before launching any instances. "
            "Tag the VPC with Name: balerica-vpc."
        ),
        "points": 1,
    },
    {
        "summary": "Create public subnet A (10.167.1.0/24, us-east-1a)",
        "description": (
            "Create a public subnet with CIDR 10.167.1.0/24 in us-east-1a. "
            "Enable auto-assign public IPv4. Tag with Name: balerica-public-a."
        ),
        "points": 1,
    },
    {
        "summary": "Create public subnet B (10.167.2.0/24, us-east-1b)",
        "description": (
            "Create a public subnet with CIDR 10.167.2.0/24 in us-east-1b. "
            "Enable auto-assign public IPv4. Tag with Name: balerica-public-b."
        ),
        "points": 1,
    },
    {
        "summary": "Create public subnet C (10.167.3.0/24, us-east-1c)",
        "description": (
            "Create a public subnet with CIDR 10.167.3.0/24 in us-east-1c. "
            "Enable auto-assign public IPv4. Tag with Name: balerica-public-c."
        ),
        "points": 1,
    },
    {
        "summary": "Create private1 subnet A (10.167.11.0/24, us-east-1a)",
        "description": (
            "Create a private subnet with CIDR 10.167.11.0/24 in us-east-1a. "
            "Do not enable auto-assign public IPv4. Tag with Name: balerica-private1-a."
        ),
        "points": 1,
    },
    {
        "summary": "Create private1 subnet B (10.167.12.0/24, us-east-1b)",
        "description": (
            "Create a private subnet with CIDR 10.167.12.0/24 in us-east-1b. "
            "Do not enable auto-assign public IPv4. Tag with Name: balerica-private1-b."
        ),
        "points": 1,
    },
    {
        "summary": "Create private1 subnet C (10.167.13.0/24, us-east-1c)",
        "description": (
            "Create a private subnet with CIDR 10.167.13.0/24 in us-east-1c. "
            "Do not enable auto-assign public IPv4. Tag with Name: balerica-private1-c."
        ),
        "points": 1,
    },
    {
        "summary": "Create private2 subnet A (10.167.21.0/24, us-east-1a)",
        "description": (
            "Create a private subnet with CIDR 10.167.21.0/24 in us-east-1a. "
            "Do not enable auto-assign public IPv4. Tag with Name: balerica-private2-a."
        ),
        "points": 1,
    },
    {
        "summary": "Create private2 subnet B (10.167.22.0/24, us-east-1b)",
        "description": (
            "Create a private subnet with CIDR 10.167.22.0/24 in us-east-1b. "
            "Do not enable auto-assign public IPv4. Tag with Name: balerica-private2-b."
        ),
        "points": 1,
    },
    {
        "summary": "Create private2 subnet C (10.167.23.0/24, us-east-1c)",
        "description": (
            "Create a private subnet with CIDR 10.167.23.0/24 in us-east-1c. "
            "Do not enable auto-assign public IPv4. Tag with Name: balerica-private2-c."
        ),
        "points": 1,
    },
    {
        "summary": "Create and attach Internet Gateway",
        "description": (
            "Create an internet gateway and attach it to balerica-vpc. "
            "The IGW enables instances in the public subnets to reach the internet. "
            "Tag with Name: balerica-igw."
        ),
        "points": 1,
    },
    {
        "summary": "Create public route table and associate public subnets",
        "description": (
            "Create a route table with a default route 0.0.0.0/0 pointing to the IGW. "
            "Associate all three public subnets (balerica-public-a, b, c). "
            "Tag with Name: balerica-public-rt."
        ),
        "points": 2,
    },
    {
        "summary": "Create private route table and associate private subnets",
        "description": (
            "Create a private route table with only the local 10.167.0.0/16 route. "
            "Associate all 6 private subnets (private1 and private2 A/B/C) to prevent "
            "accidental internet exposure through the main route table. "
            "Tag with Name: balerica-private-rt."
        ),
        "points": 2,
    },
]

# ── Jira API helpers ────────────────────────────────────────────────────────

def _validate():
    parsed = urlparse(JIRA_SITE_URL)
    if not JIRA_SITE_URL or not parsed.hostname or not parsed.hostname.endswith(".atlassian.net"):
        sys.exit("ERROR: Set JIRA_SITE_URL to https://your-site.atlassian.net in your .env file.")
    if not JIRA_EMAIL or not JIRA_API_TOKEN:
        sys.exit("ERROR: Set JIRA_EMAIL and JIRA_API_TOKEN in your .env file.")


def _adf(text: str) -> dict:
    """Wrap plain text in Atlassian Document Format for the v3 API."""
    return {
        "type": "doc",
        "version": 1,
        "content": [
            {
                "type": "paragraph",
                "content": [{"type": "text", "text": text}],
            }
        ],
    }


def _post(path: str, payload: dict) -> dict:
    response = requests.post(
        f"{JIRA_SITE_URL}/rest/api/3/{path}",
        auth=(JIRA_EMAIL, JIRA_API_TOKEN),
        headers={"Accept": "application/json", "Content-Type": "application/json"},
        json=payload,
        timeout=TIMEOUT,
    )
    if not response.ok:
        hint = {
            400: "Check project key, issue type, and required fields.",
            401: "Check JIRA_EMAIL and JIRA_API_TOKEN.",
            403: "Token lacks permission to create issues in this project.",
            404: "Check JIRA_SITE_URL and that the project key SNC exists.",
        }.get(response.status_code, "Check the Jira project settings.")
        sys.exit(f"ERROR: Jira HTTP {response.status_code}. {hint}")
    return response.json()


# ── main ────────────────────────────────────────────────────────────────────

def main():
    _validate()

    print(f"Connecting to {JIRA_SITE_URL} — project {PROJECT_KEY}")
    print()

    # Allow passing an existing epic key to skip re-creating it
    existing_epic = sys.argv[1] if len(sys.argv) > 1 else None

    if existing_epic:
        epic_key = existing_epic
        print(f"EPIC   {epic_key:12s}  (existing — skipping creation)")
        print(f"       {JIRA_SITE_URL}/browse/{epic_key}")
        print()
    else:
        epic_payload = {
            "fields": {
                "project":     {"key": PROJECT_KEY},
                "summary":     EPIC["summary"],
                "description": _adf(EPIC["description"]),
                "issuetype":   {"name": "Epic"},
            }
        }
        result = _post("issue", epic_payload)
        epic_key = result["key"]
        print(f"EPIC   {epic_key:12s}  {EPIC['summary']}")
        print(f"       {JIRA_SITE_URL}/browse/{epic_key}")
        print()

    # Create each task as a child of the epic
    for task in TASKS:
        task_payload = {
            "fields": {
                "project":          {"key": PROJECT_KEY},
                "summary":          task["summary"],
                "description":      _adf(task["description"]),
                "issuetype":        {"name": "Task"},
                "parent":           {"key": epic_key},
            }
        }
        result = _post("issue", task_payload)
        task_key = result["key"]
        print(f"TASK   {task_key:12s}  [{task['points']}pt]  {task['summary']}")

    print()
    print(f"Done. Epic {epic_key} and {len(TASKS)} tasks created in project {PROJECT_KEY}.")
    print(f"Screenshot this output for BAM_7.6.")


if __name__ == "__main__":
    main()
