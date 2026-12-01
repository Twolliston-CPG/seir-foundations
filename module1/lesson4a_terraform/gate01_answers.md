# Gate 01 Answers — Declarative versus Imperative Programming
**Name:** Twolliston  
**Date:** 2026-12-01  
**Gate:** 01 — Declarative versus Imperative Programming

---

**1. Explain the difference between imperative and declarative programming in your own words.**

Imperative programming tells the computer *how* to do something — you write every step in order: create this, wait for it, configure that, handle the error. Declarative programming tells the computer *what* you want the end result to look like — you describe the desired state and let the tool figure out the steps. A Bash script that creates a VPC is imperative; an HCL file that says "I want a VPC with this CIDR and these settings" is declarative.

---

**2. Identify four operations the Bash example explicitly performs.**

1. Creates the VPC with `aws ec2 create-vpc` and captures its ID into a variable
2. Waits for the VPC to reach the available state with `aws ec2 wait vpc-available`
3. Enables DNS support with `aws ec2 modify-vpc-attribute --enable-dns-support`
4. Enables DNS hostnames with `aws ec2 modify-vpc-attribute --enable-dns-hostnames`

---

**3. Identify the resource type, local name, and address in the HCL example.**

- **Resource type:** `aws_vpc`
- **Local name:** `balerica`
- **Resource address:** `aws_vpc.balerica`

The local name `balerica` exists only inside the Terraform configuration. It is not the AWS VPC ID and not the Name tag — Terraform records the mapping between the address and the actual AWS ID in the state file.

---

**4. Explain how the subnet obtains its VPC ID without copying it from the console.**

The subnet resource uses the reference expression `aws_vpc.balerica.id` in its `vpc_id` argument. Terraform reads that expression, looks up the VPC resource in state, retrieves the actual AWS VPC ID, and passes it to the subnet creation call. Because the subnet references the VPC, Terraform also infers a dependency — it will not attempt to create the subnet until the VPC exists. No manual ID copying is required.

---

**5. Calculate all nine subnet CIDRs if the network prefix changes to `10.30`.**

The pattern is identical to the Balerica standard — only the second octet changes from `20` to `30`.

| Tier | AZ A | AZ B | AZ C |
|---|---|---|---|
| Public | 10.30.1.0/24 | 10.30.2.0/24 | 10.30.3.0/24 |
| Private 1 | 10.30.11.0/24 | 10.30.12.0/24 | 10.30.13.0/24 |
| Private 2 | 10.30.21.0/24 | 10.30.22.0/24 | 10.30.23.0/24 |

All nine subnets remain /24, each with 256 total addresses and 251 AWS usable. All nine are inside `10.30.0.0/16`. The third octet still encodes tier and AZ — `10.30.12.x` is Private Tier 1, AZ B.

---

**6. Explain why a second execution of the Bash excerpt differs from a second Terraform plan after a successful apply.**

Running the Bash excerpt a second time unconditionally executes every command again — it has no memory of the first run, so it creates a second VPC with the same CIDR. The script does not check whether the resource already exists before creating it.

After a successful `terraform apply`, Terraform has recorded the VPC in its state file. A second `terraform plan` compares the configuration against state and the live AWS infrastructure. If nothing has changed, Terraform proposes zero actions — it recognizes the resource already exists and matches the desired configuration. It does not create a duplicate.

---

**7. Explain why the student's AMI does not determine which VPC the new instance belongs to.**

An AMI is a disk image — it contains the operating system and software the instance boots from. VPC membership is determined by the subnet selected at launch time, not by the image. The `subnet_id` argument in the `aws_instance` resource places the instance in the subnet, and the subnet belongs to the VPC. You could launch the same AMI into any subnet in any VPC; the image contents are irrelevant to network placement.

---

**8. A colleague deletes state while AWS resources remain. Explain the risk and the first three actions you should take.**

**Risk:** Terraform has lost its mapping between configuration addresses and actual AWS resource IDs. It no longer knows those resources exist. A subsequent `terraform plan` may propose creating duplicates, and a `terraform apply` could attempt to create conflicting resources or silently leave the existing ones unmanaged and unbilled-tracked. Recovery can require manual import of every resource or authorized restoration from a backend version.

**First three actions:**
1. Stop all Terraform operations immediately — do not run `plan` or `apply` until the situation is resolved
2. Verify the actual AWS infrastructure still exists in the console and confirm which resources are affected
3. Escalate to the infrastructure owner and obtain an approved recovery plan — do not attempt to recreate or import state without authorization

---

**9. A colleague removes an EC2 resource block. A plan now proposes one destruction. Explain why you must stop.**

The absent resource block tells Terraform that the EC2 instance is no longer desired. If applied, Terraform will destroy the actual running instance in AWS. Removing a configuration block is not the same as decommissioning an instance — there may be active workloads, data, or dependencies on that instance that would be permanently lost. You must stop, investigate why the block was removed, restore the approved configuration from Git, and confirm the removal was intentional and authorized before allowing any destruction to proceed.

---

**10. Your task is to change a Name tag. The plan shows 17 resources to destroy. What do you do?**

Do not apply the plan. A tag change should never cause destruction of 17 resources. Something is seriously wrong — the configuration, state, or workspace identity is likely mismatched. The correct actions are:

1. Stop and do not apply under any circumstances
2. Verify you are in the correct Terraform workspace and pointing at the correct backend
3. Compare the configuration against the last known good version in Git
4. Inspect the state file to confirm it matches the expected infrastructure
5. Escalate to the infrastructure owner — this requires an authorized investigation before any apply

Unexpected proposed destruction is always a signal to stop, never to proceed and hope for the best.

---

## Gate 01 Exit Statement

I understand that Terraform configuration describes desired infrastructure, state tracks managed resources, and AWS hosts actual infrastructure. I will not delete or manipulate authoritative state or configuration without authorization. I will review plans before applying changes.
