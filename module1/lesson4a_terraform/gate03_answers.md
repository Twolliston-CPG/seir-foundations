# Gate 03 Answers — Terraform Installation and AWS Authentication
**Name:** Twolliston  
**Date:** 2026-12-01  
**Gate:** 03 — Terraform Installation and AWS Authentication

---

**1. Explain why installing AWS CLI does not install the AWS Terraform provider.**

The AWS CLI and the AWS Terraform provider are two completely separate programs with different purposes. The AWS CLI is a standalone command-line tool that lets you interact directly with AWS APIs from the terminal. The AWS Terraform provider is a plugin that Terraform downloads and manages during `terraform init` — it lives inside the `.terraform/` directory of your project. Installing one has no effect on the other. You can have the AWS CLI installed with no Terraform at all, or Terraform installed with no AWS CLI. When you run `terraform init`, Terraform reaches out to the HashiCorp registry (or a configured mirror) and installs the provider plugin based on what `required_providers` declares.

---

**2. Explain why valid credentials do not guarantee permission to create a VPC.**

Authentication and authorization are separate AWS enforcement layers. Valid credentials (an access key pair, an SSO session, an assumed role) prove your identity to AWS — that is authentication. What you are allowed to do once authenticated is controlled by IAM policies, service control policies and permission boundaries attached to that identity — that is authorization. A valid login with no `ec2:CreateVpc` permission will receive an `AccessDenied` error when Terraform attempts to create the VPC. The credentials are valid; the action is simply not permitted. The correct response is to investigate and request approved permissions — not to broaden IAM blindly or attach AdministratorAccess without authorization.

---

**3. Identify your operating system and CPU architecture.**

- **Operating system:** macOS (darwin)
- **CPU architecture:** ARM64 (Apple Silicon — M-series chip)
- **Terraform binary:** darwin_arm64
- **Verified with:** `terraform version` → `Terraform v1.12.2 on darwin_arm64`

macOS on Apple Silicon uses ARM64 binaries. An AMD64 (Intel) binary would produce an `exec format error` on this machine. Homebrew on Apple Silicon automatically selects the correct ARM64 binary during installation.

---

**4. Explain PATH and how to detect two Terraform installations.**

PATH is an environment variable that contains an ordered list of directories the shell searches when you type a command. When you run `terraform`, the shell walks through each directory in PATH from left to right and runs the first `terraform` executable it finds. If Terraform is installed in two locations — for example once via Homebrew and once as a manually downloaded binary in `~/.local/bin` — the shell will silently run whichever comes first in PATH, possibly the wrong version.

To detect multiple installations on macOS/Linux:

```bash
type -a terraform
```

This prints every location in PATH where a `terraform` executable exists. On Windows PowerShell:

```powershell
Get-Command terraform -All
```

If more than one line appears, you have multiple installations. Verify which one runs first and confirm it is the correct version with `terraform version`.

---

**5. Explain why the SSO region may differ from the deployment region.**

IAM Identity Center (SSO) is a service hosted in a specific AWS region — the one your organization chose when it set up Identity Center. That region is where the SSO portal, permission sets and authentication flows live. It has nothing to do with where you deploy your infrastructure. You authenticate against the Identity Center region (for example `us-east-2`), obtain temporary credentials, and then use those credentials to deploy resources in a completely different region (in our case `us-east-1`). The SSO region is where your identity is verified; the deployment region is where your VPCs, EC2 instances and S3 buckets are created. Using the wrong region for `aws configure sso` means the login will fail or find no portal.

---

**6. Identify the difference between the account ID and caller ARN.**

- **Account ID:** A 12-digit number that identifies the AWS account (the billing and resource container). Every resource in your account shares the same account ID. Example: `[ACCOUNT-ID]`
- **Caller ARN:** Identifies the specific principal (user, role or role session) making the request. Example: `arn:aws:iam::[ACCOUNT-ID]:user/AWSCLI`

The account ID tells you *which account* is being used. The ARN tells you *who within that account* is calling. When using temporary credentials from an assumed role, the ARN will contain `assumed-role` and a session name. It is possible to be in the right account but authenticating as the wrong role — both values must be verified, not just the account ID.

---

**7. Explain why an independently verified account guard matters.**

The `allowed_account_ids` argument in the AWS provider block is a safety check that prevents Terraform from operating against an account other than the one you intend. Without it, a stale environment variable, a misconfigured profile, or accidentally exported credentials from a different account could silently direct Terraform at a production or someone else's account. The guard makes Terraform refuse to proceed if the authenticated account does not match the declared value. "Independently verified" means you confirmed the account ID from `aws sts get-caller-identity` before pasting it into the configuration — not that you copied it from an unverified session or guessed it. If the wrong account is authenticating, the guard should not be removed to make the error disappear; the credential source must be corrected.

---

**8. Explain the difference between init, validate and plan.**

| Command | What it does |
|---|---|
| `terraform init` | Prepares the working directory: downloads provider plugins, initializes the backend, and installs modules. Must be run before any other command. Does not contact AWS application APIs for resource operations. |
| `terraform validate` | Checks configuration syntax and internal consistency: type mismatches, missing required arguments, invalid references. It is an offline check — it does not verify that your credentials work or that referenced resources exist in AWS. |
| `terraform plan` | Reads existing managed resources from AWS (via the provider), compares desired configuration against current state, and produces a proposed change set. This is a live API operation — credentials must be valid and authorized for the read calls it makes. |

A clean `validate` does not mean a plan will succeed, and a successful plan does not guarantee apply will succeed. Each step catches a different class of problem.

---

**9. Explain why the smoke test has no managed AWS resources.**

The smoke test contains only a `data "aws_caller_identity"` block and an output — no `resource` blocks. Data sources read information from AWS without claiming ownership of anything. Because there are no managed resource blocks, Terraform has nothing to create, update or destroy. The plan shows only an output value change. This is intentional: the purpose of this gate is to verify that the provider installs correctly, authentication works, and the account guard operates as expected — not to deploy infrastructure. Using a data source rather than a managed resource also means there is no state to clean up and no risk of accidentally leaving something running in AWS.

---

**10. Explain the purpose of `.terraform.lock.hcl` and why it belongs in Git.**

`.terraform.lock.hcl` is the dependency lock file. When `terraform init` runs, it selects a specific provider version that satisfies the version constraint in `required_providers`, downloads it, and records the exact version and its checksums in the lock file. The checksums allow Terraform to verify the downloaded binary has not been tampered with.

It belongs in Git because it ensures reproducibility: every engineer on the team, every CI/CD pipeline, and every future `terraform init` will use the identical provider version and verify its integrity. Without the lock file committed, one engineer might initialize with provider v6.74.0 and another with v6.75.0 — both satisfy `~> 6.0`, but they might behave differently. Provider upgrades then become deliberate, reviewed changes (via `terraform init -upgrade`) rather than silent surprises.

It is not the state lock — do not delete it to resolve an error.

---

**11. Describe the correct response to an expired SSO session.**

An expired SSO session produces an `ExpiredToken` error. The correct response is:

1. Renew the session with `aws sso login --profile seir-lab`
2. Re-verify identity with `aws sts get-caller-identity` to confirm the renewed session is for the expected account and principal
3. Confirm environment variables are still set correctly (`AWS_PROFILE`, `AWS_REGION`)
4. Then re-run the Terraform command that failed

Do not respond by switching to long-lived access keys to avoid expiry — temporary credentials are the preferred and more secure approach. The expiry is a feature, not a bug.

---

**12. Explain why credentials must not be embedded in HCL or an AMI.**

Credentials embedded in HCL (`.tf` files, `.tfvars`, `backend.hcl`) are committed to Git and become part of the repository history permanently — even if deleted in a later commit, they remain retrievable from history. Anyone with read access to the repository, now or in the future, can extract them. If the repository is ever made public or leaked, the credentials are exposed.

Credentials baked into an AMI are even more dangerous. An AMI can be shared, copied, exported, or accidentally made public. Every instance launched from that AMI carries the embedded credentials. If the AMI snapshot is cloned or the filesystem is mounted, the credentials are readable. They also cannot be rotated without rebuilding every derived image.

The correct approach is to use approved credential mechanisms: environment variables set at runtime, shared credential profiles, IAM instance roles (for EC2), or SSO sessions — none of which are stored in source code or disk images.

---

## Gate 03 Evidence Summary

| Check | Result |
|---|---|
| Terraform version | v1.12.2 on darwin_arm64 (>= 1.10 ✓) |
| AWS CLI version | v2.34.62 (v2 ✓) |
| Git version | v2.54.0 ✓ |
| AWS account verified | [ACCOUNT-ID] (us-east-1) |
| us-east-1a/b/c available | ✓ |
| Provider installed | hashicorp/aws v6.74.0 |
| `terraform fmt -check` | PASS |
| `terraform validate` | Success |
| `terraform plan` | 0 add, 0 change, 0 destroy — data source read confirmed |
| `.terraform.lock.hcl` preserved | ✓ |
| No infrastructure deployed | ✓ |

---

## Gate 03 Exit Statement

Terraform v1.12.2 and AWS CLI v2 are installed and verified. The correct authorized training account and principal have been confirmed. Provider initialization, formatting, validation and a read-only plan all completed successfully. The `.terraform.lock.hcl` has been preserved. No AWS infrastructure was deployed or destroyed during this gate.

**Next: Gate 04 — Personal Balerica Bank AMI Preparation.**
