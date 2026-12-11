# 🚀 Deployment Guide

This guide provides step-by-step instructions for deploying the Text-to-Image application to various platforms.

## 📋 Prerequisites

- Python 3.10 or higher
- Git installed
- Hugging Face account and token
- (Optional) Docker installed for containerized deployment

## 🔑 Getting Your Hugging Face Token

1. Go to [Hugging Face](https://huggingface.co/)
2. Sign up or log in
3. Go to Settings → Access Tokens
4. Create a new token with "Read" permissions
5. Copy the token (starts with `hf_`)

## 🐳 Docker Deployment (Recommended)

### Quick Start

```bash
# Build the image
docker build -t text-to-image-app .

# Run with environment variable
docker run -p 5000:5000 -e HF_TOKEN="your_token_here" text-to-image-app
```

### Using Docker Compose

```bash
# Create .env file
echo "HF_TOKEN=hf_your_token" > .env

# Start services
docker compose up --build -d

# View logs
docker compose logs -f

# Stop services
docker compose down
```

## ☁️ Cloud Platform Deployments

### Railway

1. **Install Railway CLI**
   ```bash
   npm i -g @railway/cli
   ```

2. **Login**
   ```bash
   railway login
   ```

3. **Initialize project**
   ```bash
   railway init
   ```

4. **Set environment variable**
   ```bash
   railway variables set HF_TOKEN=your_token_here
   ```

5. **Deploy**
   ```bash
   railway up
   ```

### Render

1. Go to [Render Dashboard](https://dashboard.render.com/)
2. Click "New +" → "Web Service"
3. Connect your GitHub repository
4. Configure:
   - **Name**: text-to-image-app
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python app.py`
5. Add environment variable:
   - Key: `HF_TOKEN`
   - Value: Your Hugging Face token
6. Click "Create Web Service"

### Heroku

1. **Install Heroku CLI**
   ```bash
   # Visit https://devcenter.heroku.com/articles/heroku-cli
   ```

2. **Login**
   ```bash
   heroku login
   ```

3. **Create app**
   ```bash
   heroku create your-app-name
   ```

4. **Set environment variable**
   ```bash
   heroku config:set HF_TOKEN=your_token_here
   ```

5. **Deploy**
   ```bash
   git push heroku main
   ```

**Note**: Heroku free tier has limitations. Consider upgrading for better performance.

### Fly.io

1. **Install Fly CLI**
   ```bash
   curl -L https://fly.io/install.sh | sh
   ```

2. **Login**
   ```bash
   fly auth login
   ```

3. **Create app**
   ```bash
   fly launch
   ```

4. **Set secrets**
   ```bash
   fly secrets set HF_TOKEN=your_token_here
   ```

5. **Deploy**
   ```bash
   fly deploy
   ```

## 🖥️ VPS/Server Deployment

### Using Gunicorn (Production)

1. **SSH into your server**
   ```bash
   ssh user@your-server-ip
   ```

2. **Clone repository**
   ```bash
   git clone https://github.com/TAHER2519/GAN--Based-Text-to-image-Generator.git
   cd GAN--Based-Text-to-image-Generator
   ```

3. **Create virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Set environment variables**
   ```bash
   export HF_TOKEN="your_token_here"
   export FLASK_ENV=production
   ```

6. **Run with Gunicorn**
   ```bash
   gunicorn -c gunicorn_config.py app:app
   ```

### Using Systemd Service

1. **Create service file** (`/etc/systemd/system/text-to-image.service`):
   ```ini
   [Unit]
   Description=Text to Image Flask App
   After=network.target

   [Service]
   Type=simple
   User=your-username
   WorkingDirectory=/path/to/GAN--Based-Text-to-image-Generator
   Environment="PATH=/path/to/GAN--Based-Text-to-image-Generator/venv/bin"
   Environment="HF_TOKEN=your_token_here"
   ExecStart=/path/to/GAN--Based-Text-to-image-Generator/venv/bin/gunicorn -c gunicorn_config.py app:app
   Restart=always

   [Install]
   WantedBy=multi-user.target
   ```

2. **Enable and start service**
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable text-to-image
   sudo systemctl start text-to-image
   sudo systemctl status text-to-image
   ```

### Using Nginx Reverse Proxy

1. **Install Nginx**
   ```bash
   sudo apt-get update
   sudo apt-get install nginx
   ```

2. **Create Nginx config** (`/etc/nginx/sites-available/text-to-image`):
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;

       location / {
           proxy_pass http://127.0.0.1:5000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
       }
   }
   ```

3. **Enable site**
   ```bash
   sudo ln -s /etc/nginx/sites-available/text-to-image /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx
   ```

4. **Set up SSL with Let's Encrypt**
   ```bash
   sudo apt-get install certbot python3-certbot-nginx
   sudo certbot --nginx -d your-domain.com
   ```

## 🔒 Security Best Practices

1. **Never commit tokens to Git**
   - Use environment variables
   - Add `.env` to `.gitignore`

2. **Use HTTPS in production**
   - Set up SSL certificates
   - Redirect HTTP to HTTPS

3. **Implement rate limiting**
   - Add Flask-Limiter for API protection
   - Prevent abuse and excessive resource usage

4. **Set up monitoring**
   - Use services like Sentry for error tracking
   - Monitor server resources

5. **Regular updates**
   - Keep dependencies updated
   - Apply security patches

## 🐛 Troubleshooting

### Model Download Issues

If the model fails to download:
- Check internet connection
- Verify HF_TOKEN is correct
- Check Hugging Face service status

### Memory Issues

If you encounter out-of-memory errors:
- Reduce batch size
- Use smaller image dimensions
- Consider GPU-enabled instances

### Port Already in Use

```bash
# Find process using port 5000
lsof -i :5000

# Kill the process
kill -9 <PID>
```

### Docker Build Fails

- Ensure Docker has enough disk space
- Check Docker daemon is running
- Try clearing Docker cache: `docker system prune -a`

## 📊 Performance Tips

1. **Use GPU instances** for faster generation
2. **Cache models** to reduce startup time
3. **Use CDN** for static files
4. **Implement caching** for frequently used prompts
5. **Monitor resource usage** and scale accordingly

## 📞 Support

For issues or questions:
- Check the README.md
- Review error logs
- Open an issue on GitHub

