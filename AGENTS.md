# Organization site releases

GitHub Pages serves main directly. Preserve the Google Search Console ownership
tag on this site across releases. Keep the tag out of unrelated sites.

After copying a new build into index.html and planner.html, run
`python3 .github/prepare-release.py` to restore the organization tag.
Before committing, run `python3 .github/prepare-release.py --check` and
`git diff --check`. Keep the helper, these instructions and privacy.html
when replacing generated files. Never publish if validation fails.
