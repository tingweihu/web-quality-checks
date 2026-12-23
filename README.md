# Web Quality Checks

A small offline utility for finding common, deterministic issues in your own HTML. Useful for a landing page, a web component library, a static lesson or a GitHub Pages build before deployment.

## Use

Requires Python 3.9+ (standard library only).

```powershell
python tools/check_html.py ./site
python -m unittest discover -s tests -v
python tools/build.py
```

The checker emits a JSON report and exits 1 when it finds issues. To generate a non-blocking demonstration report, pass `--allow-findings`. The build writes `dist/index.html` from the two committed synthetic examples. It does not access websites, external URLs or account data.

Checks include missing HTML language, empty document title, missing image alt attributes, unlabelled common form controls and missing local href/src paths. Decorative images with explicit empty alt are not flagged. External URLs, single-page fragment-only links, JavaScript and rendered DOM are not checked. A lack of findings does not establish WCAG conformance, accessibility or complete website health.

## Maintain

Add real reproducible cases and tests only where needed, improve documentation and review checker limitations. The intentional error fixture is a test, not an artificial contribution. Never commit generated build files or customer/private HTML. Source changes should be useful and reviewed; CI runs tests/build on PRs, and public deployment (if separately enabled) publishes the demonstration only.

## License

See LICENSE. Confirm you have rights to any files you choose to add before making the repository public.
