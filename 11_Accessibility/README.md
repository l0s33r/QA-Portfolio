# Accessibility Testing (axe-core + Playwright)

## Files

| File | Purpose |
| :--- | :--- |
| `axe_check.py` | Script opens pages, injects axe-core, and collects WCAG violations |
| `artifacts/axe-results.json` | Actual run result |

## Execution

```bash
pip install -r ../05_Automation/requirements.txt
playwright install chromium
python axe_check.py
```

axe-core is loaded from a CDN (`cdnjs.cloudflare.com`), so no separate installation is needed.
The checked tags are `wcag2a`, `wcag2aa`, and `wcag21aa`.

## Actual Run Result

| Page | Violations | Passes | Incomplete |
| :--- | :---: | :---: | :---: |
| Login (`/`) | 0 | 18 | 0 |
| Catalog (`/inventory.html`) | 0 | 26 | 1 |

The automated audit found no violations. One `incomplete` result means axe cannot determine whether an issue exists and requires manual review.

## Why This Matters

**BUG-009** ("images lack ALT") was closed as **Not a Bug**:
the product images in the DOM have `alt="Sauce Labs Backpack"`, and the menu button has `alt="Open Menu"`.
Without the tool, I would have left a false bug in the report. Visual observations must be verified.

## Limitations

axe-core catches only automatically detectable issues (~30–40% of WCAG violations).
It **does not replace** manual keyboard and screen reader testing:
focus order, understandable error messages, and NVDA/VoiceOver behavior need manual checks.
The checklist (`01_Test_Documentation/Checklist.md`) therefore retains separate UI/UX items.
