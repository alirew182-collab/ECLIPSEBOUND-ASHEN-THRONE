# Contributing

## Setup

```
git clone <repository URL>
cd dark_fantasy_rpg
python -m venv venv
venv\Scripts\activate          # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Before you send a change

All of these must pass; CI runs the same set.

```
python -m ruff check .
python -m pytest -q
python main.py --selftest
python tools/i18n/merge.py --check
python tools/i18n/content.py check
```

## Where things live

- **UI text:** edit `tools/i18n/<lang>.json`, then run `python tools/i18n/merge.py`. Every key must exist
  in all 14 languages with the same `{placeholders}`; the check fails otherwise.
- **Story and content text:** `data/*.json` store `{"en": ..., "ru": ...}` dicts. After changing English
  text, run `python tools/i18n/content.py export` and update `tools/i18n/content/<lang>.json`.
- **Art:** put generated images in `tools/art/raw/`, list them in `tools/art/generated.tsv`, run
  `python tools/art_pipeline.py`. Record the model and license in `ASSET_LICENSES.md`.
- **Saves:** keep `SAVE_VERSION` compatible or add a migration in `db/save_manager.py`.

## Rules

- Do not add images, music, fonts or text you do not have the right to use.
- A feature counts as done when a test or the self test exercises it.
- Keep save files from earlier builds loading.

By contributing you agree that your code is released under the MIT license ([LICENSE](LICENSE)).
