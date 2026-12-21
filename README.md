# external-content-xblock

XBlock for Open edX to embed external web content (iframe/HTML) with a Studio authoring experience and a curated list of supported providers.

**Runtime:** Python 3.11+ (tested with the Open edX Platform `py3-master` line on Python 3.13 / Django 5.2).

## Install

From a checkout:

```bash
pip install -e .
```

Or install the pinned revision declared in `requirements/py313-internal/runtime-public.in` on the platform repository.

## Development

```bash
pip install -r requirements.txt
pip install -e ".[test]"
python -m unittest discover -s tests
```