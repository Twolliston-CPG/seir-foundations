# Lesson 4 Homework Runbook
**Course:** SEIR Foundations — Module 1, Lesson 4  
**Deadline:** Tuesday, December 1, 2026, 12:00 PM Eastern  
**Submission:** Send to Theo via DM or email  

> **Your VPC CIDR is based on your birth year.**  
> Formula: `10.1<last two digits of birth year>.0.0/16`  
> Born 1967 → `10.167.0.0/16`  
> Every address below uses `<YY>` — replace with your two digits throughout.

---

## Pre-work: Reading and Videos

Complete before starting the subnetting practice and network design.

| What | Where |
|---|---|
| Bahga section 2.6 | Textbook |
| RFC_1918_Explanation.md | Course repo |
| Maarek SAA Section 27 + section quiz | Udemy |
| Subnet Mask - Explained | YouTube (link in homework file) |
| Professor Messer Network+ 1.6 and 1.7 | YouTube (link in homework file) |

**Screenshot required:** Maarek Section 27 quiz results page + computer clock.  
Save as: `screenshots/Maarek_Section27_quiz.jpg`

---

## Step 1 — Set Up Folder Structure

Create in your homework repo:

```
module1/lesson4_vpc/homework/
├── README.md
├── network_architecture_<YourName>.txt
├── subnetting_practice_<YourName>.txt
├── lesson4_notes.md
└── screenshots/
    ├── Maarek_Section27_quiz.jpg
    ├── binary_game_high_score.jpg
    ├── public_subnet_a.jpg
    ├── public_subnet_b.jpg
    └── public_subnet_c.jpg
```

---

## Step 2 — Write Your Network Architecture File

File: `network_architecture_<YourName>.txt`

Copy Theo's template and replace every `20` in the second octet with `1<YY>`:

```
NETWORK ARCHITECTURE — <YourName>
Designed for region: us-east-1
Availability Zones:  us-east-1a, us-east-1b, us-east-1c

VPC
  Name:        balerica-vpc
  CIDR:        10.1<YY>.0.0/16

Public Subnet
A: 10.1<YY>.1.0/24    (us-east-1a)
B: 10.1<YY>.2.0/24    (us-east-1b)
C: 10.1<YY>.3.0/24    (us-east-1c)

Private Subnet 1
A: 10.1<YY>.11.0/24   (us-east-1a)
B: 10.1<YY>.12.0/24   (us-east-1b)
C: 10.1<YY>.13.0/24   (us-east-1c)

Private Subnet 2
A: 10.1<YY>.21.0/24   (us-east-1a)
B: 10.1<YY>.22.0/24   (us-east-1b)
C: 10.1<YY>.23.0/24   (us-east-1c)

WHY I DESIGNED IT THIS WAY
(at least 5 sentences: explain /16 and /24, AWS usable addresses per subnet,
how to read tier and AZ from an IP address alone, and growth/expansion rationale)
```

---

## Step 3 — Build Your VPC in AWS (Click-Ops)

### 3.1 Create the VPC
1. VPC → Your VPCs → **Create VPC**
2. Select **VPC only**
3. Name tag: `balerica-vpc`
4. IPv4 CIDR: `10.1<YY>.0.0/16`
5. **Create VPC**

### 3.2 Enable DNS Hostnames
1. Select `balerica-vpc`
2. **Actions → Edit VPC settings**
3. Check **Enable DNS hostnames** → **Save**

> Without this, instances get no Public IPv4 DNS name and screenshots won't work.

### 3.3 Create the Internet Gateway
1. VPC → Internet Gateways → **Create internet gateway**
2. Name: `balerica-igw` → **Create**
3. **Actions → Attach to VPC** → select `balerica-vpc` → **Attach**

### 3.4 Create 3 Public Subnets

Repeat for each AZ:

1. VPC → Subnets → **Create subnet**
2. VPC ID: `balerica-vpc`

| Subnet name | AZ | CIDR |
|---|---|---|
| `balerica-public-a` | `us-east-1a` | `10.1<YY>.1.0/24` |
| `balerica-public-b` | `us-east-1b` | `10.1<YY>.2.0/24` |
| `balerica-public-c` | `us-east-1c` | `10.1<YY>.3.0/24` |

### 3.5 Enable Auto-Assign Public IP on Each Subnet

For each of the 3 public subnets:
1. Select subnet → **Actions → Edit subnet settings**
2. Check **Enable auto-assign public IPv4 address** → **Save**

### 3.6 Create the Public Route Table
1. VPC → Route Tables → **Create route table**
2. Name: `balerica-public-rt`, VPC: `balerica-vpc` → **Create**

### 3.7 Add the Internet Route
1. Select `balerica-public-rt` → **Routes tab → Edit routes**
2. **Add route**: Destination `0.0.0.0/0`, Target → **Internet Gateway** → `balerica-igw`
3. **Save changes**

### 3.8 Associate All 3 Public Subnets
1. Select `balerica-public-rt` → **Subnet associations tab → Edit subnet associations**
2. Check `balerica-public-a`, `balerica-public-b`, `balerica-public-c`
3. **Save associations**

---

## Step 4 — Create the Security Group

1. EC2 → Security Groups → **Create security group**
2. Name: `balerica-web-sg`
3. VPC: `balerica-vpc` *(must be your VPC, not the default)*
4. Inbound rules → **Add rule**: Type `HTTP`, Port `80`, Source `My IP`
5. **Create security group**

> **My IP** = your current public IP address. AWS fills it in automatically when you select it from the Source dropdown. Run `curl ifconfig.me` in your terminal to see it.

---

## Step 5 — Launch 3 EC2 Instances

Launch each instance **separately** — one per subnet.

For each instance:

1. EC2 → Instances → **Launch instances**
2. Name: `balerica-public-a` (then `b`, then `c`)
3. AMI: **Amazon Linux 2023**
4. Instance type: **t2.micro** (or class default)
5. Key pair: your existing key pair
6. **Network settings → Edit:**
   - VPC: `balerica-vpc`
   - Subnet:

     | Instance | Subnet | CIDR |
     |---|---|---|
     | A | `balerica-public-a` | `10.1<YY>.1.0/24` |
     | B | `balerica-public-b` | `10.1<YY>.2.0/24` |
     | C | `balerica-public-c` | `10.1<YY>.3.0/24` |

   - Auto-assign public IP: **Enable**
   - Security group: **existing** → `balerica-web-sg`
7. **Advanced details → User data:** paste the full `seir_ec2_userdata.sh` script
8. **Launch instance**

---

## Step 6 — Take Screenshots

Wait **2–3 minutes** after each launch for the User Data script to finish.

For each instance:
1. EC2 → Instances → select instance → **Details tab** → copy **Public IPv4 DNS**
2. Open browser, go to: `http://<Public IPv4 DNS>` *(must be `http://`, not `https://`)*
3. The lab page shows: **Instance Private Ip Address**, **Availability Zone**, **Virtual Private Cloud (VPC)**

**Verify before screenshotting:**

| Instance | Private IP must start with | AZ |
|---|---|---|
| A | `10.1<YY>.1.` | `us-east-1a` |
| B | `10.1<YY>.2.` | `us-east-1b` |
| C | `10.1<YY>.3.` | `us-east-1c` |

- All 3 must show the **same VPC ID**
- Address bar must show `http://` not `https://`

Each screenshot must show in one image:
1. Browser address bar with `http://<Public IPv4 DNS>`
2. The lab page (private IP, AZ, VPC ID)
3. Your computer's clock with the date

Save as: `screenshots/public_subnet_a.jpg`, `public_subnet_b.jpg`, `public_subnet_c.jpg`

---

## Step 7 — Fill In README.md

From the lab page: **Private IPv4**, **VPC ID**  
From EC2 → Instances → Details: **Instance ID**, **Public IPv4 DNS**

Fill in the EC2 instance table:

| Instance | Date | TZ | AZ | Public subnet | Private IPv4 | VPC ID | Instance ID | Public IPv4 DNS | Screenshot | Terminated? |
|---|---|---|---|---|---|---|---|---|---|---|
| A | | America/Chicago | us-east-1a | 10.1\<YY\>.1.0/24 | | | | | screenshots/public_subnet_a.jpg | Yes |
| B | | America/Chicago | us-east-1b | 10.1\<YY\>.2.0/24 | | | | | screenshots/public_subnet_b.jpg | Yes |
| C | | America/Chicago | us-east-1c | 10.1\<YY\>.3.0/24 | | | | | screenshots/public_subnet_c.jpg | Yes |

---

## Step 8 — Cleanup

Do immediately after screenshots are confirmed good.

1. Select all 3 instances → **Instance state → Terminate**
2. EC2 → **Volumes** → confirm no orphaned volumes
3. EC2 → **Elastic IPs** → confirm none allocated
4. VPC → Your VPCs → select `balerica-vpc` → **Actions → Delete VPC** → type `delete` → confirm

---

## Step 9 — Cisco Binary Game

1. Play at: https://learningcontent.cisco.com/games/binary/index.html
2. Memorize the 8 weights: **128, 64, 32, 16, 8, 4, 2, 1**
3. Screenshot your high score + computer clock
4. Save as: `screenshots/binary_game_high_score.jpg`

---

## Step 10 — Subnetting Practice

File: `subnetting_practice_<YourName>.txt`

**20 questions total. Work must be shown for every answer — no work = no credit.**

Format:
```
SUBNETTING PRACTICE — <YourName>

Q1:
Answer:
Work:

Fixed:   ← only needed if you got it wrong on the first try
```

Questions 1–7 come from `RFC_1918_Explanation.md`.  
Questions 8–20 are in Sections 7.3–7.5 of the homework file.

---

## Step 11 — Write lesson4_notes.md

Required section: **"How I put each EC2 in a different public subnet"** (at least 5 sentences)

Cover:
- Where in the launch wizard you chose the VPC and subnet for each instance
- How you ensured each instance got a public IPv4 address
- What had to be set up before port 80 would load (route table, security group, DNS hostnames)
- Anything that went wrong and how you fixed it

---

## Step 12 — Commit and Push

```bash
cd <your-homework-repo>
git add module1/lesson4_vpc/homework/
git commit -m "Add Module 1 Lesson 4 VPC homework"
git push
```

Push before **Tuesday, December 1, 2026, 12:00 PM Eastern**.

---

## Common Problems

| Symptom | Fix |
|---|---|
| Page won't load — connection refused | Wait 2 more minutes; User Data script still running |
| Browser redirects to `https://` | Type `http://` manually and force HTTP |
| No Public IPv4 DNS shown on instance | DNS hostnames not enabled on the VPC — enable it, then stop/start the instance |
| Security group not available in launch wizard | You created it in the wrong VPC — make a new one in `balerica-vpc` |
| Private IP is in wrong subnet | Wrong subnet selected at launch — terminate and re-launch in the correct subnet |
| VPC IDs differ across screenshots | Instances are in different VPCs — check subnet selection on the ones that are wrong |

---

## Submission Checklist

| Item | File | Done? |
|---|---|---|
| Bahga section 2.6 | — | |
| RFC_1918_Explanation.md | — | |
| Maarek SAA Section 27 + quiz | `screenshots/Maarek_Section27_quiz.jpg` | |
| Subnet Mask - Explained video | — | |
| Professor Messer Network+ 1.6 and 1.7 | — | |
| Network architecture (your CIDR, 3 public + 6 private subnets, why section) | `network_architecture_<YourName>.txt` | |
| EC2 lab: port 80, one instance per public subnet | `screenshots/public_subnet_a/b/c.jpg` | |
| EC2 instance table | in README.md | |
| Notes: how I put each EC2 in a different subnet | `lesson4_notes.md` | |
| Cisco Binary Game high score | `screenshots/binary_game_high_score.jpg` | |
| Subnetting practice: 20 questions, work shown | `subnetting_practice_<YourName>.txt` | |
| Everything pushed to GitHub | — | |
| Sent to Theo via DM or email | — | |
