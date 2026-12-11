# Spec: <name>

Copy to `<candidates_dir>/specs/<name>.md`. A spec only says what to look for. The candidate-gen skill does the rest.

- **Question:** <who you want to find, in one sentence>
- **Include:** <company type, size, region, product>
- **Exclude:** <companies or kinds to skip>
- **Window:** <e.g. "last 7 days, or since the last run of this spec", or "since 2025-01-01">
- **Sources:** <numbers from the skill's source catalog, e.g. 1, 2, 3, 4, 5, and/or your own sources described here. Edit these for your use case; the catalog is built for abuse at AI companies>
- **Terms:** <search phrases to start from (method.md adds the ones that worked)>
- **Score:** <how to rank, e.g. freshness, then a company fix > complaints > a tool>
- **Stop when:** <e.g. "about 40 minutes", or "a round adds under 15% new candidates">
- **Top candidates:** <how many go in the run file, e.g. 8>
- **max_tracker_rows:** <how many go in the tracker, e.g. 5>
- **stale_after_days:** <optional; mark tracker rows stale after this many days uncontacted>
- **Failing if:** <what would show the spec isn't working>
- **Notes:** <the tactic behind this spec, anything the run should know>
