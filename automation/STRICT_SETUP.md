# Strict verified vacancy automation

**No vacancies are invented. No AI is used to write or approve listings.** The initial live listings file is empty. The scheduled workflow runs daily, but publishes nothing until at least one approved structured source is configured.

## What qualifies for automatic publication?
- An HTTPS structured JSON feed published or authorized by an employer or trusted partner.
- Explicit written permission to syndicate the source's listing summaries.
- Every record must include `title`, `official_url`, `deadline` in `YYYY-MM-DD`, `status: "open"`, `type`, `region`, `institution`, and a relevant agricultural/environmental/bioscience topic.
- The official URL must be on an approved employer domain, and the closing date must be today or later, no more than 365 days away.
- The script removes any record once its confirmed deadline passes. It does **not** detect early closures unless the feed provides updates and a future enhancement reconciles statuses.
- This is strict feed-based validation, not independent live verification of employer pages. An explicit deadline/status in a feed can be wrong or outdated. For truly reliable closure checks, integrate each employer's official vacancy API and its status changes, or add a manual review queue.

## Configure a source
In `automation/sources.json` add, after obtaining an authorized structured feed:
```json
[
  {
    "name": "Approved University Careers",
    "feed_url": "https://careers.example.edu/api/public-vacancies.json",
    "allowed_employer_domains": ["careers.example.edu"],
    "permission_confirmed": true,
    "enabled": true
  }
]
```
The URL is an **example only**; replace it with a working, authorized feed. `EXAMPLE_SOURCE_FORMAT.json` shows the required data format. An RSS feed without explicit deadline/status is intentionally rejected.

## Launch
Upload the full folder including `.github` and `automation` to GitHub. In Actions, run **Update opportunity listings** manually once. Inspect logs and the resulting `opportunities.js`. The scheduled run is daily. Give Actions `contents: write` permission if commits fail.

## Operational safeguards and limitations
- No automatic scraping of job portals or copied full descriptions.
- No invented deadlines, employer names, or vacancy details.
- A source with no valid entries produces no new listings.
- Listings past their closing date are removed on the next successful scheduled run.
- Early closures cannot be reliably detected without an authoritative status API or human check.
- The script does not follow application redirects or independently confirm that every official employer page still exists. This is a necessary next enhancement before claiming every posting is live-verified.
- GitHub Actions schedules may be delayed or disabled after repository inactivity. Monitor workflow failures.

## Expansion shortlist: 28 institutions
See `source_candidates.json` for 28 university and research-institute candidates across Europe, North America, Australia and international agricultural research. **These are candidates, not 28 operational feeds.** Cambridge and Kent have public RSS examples; neither is enabled because the strict publisher requires explicit deadline/status fields and syndication permission. The other entries are official institutional starting points, not confirmed feed URLs.

### Early-closure reconciliation
For an authorized structured API that returns a **complete snapshot** of currently open jobs, set `"complete_snapshot": true` in its source config. On a successful fetch, previously published vacancies from that source that are absent from the current open snapshot are removed, even before their deadline. Only enable this if the provider confirms the feed is complete. Partial/paginated feeds must NOT use this setting. A failed request never triggers early removal.

### Rollout checklist per institution
1. Confirm the official careers endpoint and whether it provides RSS, JSON, API or authorized export.
2. Obtain permission for commercial reuse of titles, short summaries and source links.
3. Ensure reliable closing dates, open/closed status and complete pagination.
4. Build a source-specific adapter that converts its format into the strict JSON schema.
5. Test with real vacancies, including an expired posting and an early-closed posting.
6. Add the validated source to `sources.json` with permission confirmation; enable complete snapshots only if documented.
