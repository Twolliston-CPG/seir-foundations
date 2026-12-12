# Lesson 4 Notes — VPC Networking
**Name:** Twolliston  
**Date:** 2026-12-01  
**Region:** us-east-1  
**VPC CIDR:** 10.167.0.0/16

---

## How I put each EC2 in a different public subnet

During the launch wizard, the network assignment happens under the **Network settings**
section — specifically the **VPC** dropdown and the **Subnet** dropdown that appears
immediately below it. By default, AWS pre-selects the account's default VPC and a
subnet inside it, so I had to actively change both fields for every instance. For
Instance A, I selected my `balerica-vpc` (10.167.0.0/16) in the VPC field and then
chose the `10.167.1.0/24` subnet in the Subnet field, which placed it in `us-east-1a`.
For Instance B I repeated the same VPC selection but chose `10.167.2.0/24`
(`us-east-1b`), and for Instance C I chose `10.167.3.0/24` (`us-east-1c`) — a
different subnet each time, one per Availability Zone.

To ensure each instance received a public IPv4 address, I confirmed that **Auto-assign
public IP** was set to **Enable** in the Network settings for every launch. Public
subnets in a custom VPC do not auto-assign public IPs by default the way the default
VPC does, so this had to be set explicitly in the launch wizard each time — or I could
have enabled auto-assign at the subnet level beforehand in VPC → Subnets → Edit subnet
settings. Without a public IP the instance would have no way to receive inbound HTTP
traffic from outside the VPC.

Before the port 80 page would load, four things had to be in place. First, the VPC
needed **DNS hostnames enabled** (VPC → Your VPCs → Actions → Edit VPC settings →
Enable DNS hostnames) so that each instance was assigned a Public IPv4 DNS name rather
than just a raw IP — the class lab page URL uses that DNS name. Second, the **Internet
Gateway** had to be created and attached to the VPC; without it there is no path
between the subnets and the public internet. Third, the **public route table** needed
a route for `0.0.0.0/0` pointing to the IGW, with all three public subnets associated
to it — traffic from an instance in a public subnet that is not associated to this
route table cannot reach the internet. Fourth, the **security group** (created in my
VPC, not the default VPC) had to allow **HTTP (port 80) inbound from My IP**; a
security group from another VPC cannot be reused because security groups are scoped to
a single VPC.

The User Data script from the class lab (`seir_ec2_userdata.sh`) takes a minute or two
to run after launch, so the page did not load immediately when I first tried the DNS
name — I got a connection refused error. Waiting about two minutes and refreshing
resolved it. I also confirmed I was using `http://` in the address bar, not `https://`
— the browser's default to HTTPS would result in a connection reset because the User
Data script only serves on port 80.

When I launched Instance B, I selected the wrong subnet in the Network settings and it landed in `balerica-public-a` (10.167.1.0/24) instead of `balerica-public-b` (10.167.2.0/24) — the private IP came back as `10.167.1.198` instead of a `10.167.2.x` address. I caught the error by checking the private IP against my design file before submitting, terminated the instance, and re-launched it with the correct subnet selected, confirming the new IP was `10.167.2.198`.

---

## BAM_7.1 — check_my_vpc.py

Running `python3 check_my_vpc.py` against my plan (10.167.0.0/16, 9 subnets) printed
`PLAN OK` — all subnets are inside the VPC, on valid /24 boundaries, and non-overlapping.
This matched my hand math from `subnetting_practice_Twolliston.txt`: each /24 starts at a
third-octet multiple of 1 (which is trivially valid since every integer is a multiple of 1),
and the ranges 10.167.1–3.x, 10.167.11–13.x, and 10.167.21–23.x have no shared addresses.
The script confirmed the AWS-usable count of 251 per subnet (256 − 5), which also matched Q10
in my subnetting practice.

Deliberate break — running `python3 check_my_vpc.py --break` replaced `balerica-private2-c`
with `10.167.21.0/25` (a /25 starting at the same address as `balerica-private2-a`'s
`10.167.21.0/24`). The script immediately caught it:

```
OVERLAPS  balerica-private2-a (10.167.21.0/24)  ↔  balerica-private2-c (10.167.21.0/25)
```

A /25 starting at .21.0 sits entirely inside the /24 at .21.0, so the overlap is total —
every address in the /25 is also in the /24. This is exactly the kind of misconfiguration
that would cause AWS to reject the second subnet at creation time.

---

## EC2 Instance notes

| Instance | AZ | Subnet | Private IPv4 | Instance ID | Terminated? |
|----------|----|--------|--------------|-------------|-------------|
| A | us-east-1a | 10.167.1.0/24 | 10.167.1.227 | i-046597e6b6cd2657c | Yes |
| B | us-east-1b | 10.167.2.0/24 | 10.167.2.198 | i-02ead0c6eb36c1aa7 | Yes |
| C | us-east-1c | 10.167.3.0/24 | 10.167.3.19 | i-01d558d02330f726e | Yes |

---

## Cleanup

After taking all three screenshots I terminated the instances from EC2 → Instances →
select all three → Instance state → Terminate. I then checked EC2 → Volumes to confirm
no orphaned EBS volumes remained, and EC2 → Elastic IPs to confirm no addresses were
allocated. Finally I deleted the VPC from VPC → Your VPCs → select balerica-vpc →
Actions → Delete — AWS automatically removed the subnets, route table associations,
and IGW attachment in the same operation.
