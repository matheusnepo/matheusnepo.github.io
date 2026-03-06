# CLAUDE.md

This file provides guidance for AI assistants working on this repository.

## Project Overview

A minimal static personal portfolio website hosted on GitHub Pages for Matheus Nepomuceno (Front-End Engineer). No build tools, frameworks, or package managers are used — the site is plain HTML and CSS served directly by GitHub Pages.

## Repository Structure

```
matheusnepo.github.io/
├── index.html      # Main (and only) page of the site
└── styles.css      # Global stylesheet
```

## Technology Stack

- **HTML5** — markup (no DOCTYPE or `<head>` currently present)
- **CSS3** — styling with IBM Plex Mono font
- **GitHub Pages** — hosting (files are served as-is, no build step)
- **Git** — version control

No JavaScript, no Node.js, no npm, no bundlers, no preprocessors.

## Known Issues in the Current Codebase

- `styles.css` is missing its closing `}` brace — the rule block for `h1` is unclosed.
- `index.html` lacks a `<!DOCTYPE html>` declaration, `<head>` section, `<meta charset>`, and `<meta name="viewport">` tags.
- The stylesheet is not linked from `index.html` (no `<link rel="stylesheet">` tag).
- The embedded image references an external Codecademy CDN URL, which may break if the CDN changes.

## Development Workflow

There is no build or install step. To make changes:

1. Edit `index.html` or `styles.css` directly.
2. Commit and push to the `main` (or `master`) branch.
3. GitHub Pages automatically serves the updated files.

```bash
git add .
git commit -m "descriptive message"
git push origin main
```

## Branch Strategy

- `main` / `master` — production branch, deployed directly to GitHub Pages.
- `claude/<description>-<id>` — AI-assistant feature branches; open a PR to merge into `main`.

## Conventions

- Keep changes minimal and focused; this is a simple static site.
- Prefer editing existing files over creating new ones.
- Commit messages should be short and descriptive (e.g., `Fix missing closing brace in styles.css`).
- Do not introduce JavaScript, npm, or build tooling unless the owner explicitly requests it.
- Do not add files that are not relevant to the site (no lock files, node_modules, etc.).

## Deployment

No CI/CD pipeline exists. GitHub Pages picks up changes from the default branch automatically. There is nothing to run locally unless you start a simple HTTP server (e.g., `python3 -m http.server`).

## Testing

No automated tests exist. Manual verification consists of opening `index.html` in a browser and checking that:

- The heading and paragraph render correctly.
- The image loads.
- Fonts and colors are applied as expected.
