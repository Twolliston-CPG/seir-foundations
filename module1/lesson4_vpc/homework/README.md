# Lesson 4 — VPC Networking
**Name:** Twolliston  
**Region:** us-east-1  
**VPC CIDR:** 10.167.0.0/16  
**Deadline:** 2026-12-01 12:00 PM Eastern

---

## EC2 Instance Table (Section 5.4)

| Instance | Date (local) | Time zone | AZ | Public subnet (from my design) | Private IPv4 | VPC ID | Instance ID | Public IPv4 DNS | Screenshot | Terminated? |
|----------|--------------|-----------|----|--------------------------------|--------------|--------|-------------|-----------------|------------|-------------|
| A | 2026-11-30 | America/New York | us-east-1a | 10.167.1.0/24 | 10.167.1.227 | vpc-0c96cb05660a87403 | i-046597e6b6cd2657c | ec2-100-58-167-39.compute-1.amazonaws.com | [`screenshots/public_subnet_a.jpg`](screenshots/public_subnet_a.jpg) | Yes |
| B | 2026-11-30 | America/New York | us-east-1b | 10.167.2.0/24 | 10.167.2.198 | vpc-0c96cb05660a87403 | i-02ead0c6eb36c1aa7 | ec2-32-194-175-92.compute-1.amazonaws.com | [`screenshots/public_subnet_b.jpg`](screenshots/public_subnet_b.jpg) | Yes |
| C | 2026-11-30 | America/New York | us-east-1c | 10.167.3.0/24 | 10.167.3.19 | vpc-0c96cb05660a87403 | i-01d558d02330f726e | ec2-98-84-149-190.compute-1.amazonaws.com | [`screenshots/public_subnet_c.jpg`](screenshots/public_subnet_c.jpg) | Yes |

---

## Evidence Checklist (Section 8)

| Item | File | Done? |
|------|------|-------|
| Bahga section 2.6 | — | Yes |
| `RFC_1918_Explanation.md` | — | Yes |
| Maarek SAA Section 27 + section quiz | [`screenshots/Maarek_Section27_quiz.jpg`](screenshots/Maarek_Section27_quiz.jpg) | Yes |
| Subnet Mask - Explained video | — | Yes |
| Professor Messer Network+ 1.6 and 1.7 | — | Yes |
| Network architecture | [`network_architecture_Twolliston.txt`](network_architecture_Twolliston.txt) | Yes |
| Class EC2 lab in my VPC: port 80, one per public subnet | [`screenshots/public_subnet_a.jpg`](screenshots/public_subnet_a.jpg), [`screenshots/public_subnet_b.jpg`](screenshots/public_subnet_b.jpg), [`screenshots/public_subnet_c.jpg`](screenshots/public_subnet_c.jpg) | Yes |
| EC2 instance table (Section 5.4) | in this README | Yes |
| Notes: how I put each EC2 in a different subnet | [`lesson4_notes.md`](lesson4_notes.md) | Yes |
| Cisco Binary Game | [`screenshots/binary_game_high_score.jpg`](screenshots/binary_game_high_score.jpg) | Yes |
| Subnetting practice (20 questions, work shown) | [`subnetting_practice_Twolliston.txt`](subnetting_practice_Twolliston.txt) | Yes |
| BAM_7.1: check_my_vpc.py PLAN OK | [`screenshots/BAM_7.1.jpg`](screenshots/BAM_7.1.jpg) | Yes |
| BAM_7.2: Jira backlog screenshots | [`screenshots/BAM_7.2a.jpg`](screenshots/BAM_7.2a.jpg), [`screenshots/BAM_7.2b.jpg`](screenshots/BAM_7.2b.jpg) | Yes |
| BAM_7.3: Change request + classmate approval | [`screenshots/BAM_7.3a.jpg`](screenshots/BAM_7.3a.jpg), [`screenshots/BAM_7.3b.jpg`](screenshots/BAM_7.3b.jpg) | Yes |
| BAM_7.4: Resource map — all 9 subnets | [`screenshots/BAM_7.4.jpg`](screenshots/BAM_7.4.jpg) | Yes |
| BAM_7.5: Teardown ticket Done | [`screenshots/BAM_7.5.jpg`](screenshots/BAM_7.5.jpg) | Yes |
| BAM_7.6: vpc_to_jira.py output | [`screenshots/BAM_7.6.jpg`](screenshots/BAM_7.6.jpg) | Yes |
| BAM_7.7: Runbook Gates 01–03 + bash -n PASS | [`screenshots/BAM_7.7.jpg`](screenshots/BAM_7.7.jpg) | Yes |

---

**My binary game high score:** 200

**Subnetting practice:** 12 / 20 correct on the first try. The question that took me longest was Q20 — proving VPC CIDR safety against 10.0.0.0/12 required working in binary on the second octet and I initially misread option (a) as unsafe before catching that second octet 20 falls outside the 0–15 range of the /12.

**My VPC CIDR and region:** `10.167.0.0/16` in `us-east-1`

**The hardest part of the design:** Choosing the right subnet size for the private tiers was the hardest decision — /24 is the obvious default, but the constraint of 1,000 usable addresses forced me to go to /22, and /22 subnets must start on third-octet multiples of 4, which meant I couldn't just number them sequentially from where the public subnets ended. I had to pick a clean starting point (octet 16) that was both far enough above the public subnets to leave headroom and aligned to a /22 boundary, then verify that the two private tiers didn't overlap each other across their 4-octet spans.
