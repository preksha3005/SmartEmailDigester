# Deployment Guide

This guide covers deploying the Inbox Whisperer frontend to production.

## Prerequisites

- Node.js 20.19+ or 22.12+ (recommended)
- npm or yarn package manager
- Access to the backend Python script and digest directory

## Build Process

### 1. Configure Environment Variables

Create or update `.env.production` with your production settings:

```bash
# Copy the example file
cp .env.example .env.production

# Edit with your production values
nano .env.production
```

Key variables to configure:

```env
VITE_BACKEND_SCRIPT_PATH=../../src/backend/main.py
VITE_PYTHON_EXECUTABLE=python3
VITE_CONFIG_PATH=../../config/config.yaml
VITE_DIGEST_DIR=../../digest
```

### 2. Run Type Checking

Ensure there are no TypeScript errors:

```bash
npm run type-check
```

### 3. Run Tests

Verify all tests pass:

```bash
npm run test
```

### 4. Build for Production

Create an optimized production build:

```bash
npm run build:prod
```

This will:
- Compile TypeScript to JavaScript
- Bundle and minify all code
- Split code into optimized chunks
- Generate sourcemaps for debugging
- Output to the `dist/` directory

### 5. Test the Build Locally

Preview the production build:

```bash
npm run preview:prod
```

Visit `http://localhost:4173` to test the build.

## Deployment Options

### Option 1: Static File Server

The `dist/` directory contains a static website that can be served by any web server.

**Nginx Example:**

```nginx
server {
    listen 80;
    server_name inbox-whisperer.example.com;
    root /path/to/inbox-whisperer/src/frontend/dist;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    # Cache static assets
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

**Apache Example:**

```apache
<VirtualHost *:80>
    ServerName inbox-whisperer.example.com
    DocumentRoot /path/to/inbox-whisperer/src/frontend/dist

    <Directory /path/to/inbox-whisperer/src/frontend/dist>
        Options -Indexes +FollowSymLinks
        AllowOverride All
        Require all granted
        
        # Enable SPA routing
        RewriteEngine On
        RewriteBase /
        RewriteRule ^index\.html$ - [L]
        RewriteCond %{REQUEST_FILENAME} !-f
        RewriteCond %{REQUEST_FILENAME} !-d
        RewriteRule . /index.html [L]
    </Directory>
</VirtualHost>
```

### Option 2: Node.js Server

Use a simple Node.js server to serve the static files:

```javascript
// server.js
const express = require('express');
const path = require('path');
const app = express();

app.use(express.static(path.join(__dirname, 'dist')));

app.get('*', (req, res) => {
  res.sendFile(path.join(__dirname, 'dist', 'index.html'));
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});
```

### Option 3: Cloud Platforms

#### Vercel

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
vercel --prod
```

#### Netlify

```bash
# Install Netlify CLI
npm i -g netlify-cli

# Deploy
netlify deploy --prod --dir=dist
```

#### AWS S3 + CloudFront

```bash
# Build the app
npm run build:prod

# Upload to S3
aws s3 sync dist/ s3://your-bucket-name --delete

# Invalidate CloudFront cache
aws cloudfront create-invalidation --distribution-id YOUR_DIST_ID --paths "/*"
```

## Post-Deployment

### 1. Verify Deployment

- Visit your deployed URL
- Check that the digest loads correctly
- Test theme switching
- Test digest selection
- Verify the "Generate Digest" button works (if backend is accessible)

### 2. Monitor Performance

Use browser DevTools to check:
- Initial load time
- Bundle sizes
- Network requests
- Console errors

### 3. Set Up Monitoring

Consider adding:
- Error tracking (e.g., Sentry)
- Analytics (e.g., Google Analytics)
- Performance monitoring (e.g., Lighthouse CI)

## Troubleshooting

### Build Fails

**Issue**: TypeScript compilation errors

**Solution**: Run `npm run type-check` to see detailed errors

**Issue**: Out of memory during build

**Solution**: Increase Node.js memory limit:
```bash
NODE_OPTIONS=--max-old-space-size=4096 npm run build
```

### Deployment Issues

**Issue**: 404 errors on page refresh

**Solution**: Configure your server to serve `index.html` for all routes (SPA routing)

**Issue**: Assets not loading

**Solution**: Check that the `base` path in `vite.config.ts` matches your deployment path

**Issue**: Environment variables not working

**Solution**: Ensure variables are prefixed with `VITE_` and rebuild the app

### Runtime Issues

**Issue**: Digest files not loading

**Solution**: Verify the `VITE_DIGEST_DIR` path is correct and accessible

**Issue**: Backend execution fails

**Solution**: Check that the backend script path and Python executable are correct

## Security Considerations

1. **HTTPS**: Always serve the app over HTTPS in production
2. **CSP Headers**: Configure Content Security Policy headers
3. **CORS**: Configure CORS if using a separate backend API
4. **Environment Variables**: Never commit `.env` files with sensitive data
5. **Access Control**: Restrict access to digest files if they contain sensitive information

## Performance Optimization

1. **Enable Compression**: Configure gzip/brotli compression on your server
2. **CDN**: Use a CDN for static assets
3. **Caching**: Set appropriate cache headers for assets
4. **Lazy Loading**: The build already includes code splitting
5. **Image Optimization**: Optimize any images before deployment

## Rollback Procedure

If you need to rollback to a previous version:

1. Keep previous builds in a separate directory
2. Use version tags in your deployment
3. Have a quick way to switch between versions

Example:
```bash
# Tag the current build
mv dist dist-v1.0.0

# Build new version
npm run build:prod

# If issues occur, rollback
rm -rf dist
mv dist-v1.0.0 dist
```

## Continuous Deployment

### GitHub Actions Example

```yaml
name: Deploy Frontend

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '20'
          
      - name: Install dependencies
        run: |
          cd src/frontend
          npm ci
          
      - name: Run tests
        run: |
          cd src/frontend
          npm run test
          
      - name: Build
        run: |
          cd src/frontend
          npm run build:prod
          
      - name: Deploy
        # Add your deployment step here
        run: echo "Deploy to your hosting platform"
```

## Support

For issues or questions:
- Check the main README.md
- Review BUILD.md for build configuration details
- Check the GitHub issues page
