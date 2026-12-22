---
tags:
  - devops
  - hub
type: hub
---

# Setting Up Nginx, Certbot in Ec2

This is the home page for putting web apps behind nginx with free HTTPS certificates on an Ubuntu EC2 instance. Use the runbook when setting up a server, and the concepts note to understand why each step works.

## Notes

- [[EC2 Nginx Certbot - Runbook]]: step-by-step commands to serve a frontend (`bharadwaj.com`) and a backend API (`api.bharadwaj.com`) over HTTPS, with a short explanation for each step and a troubleshooting table.
- [[Nginx and Certbot - How It Works]]: how nginx routes a request, what `sites-available` and `sites-enabled` are, how certbot proves you own a domain, and what changes in nginx once certificates exist.

## Adding a new note

Name the file after the idea, start it with the frontmatter below, and link it here with a one-line summary. Use example domains, never a real server's IP, domain, or email.

```yaml
---
tags:
  - devops
  - devops/<topic>
type: note   # or concept
---
```
