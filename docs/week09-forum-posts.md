# Week 9 · Block A — forum post

Posted to the course's Discussion & Posting Forum, thread *Output posting*, as
one reply ("Re: Output posting") on **15 December 2026 at 00:42**, the day
before the Session 9 live session (16 December; the course runs one week late).
The text below is transcribed from a screenshot of the posted reply, unchanged.

**How it was written:** drafted with Claude Code on 15 December at Carlos's
request, from that day's results, and posted as drafted. The post itself does
not carry a "drafted with Claude Code" line; it is recorded here as AI-drafted,
as the Week 3, 7 and 8 posts were.

**Where the facts come from:**

- `docker run --rm hello-world` was run on the Legion on 15 December (Docker
  engine 29.10.1) and printed "Hello from Docker!".
- That day Docker Desktop first failed to start with "initializing Secrets
  Engine … engine.sock … The file cannot be accessed by the system". It was
  fixed with `wsl --shutdown` and deleting the stale `engine.sock` files in
  `%LOCALAPPDATA%\docker-secrets-engine`, without a factory reset.
- The AWS account was created on 15 December on the Free plan; root MFA, the
  `CCT-Monthly` budget ($10) and the Lightsail pricing are Sheet item 76.
- The Lightsail container prices were read from
  https://aws.amazon.com/lightsail/pricing/ on 15 December (Nano $7/month,
  Micro $10/month).

**Differences from the draft:**

- The question numbers (1–3) were dropped in the posted text.
- Two screenshots were attached: the `hello-world` terminal output and the AWS
  "Register virtual MFA device" confirmation page. The second shows the root
  email and the recovery phone number as they were before the phone was
  corrected; they are not reproduced here.

---

## Reply — 15 December 2026, 00:42

Session 9

What is the difference between an image and a container?

An image is a read-only template: the base system, Python, my app's packages
and my code, frozen into one package. A container is a running instance of
that image, with its own small writable layer on top. One image can start many
containers, and when a container is removed, anything written inside it is
lost unless it was saved to a volume. In short, the image is the recipe and
the container is the dish being served from it.

What is a layer, and why does the order of lines in a Dockerfile change how
long a rebuild takes?

Each instruction in a Dockerfile (FROM, COPY, RUN...) creates a layer, and
Docker caches each one. When a layer changes, that layer and every layer after
it are rebuilt, while the ones before it are reused from the cache. That is
why requirements.txt is copied and installed before the rest of the code. My
code changes all the time but my dependencies rarely do, so a one-line edit
only rebuilds the last layer instead of reinstalling every package. If COPY . .
came before pip install, every small change would trigger the slow install
again.

Is Docker working, and do you have an AWS account with MFA enabled?

Yes to both. Docker Desktop (engine 29.10.1) runs on my laptop and docker run
--rm hello-world prints "Hello from Docker!" (screenshot attached). On 15
December it failed to start because of a stale secrets-engine socket file; I
fixed it by shutting down WSL and deleting that file, without a factory reset.
My AWS account was created on 15 December on the Free plan, MFA is enabled on
the root user, and a monthly cost budget alerts me at $10. I read the
Lightsail container pricing: the smallest service (Nano) is $7/month and bills
from the moment it exists.

*[Screenshot: terminal, `docker run --rm hello-world` output]*
*[Screenshot: AWS "Register virtual MFA device" success page]*
