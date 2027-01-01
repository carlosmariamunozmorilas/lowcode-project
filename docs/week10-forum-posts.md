# Week 10 · Block A — forum post

**Status: NOT POSTED YET.** Written 15 December 2026, ready to post before the
Session 10 live session (expected 6 January 2027; the course runs one week
late). When it is posted, add the thread, date and time here and note any
differences from this text, as in `week09-forum-posts.md`. Updated on 27
December: answers 2 and 3 now describe the server Carlos chose on 20 December,
not the container service of the first plan.

**How it was written:** drafted with Claude Code on 15 December at Carlos's
request (Sheet item 83). The text below is the reworded version Carlos supplied on 1
January 2027; the earlier draft is in Git's history. Record it as AI-drafted, as the Week 3, 7, 8 and 9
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
      shut the server down once the marks are in. Claude Code drafted the sentence and its
      reasons; Carlos's version keeps them.

---

## Reply — final text, not posted yet

Session 10

**What does a TLS certificate actually prove?**

A TLS certificate confirms that the person or system holding the private key demonstrated control over the domain when the certificate was issued. A certificate authority, such as Let’s Encrypt, verifies this control through a challenge involving the domain’s DNS settings or web server. Once verified, the authority digitally signs a certificate linking the domain name to a public key.

When my browser displays the padlock, it has checked the certificate’s signature, validity period and whether the domain matches the website address. This does not guarantee that the organisation is trustworthy or that the website is safe. Even a phishing website can obtain a valid certificate. Certificates also expire. Let’s Encrypt certificates traditionally last 90 days, making automatic renewal important.

**What is the difference between an open port and a service listening on it?**

An open port means that network rules allow traffic to reach that port. A listening service means that an application is attached to the port and waiting for incoming connections. Both conditions are necessary for a successful connection.

If the port is accessible but no application is listening, the connection will typically be refused. If the application is listening but a firewall silently blocks the traffic, the connection will usually time out.

In my container, Gunicorn listens on port 5000 using the address `0.0.0.0`. This allows it to accept connections through the container’s network interfaces. If I configured it to use `127.0.0.1`, it would only accept connections from within the same container. Caddy, running in a separate container and handling incoming visitors, would then be unable to connect to Gunicorn even if the port were open.

**From the pricing page, how much will your container service cost per month, and what will you do after the course?**

I decided against using the managed container service. Although a Micro node would cost $10 per month, my application stores its data in a single SQLite file. I could not find a description of persistent storage for that service, so I was concerned that the file could be lost during a new deployment.

Instead, I selected a small Lightsail server with 1 GB of memory for $7 per month. It can run the same container and store the SQLite file on the server’s disk.

Lightsail charges by the hour from the moment the server is created, even when nobody is using it. For this reason, I plan to create it shortly before I need it. I have also set a monthly budget of $10 on my account to receive an alert if costs exceed my expectations.

Once the course is finished and I have received my marks, I will delete the server to avoid further charges and maintenance. Simply stopping it would still result in billing.
