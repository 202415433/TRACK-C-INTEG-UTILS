# 🚀 Guide de Déploiement - INTEGRATION-HUB

Guide complet pour déployer INTEGRATION-HUB en production

---

## 📋 **Prérequis**

### **Serveur**
- **OS** : Ubuntu 20.04+ / CentOS 8+ / Windows Server 2019+
- **RAM** : 4GB minimum, 8GB recommandé
- **CPU** : 2 cores minimum, 4 cores recommandé
- **Stockage** : 20GB minimum, SSD recommandé
- **Réseau** : IP publique avec ports 80/443/8000 ouverts

### **Logiciels**
- **Python** : 3.11+
- **PostgreSQL** : 15+
- **Redis** : 7+
- **Docker** : 20.10+ (optionnel mais recommandé)
- **Nginx** : 1.20+ (reverse proxy recommandé)

---

## 🐳 **Déploiement Docker (Recommandé)**

### **1. Préparation**

```bash
# Cloner le projet
git clone <repository-url>
cd INTEGRATION-HUB

# Créer les répertoires de données
mkdir -p data/postgres data/redis logs exports cache temp

# Configurer les permissions
chmod 755 data logs exports cache temp
```

### **2. Configuration**

```bash
# Copier et éditer la configuration
cp .env.example .env
nano .env
```

**Configuration production (.env)** :
```bash
# === PRODUCTION CONFIGURATION ===

# Serveur
HOST=0.0.0.0
PORT=8000
DEBUG=false
WORKERS=4
ENVIRONMENT=production

# Base de données
DATABASE_URL=postgresql://integration_user:STRONG_PASSWORD@postgres:5432/integration_hub
DB_POOL_SIZE=20
DB_MAX_OVERFLOW=30

# Redis
REDIS_URL=redis://redis:6379/0

# Sécurité
SECRET_KEY=GENERATE_STRONG_SECRET_KEY_HERE
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# SSL/TLS
SSL_ENABLED=true
SSL_CERT_PATH=/app/ssl/cert.pem
SSL_KEY_PATH=/app/ssl/key.pem

# CORS (restreindre en production)
CORS_ORIGINS=["https://yourdomain.com","https://api.yourdomain.com"]

# Rate Limiting
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW=60
RATE_LIMIT_BURST=20

# Logging
LOG_LEVEL=WARNING
LOG_FILE=logs/integration-hub.log
LOG_MAX_SIZE=10485760
LOG_BACKUP_COUNT=10
```

### **3. Certificats SSL**

```bash
# Créer le répertoire SSL
mkdir -p ssl

# Option 1: Let's Encrypt (recommandé)
certbot certonly --standalone -d yourdomain.com
cp /etc/letsencrypt/live/yourdomain.com/fullchain.pem ssl/cert.pem
cp /etc/letsencrypt/live/yourdomain.com/privkey.pem ssl/key.pem

# Option 2: Certificat auto-signé (développement uniquement)
openssl req -x509 -newkey rsa:4096 -keyout ssl/key.pem -out ssl/cert.pem -days 365 -nodes
```

### **4. Déploiement**

```bash
# Démarrer la stack complète
docker-compose up -d

# Vérifier les services
docker-compose ps
docker-compose logs -f app

# Tester l'accès
curl -k https://localhost:8000/health
```

### **5. Configuration Nginx (Reverse Proxy)**

```nginx
# /etc/nginx/sites-available/integration-hub
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    # SSL Configuration
    ssl_certificate /path/to/ssl/cert.pem;
    ssl_certificate_key /path/to/ssl/key.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES128-GCM-SHA256:ECDHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers off;

    # Security Headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload";

    # Rate Limiting
    limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
    limit_req zone=api burst=20 nodelay;

    # Proxy to FastAPI
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    # Static files (if any)
    location /static/ {
        alias /path/to/static/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # Logs
    access_log /var/log/nginx/integration-hub.access.log;
    error_log /var/log/nginx/integration-hub.error.log;
}
```

```bash
# Activer la configuration
ln -s /etc/nginx/sites-available/integration-hub /etc/nginx/sites-enabled/
nginx -t
systemctl reload nginx
```

---

## 🖥️ **Déploiement Manuel (Sans Docker)**

### **1. Préparation du système**

```bash
# Ubuntu/Debian
apt update && apt upgrade -y
apt install -y python3.11 python3.11-venv python3-pip postgresql-15 redis-server nginx

# CentOS/RHEL
dnf update -y
dnf install -y python3.11 python3-pip postgresql15-server redis nginx
```

### **2. Configuration PostgreSQL**

```bash
# Initialiser PostgreSQL
sudo -u postgres initdb -D /var/lib/pgsql/data

# Démarrer PostgreSQL
systemctl enable postgresql
systemctl start postgresql

# Créer la base de données
sudo -u postgres psql << EOF
CREATE DATABASE integration_hub;
CREATE USER integration_user WITH PASSWORD 'STRONG_PASSWORD';
GRANT ALL PRIVILEGES ON DATABASE integration_hub TO integration_user;
ALTER USER integration_user CREATEDB;
\q
EOF
```

### **3. Configuration Redis**

```bash
# Configurer Redis
nano /etc/redis/redis.conf

# Modifications importantes :
# bind 127.0.0.1
# maxmemory 256mb
# maxmemory-policy allkeys-lru

# Démarrer Redis
systemctl enable redis
systemctl start redis
```

### **4. Installation de l'application**

```bash
# Créer l'utilisateur système
useradd -r -s /bin/false integration-hub
mkdir -p /opt/integration-hub
chown integration-hub:integration-hub /opt/integration-hub

# Déployer le code
cd /opt/integration-hub
git clone <repository-url> .
chown -R integration-hub:integration-hub .

# Créer l'environnement virtuel
sudo -u integration-hub python3.11 -m venv venv
sudo -u integration-hub venv/bin/pip install -r requirements.txt

# Configuration
sudo -u integration-hub cp .env.example .env
# Éditer .env avec les bonnes valeurs

# Créer les répertoires
sudo -u integration-hub mkdir -p logs exports cache temp
```

### **5. Service systemd**

```ini
# /etc/systemd/system/integration-hub.service
[Unit]
Description=Integration Hub API Server
After=network.target postgresql.service redis.service
Requires=postgresql.service redis.service

[Service]
Type=exec
User=integration-hub
Group=integration-hub
WorkingDirectory=/opt/integration-hub
Environment=PATH=/opt/integration-hub/venv/bin
ExecStart=/opt/integration-hub/venv/bin/python main.py
ExecReload=/bin/kill -HUP $MAINPID
Restart=always
RestartSec=5
StandardOutput=journal
StandardError=journal

# Security
NoNewPrivileges=yes
PrivateTmp=yes
ProtectSystem=strict
ReadWritePaths=/opt/integration-hub/logs /opt/integration-hub/exports /opt/integration-hub/cache /opt/integration-hub/temp

[Install]
WantedBy=multi-user.target
```

```bash
# Activer et démarrer le service
systemctl daemon-reload
systemctl enable integration-hub
systemctl start integration-hub

# Vérifier le statut
systemctl status integration-hub
journalctl -u integration-hub -f
```

---

## 🔧 **Configuration Avancée**

### **1. Load Balancing (Multi-instances)**

```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  app1:
    build: .
    environment:
      - HOST=0.0.0.0
      - PORT=8001
      - WORKERS=2
    depends_on:
      - postgres
      - redis

  app2:
    build: .
    environment:
      - HOST=0.0.0.0
      - PORT=8002
      - WORKERS=2
    depends_on:
      - postgres
      - redis

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
    depends_on:
      - app1
      - app2
```

**Configuration Nginx Load Balancer** :
```nginx
upstream integration_hub {
    least_conn;
    server app1:8001 max_fails=3 fail_timeout=30s;
    server app2:8002 max_fails=3 fail_timeout=30s;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    location / {
        proxy_pass http://integration_hub;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### **2. Monitoring avec Prometheus**

```yaml
# Ajouter au docker-compose.yml
  prometheus:
    image: prom/prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml

  grafana:
    image: grafana/grafana
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin123
```

### **3. Sauvegarde automatique**

```bash
#!/bin/bash
# /opt/integration-hub/backup.sh

DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backup/integration-hub"

# Créer le répertoire de sauvegarde
mkdir -p $BACKUP_DIR

# Sauvegarde PostgreSQL
pg_dump -h localhost -U integration_user integration_hub > $BACKUP_DIR/db_$DATE.sql

# Sauvegarde des logs
tar -czf $BACKUP_DIR/logs_$DATE.tar.gz logs/

# Sauvegarde des exports
tar -czf $BACKUP_DIR/exports_$DATE.tar.gz exports/

# Nettoyer les anciennes sauvegardes (garder 30 jours)
find $BACKUP_DIR -name "*.sql" -mtime +30 -delete
find $BACKUP_DIR -name "*.tar.gz" -mtime +30 -delete

echo "Sauvegarde terminée: $DATE"
```

```bash
# Crontab pour sauvegarde quotidienne
crontab -e
# Ajouter: 0 2 * * * /opt/integration-hub/backup.sh >> /var/log/backup.log 2>&1
```

---

## 📊 **Monitoring et Maintenance**

### **1. Health Checks**

```bash
#!/bin/bash
# /opt/integration-hub/healthcheck.sh

# Vérifier l'API
if curl -f -s http://localhost:8000/health > /dev/null; then
    echo "✅ API OK"
else
    echo "❌ API DOWN"
    systemctl restart integration-hub
fi

# Vérifier PostgreSQL
if pg_isready -h localhost -U integration_user > /dev/null; then
    echo "✅ PostgreSQL OK"
else
    echo "❌ PostgreSQL DOWN"
fi

# Vérifier Redis
if redis-cli ping > /dev/null; then
    echo "✅ Redis OK"
else
    echo "❌ Redis DOWN"
fi
```

### **2. Rotation des logs**

```bash
# /etc/logrotate.d/integration-hub
/opt/integration-hub/logs/*.log {
    daily
    rotate 30
    compress
    delaycompress
    missingok
    notifempty
    create 644 integration-hub integration-hub
    postrotate
        systemctl reload integration-hub
    endscript
}
```

### **3. Alertes**

```bash
#!/bin/bash
# /opt/integration-hub/alerts.sh

# Vérifier l'espace disque
DISK_USAGE=$(df -h /opt/integration-hub | awk 'NR==2 {print $5}' | sed 's/%//')
if [ $DISK_USAGE -gt 80 ]; then
    echo "ALERTE: Espace disque > 80% ($DISK_USAGE%)"
    # Envoyer email/notification
fi

# Vérifier la mémoire
MEM_USAGE=$(free | awk 'NR==2{printf "%.0f", $3*100/$2}')
if [ $MEM_USAGE -gt 90 ]; then
    echo "ALERTE: Utilisation mémoire > 90% ($MEM_USAGE%)"
fi
```

---

## 🔒 **Sécurité Production**

### **1. Firewall**

```bash
# UFW (Ubuntu)
ufw enable
ufw allow ssh
ufw allow 80/tcp
ufw allow 443/tcp
ufw deny 8000/tcp  # Bloquer l'accès direct à FastAPI

# iptables
iptables -A INPUT -p tcp --dport 22 -j ACCEPT
iptables -A INPUT -p tcp --dport 80 -j ACCEPT
iptables -A INPUT -p tcp --dport 443 -j ACCEPT
iptables -A INPUT -p tcp --dport 8000 -s 127.0.0.1 -j ACCEPT
iptables -A INPUT -p tcp --dport 8000 -j DROP
```

### **2. Fail2Ban**

```ini
# /etc/fail2ban/jail.local
[integration-hub]
enabled = true
port = 80,443
filter = integration-hub
logpath = /opt/integration-hub/logs/security.log
maxretry = 5
bantime = 3600
findtime = 600
```

```ini
# /etc/fail2ban/filter.d/integration-hub.conf
[Definition]
failregex = .*LOGIN_FAILED.*ip_address.*<HOST>
            .*RATE_LIMIT_EXCEEDED.*ip_address.*<HOST>
            .*UNAUTHORIZED_ACCESS.*ip_address.*<HOST>
ignoreregex =
```

### **3. Mise à jour automatique**

```bash
#!/bin/bash
# /opt/integration-hub/update.sh

# Sauvegarder avant mise à jour
./backup.sh

# Mettre à jour le code
git pull origin main

# Mettre à jour les dépendances
venv/bin/pip install -r requirements.txt --upgrade

# Redémarrer le service
systemctl restart integration-hub

# Vérifier que tout fonctionne
sleep 10
if curl -f -s http://localhost:8000/health > /dev/null; then
    echo "✅ Mise à jour réussie"
else
    echo "❌ Erreur mise à jour, restauration..."
    git checkout HEAD~1
    systemctl restart integration-hub
fi
```

---

## 🚨 **Dépannage**

### **Problèmes courants**

1. **Service ne démarre pas**
   ```bash
   journalctl -u integration-hub -n 50
   systemctl status integration-hub
   ```

2. **Erreur de connexion base de données**
   ```bash
   pg_isready -h localhost -U integration_user
   sudo -u postgres psql -c "\l"
   ```

3. **Problème de permissions**
   ```bash
   chown -R integration-hub:integration-hub /opt/integration-hub
   chmod +x /opt/integration-hub/main.py
   ```

4. **Port déjà utilisé**
   ```bash
   netstat -tulpn | grep :8000
   lsof -i :8000
   ```

### **Logs utiles**

```bash
# Logs application
tail -f /opt/integration-hub/logs/integration-hub.log

# Logs système
journalctl -u integration-hub -f

# Logs Nginx
tail -f /var/log/nginx/integration-hub.error.log

# Logs PostgreSQL
tail -f /var/log/postgresql/postgresql-15-main.log
```

---

## 📈 **Optimisation Performance**

### **1. Configuration PostgreSQL**

```sql
-- /etc/postgresql/15/main/postgresql.conf
shared_buffers = 256MB
effective_cache_size = 1GB
maintenance_work_mem = 64MB
checkpoint_completion_target = 0.9
wal_buffers = 16MB
default_statistics_target = 100
random_page_cost = 1.1
effective_io_concurrency = 200
```

### **2. Configuration Redis**

```conf
# /etc/redis/redis.conf
maxmemory 512mb
maxmemory-policy allkeys-lru
tcp-keepalive 300
timeout 300
```

### **3. Configuration système**

```bash
# /etc/sysctl.conf
net.core.somaxconn = 65535
net.ipv4.tcp_max_syn_backlog = 65535
net.ipv4.ip_local_port_range = 1024 65535
vm.swappiness = 10
```

---

*Guide de déploiement INTEGRATION-HUB v1.0.0*
