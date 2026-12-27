# Lesson 4A Notes: Terraform

## What Terraform did

I rebuilt the class lab in a clean `class5` folder that held only `0-Auth.tf` and `1-VPC.tf`. `terraform init` downloaded the AWS provider (version 5.100.0) into a hidden `.terraform` folder and wrote `.terraform.lock.hcl` to pin that version. `terraform plan` compared my code with what already existed in AWS and printed `Plan: 1 to add, 0 to change, 0 to destroy`. I read it before applying, and the only resource was `aws_vpc.app1` with CIDR `10.32.0.0/16` and the tags Name, Service, Owner and Planet. `terraform apply` then created the VPC in `eu-west-1` (Ireland), and the result was VPC ID `vpc-0185c5394da5523ae`. Terraform recorded that VPC in the state file, `terraform.tfstate`, which sits in the `class5` folder on my laptop. That file is how Terraform knows it owns the VPC, so I must never delete it or commit it to Git. `terraform state list` showed only `aws_vpc.app1`, and `terraform state show aws_vpc.app1` showed the ID, CIDR and tags. What went wrong: the class file pinned the AWS provider to `~> 3.0`, which has no build for my Apple Silicon Mac, so I changed it to `~> 5.0`. The prerequisite check also failed at first because my terminal was still running an old Terraform 1.12.2 from `/usr/local/bin`. Homebrew had already installed 1.17.3 but had not linked it, so I ran `brew link terraform`.

## Mistakes I made

- I left the provider at `~> 3.0`, which does not work on an Apple Silicon Mac. I changed it to `~> 5.0`.
- I trusted the prerequisite script's error message instead of checking which `terraform` my shell was running. The old copy in `/usr/local/bin` was still being found, and Homebrew's new version was installed but not linked.
- I started with a folder that held 17 files, but the homework wants `class5` to hold only `0-Auth.tf` and `1-VPC.tf`. I made a clean `tf_demo/class5` and copied only those two files.
- I was not sure which CIDR counted as "my Week 7 CIDR", so I looked it up instead of guessing. `create_balerica_vpc.sh` and `check_my_vpc.py` both use `10.167.0.0/16`.

## Commands I now know by heart

- `whoami && date`: proof of who ran it and when, before every screenshot
- `terraform version`: which Terraform and provider versions I am running
- `terraform init`: download the provider and set up the folder
- `terraform fmt`: tidy the formatting of my `.tf` files
- `terraform validate`: check that the code is valid
- `terraform plan`: show what would change, without changing anything. I read this every time.
- `terraform apply`: make the changes, after I type `yes`
- `terraform state list`: list the resources Terraform is tracking
- `terraform state show aws_vpc.app1`: show the details of one tracked resource
- `terraform destroy`: delete what this folder's state tracks. I run `pwd` first.
- `pwd`: confirm which folder I am in before destroy

## BAM_8.1: My own Terraform VPC (build it, check it, destroy it)

**VPC ID and CIDR**
- VPC resource: `aws_vpc.mine`, built in the separate `bam8_mine` folder, region `eu-west-1`
- VPC ID: `vpc-0a9b4c54c1db153f4`
- CIDR: `10.167.0.0/16` (the same `10.167` prefix I used for my Week 7 VPC)
- After `terraform destroy` finished, `terraform state list` returned nothing. The VPC was gone and state was empty.

**Where the Owner tag came from**

The `Owner = "Chewbacca"` tag is not added by AWS or by Terraform on its own. I wrote it in the `tags` block of `1-VPC.tf`, and I copied that block from the class lab's `aws_vpc.app1` resource. `terraform state show aws_vpc.mine` showed it in both `tags` and `tags_all`.

**Why a separate folder keeps the class VPC safe**

Terraform keeps track of what it built in a state file, `terraform.tfstate`, and that file lives in the folder where I run it. `class5` has its own state file that tracks `aws_vpc.app1`. `bam8_mine` has a different state file that tracks only `aws_vpc.mine`. When I ran `terraform destroy` inside `bam8_mine`, Terraform could only see `aws_vpc.mine`, so it had no way to touch `app1`. If I had destroyed from `class5`, the plan would have named `aws_vpc.app1`. Running `pwd` before destroy confirmed which folder I was in.

## Remote state and the network

I built the S3 bucket in a separate Terraform project, `bootstrap_state/`, because `class5` needs the bucket to exist before it can store its state there. If the bucket lived in `class5`, Terraform would need the backend to create the bucket that the backend points at, and that is circular. The bootstrap project keeps its own local state, and it created five resources: the bucket, versioning, the public access block, encryption and the `class5/` folder marker. `terraform init -migrate-state` copied my existing `class5` state from the local `terraform.tfstate` file into the bucket at `class5/terraform.tfstate`. I answered `yes` only after the prompt said it was copying from the local backend to the s3 backend. I proved it worked in two ways. `aws s3api head-object` found the state object (2,161 bytes), and `terraform plan -detailed-exitcode` printed "No changes" with `exit code: 0`. That told me Terraform still recognised `aws_vpc.app1` and wanted to create nothing new.

The Internet Gateway and the NAT gateway do different jobs. The IGW gives a public subnet two-way access to the internet, so the public route table sends `0.0.0.0/0` to the IGW. The NAT gateway lets private subnets start connections out to the internet without being reachable from it, so the private route table sends `0.0.0.0/0` to the NAT. The NAT gateway sits in the public subnet in `eu-west-1a` and uses an Elastic IP. The design follows the "create network layers" idea in the Well-Architected Framework.

There is only one NAT gateway, in `eu-west-1a`. If that Availability Zone goes down, the private subnets in `1b` and `1c` lose their outbound internet access, even though their own zones are fine. This is a single point of failure, and it goes against the multi-location advice in REL10-BP01. The fix is one NAT gateway per AZ, each with its own private route table, which costs more.

I destroyed the network at the end of the lab because the NAT gateway and its Elastic IP bill by the hour. The destroy plan said 18 to destroy, and I read it first to confirm it listed only `class5` resources and not the bucket. I kept the S3 bucket and `bootstrap_state/`, because my empty state now lives in the bucket and the next class continues from there. A bucket holding a tiny state file costs a fraction of a cent.

## Notes on the network build (what went wrong)

- The class `5-Route.tf` used the old `route = [ { ... } ]` list style, which AWS provider 5.x rejects. First it asked for `core_network_arn`. Then, at apply time, it rejected the empty `""` values with `"" is not a valid CIDR block`.
- The first apply created 9 resources (6 subnets, the IGW, the Elastic IP and the NAT gateway). The route tables and their 6 associations failed.
- I rewrote both route tables with standard `route { ... }` blocks, made a new plan (8 to add) and applied it. Together the two applies added the 17 network resources, and `state list` showed 18 including the VPC.
- `plan` did not catch this error. Only `apply` did, so a clean plan is not a guarantee.
- `4-NAT.tf` prints a harmless warning: `vpc = true` is deprecated and should be `domain = "vpc"`.
- A saved plan can only be applied once. When I re-ran my command block, Terraform said "Saved plan is stale", because the first run had already applied it.

## 21 runs

Run 1 took me about 25 minutes from the first plan to the finished destroy, and run 21 took about 13 minutes. The step that got faster the most was the plan, because by then I knew what to look for in the output and where to look for it. The one thing that went wrong was on run 20, when I ran the apply before making a new plan. Terraform refused with "Saved plan is stale", because the old plan file had already been used and the state had changed since. I fixed it by running the plan step first, then the apply.

If I rename `aws_vpc.app1` to `aws_vpc.run01` in my code, Terraform still sees `app1` in the state but no longer finds it in my code, so it plans to destroy the real VPC in AWS and create a new one called `run01`. A resource's address is its identity, so a new name looks like a different resource to Terraform, not a rename of the old one.
