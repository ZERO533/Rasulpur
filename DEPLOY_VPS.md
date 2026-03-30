# VPS Deployment

This project is prepared for deployment with `Nginx + Gunicorn + MySQL` on a Linux VPS.

## 1. Server packages

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip python3-dev build-essential pkg-config libmysqlclient-dev mysql-server nginx
```

## 2. App directory

```bash
sudo mkdir -p /var/www/rasulpur
sudo chown -R $USER:$USER /var/www/rasulpur
```

Copy the project into `/var/www/rasulpur`.

## 3. Python environment

```bash
cd /var/www/rasulpur
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

## 4. Production environment file

Create `/var/www/rasulpur/.env` based on `.env.example`.

Minimum values:

```env
DJANGO_SECRET_KEY=change-this-to-a-long-random-secret
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=your-domain.com,www.your-domain.com,server-ip
DJANGO_CSRF_TRUSTED_ORIGINS=https://your-domain.com,https://www.your-domain.com
DJANGO_SECURE_SSL_REDIRECT=False
DJANGO_SESSION_COOKIE_SECURE=False
DJANGO_CSRF_COOKIE_SECURE=False
DJANGO_USE_X_FORWARDED_HOST=True
MYSQL_DATABASE=tuition_management
MYSQL_USER=tuition_user
MYSQL_PASSWORD=strong-password
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
```

Set the three `...SECURE...` values to `True` after HTTPS is configured.

## 5. MySQL database

```sql
CREATE DATABASE tuition_management CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'tuition_user'@'127.0.0.1' IDENTIFIED BY 'strong-password';
GRANT ALL PRIVILEGES ON tuition_management.* TO 'tuition_user'@'127.0.0.1';
FLUSH PRIVILEGES;
```

## 6. Django setup

```bash
cd /var/www/rasulpur
source .venv/bin/activate
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser
```

## 7. Gunicorn service

Copy `deploy/systemd/rasulpur-gunicorn.service.example` to:

```bash
sudo cp deploy/systemd/rasulpur-gunicorn.service.example /etc/systemd/system/rasulpur-gunicorn.service
```

Then:

```bash
sudo systemctl daemon-reload
sudo systemctl enable rasulpur-gunicorn
sudo systemctl start rasulpur-gunicorn
sudo systemctl status rasulpur-gunicorn
```

## 8. Nginx config

Copy `deploy/nginx/rasulpur.conf.example` to:

```bash
sudo cp deploy/nginx/rasulpur.conf.example /etc/nginx/sites-available/rasulpur
sudo ln -s /etc/nginx/sites-available/rasulpur /etc/nginx/sites-enabled/rasulpur
sudo nginx -t
sudo systemctl reload nginx
```

Replace:
- `your-domain.com`
- `/var/www/rasulpur`

## 9. HTTPS

After DNS points to the VPS:

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com -d www.your-domain.com
```

After HTTPS works, update `.env`:

```env
DJANGO_SECURE_SSL_REDIRECT=True
DJANGO_SESSION_COOKIE_SECURE=True
DJANGO_CSRF_COOKIE_SECURE=True
```

Then restart Gunicorn:

```bash
sudo systemctl restart rasulpur-gunicorn
```

## 10. Useful commands

```bash
sudo systemctl restart rasulpur-gunicorn
sudo systemctl reload nginx
sudo journalctl -u rasulpur-gunicorn -n 100 --no-pager
```

## Notes

- `static/` is served by Nginx from `/var/www/rasulpur/staticfiles/`
- `media/` is served by Nginx from `/var/www/rasulpur/media/`
- uploaded images and PDFs require the `media/` directory to be writable by the app user
