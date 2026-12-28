---
tags:
  - devops
  - devops/nginx
type: concept
---

# Nginx and Certbot - How It Works

This note explains the ideas behind [[EC2 Nginx Certbot - Runbook]]. The examples use `bharadwaj.com` (frontend, port 3000) and `api.bharadwaj.com` (backend, port 8000).

---

## 1. What is a reverse proxy?

A **reverse proxy** is a program that sits in front of your apps. It receives every request from the internet and forwards it to the right app.

nginx is our reverse proxy. It is the only program the internet talks to.

```
Browser ──► nginx :80/:443 ──► 127.0.0.1:3000  (frontend)
                           └─► 127.0.0.1:8000  (backend)
```

- `127.0.0.1` means "this same machine". Apps listening there cannot be reached from outside.
- nginx also handles HTTPS. This is called **TLS termination**: traffic is encrypted between the browser and nginx, and nginx talks plain HTTP to the apps inside the server.

**Example:** the app is reachable on the server, but not from your laptop.

```bash
# on the server
curl -sI http://127.0.0.1:3000 | head -1
```

Output:

```
HTTP/1.1 200 OK
```

From your laptop, `curl http://<your Elastic IP>:3000` just times out, because port 3000 is closed.

---

## 2. sites-available and sites-enabled

- `sites-available/` is a **shelf**. You keep site files here. nginx never reads it.
- `sites-enabled/` holds **symlinks** (shortcuts) to the files you want switched on. nginx loads only this folder.

Why? The main config file, `/etc/nginx/nginx.conf`, has this line:

```nginx
include /etc/nginx/sites-enabled/*;
```

**Example: switch a site on**

```bash
sudo ln -s /etc/nginx/sites-available/bharadwaj.conf /etc/nginx/sites-enabled/
ls -l /etc/nginx/sites-enabled/
```

Output:

```
lrwxrwxrwx 1 root root 41 Dec 22 10:00 bharadwaj.conf -> /etc/nginx/sites-available/bharadwaj.conf
```

The `->` shows it is a shortcut to the real file.

**Example: switch a site off**

```bash
sudo rm /etc/nginx/sites-enabled/bharadwaj.conf
```

Only the shortcut is removed. The real file stays on the shelf.

> Nothing changes until you run `sudo nginx -t && sudo systemctl reload nginx`.

---

## 3. Test, reload, and restart

| Command | What it does |
| --- | --- |
| `sudo nginx -t` | Checks the config for mistakes. Changes nothing. |
| `sudo systemctl reload nginx` | Loads the new config with **no downtime**. If the config is broken, nginx keeps the old one. |
| `sudo systemctl restart nginx` | Stops and starts nginx. Open connections are dropped. |

**Example: a typo in the config**

```bash
sudo nginx -t
```

Output:

```
nginx: [emerg] unexpected "}" in /etc/nginx/sites-enabled/bharadwaj.conf:12
nginx: configuration file /etc/nginx/nginx.conf test failed
```

Fix the line it names, then test again. Use `reload`, not `restart`, for config changes.

To see the full config nginx is really using, with all files merged:

```bash
sudo nginx -T
```

---

## 4. How a request finds its app

nginx decides where a request goes in four steps:

1. **Port** (`listen`): which port did it arrive on? 80 or 443.
2. **Domain** (`server_name`): which domain did the browser ask for? The browser sends this in the `Host` header.
3. **Path** (`location`): which URL path? `location /` matches every path.
4. **Forward** (`proxy_pass`): send it to the app and pass the reply back.

**Example:** a request for `https://api.bharadwaj.com/users/42`

| Step | Matches |
| --- | --- |
| Port | `listen 443` |
| Domain | `server_name api.bharadwaj.com` |
| Path | `location /` |
| Forward | `proxy_pass http://127.0.0.1:8000` → app gets `/users/42` |

This is how **one IP serves many domains**: nginx reads the `Host` header.

You can test this yourself by faking the `Host` header:

```bash
curl -sI -H "Host: api.bharadwaj.com" http://127.0.0.1 | head -1
```

Output (when the API app is running and before HTTPS is set up):

```
HTTP/1.1 200 OK
```

### The default server

If no `server_name` matches, for example someone opens `http://<your Elastic IP>` directly, nginx uses the **first** `server` block for that port. In our file that is the frontend.

To refuse unknown domains instead, add this block:

```nginx
server {
    listen 80 default_server;
    return 444;   # close the connection without a reply
}
```

---

## 5. The proxy headers

Without these lines, the app thinks every request comes from nginx at `127.0.0.1` over plain HTTP. They pass on what the browser really sent.

| Header | Tells the app |
| --- | --- |
| `Host $host` | The domain the browser asked for. Frameworks check it, e.g. Django's `ALLOWED_HOSTS`. |
| `X-Real-IP $remote_addr` | The visitor's real IP. |
| `X-Forwarded-For $proxy_add_x_forwarded_for` | The list of IPs the request passed through. |
| `X-Forwarded-Proto $scheme` | `http` or `https`, so the app builds correct links and secure cookies. |

Two more settings in the API block:

| Setting | Meaning | Error if exceeded |
| --- | --- | --- |
| `client_max_body_size 50M` | Largest request body (upload) allowed | `413 Request Entity Too Large` |
| `proxy_read_timeout 120s` | How long to wait for the app's reply | `504 Gateway Timeout` |

---

## 6. Certificates and how certbot gets one

A **certificate** is a file signed by a trusted authority (here, Let's Encrypt) that says "this server really is bharadwaj.com". Browsers trust it, show the padlock, and encrypt the connection.

To get one, you must **prove you control the domain**. Certbot does this with the **HTTP-01 challenge**: Let's Encrypt gives a secret token, your server publishes it over HTTP, and Let's Encrypt fetches it.

![Certbot HTTP-01 challenge (animated)](../shared_Images/certbot-http01-challenge.gif)

Step by step:

1. Certbot asks Let's Encrypt for a certificate for `bharadwaj.com`.
2. Let's Encrypt replies with a token.
3. Certbot **temporarily** adds a rule to nginx to serve the token at `http://bharadwaj.com/.well-known/acme-challenge/<token>`.
4. Let's Encrypt looks up `bharadwaj.com` in DNS and gets your IP.
5. It fetches the token from your server on **port 80**.
6. If the token matches, it issues the certificate. Certbot removes the temporary rule.

**So for certbot to work:** DNS must point to your server, and port 80 must be open. Keep port 80 open forever, because every renewal repeats this check.

### Files certbot creates

```bash
sudo ls -l /etc/letsencrypt/live/bharadwaj.com/
```

Output (trimmed, dates are examples):

```
README
cert.pem -> ../../archive/bharadwaj.com/cert1.pem
chain.pem -> ../../archive/bharadwaj.com/chain1.pem
fullchain.pem -> ../../archive/bharadwaj.com/fullchain1.pem
privkey.pem -> ../../archive/bharadwaj.com/privkey1.pem
```

| File | What it is |
| --- | --- |
| `fullchain.pem` | Your certificate plus Let's Encrypt's. nginx sends this to browsers. |
| `privkey.pem` | The private key. Never share or commit it. |
| `/etc/letsencrypt/archive/<domain>/` | Every version ever issued (`fullchain1.pem`, `fullchain2.pem`, ...). |
| `/etc/letsencrypt/renewal/<domain>.conf` | How the certificate was obtained, so renewal can repeat it. |

The files in `live/` are symlinks to the newest version in `archive/`. After renewal the path stays the same, so you never edit the nginx config. You only reload nginx.

---

## 7. What changes in nginx after certbot

With `certbot certonly` (what the runbook uses), certbot **does not touch your nginx config**. It only creates certificate files. You change the config yourself in step 7.

![Nginx config before and after certbot](../shared_Images/nginx-before-after-certbot.png)

**Before (HTTP only):**

```nginx
server {
    listen 80;
    server_name bharadwaj.com;
    location / { proxy_pass http://127.0.0.1:3000; ... }
}
```

**After (HTTPS):**

```nginx
# port 80: send everyone to https, keeping the path
server {
    listen 80;
    server_name bharadwaj.com api.bharadwaj.com;
    return 301 https://$host$request_uri;
}

# port 443: same routing, plus the certificate
server {
    listen 443 ssl http2;
    server_name bharadwaj.com;

    ssl_certificate     /etc/letsencrypt/live/bharadwaj.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/bharadwaj.com/privkey.pem;

    location / { proxy_pass http://127.0.0.1:3000; ... }
}
```

What changed:

| Change | Why |
| --- | --- |
| Proxy block moved from `listen 80` to `listen 443 ssl` | 443 is the HTTPS port. `ssl` tells nginx to decrypt traffic there. |
| `ssl_certificate` and `ssl_certificate_key` added | Which certificate and key to use. |
| `http2` added | A faster protocol browsers use over HTTPS. |
| Port 80 became `return 301 https://...` | Anyone typing `http://` is sent to the secure version. |
| `location` and `proxy_pass` | **Unchanged.** Routing works the same. |

**Example: check the redirect**

```bash
curl -sI http://bharadwaj.com/login | grep -iE '^HTTP|^location'
```

Output:

```
HTTP/1.1 301 Moved Permanently
Location: https://bharadwaj.com/login
```

### The other way: `certbot --nginx`

`sudo certbot --nginx -d bharadwaj.com` (without `certonly`) gets the certificate **and edits your site file** for you. It adds lines marked `# managed by Certbot`, roughly:

```nginx
server {
    server_name bharadwaj.com;
    location / { proxy_pass http://127.0.0.1:3000; ... }

    listen 443 ssl; # managed by Certbot
    ssl_certificate /etc/letsencrypt/live/bharadwaj.com/fullchain.pem; # managed by Certbot
    ssl_certificate_key /etc/letsencrypt/live/bharadwaj.com/privkey.pem; # managed by Certbot
    include /etc/letsencrypt/options-ssl-nginx.conf; # managed by Certbot
    ssl_dhparam /etc/letsencrypt/ssl-dhparams.pem; # managed by Certbot
}

server {
    if ($host = bharadwaj.com) {
        return 301 https://$host$request_uri;
    } # managed by Certbot
    listen 80;
    server_name bharadwaj.com;
    return 404; # managed by Certbot
}
```

The result is the same shape as ours.

| | `certonly` + your own file | `certbot --nginx` |
| --- | --- | --- |
| Who writes the HTTPS config | You | Certbot |
| Config is clean and easy to keep in a repo | Yes | Mixed with certbot's lines |
| Reload after renewal | Needs the deploy hook (runbook step 6) | Automatic |

---

## 8. Renewal

Let's Encrypt certificates are short-lived (currently 90 days). A timer runs `certbot renew` twice a day and renews only the ones close to expiry.

**Example: see when the next check runs**

```bash
systemctl list-timers | grep certbot
```

Output (times are examples):

```
Wed 2026-12-23 17:41:00 UTC  12h left  ...  snap.certbot.renew.timer  snap.certbot.renew.service
```

- Renewal repeats the HTTP-01 check, so DNS and port 80 must still work.
- With `certonly`, the deploy hook in `/etc/letsencrypt/renewal-hooks/deploy/` reloads nginx after each renewal.
- Test everything safely with `sudo certbot renew --dry-run --run-deploy-hooks`.

---

## Common mistakes

- **Editing a file in `sites-enabled/` and expecting a change.** Nothing happens until you `nginx -t` and reload.
- **Using `restart` for config changes.** It drops connections. Use `reload`.
- **Closing port 80 after HTTPS works.** Renewals need port 80. Keep it open; it only redirects.
- **Leaving the default site enabled.** It can catch your traffic. Remove `sites-enabled/default`.
- **Same domain in two enabled files.** nginx warns `conflicting server name` and uses only one.
- **Forgetting the proxy headers.** The app sees every visitor as `127.0.0.1` on HTTP, and builds wrong links or insecure cookies.
- **Opening app ports (3000, 8000) in the security group.** Only nginx should reach them.
- **Sharing `privkey.pem`.** Anyone with it can pretend to be your site.

---

## Quick recap

- **nginx** = reverse proxy. The only thing the internet talks to.
- **sites-available** = shelf. **sites-enabled** = symlinks nginx actually loads.
- **`nginx -t`** checks, **`reload`** applies with no downtime.
- **Routing:** port → domain (`Host` header) → path (`location`) → `proxy_pass`.
- **Proxy headers** tell the app the real domain, IP, and `http`/`https`.
- **Certificate** = proof you own the domain. **HTTP-01** = Let's Encrypt fetches a token over port 80.
- **`certonly`** gets files only. You write the HTTPS config, and a deploy hook reloads nginx on renewal.
- **After HTTPS:** port 80 redirects (301), port 443 serves with the certificate. Routing is unchanged.
