# SYNC Robotics Website

The public landing page lives in `site/` and is dependency-free.

## Local preview

From the repository root:

    python -m http.server 8000 --directory site

Open http://localhost:8000.

## Included

- responsive company landing page
- interactive SYNC Core simulation
- product vision, safety principles and roadmap
- favicon, robots.txt and sitemap.xml
- GitHub Pages deployment workflow

The sign-up form is a front-end interaction only. It does not send or store email addresses yet.

## Deployment

The `.github/workflows/deploy-pages.yml` workflow publishes `site/` to GitHub Pages after a push to `main`.

In the repository settings, choose **Pages → Source: GitHub Actions** once. After that, pushes to `main` will deploy the page automatically.
