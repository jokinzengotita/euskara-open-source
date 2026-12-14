# Public website

Basque is the default language; Spanish and English have their own static pages. The build uses only reviewed text in `scripts/build_site.py`, local styles, pinned brand assets and aggregate counts from the tracking register. It does not copy the repository, PR data, README, logs, or personal identifiers into the deployment artifact. No browser scripts, external fonts, analytics or user accounts are used. Hosting itself is subject to GitHub's privacy policy.

## Preview and deployment

Run `python3 -B -m unittest discover -s scripts -p 'test_build_site.py'`, then `python3 -B scripts/build_site.py --output /path/to/new/output`. Serve the generated directory locally using Python's HTTP server bound to localhost. Do not serve the repository root.

Enable GitHub Pages with **GitHub Actions** as the source in the repository settings. The Pages workflow builds only the allowlisted output and deploys after tests pass. It runs on relevant pushes, manual dispatch and an hourly schedule (minute 47 UTC). Scheduled runs may be delayed. Tracking commits made with the Actions token do not trigger another workflow; scheduled builds pick up the latest register. No extra tokens are required. Asset hash changes require explicit review and a corresponding allowlist update.

The default Pages URL includes the repository owner account. Public repository history and external PRs remain separately visible; this build does not anonymize them. Do not add personal data to website copy or artifacts.
