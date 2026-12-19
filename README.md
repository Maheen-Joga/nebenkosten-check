# nebenkosten-check

Check a German service-charge statement (Nebenkostenabrechnung) before you pay the back payment:
deadlines, costs a landlord may not pass on, missing details and wrong sums, explained in English
or German with the legal basis. Pure Python, no dependencies.

**Status: early development.** Built in small steps; checked items exist and are tested.

- [x] Read a statement: billing period, cost items, keys, advance payments, result
- [ ] Deadlines: 12-month billing rule and the tenant's objection period (§ 556 Abs. 3 BGB)
- [ ] Costs that can't be passed on, missing minimum details, heating rules, arithmetic
- [ ] Command line and reports in English and German (text, Markdown, JSON)
- [ ] Claude skill (SKILL.md) and full documentation

Not legal advice. For a binding answer ask a Mieterverein or a lawyer.

```bash
pip install -e ".[dev]"
pytest
```

## License

MIT
