# AWS Lightsail Deployment (Cheapest Single VM)

## 1) Create VM

1. Create an Ubuntu 22.04 Lightsail instance (1 vCPU / 1 GB RAM for cheapest start).
2. Open ports 22, 80, 443.
3. SSH into instance.

## 2) Install Docker + Compose

```bash
sudo apt-get update
sudo apt-get install -y ca-certificates curl gnupg
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo $VERSION_CODENAME) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo usermod -aG docker $USER
newgrp docker
```

## 3) Deploy app

```bash
git clone <your-repo-url> nawia
cd nawia
cp .env.example .env
# edit .env values
make demo
```

## 4) HTTPS

Use Caddy (recommended for simplicity) or Nginx + Let's Encrypt.

### Caddy quick setup

```bash
sudo apt-get install -y debian-keyring debian-archive-keyring apt-transport-https
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | sudo gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' | sudo tee /etc/apt/sources.list.d/caddy-stable.list
sudo apt-get update
sudo apt-get install -y caddy
```

`/etc/caddy/Caddyfile`:

```caddyfile
api.example.com {
  reverse_proxy localhost:8000
}
```

Then:

```bash
sudo systemctl reload caddy
```

## 5) Backups + restore

Set env vars and run scripts:

```bash
export POSTGRES_HOST=127.0.0.1
export POSTGRES_PORT=5432
export POSTGRES_DB=nawia
export POSTGRES_USER=nawia
export POSTGRES_PASSWORD=<db-password>
./scripts/backup_db.sh
./scripts/restore_db.sh nawia_backup_YYYYMMDDTHHMMSSZ.dump
```

## 6) Cron backup example

```bash
crontab -e
```

Add:

```cron
0 2 * * * cd /home/ubuntu/nawia && /usr/bin/env POSTGRES_HOST=127.0.0.1 POSTGRES_PORT=5432 POSTGRES_DB=nawia POSTGRES_USER=nawia POSTGRES_PASSWORD=*** ./scripts/backup_db.sh >> /var/log/nawia-backup.log 2>&1
```
