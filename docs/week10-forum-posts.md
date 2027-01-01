# Week 10 · Block A — forum post

**Status: NOT POSTED YET.** Written 15 December 2026, ready to post before the
Session 10 live session (expected 6 January 2027; the course runs one week
late). When it is posted, add the thread, date and time here and note any
differences from this text, as in `week09-forum-posts.md`. Updated on 27
December: answers 2 and 3 now describe the server Carlos chose on 20 December,
not the container service of the first plan.

**How it was written:** drafted with Claude Code on 15 December at Carlos's
request (Sheet item 83). Record it as AI-drafted, as the Week 3, 7, 8 and 9
posts were.

**Where the facts come from:**

- The three questions are from `Week_10_Directed_Learning.pdf`, Block A.
- Prices: https://aws.amazon.com/lightsail/pricing/. Containers, read by Carlos on
  15 December: Nano $7/month, Micro $10/month (Sheet item 76). Server with 1 GB of
  memory: $7/month, read again on 27 December. Carlos chose the server on 20
  December (Sheet item 84).
- The app listens on `0.0.0.0:5000` inside the container (gunicorn, see the
  `Dockerfile`; Sheet item 80).
- The AWS account (Free plan, $100 credits until 15 June 2027) and the
  `CCT-Monthly` budget at $10 are Sheet item 76.

**To check before posting:**

- [x] The price and memory on the pricing page: $7 a month, 1 GB (27 December).
- [x] Whether the Free plan's credits cover Lightsail: AWS's pages say yes
      (`deployment.md`, section 2); not checked in the account itself.
- [x] The plan after the course, in answer 3: Carlos decided on 1 January 2027 to
      shut the server down once the marks are in. Claude Code wrote the sentence and its
      reasons; Carlos confirms them by posting.

---

## Reply — draft

Session 10

What does a TLS certificate actually prove?

It proves that whoever holds the certificate's private key controlled the
domain name at the moment the certificate was issued. A certificate authority
(such as Let's Encrypt) checks this with a challenge that only the owner of the
DNS or the server can answer, then signs a statement binding that domain name
to a public key. When my browser shows the padlock, it has checked that
signature, the dates and that the name matches the address. It does not prove
who the organisation is, or that the site is honest or safe: a phishing site can
have a perfectly valid certificate. And it expires (90 days for Let's Encrypt),
so renewal has to be automatic.

What is the difference between a port being open and a service listening on it?

A port being open is a network question: the firewall lets traffic through to
that port. A service listening is a process question: a program has bound to
that port and is waiting for connections. You need both. If the port is open
but nothing is listening, the connection is refused; if a service is listening
but the firewall blocks the port, the connection just times out. Inside my
container, gunicorn listens on port 5000 on 0.0.0.0. If it listened on
127.0.0.1 instead, it would only accept connections from inside the container,
and Caddy, which receives the visitors in the container next to it, could not
reach it even though the port is "open".

From the pricing page: what will your container service cost per month, and
what will you do about it after the course?

I am not using the container service. A Micro node would cost $10 a month, but my
app keeps its data in one SQLite file, and I found no lasting disk described for
that service, so a new deployment could lose the data. I chose a small Lightsail
server with 1 GB of memory, at $7 a month, which runs the same container and keeps
the file on its own disk. It bills by the hour from the moment it exists, whether anyone uses it or not, so I will create
it shortly before I need it, not weeks ahead. My account has a $10 monthly cost
budget, so the alert will tell me if anything costs more than expected.
After the course I will shut the server down, but only once I have my marks, so
that it stops costing money and there is nothing left online to maintain. I will
delete it, not just stop it, because a stopped server is still billed.
