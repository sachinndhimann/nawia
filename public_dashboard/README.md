# Public Dashboard (S3 + CloudFront)

This folder contains the static NAWIA public dashboard:

- `index.html`
- `styles.css`
- `app.js`

## Local quick test

Serve it locally with any static server:

```bash
python -m http.server 8081
```

Open `http://localhost:8081` and set API base URL to your NAWIA deployment.

## Deploy with Terraform

Use module `infra/terraform/modules/s3_cloudfront_dashboard`.

The module uploads these files to S3 and exposes CloudFront URL output.
