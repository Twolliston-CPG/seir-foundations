# Gate 02 Answers — Terraform Architecture and Providers
**Name:** Twolliston  
**Date:** 2026-12-01  
**Gate:** 02 — Terraform Architecture and Providers

---

**1. Explain why Terraform Core does not need to implement every AWS API itself.**

Terraform Core is responsible for the general work: reading configuration, building the dependency graph, planning changes and coordinating operations. The platform-specific work — knowing what arguments an `aws_vpc` resource accepts, what API calls to make, and how to interpret the response — is delegated to provider plugins. The AWS provider handles all AWS-specific API interactions. This separation means Terraform Core can work with any cloud platform as long as a provider plugin exists for it, without Core itself needing to know anything about AWS, Azure or GCP.

---

**2. Identify the provider source, local name and version constraint in `versions.tf`.**

- **Provider source:** `hashicorp/aws`
- **Local name:** `aws`
- **Version constraint:** `~> 6.0` — allows any 6.x release but excludes 7.0 and later

---

**3. Explain the difference between `required_providers` and `provider "aws"`.**

`required_providers` in `versions.tf` is a declaration — it tells Terraform which plugins this configuration needs and what versions are acceptable. It is a requirement, not a configuration. `provider "aws"` in `provider.tf` is a configuration block — it tells the already-selected AWS provider how to operate at runtime: which region to use, what default tags to apply, and so on. One selects and pins the plugin; the other configures how that plugin behaves.

---

**4. Explain why valid AWS credentials do not guarantee permission to create a VPC.**

Authentication and authorization are separate concerns. Valid credentials (an access key, a profile, a role) answer the question "who are you?" — they prove identity. What you are allowed to do is controlled by IAM policies attached to that identity. A valid login with no `ec2:CreateVpc` permission will get an `AccessDenied` error when Terraform tries to create the VPC. The credentials are valid; the action is not permitted. These are two different enforcement layers.

---

**5. Identify the resource type, local name, address and AWS ID reference in the VPC example.**

- **Resource type:** `aws_vpc`
- **Local name:** `balerica`
- **Resource address:** `aws_vpc.balerica`
- **AWS ID reference:** `aws_vpc.balerica.id`

The local name `balerica` exists only in the Terraform configuration. It is not the AWS VPC ID and not the Name tag. Terraform stores the mapping between the address and the actual AWS-assigned ID in its state file.

---

**6. Explain why the personal AMI is a data source rather than a managed resource in this lab.**

The AMI already exists — it was created separately in Gate 04 and belongs to the student's AWS account. Terraform is not responsible for creating or destroying it as part of this deployment. A data source reads information about an existing resource without taking ownership of its lifecycle. If the application deployment is torn down, the data source disappears from the plan but the actual AMI and its backing EBS snapshots remain untouched in AWS. Using a managed resource block instead would put the AMI under Terraform's control — a `terraform destroy` could attempt to deregister it.

---

**7. Draw the dependency relationships between the custom VPC, public subnet, security group, AMI and EC2 instance.**

```
Personal AMI (data source, pre-existing)
         |
         v
Custom Balerica VPC
    |           |
    v           v
Public       Application
Subnet A     Security Group
    |           |
    +-----+-----+
          |
          v
       Balerica EC2 instance
```

- The VPC must exist before the subnet and security group can be created (both reference `aws_vpc.balerica.id`)
- The subnet, security group, and AMI data source must all be ready before the EC2 instance can be created
- The Internet Gateway and route table also depend on the VPC and must be in place before the application can reach the internet, which may require an explicit `depends_on` on the EC2 instance

---

**8. Explain why `(known after apply)` is normal for a newly created VPC ID.**

AWS assigns the VPC ID at creation time — it does not exist until the API call succeeds. During `terraform plan`, the VPC has not been created yet, so the ID genuinely does not exist. Terraform displays `(known after apply)` to indicate it knows a value will be produced and can wire it to dependent resources after the VPC is created, but it cannot show the actual ID until apply runs. It does not mean something is wrong. The correct response is to review the plan and apply it — not to invent an ID or copy one from the console.

---

**9. Explain the difference between the AWS provider and the S3 backend.**

The AWS provider manages application infrastructure — it creates, reads, updates and deletes resources like VPCs, subnets and EC2 instances by making API calls to AWS. The S3 backend stores Terraform's state file and coordinates locking so that multiple engineers or concurrent runs do not corrupt the state. The provider and backend both communicate with AWS, but for completely different purposes. Their configurations are separate: the provider is configured in `provider.tf`, the backend is configured in `backend.hcl` and initialized separately. The backend must exist before the application VPC is created and must survive application teardown.

---

**10. Compare `.terraform.lock.hcl` with the S3 state lockfile.**

`.terraform.lock.hcl` is the dependency lock file — it records the specific provider versions and checksums selected during `terraform init`. It lives in the project directory, is committed to Git, and ensures all engineers use the same provider binaries. It is a consistency control.

The S3 state lockfile (`terraform.tfstate.tflock`) is a coordination lock — it prevents two simultaneous `apply` or `destroy` operations from corrupting the shared state file. It lives in the S3 backend and is created and released automatically during state-writing operations.

They are completely different things. Deleting the dependency lock file does not release a state lock. Deleting the state lock does not grant permission to deploy. Never confuse or delete either one to solve a problem.

---

**11. An apply creates six subnets and then fails. What should you do? What must you never do?**

**What to do:**
1. Stop all Terraform operations — do not run another apply immediately
2. Preserve the state file exactly as it is — it now tracks the six subnets that were created
3. Go to the AWS console and verify which resources actually exist
4. Investigate the error message to understand what failed and why
5. Verify your identity, permissions and quotas
6. Escalate if the error is not straightforward
7. Review a fresh `terraform plan` once the root cause is identified and approved to proceed

**What you must never do:**
- Delete or modify the state file — the six created subnets are tracked there and would become orphaned in AWS
- Bypass the lock or force-unlock without understanding why the lock exists
- Run `terraform destroy` to "start clean" without an approved plan
- Delete HCL files to make errors go away

---

**12. A student deletes the VPC resource block and proposes applying immediately. Explain the possible consequences and the correct response.**

If the VPC resource block is deleted while the VPC is still tracked in state, Terraform will interpret this as "the engineer no longer wants this resource." A plan will propose destroying the VPC — and because all subnets, route tables, security groups and the IGW depend on the VPC, it may propose destroying the entire network stack. Applying that plan would permanently delete running infrastructure.

The correct response is to stop immediately, not apply. Restore the deleted resource block from Git, run `terraform plan` to confirm the plan is clean, and investigate why the block was removed. If a resource genuinely needs to be decommissioned, that is a deliberate change that requires an approved plan reviewed by the team — not an accidental deletion applied without review.

---

## Gate 02 Exit Statement

No infrastructure was deployed or destroyed during this gate. I understand that Terraform Core delegates platform-specific operations to providers, that resource lifecycle is separate from data source reads, and that the dependency lock file and state lock are different controls that must never be deleted to resolve errors.

**Next: Gate 03 — Terraform Installation and AWS Authentication.**
