# Documentation hosting

The developer portal is a static site generated from the public repository, with no application secrets, database or API credentials. The proposed canonical hostname is docs.prymestudy.com. Publishing the source to GitHub does not configure DNS or publish SDK registries.

## Build

From the repository root:

```bash
python3 -m venv .docs-venv
.docs-venv/bin/pip install -r site/requirements.txt
.docs-venv/bin/python scripts/build_docs.py
python3 -m http.server 8080 --directory dist/docs
```

Open http://localhost:8080. Connect CI builds the site and uploads the static output as connect-documentation. The site uses relative links and does not execute authenticated requests in a browser.

## GCP VM deployment (Nginx example)

Use the existing authorized deployment account and check the current DNS zone, reserved static IP/load balancer and TLS termination before changes. If using a GCP VM with Nginx, copy the contents of dist/docs to /var/www/prymestudy-connect-docs. Prefer a versioned directory and atomic symlink switch for rollback. Never expose the Git working tree.

Add an explicit virtual host (adapt to your existing TLS setup):

```nginx
server {
    listen 80;
    server_name docs.prymestudy.com;
    root /var/www/prymestudy-connect-docs;
    index index.html;
    location / { try_files $uri $uri/ =404; }
    location ~ /\. { deny all; }
}
```

Check with nginx -t and reload only after success. Point an explicit docs DNS record to the correct static VM IP or load balancer; use the existing authoritative DNS provider. Issue a certificate for docs.prymestudy.com with the existing certificate manager. If using Certbot on Nginx, run sudo certbot --nginx -d docs.prymestudy.com after DNS and HTTP validation. For a managed load balancer, attach the certificate and an exact host rule instead.

Do not replace wildcard routing or send the docs host into the Laravel institution resolver. Existing wildcard institutional routing and auth/API hosts must remain unchanged. Wildcard TLS is separate from wildcard DNS; wildcard certificate issuance generally requires DNS validation. A dedicated docs record and certificate suffice for this site.

## Verify

```bash
dig +short docs.prymestudy.com
curl --fail --head https://docs.prymestudy.com/
curl --fail https://docs.prymestudy.com/openapi/connect-v1.yaml
```

Confirm the certificate, homepage, navigation, search, API reference, SDK examples, mobile layout and downloadable OpenAPI file. Check institution, auth and API host routing after the deployment. Do not announce the docs hostname as live until these checks pass. No broad DNS changes are necessary to publish this portal.
