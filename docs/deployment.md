# Deployment guide: Scaling on AWS Lightsail

> **DRAFT, not yet deployed.** Written by Claude Code on 19 December 2026 (to-do item 85). The AWS steps have **not been
> run**. The Docker steps were rehearsed on the laptop that day and again on 20 and 27 December, see section 9. After the real deployment, correct
> whatever differed and remove this notice.

## 1 · Decision needed first: where the app runs

Matt's requirement (16 December): the data must survive a restart **and** a new deployment. The app keeps its data in one
SQLite file, so the file needs a disk that outlives the container.

| | A · Lightsail **instance** (recommended) | B · Lightsail **container service** (the Week 10 plan) |
|---|---|---|
| What it is | A small Linux computer that runs our Docker Compose file | AWS runs the container for us |
| Data after a new deployment | Kept, in a Docker volume on the instance's disk | No persistent disk is described in the AWS pages read [1][2]. Treat the file as lost |
| HTTPS | We add it (Caddy, step 5) and need a host name | Included, with an AWS address |
| Price per month | Nano 0.5 GB $5 · Micro 1 GB $7 [3] | Nano 0.5 GB $7 · Micro 1 GB $10 [3] |
| Our work | More: updates, HTTPS, backups | Less, but the database would have to change |

**Recommended: A, the Micro instance ($7).** B would need a different database, which the project rules exclude. This replaced
the first plan (container service, Micro, $10). *Confirm with Matt on 6 January.*

**Carlos's decision, 20 December 2026:** A, the Micro instance, with the free `sslip.io` name and a clean demo database. It
replaces the choice of 12 December (container service), because the data must survive a new deployment.

The rest of this guide is for option A.

## 2 · Before you start

- [ ] The pull requests you want live are merged into `main` and the tests pass.
- [ ] AWS CLI signed in as an IAM user, never the root account (item 82).
- [ ] The AWS account can use Lightsail. AWS lists Lightsail among the services of the new Free
      Tier [9] and says the credits can be used for virtual servers "in both Free and Paid plans" [10] (read 27 December).
      Not checked in this account: look at the credits in the billing page after the first day.
- [ ] A host name for HTTPS. Caddy needs a name that points at the server [5]. Use your own domain, or a free service such
      as `sslip.io`, which turns an IP address into a name (`3-250-1-2.sslip.io`). The free option is not tested.
      All its users share one weekly limit of Let's Encrypt certificates, which ran out in February 2026 and was raised to
      200,000 in March [11]. If that happens, Caddy tries a second issuer, ZeroSSL, by itself [5].
- [ ] The budget alert is on.

**The IAM user**, made once by Carlos in the AWS website (IAM, then Users, then Create user): name `scaling-deploy`, with console
access and two permissions. One is the AWS policy `SignInLocalDevelopmentAccess`, which `aws login` needs [8]. The other is an inline
policy that allows Lightsail and nothing else:

```json
{"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Action": "lightsail:*", "Resource": "*"}]}
```

Sign out of the root user, then sign in from the laptop. The browser opens, and no permanent key is saved on the laptop:

```powershell
aws login --region eu-west-1
```

Check the account. The first command must **not** end in `:root`:

```powershell
aws sts get-caller-identity --query Arn --output text
```

```powershell
aws lightsail get-regions --query "regions[?name=='eu-west-1'].name" --output text
```

## 3 · Create the server

Look up the current ids, because AWS changes them. Expect something like `ubuntu_24_04` and `micro_3_0`:

```powershell
aws lightsail get-blueprints --region eu-west-1 --query "blueprints[?platform=='LINUX_UNIX' && type=='os'].[blueprintId,name]" --output table
```

```powershell
aws lightsail get-bundles --region eu-west-1 --query "bundles[?price<=``12``].[bundleId,price,ramSizeInGb,publicIpv4AddressCount]" --output table
```

Choose the one that costs $7, has 1 GB and shows `1` in the last column. Another plan with 1 GB costs $5 but has no
ordinary (IPv4) address, so many networks could not open the app.

Create the instance. **Charges start here.** Put in the ids you found:

```powershell
aws lightsail create-instances --region eu-west-1 --instance-names scaling-web --availability-zone eu-west-1a --blueprint-id ubuntu_24_04 --bundle-id micro_3_0
```

Give it a fixed address. Without one, the address changes when the instance stops:

```powershell
aws lightsail allocate-static-ip --region eu-west-1 --static-ip-name scaling-ip
```

```powershell
aws lightsail attach-static-ip --region eu-west-1 --static-ip-name scaling-ip --instance-name scaling-web
```

```powershell
aws lightsail get-static-ip --region eu-west-1 --static-ip-name scaling-ip --query staticIp.ipAddress --output text
```

Open web traffic. This command replaces the whole list, so it must include port 22 (remote access). Port 5000 stays
closed on purpose:

```powershell
aws lightsail put-instance-public-ports --region eu-west-1 --instance-name scaling-web --port-infos fromPort=22,toPort=22,protocol=tcp fromPort=80,toPort=80,protocol=tcp fromPort=443,toPort=443,protocol=tcp
```

Point your host name at the fixed address (an A record), unless you use `sslip.io`.

## 4 · Install Docker on the server

In the Lightsail website, open the instance and choose **Connect using SSH**. From here to step 6, type in that window.
These are Docker's own instructions for Ubuntu [6], plus `-y`, so that you can paste the whole block: without it, the
installer stops to ask and can swallow the lines that follow.

```bash
sudo apt update
sudo apt install -y ca-certificates curl git
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
sudo tee /etc/apt/sources.list.d/docker.sources <<END
Types: deb
URIs: https://download.docker.com/linux/ubuntu
Suites: $(. /etc/os-release && echo "${UBUNTU_CODENAME:-$VERSION_CODENAME}")
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
END
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

Check it: `sudo docker run --rm hello-world` must print a greeting.

## 5 · Settings

```bash
git clone https://github.com/carlosmariamunozmorilas/lowcode-project.git scaling
cd scaling
```

**5.1 · Secrets.** Carlos types these on the server. They are never committed, sent by chat or pasted into a document.

```bash
umask 077
nano .env
```

| Name | What to put |
|---|---|
| `COMPOSE_FILE` | `docker-compose.yml:docker-compose.prod.yml` |
| `SITE_HOST` | The host name only, without `https://` |
| `SECRET_KEY` | A **new** value, not the laptop's: `openssl rand -hex 32` |
| `DEMO_PASSWORD` | A **new** password for the demo accounts. The default one is in the public repository |
| `OUTBOX_SECRET` | A new value, made the same way |
| `API_SECRET_SHOP_INTAKE`, `API_SECRET_BELOW_TARGET_ALERT`, `API_SECRET_APPROVAL_ROUTING`, `API_SECRET_REPORT_DRAFT` | The same four values that Make has |
| `MAKE_WEBHOOK_DATA_LOADED`, `MAKE_WEBHOOK_ACTIONS` | Leave out until step 7 |

**5.2 · Production file.** [`docker-compose.prod.yml`](../docker-compose.prod.yml) is in the repository. It adds Caddy for
HTTPS, closes port 5000 to the internet, restarts the containers with the server and marks the session cookie as "HTTPS
only". The app does not start if a required value is missing.

## 6 · Start and check

```bash
sudo docker compose up -d --build
sudo docker compose ps
```

The first start creates the fictional demo database, with shop data from May to October 2026. The laptop's database,
with the November and December test runs, is **not** copied.

- [ ] Both containers say `Up`.
- [ ] `https://<host name>/login` opens with a padlock.
- [ ] It opens on a phone with the Wi-Fi off.
- [ ] Signing in works with the new password, and **fails** with the old default one.
- [ ] `https://<host name>/clients/999` shows "Not found", not an error page.
- [ ] **Restart:** change something small, run `sudo docker compose restart`, and it is still there.
- [ ] **New deployment:** run `sudo docker compose up -d --build --force-recreate`, and it is still there.

If something fails, `sudo docker compose logs --tail 50` shows why.

## 7 · Connect Make

1. In Make, set the team variable `scaling_app_url` to `https://<host name>`, with no slash at the end.
2. Put the two webhook addresses in `.env` and run `sudo docker compose up -d`.
3. Run A2 once by hand and check its rows in the run log. Only then turn on the schedules.

A2 loads at most 31 missing days per store per run, so the new database needs more than one run to catch up.

## 8 · Update, back up, go back

**Back up before every update.** This makes a safe copy while the app is running:

```bash
sudo docker compose exec web python -c "import sqlite3; sqlite3.connect('/data/marketingops_v2.db').backup(sqlite3.connect('/data/backup.db'))"
sudo docker compose cp web:/data/backup.db ~/scaling-backup-$(date +%F-%H%M).db
git rev-parse HEAD
```

Write down the code that the last line prints: it is the version to go back to. A copy of the whole server, from the laptop
(snapshots cost $0.05 per GB a month [3]):

```powershell
aws lightsail create-instance-snapshot --region eu-west-1 --instance-name scaling-web --instance-snapshot-name scaling-before-update
```

**Update:**

```bash
git pull
sudo docker compose up -d --build
sudo docker compose exec web flask --app app upgrade-db
```

The last line brings the database up to date with the new version. Run it every time: when there is
nothing to do it says "Nothing to apply". Until it has run, some pages can fail.

**Go back to the previous version.** If `upgrade-db` said "Applied", the old version cannot use the
upgraded database: after these two lines, also go back to the previous data (below). If not, the data
stays as it is:

```bash
git checkout <the code you wrote down>
sudo docker compose up -d --build
```

When the problem is solved, `git checkout main` returns to the normal version.

**Go back to the previous data.** This replaces everything entered since the backup:

```bash
sudo docker compose stop web
sudo docker compose run --rm --no-deps web cp /data/backup.db /data/marketingops_v2.db
sudo docker compose start web
```

**Never run `docker compose down -v`.** The `-v` deletes the database.

## 9 · What was rehearsed, and what was not

On the laptop, 19 December 2026, in a separate Docker project that was deleted afterwards, with throwaway secrets:

| Checked | Result |
|---|---|
| Both files together build and start | Yes |
| Sign-in page over HTTPS through Caddy | 200, with a local test certificate |
| A test user is still there after `--force-recreate` and after `down` and `up` | Yes |
| Backup, deletion of the test user, restore | The user came back |
| A badly signed request to the API | 401 |
| Memory in use | About 68 MB for the app and 17 MB for Caddy |

Rehearsed again on 20 December with the committed `docker-compose.prod.yml`: `http://` goes to `https://`; the session cookie is
marked `Secure`; the new password signs in and the old default one does not (401); `/clients/999` gives 404 to a signed-in
user; a mark in the database is still there after `--force-recreate`.

Rehearsed a third time on 27 December, following sections 5, 6 and 8 with a copy of the repository
([output](evidence/session10/rehearsal-2026-12-27.txt)):

| Checked | Result |
|---|---|
| Start the version before the costs change, back it up, update to `main` | Works; between the update and `upgrade-db`, an action's page gives an error (500), as section 8 warns |
| `upgrade-db`, twice | "Applied", then "Nothing to apply"; the data is kept |
| Go back to the old code, then to the old data | Works; the data is as it was in the backup |
| Sign-in, `http://` to `https://`, `Secure` cookie, old password refused, 404, signed and badly signed API requests | As expected at every step |
| App limited to 768 MB and Caddy to 128 MB | About 69 MB and 21 MB in use |
| Build the image with 768 MB of memory | Works, 22 seconds on the laptop's processor |
| Section 4 on a clean Ubuntu 24.04 | Docker and Compose install, the repository downloads, both files are accepted, and a missing secret is refused |
| Shape of six of the AWS commands | Accepted by the AWS program, without sending them |

**Not tested:** any AWS command for real, starting Docker on the real server, the real certificate, building on the server's
slower processor, and Make calling the deployed app. With the old code on the upgraded data, pages open; saving was not tried.

## 10 · Switch everything off

Only after CA2 is marked; keep the app running until at least the end of January. **A stopped instance is still
charged** [7]; only deleting it ends the cost.

1. Turn off the Make schedules, or they will fail and send error emails.
2. Make a last backup (section 8) and download it to the laptop.
3. Delete the server. **This deletes the database for good:**

```powershell
aws lightsail delete-instance --region eu-west-1 --instance-name scaling-web
```

4. Release the address, because an unused one is charged [7]:

```powershell
aws lightsail release-static-ip --region eu-west-1 --static-ip-name scaling-ip
```

5. Delete the snapshots. List them, then delete each one by name:

```powershell
aws lightsail get-instance-snapshots --region eu-west-1 --query "instanceSnapshots[].name" --output text
```

```powershell
aws lightsail delete-instance-snapshot --region eu-west-1 --instance-snapshot-name scaling-before-update
```

6. Check the bill two days later.

## Sources (read 19 December 2026)

1. AWS, Container services: https://docs.aws.amazon.com/lightsail/latest/userguide/amazon-lightsail-container-services.html
2. AWS, Container service deployments: https://docs.aws.amazon.com/lightsail/latest/userguide/amazon-lightsail-container-services-deployments.html
3. AWS, Lightsail pricing: https://aws.amazon.com/lightsail/pricing/
4. AWS, Free Tier: https://aws.amazon.com/free/
5. Caddy, Automatic HTTPS: https://caddyserver.com/docs/automatic-https
6. Docker, Install on Ubuntu: https://docs.docker.com/engine/install/ubuntu/
7. AWS, Lightsail FAQ: https://aws.amazon.com/lightsail/faq/
8. AWS, Sign in with console credentials: https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sign-in.html (read 20 December 2026)
9. AWS, Services for the new sign-up: https://docs.aws.amazon.com/accounts/latest/reference/supported-services-sign-up-new.html (read 27 December 2026)
10. AWS, Free Lightsail: https://aws.amazon.com/free/compute/lightsail/ (read 27 December 2026)
11. sslip.io, certificate limit, issue 108: https://github.com/cunnie/sslip.io/issues/108 (read 27 December 2026)
