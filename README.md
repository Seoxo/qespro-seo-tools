# QESPRO SEO Tools

A lightweight, dependency-free HTML SEO checker for developers, website owners and small businesses. An independent open-source utility associated with [QESPRO](https://qespro.com/).

## Quick start

Requires Python 3.9+; no packages or API keys.

```bash
python3 seo_audit.py example.html
python3 seo_audit.py example.html --json
python3 -m unittest discover -s tests -v
```

Save the HTML source of a page as a UTF-8 file or use the included example. The tool reads the file locally and does not transmit it.

## Checks

- Page title and meta description, presence, duplicates and approximate length guidance
- Canonical link presence, multiple declarations and absolute HTTP(S) URL
- Robots meta noindex
- Main heading and heading level structure
- Images without alt attributes (empty alt is valid for decorative images)
- Document language and viewport
- Basic counts of links and images

## Scope and limitations

Results are suggestions for human review, not a ranking prediction. Title and description lengths are heuristics, not search-engine requirements. Canonical and heading decisions depend on the page context. This tool does not crawl websites, execute JavaScript, check HTTP headers, robots.txt, performance, backlinks or actual indexation. It analyzes supplied HTML only.

## Contributing

Issues and pull requests with reproducible examples, new tests and accessibility improvements are welcome. Never include private HTML or credentials in issue reports. Run tests before submitting a change.

## License

MIT. See LICENSE.
