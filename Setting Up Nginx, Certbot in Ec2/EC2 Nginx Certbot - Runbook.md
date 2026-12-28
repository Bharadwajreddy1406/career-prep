---
tags:
  - devops
  - devops/nginx
type: note
---

# EC2 Nginx Certbot - Runbook

This runbook puts two apps on one Ubuntu EC2 server, each on its own domain, with HTTPS:

- Frontend: `bharadwaj.com` → app on port `3000`
- Backend API: `api.bharadwaj.com` → app on port `8000`

Follow the steps in order. You only change the values in step 1.

Want the "why" behind each step? Read [[Nginx and Certbot - How It Works]].

---

## The goal

![Nginx on EC2 architecture](../shared_Images/nginx-ec2-architecture.png)

- **nginx** is a **reverse proxy**: a program that receives every request from the internet and forwards it to the right app on the server.
- The apps listen only on `127.0.0.1` (the server itself), so the internet cannot reach them directly.

---

## Step 0: Prepare AWS and DNS

Do this in the AWS console and your domain provider, before you log in to the server.

| Task | Where | Why |
| --- | --- | --- |
| Attach an **Elastic IP** to the instance | EC2 → Elastic IPs | A normal public IP changes when the instance restarts. An Elastic IP stays fixed. |
| Add a **DNS A record** for `bharadwaj.com` and `api.bharadwaj.com`, both pointing to the Elastic IP | Domain registrar or Route 53 | An A record links a domain name to an IP address. |
| Open inbound ports **80** and **443** to everyone, and **22** to your IP only | EC2 → Security groups | 80 = HTTP, 443 = HTTPS, 22 = SSH. Keep 3000 and 8000 **closed**. |

---

## Step 1: Set your values

These are **shell variables**: names that hold a value for the current terminal. Every later command uses them.

```bash
DOMAIN="bharadwaj.com"            # frontend
API_DOMAIN="api.bharadwaj.com"    # backend
FRONTEND_PORT=3000                # where the frontend app listens
API_PORT=8000                     # where the backend app listens
SITE=bharadwaj                    # name of the nginx site file
EMAIL="you@example.com"           # Let's Encrypt sends expiry warnings here
SERVER_IP="<your Elastic IP>"
```

**Check a value:**

```bash
echo "$DOMAIN"
```

Output:

```
bharadwaj.com
```

> Variables are lost when you log out. Set them again after you reconnect.

---

## Step 2: Install nginx and check DNS

```bash
sudo apt update && sudo apt install -y nginx
nginx -v
```

Output (version varies):

```
nginx version: nginx/1.24.0 (Ubuntu)
```

Now check that DNS points to your server. `dig +short` prints the IP a domain points to.

```bash
dig +short "$DOMAIN"
dig +short "$API_DOMAIN"
```

Output (example IP; you must see **your** Elastic IP):

```
203.0.113.10
203.0.113.10
```

Check the firewall:

```bash
sudo ufw status
```

- `Status: inactive` → fine.
- `Status: active` → run `sudo ufw allow 'Nginx Full'` to open 80 and 443.

> **`dig` prints nothing?** The record is missing or not visible yet. Find your nameservers with `dig +short NS bharadwaj.com`, then ask one directly: `dig +short "$DOMAIN" @<nameserver>`. Wait until it prints your IP before going on.

---

## Step 3: Create the HTTP site

First we serve plain HTTP on port 80. It must work before certbot, because Let's Encrypt checks your domain over HTTP.

### 3a. Write the site file

One file with two `server` blocks. Each block says: "requests for this domain go to this local port".

```bash
sudo tee /etc/nginx/sites-available/$SITE.conf > /dev/null <<'EOF'
# HTTP only. Replaced by the HTTPS version in step 7.

# Frontend
server {
    listen 80;
    server_name __DOMAIN__;

    location / {
        proxy_pass http://127.0.0.1:__FRONTEND_PORT__;
        proxy_set_header Host              $host;
        proxy_set_header X-Real-IP         $remote_addr;
        proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}

# Backend API
server {
    listen 80;
    server_name __API_DOMAIN__;

    client_max_body_size 50M;      # largest upload nginx accepts

    location / {
        proxy_pass http://127.0.0.1:__API_PORT__;
        proxy_set_header Host              $host;
        proxy_set_header X-Real-IP         $remote_addr;
        proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 120s;   # how long to wait for a slow API reply
    }
}
EOF

sudo sed -i -e "s/__DOMAIN__/$DOMAIN/g"               -e "s/__API_DOMAIN__/$API_DOMAIN/g" \
            -e "s/__FRONTEND_PORT__/$FRONTEND_PORT/g" -e "s/__API_PORT__/$API_PORT/g" \
            /etc/nginx/sites-available/$SITE.conf
```

**Why `'EOF'` in quotes, then `sed`?** The quotes stop the shell from replacing nginx's own variables like `$host`. So we write `__PLACEHOLDERS__`, and `sed` (a find-and-replace tool) fills in the real values.

**Check it worked:**

```bash
grep server_name /etc/nginx/sites-available/$SITE.conf
```

Output:

```
    server_name bharadwaj.com;
    server_name api.bharadwaj.com;
```

### 3b. Enable the site, test, reload

nginx only loads files from `sites-enabled/`. A **symlink** (a shortcut to another file) there switches a site on.

```bash
sudo ln -sf /etc/nginx/sites-available/$SITE.conf /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default        # Ubuntu's "Welcome to nginx" page
sudo nginx -t && sudo systemctl reload nginx
ls -l /etc/nginx/sites-enabled/
```

Output:

```
nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
nginx: configuration file /etc/nginx/nginx.conf test is successful
total 0
lrwxrwxrwx 1 root root 41 Dec 22 10:00 bharadwaj.conf -> /etc/nginx/sites-available/bharadwaj.conf
```

- `nginx -t` tests the config without applying it.
- `reload` applies it with no downtime.

### 3c. Test the routing

`-H "Host: ..."` pretends to be a browser asking for that domain. This works even before DNS is ready.

```bash
curl -sI -H "Host: $DOMAIN"     http://127.0.0.1 | head -1
curl -sI -H "Host: $API_DOMAIN" http://127.0.0.1 | head -1
sudo tail -n 2 /var/log/nginx/error.log
```

Output if the apps are **not running yet**:

```
HTTP/1.1 502 Bad Gateway
HTTP/1.1 502 Bad Gateway
```

That is a **pass**. `502` means nginx tried to forward the request but no app answered. The error log shows which port each domain went to (`upstream: "http://127.0.0.1:3000/"`). Once the apps run, you get `HTTP/1.1 200 OK`.

---

## Step 4: Install certbot

**Certbot** is a tool that gets free HTTPS **certificates** from **Let's Encrypt** and renews them. A certificate is a file that proves to browsers that the server really owns the domain.

```bash
sudo snap install --classic certbot
sudo ln -sf /snap/bin/certbot /usr/bin/certbot

certbot --version
sudo certbot plugins 2>/dev/null | grep -E '^\* nginx'
systemctl list-timers | grep -i certbot
sudo ls /etc/letsencrypt/live/ 2>/dev/null || echo "no certificates yet"
```

Output (versions and times vary):

```
certbot 5.12.0
* nginx
Wed 2026-12-23 17:41:00 UTC  12h left  ...  snap.certbot.renew.timer  snap.certbot.renew.service
no certificates yet
```

- `* nginx` → the nginx plugin is installed.
- `snap.certbot.renew.timer` → automatic renewal is set up.

---

## Step 5: Get the certificates

Let's Encrypt checks you own the domain by fetching a secret file from your server over HTTP. This check is called **HTTP-01**. With `--nginx`, certbot sets this up for you.

### 5a. Dry run first

A **dry run** uses Let's Encrypt's test server, so mistakes do not count against the real rate limits.

```bash
sudo certbot certonly --nginx --dry-run -d "$DOMAIN"     -m "$EMAIL" --agree-tos --no-eff-email --non-interactive
sudo certbot certonly --nginx --dry-run -d "$API_DOMAIN" -m "$EMAIL" --agree-tos --no-eff-email --non-interactive
```

Output (for each domain):

```
Saving debug log to /var/log/letsencrypt/letsencrypt.log
Simulating a certificate request for bharadwaj.com
The dry run was successful.
```

### 5b. Real certificates

```bash
sudo certbot certonly --nginx -d "$DOMAIN"     -m "$EMAIL" --agree-tos --no-eff-email --non-interactive
sudo certbot certonly --nginx -d "$API_DOMAIN" -m "$EMAIL" --agree-tos --no-eff-email --non-interactive
sudo certbot certificates
```

Output of `certbot certificates` (dates are examples):

```
Found the following certs:
  Certificate Name: bharadwaj.com
    Domains: bharadwaj.com
    Expiry Date: 2027-03-22 10:00:00+00:00 (VALID: 89 days)
    Certificate Path: /etc/letsencrypt/live/bharadwaj.com/fullchain.pem
    Private Key Path: /etc/letsencrypt/live/bharadwaj.com/privkey.pem
  Certificate Name: api.bharadwaj.com
    ...
```

- `fullchain.pem` = the certificate.
- `privkey.pem` = its private key. Never share it.
- `certonly` = "only get the files". It does **not** edit your nginx config. You do that in step 7.

---

## Step 6: Reload nginx after each renewal

Certificates renew automatically, but nginx keeps the old one in memory until it reloads. A **deploy hook** is a script certbot runs after every successful renewal.

```bash
sudo tee /etc/letsencrypt/renewal-hooks/deploy/reload-nginx.sh > /dev/null <<'EOF'
#!/bin/sh
# Runs after every successful renewal: load the new certificate into nginx.
nginx -t && systemctl reload nginx
EOF
sudo chmod 755 /etc/letsencrypt/renewal-hooks/deploy/reload-nginx.sh

# verify
systemctl list-timers | grep certbot
sudo certbot renew --dry-run --run-deploy-hooks
```

Output of the dry run (end):

```
Congratulations, all simulated renewals succeeded:
  /etc/letsencrypt/live/bharadwaj.com/fullchain.pem (success)
  /etc/letsencrypt/live/api.bharadwaj.com/fullchain.pem (success)
```

---

## Step 7: Switch nginx to HTTPS

Now port 80 only **redirects** to `https://`. Two new port-443 blocks serve the sites using the certificates. Routing to the apps stays the same.

### 7a. Back up, then replace the site file

```bash
sudo ls /etc/letsencrypt/live/$DOMAIN/fullchain.pem /etc/letsencrypt/live/$API_DOMAIN/fullchain.pem   # both must exist
sudo cp /etc/nginx/sites-available/$SITE.conf /etc/nginx/sites-available/$SITE.conf.http-backup

sudo tee /etc/nginx/sites-available/$SITE.conf > /dev/null <<'EOF'
# HTTPS. Port 80 only redirects.

# Any http:// request -> same URL on https://
server {
    listen 80;
    server_name __DOMAIN__ __API_DOMAIN__;
    return 301 https://$host$request_uri;
}

# Frontend
server {
    listen 443 ssl http2;   # Ubuntu's nginx (1.18 / 1.24) uses this form, not `http2 on;`
    server_name __DOMAIN__;

    ssl_certificate     /etc/letsencrypt/live/__DOMAIN__/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/__DOMAIN__/privkey.pem;
    ssl_protocols       TLSv1.2 TLSv1.3;
    ssl_session_cache   shared:SSL:10m;
    ssl_session_timeout 1d;

    location / {
        proxy_pass http://127.0.0.1:__FRONTEND_PORT__;
        proxy_set_header Host              $host;
        proxy_set_header X-Real-IP         $remote_addr;
        proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}

# Backend API
server {
    listen 443 ssl http2;
    server_name __API_DOMAIN__;

    ssl_certificate     /etc/letsencrypt/live/__API_DOMAIN__/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/__API_DOMAIN__/privkey.pem;
    ssl_protocols       TLSv1.2 TLSv1.3;
    ssl_session_cache   shared:SSL:10m;
    ssl_session_timeout 1d;

    client_max_body_size 50M;

    location / {
        proxy_pass http://127.0.0.1:__API_PORT__;
        proxy_set_header Host              $host;
        proxy_set_header X-Real-IP         $remote_addr;
        proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 120s;
    }
}
EOF

sudo sed -i -e "s/__DOMAIN__/$DOMAIN/g"               -e "s/__API_DOMAIN__/$API_DOMAIN/g" \
            -e "s/__FRONTEND_PORT__/$FRONTEND_PORT/g" -e "s/__API_PORT__/$API_PORT/g" \
            /etc/nginx/sites-available/$SITE.conf
```

- **TLS** is the encryption behind HTTPS. `ssl_protocols TLSv1.2 TLSv1.3` allows only the modern, safe versions.
- `return 301` is a permanent redirect.

### 7b. Test and reload (rolls back on failure)

```bash
sudo nginx -t && sudo systemctl reload nginx && echo "HTTPS config live" \
  || { sudo cp /etc/nginx/sites-available/$SITE.conf.http-backup /etc/nginx/sites-available/$SITE.conf; \
       sudo systemctl reload nginx; echo "FAILED - restored the HTTP version"; }
```

Output:

```
nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
nginx: configuration file /etc/nginx/nginx.conf test is successful
HTTPS config live
```

### 7c. Check it, then delete the backup

```bash
curl -sI "http://$DOMAIN/x?y=1" | grep -iE '^HTTP|^location'
curl -sI "https://$DOMAIN"     | head -1
curl -sI "https://$API_DOMAIN" | head -1
```

Output:

```
HTTP/1.1 301 Moved Permanently
Location: https://bharadwaj.com/x?y=1
HTTP/2 200
HTTP/2 200
```

(`HTTP/2 502` instead of `200` just means the app is not running.)

Check who issued the certificate and when it expires:

```bash
echo | openssl s_client -connect $DOMAIN:443 -servername $DOMAIN 2>/dev/null | openssl x509 -noout -subject -issuer -enddate
```

Output (issuer name and date are examples):

```
subject=CN = bharadwaj.com
issuer=C = US, O = Let's Encrypt, CN = R11
notAfter=Mar 22 10:00:00 2027 GMT
```

Remove the backup:

```bash
sudo rm /etc/nginx/sites-available/$SITE.conf.http-backup
```

> The symlink in `sites-enabled/` needs no change. It points to the file by name, so it sees the new content.

---

## Step 8: Tell the apps they are on HTTPS

nginx handles HTTPS, but the apps have their own URL settings. Change any `http://` to `https://`, then restart the apps.

| App | Setting | New value |
| --- | --- | --- |
| Backend | Allowed CORS origins | `https://bharadwaj.com` |
| Backend | Cookies | `Secure` |
| Backend | Allowed hosts | `api.bharadwaj.com` |
| Frontend | API base URL (and CSP `connect-src`) | `https://api.bharadwaj.com` |
| Other services, e.g. S3 CORS | Allowed origin | `https://bharadwaj.com` |

---

## Useful commands for debugging

```bash
sudo tail -f /var/log/nginx/error.log         # what nginx tried and why it failed
sudo tail -f /var/log/nginx/access.log        # every request that came in
sudo nginx -T                                 # the full config nginx is really using
sudo less /var/log/letsencrypt/letsencrypt.log
```

---

## Common mistakes

| Symptom | Cause | Fix |
| --- | --- | --- |
| `No such file or directory` from a command | A `<placeholder>` was left in. Bash reads `<` as "read from file". | Put in the real value. |
| `502 Bad Gateway` | nginx works, but no app is listening on the port. | Start the app. Check with `curl -I http://127.0.0.1:8000`. |
| `nginx -t`: `cannot load certificate` | The HTTPS file went in before the certificates existed. | Do step 5 first, then restore the backup. |
| `conflicting server name` warning | The same domain is in two enabled files. | Keep only one file in `sites-enabled/`. |
| certbot: `Timeout during connect` or `Connection refused` | Port 80 is blocked. | Open 80 in the security group or ufw. |
| certbot: `NXDOMAIN` or `DNS problem` | DNS record is missing or not visible yet. | Re-run the `dig` checks in step 2. |
| HTTPS request hangs | Port 443 is closed. | Open 443 in the security group. |
| Browser says the certificate expired | The renewal hook is missing. | Do step 6. |
| `413 Request Entity Too Large` | Upload is bigger than `client_max_body_size`. | Raise it, then test and reload. |
| Changes do nothing | You edited the file but did not reload. | `sudo nginx -t && sudo systemctl reload nginx` |

---

## Quick recap

- **Before the server:** Elastic IP, DNS A records, ports 80/443 open (22 for you only).
- **Step 1:** set the variables in every new terminal.
- **Step 3:** write the HTTP site in `sites-available/`, symlink it into `sites-enabled/`, then `nginx -t` and reload.
- **Step 5:** dry run first, then real certificates with `certbot certonly --nginx`.
- **Step 6:** add the deploy hook so renewals reload nginx.
- **Step 7:** port 80 redirects, port 443 serves HTTPS. Back up first.
- **Step 8:** switch app settings to `https://`.
- **Always:** `nginx -t` before `reload`. `502` = app down, not nginx broken.
