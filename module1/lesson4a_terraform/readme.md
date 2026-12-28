# SEIR Foundations — Module 1
## Special Lab 4A: Terraform Foundations

**Prerequisite:** Completion of Lab 4 — Cloud Network Automation Scripting (the Bash VPC lab).  
**Region:** us-east-1 | **Minimum Terraform version:** 1.10 | **AWS account:** personal authorized training account only.  
**Estimated total time:** 25–35 hours across 16 gates.

---

## Purpose

In Lab 4 you built the Balerica Bank network using AWS CLI and Bash — specifying every operation in order, capturing IDs, and managing dependencies yourself. This lab re-implements the same network using Terraform's declarative model, adds a fully secured remote state backend, deploys the Balerica Bank EC2 instance from your personal AMI, and teaches you to validate, govern, and safely tear down the deployment.

By the end of Gate 16 you will be able to build, change, validate, detect drift, and decommission a Terraform-managed AWS environment using reviewed saved plans and remote state under version control.

---

## Prerequisites

Before starting Gate 01:

- Lab 4 (Bash VPC) complete — you understand the Balerica Bank network architecture and have created the VPC at least once manually.
- A working Balerica Bank EC2 instance (or the ability to restore one) — Gate 04 will capture it as a personal AMI.
- An authorized personal AWS training account in us-east-1.
- Basic familiarity with IP addressing and CIDR notation. See `../lesson4_vpc/RFC_1918_Explanation.md` and the Lab 4 homework for a refresher.
- Git installed and a personal student repository or branch assigned by the instructor.
- Run the following script: 


**For Windows users:** You should run Git Bash as an administrator. 

Run this command: 
```bash
curl https://raw.githubusercontent.com/aaron-dm-mcdonald/class8-notes/refs/heads/main/terraform/terraform-basics/assets/check.sh | bash
```

If you get a revocation error, run this instead:
```bash
curl --ssl-no-revoke https://raw.githubusercontent.com/aaron-dm-mcdonald/class8-notes/refs/heads/main/terraform/terraform-basics/assets/check.sh | bash
```

### What the script does

The script checks the following: 
- AWS CLI installed, configured and authenticated 
- Terraform binary is installed and up to date
- TheoWAF folder present at `~/Documents/TheoWAF/class8/SEIR_Foundations/AWS/Terraform`
- Creates a .gitignore file

It will create the TheoWAF folder structure if needed and will download a .gitignore file configured for Terraform projects.

---

## Repository layout

This lab lives at `module1/lesson4a_terraform/` in the course repository. Gates are individual Markdown files:

```
module1/lesson4a_terraform/
├── readme.md          ← you are here
├── gate01.md – gate16.md
```

Your working Terraform project will be created inside your personal course repository at `module1/lesson4a_terraform/` as you progress through the gates. Do not create the project directory until Gate 05 instructs you to.

---

## Gate Index

| Gate | Title | Duration | AWS resources created |
|---:|---|---|---|
| 01 | Declarative versus Imperative Programming | 45–60 min | None |
| 02 | Terraform Architecture and Providers | 60–75 min | None |
| 03 | Terraform Installation and AWS Authentication | 60–90 min | None (read-only smoke test) |
| 04 | Personal Balerica Bank AMI Preparation | 75–120 min + imaging | AMI + EBS snapshots |
| 05 | Terraform Project Structure and HCL | 60–90 min | None |
| 06 | Variables, Types, Validation and Locals | 75–90 min | None |
| 07 | Terraform State and Professional Conduct | 90 min | None |
| 08 | S3 Remote Backend Bootstrap | 75–100 min | S3 bucket (backend only) |
| 09 | State Locking, Versioning and Security | 90–120 min | Demo state object (temporary) |
| 10 | VPC and Dynamic Subnet Creation | 75–90 min | 1 VPC + 9 subnets |
| 11 | Internet Gateway and Route Tables | 75–90 min | 1 IGW + 3 route tables + 9 associations + 1 route |
| 12 | Security Groups and EC2 Deployment | 90 min | 1 EC2 + 1 SG + 3 rules |
| 13 | Terraform Commands and Execution Plans | 90–120 min | Tag change only (no new resources) |
| 14 | Balerica Bank Application Validation | 90–120 min | None |
| 15 | Git, Configuration Management and Drift | 90–120 min | Tag change only |
| 16 | Controlled Teardown and State Preservation | 90–120 min | Destroys all 29 managed resources |

**Cumulative managed resource count after Gate 16:** 0 (all destroyed). The S3 backend bucket, your personal AMI, its EBS snapshots, and your original Bash-created VPC are **not** managed by this Terraform project and are **not** destroyed in Gate 16.

---

## How to navigate the gates

1. **Work in order.** Each gate lists its prerequisites explicitly. Gates 01–06 are conceptual and produce no AWS resources; complete them before touching Gate 07 or later.
2. **One working directory, throughout.** Gate 05 creates the project at `module1/lesson4a_terraform/`. All subsequent gates add files to or run commands in that same directory. Do not create a fresh directory per gate.
3. **Read the full gate before running any commands.** Each gate includes a preflight checklist, learning objectives, instructor answer keys, and a completion checklist. The completion checklist is the exit criterion for that gate.
4. **Never apply a plan you have not reviewed.** Every gate that changes AWS infrastructure requires a saved plan (`-out=FILE`), human review, and instructor approval before `terraform apply`.
5. **Submit per-gate answers.** Each gate asks for a `gateNN_answers.md` file in your student repository. Do not include credentials, state, saved plans or private configuration in any submission.

---

## What you will build

A complete Terraform-managed deployment of the Balerica Bank application:

| Component | Detail |
|---|---|
| VPC | `10.20.0.0/16`, DNS enabled, non-default |
| Subnets | 9 × /24 across 3 AZs (public, private 1, private 2 tiers) |
| Internet Gateway | Attached to custom VPC |
| Route tables | Public (default route to IGW) + 2 private (local only) |
| Security group | TCP 22 + TCP 8000 from your authorized /32 only |
| EC2 instance | t3.micro, your personal AMI, IMDSv2 required, encrypted root |
| Remote state | Versioned, encrypted S3 bucket with native state locking |

---

## Cost awareness

Gates 01–09 incur no or minimal charges (S3 storage and requests only from Gate 08 onward). Gates 10–15 run a live EC2 instance with a public IPv4 address in a custom VPC — these have hourly charges. Gate 16 destroys all application resources. The S3 backend bucket incurs storage charges; retain it per the instructor's retention policy for later labs.

**Do not leave the EC2 instance running after Gate 16 without authorization.**

---

## Sith warning

This lab repeatedly emphasizes one rule: **do not delete or manipulate Terraform state, provider lock files, or authoritative HCL without explicit authorization.** A broken deployment is a support ticket. Unauthorized state deletion is an infrastructure incident. The distinction matters at work.

Chewbacca is watching.

---

## Week 8 homework: evidence

### Evidence table

| Item | Class lab: `aws_vpc.app1` | BAM_8.1: `aws_vpc.mine` |
|---|---|---|
| Date | 2026-12-23 | 2026-12-23 |
| Time zone | EST (America/New_York) | EST (America/New_York) |
| Time of apply | about 14:32 | about 15:21 |
| Region | eu-west-1 (Europe, Ireland) | eu-west-1 (Europe, Ireland) |
| VPC ID | `vpc-0185c5394da5523ae` | `vpc-0a9b4c54c1db153f4` |
| CIDR | `10.32.0.0/16` | `10.167.0.0/16` |
| Terraform version | 1.17.3 | 1.17.3 |
| AWS provider version | 5.100.0 (`~> 5.0`) | 5.100.0 (`~> 5.0`) |
| Plan | 1 to add, 0 to change, 0 to destroy | 1 to add, 0 to change, 0 to destroy |
| Apply result | Apply complete: 1 added | Apply complete: 1 added |
| Destroyed? | No. Kept for next class. | Yes. Destroy complete: 1 destroyed, `state list` empty |
| Folder | `class5` (only `0-Auth.tf` and `1-VPC.tf`) | `bam8_mine` (only `0-Auth.tf` and `1-VPC.tf`) |
| Screenshots | [`tf_apply.jpg`](screenshots/tf_apply.jpg), [`tf_vpc_console.jpg`](screenshots/tf_vpc_console.jpg) | [`BAM_8.1.jpg`](screenshots/BAM_8.1.jpg) |

### Checklist

- [x] Week 7 complete (see `../lesson4_vpc/`)
- [x] Terraform prerequisite check passing: [`tf_prereq_check.jpg`](screenshots/tf_prereq_check.jpg)
- [x] Terraform build of the class VPC (`class5`, files 0 and 1 only)
- [x] Console screenshot with matching VPC ID
- [x] Notes written: [`lesson4a_notes.md`](lesson4a_notes.md)
- [x] BAM_8.1 built, checked and destroyed

Notes: the class VPC (`aws_vpc.app1`) and its state file were not destroyed. No state, `.terraform/` or `.tfvars` files are in this repo.

**Update (2026-12-23, after the Week 8 screenshots):** the `app1` VPC shown in the Week 8 screenshots (`vpc-0185c5394da5523ae`) was deleted from my AWS account later the same day, so it is no longer there. I recreated `app1` with `terraform apply` as `vpc-0320e15ea774a7806`. I then destroyed that VPC at 21:01 EST in the Week 9 class 5 lab (step 8.5), so `app1` no longer exists in my account. The Week 8 screenshots and notes are accurate for when I took them. The Week 9 evidence is in the section below.

---

## Week 9 homework: class 5 lab evidence

| Date (local) | Time zone | Bucket name (account number blurred) | State key | VPC ID | NAT gateway ID | Resources added (8.4) | Resources destroyed (8.5) | Screenshots |
|---|---|---|---|---|---|---|---|---|
| 2026-12-23 | America/New_York (EST) | seir-tfstate-XXXXXXXXXXXX-twolliston01 | class5/terraform.tfstate | vpc-0320e15ea774a7806 | nat-0df15ee3a3dcf7ca2 | 17 (9 in the first apply, 8 in the second) | 18 | [`tf_bootstrap.jpg`](screenshots/tf_bootstrap.jpg), [`tf_migrate.jpg`](screenshots/tf_migrate.jpg), [`tf_network_apply.jpg`](screenshots/tf_network_apply.jpg), [`tf_network_console.jpg`](screenshots/tf_network_console.jpg), [`tf_destroy.jpg`](screenshots/tf_destroy.jpg) |

Notes on the row:
- The network build took two applies. The first created 9 resources, and the route tables failed because the class `5-Route.tf` does not work with AWS provider 5.x. After I rewrote the route tables, the second apply added the remaining 8. Together that is 17 added, and `state list` showed 18 with the VPC. Details are in [`lesson4a_notes.md`](lesson4a_notes.md).
- The `app1` VPC ID is `vpc-0320e15ea774a7806` (the VPC was recreated earlier the same day).
- The S3 state bucket and `bootstrap_state/` were kept. The NAT gateway shows as deleted and no Elastic IP is left.


### 21 runs (plan, apply, destroy)

Each run used the fixed class 5 network code in the `class5_21runs` folder with its own local state (no backend, no `outputs.tf`). Before each run I changed two things: the VPC name (`runNN`) and the CIDR, and every plan said `Plan: 18 to add, 0 to change, 0 to destroy.` I destroyed each run (18 resources) before starting the next one, and `terraform state list` was empty after every destroy. Run 1 uses my Week 7 CIDR (`10.167.0.0/16`) and each run adds 1 to the second number. Dates and times are America/New_York (EST) from the plan file timestamp, and no more than 7 plans fall on any one day (7 on Dec 23, 7 on Dec 24, 7 on Dec 25).

Note on the screenshots: the console Resource map shows **3** route tables for each VPC. That is the 2 route tables Terraform creates (`public` and `private`) plus the VPC's automatic main route table, which AWS always adds.

| Run | Date (local) | Terraform resource | `Name` tag | VPC CIDR | VPC ID | Plan file | Plan says | Destroyed? | Screenshot |
|-----|--------------|--------------------|------------|----------|--------|-----------|-----------|------------|------------|
| 01 | 2026-12-23 | `aws_vpc.run01` | run01 | 10.167.0.0/16 | vpc-0fe305c2018ab962e | [`tfplan-1798078619.txt`](runs/run01/tfplan-1798078619.txt) | 18 to add | Yes, 18 destroyed | [`run01_resource_map.jpg`](runs/run01/run01_resource_map.jpg) |
| 02 | 2026-12-23 | `aws_vpc.run02` | run02 | 10.168.0.0/16 | vpc-06f16d9b172f9e573 | [`tfplan-1798079914.txt`](runs/run02/tfplan-1798079914.txt) | 18 to add | Yes, 18 destroyed | [`run02_resource_map.jpg`](runs/run02/run02_resource_map.jpg) |
| 03 | 2026-12-23 | `aws_vpc.run03` | run03 | 10.169.0.0/16 | vpc-01e6b8ae4f822627d | [`tfplan-1798080513.txt`](runs/run03/tfplan-1798080513.txt) | 18 to add | Yes, 18 destroyed | [`run03_resource_map.jpg`](runs/run03/run03_resource_map.jpg) |
| 04 | 2026-12-23 | `aws_vpc.run04` | run04 | 10.170.0.0/16 | vpc-0af07e5a189c8643c | [`tfplan-1798081648.txt`](runs/run04/tfplan-1798081648.txt) | 18 to add | Yes, 18 destroyed | [`run04_resource_map.jpg`](runs/run04/run04_resource_map.jpg) |
| 05 | 2026-12-23 | `aws_vpc.run05` | run05 | 10.171.0.0/16 | vpc-08c595b150569ef91 | [`tfplan-1798082526.txt`](runs/run05/tfplan-1798082526.txt) | 18 to add | Yes, 18 destroyed | [`run05_resource_map.jpg`](runs/run05/run05_resource_map.jpg) |
| 06 | 2026-12-23 | `aws_vpc.run06` | run06 | 10.172.0.0/16 | vpc-0b4d3f818cd5b09d4 | [`tfplan-1798083587.txt`](runs/run06/tfplan-1798083587.txt) | 18 to add | Yes, 18 destroyed | [`run06_resource_map.jpg`](runs/run06/run06_resource_map.jpg) |
| 07 | 2026-12-23 | `aws_vpc.run07` | run07 | 10.173.0.0/16 | vpc-04d66102bdf5403e4 | [`tfplan-1798084358.txt`](runs/run07/tfplan-1798084358.txt) | 18 to add | Yes, 18 destroyed | [`run07_resource_map.jpg`](runs/run07/run07_resource_map.jpg) |
| 08 | 2026-12-24 | `aws_vpc.run08` | run08 | 10.174.0.0/16 | vpc-0d724d88bb8fe0670 | [`tfplan-1798131487.txt`](runs/run08/tfplan-1798131487.txt) | 18 to add | Yes, 18 destroyed | [`run08_resource_map.jpg`](runs/run08/run08_resource_map.jpg) |
| 09 | 2026-12-24 | `aws_vpc.run09` | run09 | 10.175.0.0/16 | vpc-0df00f0ae948a490e | [`tfplan-1798132072.txt`](runs/run09/tfplan-1798132072.txt) | 18 to add | Yes, 18 destroyed | [`run09_resource_map.jpg`](runs/run09/run09_resource_map.jpg) |
| 10 | 2026-12-24 | `aws_vpc.run10` | run10 | 10.176.0.0/16 | vpc-06d3f6f6a06d52eeb | [`tfplan-1798132633.txt`](runs/run10/tfplan-1798132633.txt) | 18 to add | Yes, 18 destroyed | [`run10_resource_map.jpg`](runs/run10/run10_resource_map.jpg) |
| 11 | 2026-12-24 | `aws_vpc.run11` | run11 | 10.177.0.0/16 | vpc-0a5689daa77714a79 | [`tfplan-1798134065.txt`](runs/run11/tfplan-1798134065.txt) | 18 to add | Yes, 18 destroyed | [`run11_resource_map.jpg`](runs/run11/run11_resource_map.jpg) |
| 12 | 2026-12-24 | `aws_vpc.run12` | run12 | 10.178.0.0/16 | vpc-0dce0fc050ceb3027 | [`tfplan-1798134916.txt`](runs/run12/tfplan-1798134916.txt) | 18 to add | Yes, 18 destroyed | [`run12_resource_map.jpg`](runs/run12/run12_resource_map.jpg) |
| 13 | 2026-12-24 | `aws_vpc.run13` | run13 | 10.179.0.0/16 | vpc-02fcc268f40f4f569 | [`tfplan-1798135545.txt`](runs/run13/tfplan-1798135545.txt) | 18 to add | Yes, 18 destroyed | [`run13_resource_map.jpg`](runs/run13/run13_resource_map.jpg) |
| 14 | 2026-12-24 | `aws_vpc.run14` | run14 | 10.180.0.0/16 | vpc-0cdad9b2c7df3bebd | [`tfplan-1798136049.txt`](runs/run14/tfplan-1798136049.txt) | 18 to add | Yes, 18 destroyed | [`run14_resource_map.jpg`](runs/run14/run14_resource_map.jpg) |
| 15 | 2026-12-25 | `aws_vpc.run15` | run15 | 10.181.0.0/16 | vpc-0c55f3f61307a9346 | [`tfplan-1798212784.txt`](runs/run15/tfplan-1798212784.txt) | 18 to add | Yes, 18 destroyed | [`run15_resource_map.jpg`](runs/run15/run15_resource_map.jpg) |
| 16 | 2026-12-25 | `aws_vpc.run16` | run16 | 10.182.0.0/16 | vpc-0f570f1ce948ea525 | [`tfplan-1798215619.txt`](runs/run16/tfplan-1798215619.txt) | 18 to add | Yes, 18 destroyed | [`run16_resource_map.jpg`](runs/run16/run16_resource_map.jpg) |
| 17 | 2026-12-25 | `aws_vpc.run17` | run17 | 10.183.0.0/16 | vpc-07af2690ef5143c44 | [`tfplan-1798216557.txt`](runs/run17/tfplan-1798216557.txt) | 18 to add | Yes, 18 destroyed | [`run17_resource_map.jpg`](runs/run17/run17_resource_map.jpg) |
| 18 | 2026-12-25 | `aws_vpc.run18` | run18 | 10.184.0.0/16 | vpc-02425c14a552dfbe2 | [`tfplan-1798217560.txt`](runs/run18/tfplan-1798217560.txt) | 18 to add | Yes, 18 destroyed | [`run18_resource_map.jpg`](runs/run18/run18_resource_map.jpg) |
| 19 | 2026-12-25 | `aws_vpc.run19` | run19 | 10.185.0.0/16 | vpc-0d039b01c02714e2a | [`tfplan-1798218696.txt`](runs/run19/tfplan-1798218696.txt) | 18 to add | Yes, 18 destroyed | [`run19_resource_map.jpg`](runs/run19/run19_resource_map.jpg) |
| 20 | 2026-12-25 | `aws_vpc.run20` | run20 | 10.186.0.0/16 | vpc-0e97366ae4d253a1d | [`tfplan-1798219827.txt`](runs/run20/tfplan-1798219827.txt) | 18 to add | Yes, 18 destroyed | [`run20_resource_map.jpg`](runs/run20/run20_resource_map.jpg) |
| 21 | 2026-12-25 | `aws_vpc.run21` | run21 | 10.187.0.0/16 | vpc-099b528fc3fc1e101 | [`tfplan-1798220598.txt`](runs/run21/tfplan-1798220598.txt) | 18 to add | Yes, 18 destroyed | [`run21_resource_map.jpg`](runs/run21/run21_resource_map.jpg) |


---

## Week 9 homework: evidence checklist

| Item | File | Done? |
|------|------|-------|
| Maarek SAA, Section 12 (Amazon S3 Introduction) quiz completed | [`screenshots/Maarek_Section12_quiz.jpg`](screenshots/Maarek_Section12_quiz.jpg) | Yes |
| Maarek SAA, Section 13 (Advanced Amazon S3) quiz completed | [`screenshots/Maarek_Section13_quiz.jpg`](screenshots/Maarek_Section13_quiz.jpg) | Yes |
| Udemy, Terraform certification course, Sections 3-4 | [`screenshots/Udemy_TFCert_Sections3-4.jpg`](screenshots/Udemy_TFCert_Sections3-4.jpg) | Yes |
| Udemy, AWS Terraform course, Section 2 (videos 10-16) and Section 3 | [`screenshots/Udemy_AWSTF_Sections2-3.jpg`](screenshots/Udemy_AWSTF_Sections2-3.jpg) | Yes |
| Week 7, everything, including BAM_7.1-7.7 | [`../lesson4_vpc/`](../lesson4_vpc/) | Yes |
| Terraform prerequisite check, every check passing | [`screenshots/tf_prereq_check.jpg`](screenshots/tf_prereq_check.jpg) | Yes |
| Terraform build: apply, state list, state show | [`screenshots/tf_apply.jpg`](screenshots/tf_apply.jpg) | Yes |
| VPC `app1` in the console, `eu-west-1` | [`screenshots/tf_vpc_console.jpg`](screenshots/tf_vpc_console.jpg) | Yes |
| Terraform build evidence table (Section 7.4) | in this README | Yes |
| Notes: What Terraform did | [`lesson4a_notes.md`](lesson4a_notes.md) | Yes |
| Class 5 lab: S3 bucket bootstrapped | [`screenshots/tf_bootstrap.jpg`](screenshots/tf_bootstrap.jpg) | Yes |
| Class 5 lab: state migrated to S3, exit code 0 | [`screenshots/tf_migrate.jpg`](screenshots/tf_migrate.jpg) | Yes |
| Class 5 lab: files 2-5 applied, 18 resources | [`screenshots/tf_network_apply.jpg`](screenshots/tf_network_apply.jpg), [`screenshots/tf_network_console.jpg`](screenshots/tf_network_console.jpg) | Yes |
| Class 5 lab: network destroyed with a reviewed plan | [`screenshots/tf_destroy.jpg`](screenshots/tf_destroy.jpg) | Yes |
| Class 5 lab evidence table (Section 8.6) | in this README | Yes |
| Notes: Remote state and the network | [`lesson4a_notes.md`](lesson4a_notes.md) | Yes |
| 21 deployments: resource map and plan text for each run | [`runs/run01/`](runs/run01/) to [`runs/run21/`](runs/run21/) | Yes |
| 21 deployments evidence table (Section 10.5) | in this README | Yes |
| Notes: 21 runs | [`lesson4a_notes.md`](lesson4a_notes.md) | Yes |
| Terraform interview quiz (12 questions, names and sources on every answer) | [`terraform_interview_TimWolliston.txt`](terraform_interview_TimWolliston.txt) | Yes |
| BAM_8.1: my own VPC built, checked, and destroyed | [`screenshots/BAM_8.1.jpg`](screenshots/BAM_8.1.jpg) | Yes |
| Notes: My own VPC (BAM_8.1) | [`lesson4a_notes.md`](lesson4a_notes.md) | Yes |

- **Link to my Week 7 folder on GitHub:** https://github.com/Twolliston-CPG/seir-foundations/tree/main/module1/lesson4_vpc
- **Week 7 and Week 8 items I finished this week:** Week 7 was finished and pushed on Dec 12. These Week 8 items were finished late, on Dec 23: the Terraform prerequisite check, the class VPC build and console screenshot, the Terraform build evidence table, the "What Terraform did" notes, BAM_8.1 (built, checked and destroyed), and the BAM_8.1 notes.
- **My change control ticket key (BAM_9.4, extra credit):** None. I did not do the extra credit.
- **Did the prerequisite script pass on the first try? If not, what did you fix?** It passed on the first try. Nothing needed fixing.
- **My class VPC ID (`app1`) from Terraform:** `vpc-0320e15ea774a7806`
- **Confirmation that the class network (and its NAT gateway) is destroyed, and my S3 state bucket is kept:** Yes. `terraform destroy` removed all 18 resources, including NAT gateway `nat-0df15ee3a3dcf7ca2`, and no Elastic IP is left. The S3 state bucket and `bootstrap_state/` were kept.
- **My practice VPC's CIDR (BAM_8.1), and confirmation that it's destroyed:** `10.167.0.0/16`. Yes, destroyed: `Destroy complete! Resources: 1 destroyed.` and `terraform state list` was empty.
