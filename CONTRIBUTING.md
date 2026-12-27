# Contributing

Thanks for helping make open-source contribution discovery friendlier.

## Good starter contributions

- Improve a scoring explanation or add a focused test.
- Improve docs, keyboard navigation, or dashboard empty states.
- Propose another forge adapter with a small design note first.

## Development

```bash
python -m pip install -e . pytest
pytest
python -m issuecompass scan pallets/flask --limit 10
```

For the dashboard: `cd web && npm install && npm run dev`.

Keep changes focused, explain user impact, and do not add telemetry or transmit scan data. Avoid dependencies without a clear reason. Scoring changes need clear docs and tests.

Use the PR template, link related issues, and include screenshots for visual changes. Maintainer review focuses on correctness, accessibility, and explainability.
