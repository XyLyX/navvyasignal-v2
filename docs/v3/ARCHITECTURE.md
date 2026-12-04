# NavvyaSignal 3.0 — Hybrid Editorial Architecture
Status: phased production cutover. See live delivery receipts and scheduled workflow history for acceptance evidence.

## Scope
One shared research pipeline; four regional publication desks (North America, Europe, India & Subcontinent, UAE & Middle East); cross-cutting coverage themes. Preserve historical published articles, URLs, Notion editorial records, and existing website until verified cutover.

## Pipeline
1. Scout: poll licensed/allowed RSS, official sources, and watchlists; retain URL, timestamp, publisher, source hash; enforce source limits and backoff.
2. Analyst: canonicalize URLs; cluster same event; record source independence, factual claims, corroboration, geography, significance, risk, and provenance.
3. Editor: Claude drafts only qualified stories; claim-to-source mapping, attribution, source dates, and concise analysis. No invented sources or unverified facts.
4. Policy gate: deterministic mandatory checks plus editorial risk classification. AI confidence never overrides missing evidence.
5. Supabase: target canonical editorial and publication system of record; explicit verified eligibility is sole input to publication. Notion remains the legacy source until parity and cutover are verified. One canonical story may have multiple regional/theme tags, but one canonical published URL.
6. Publication bridge: idempotent canonical snapshot-to-site reconciliation, content hash/change detection, build lock, verification, retry, alert; never invoke LLM on a no-change run.
7. Delivery: daily release and brief only after verified publication; breaking news uses controlled exceptional release.

## Hybrid autonomy
Auto-eligible only when: primary official source or multiple genuinely independent reliable corroborations; low-risk non-disputed factual claim; complete source and publication metadata; no allegations/casualty/war/security sensitive details; no conflicting reports; no previously rejected event; editorial policy gate passes. Any failure => Unverified/manual review. Manual approval is required for military conflict, casualty counts, criminal allegations, political disputes, leaks, and consequential disputed claims. Automatic approval is restricted to the routine-statistics policy and has an emergency-off variable.

## Story state machine
DISCOVERED -> EVIDENCE_PENDING -> QUALIFIED -> DRAFTED -> POLICY_CHECKED -> (AUTO_ELIGIBLE | REVIEW_REQUIRED) -> READY_TO_POST -> PUBLISHING -> PUBLISHED -> LIVE_VERIFIED.
Failure: RETRYABLE_FAILURE -> retry with bounded exponential backoff; terminal -> UNVERIFIED. REJECTED and DELETED never auto-reenter. Use tombstones keyed by canonical event fingerprint and source IDs to prevent resurfacing; tombstones contain no article body.
Allowed transitions are atomic and audited. No implicit status changes by build jobs.

## Data model
event_id, canonical_story_id, source_id, source_url, source_published_at, discovered_at, content_hash, event_fingerprint, independent_source_group, claim_evidence[], region_tags[], theme_tags[], severity, editorial_risk, decision_reason, decision_actor, approval_timestamp, notion_page_id, notion_status, published_url, publication_hash, last_verified_at, retry_count, job_id, workflow_version. Credentials must be in secret storage, never in repository.

## Scheduling
Lightweight source discovery approximately every 30 minutes, with event-triggered AI analysis. Preserve the existing independent 30-minute Ready-to-Post checker until replacement passes parity tests. One normal 09:00 Dubai release and 10:00 brief, subject to verifying current production schedules. No-change => no build. Concurrency locks and idempotency required.

## Acceptance gates
0 duplicate publications; 0 unsupported source links; 0 deleted story resurrections; 100% sensitive stories manual-gated in test fixtures; publication idempotent under retries; no change produces no build; 99%+ approved-content publication success in pilot; measurable cost per published signal; rollback tested. Targets are aspirational until benchmarked.

## Rollout
A. Inventory production dependencies and establish baseline. B. Shadow-run without Notion writes or deploys. C. Compare coverage, errors, source quality and spend. D. Use the approved production pilot and record live delivery evidence. E. Validate reliability for 48 hours. F. Review legacy retirement after parity is established.

## December integration constraints
Reuse existing publication_shadow and publication_private migrations after schema audit. No owner-role runtime credentials. Preserve legacy refresh until parity and rollback tests pass. NS-REI-001 and held Strategic Outlook revisions excluded from migration release. Routine low-risk automation requires verified policy acceptance before activation. Production acceptance requires genuine fresh intelligence visible on the live site, not merely a successful build. No destructive changes in this integration branch.


## Production operation

The default branch schedules `v3-approved-promotion.yml` twice hourly. The Netlify scheduler checks for missed V3 runs and can dispatch the same workflow. Private shadow workflows remain available on demand and share the editorial concurrency group. Regional publishing continues to use the existing database publication lease.

The delivery worker only auto-approves fully verified, recent routine Eurostat releases on the approved publication URL pattern. The claim and headline verdict are separate. Unknown source routes, disputes, forecasts, sensitive claims, Insights and Long Reads require editorial review. Drafts, assessments and approvals stay private. Synthesis requires recent verified material from independent publishers and at least two desks. A source from a held or excluded Signal cannot be selected in a new synthesis. LinkedIn has no active delivery channel.

The immutable approval binds the assessment and draft hash. The website and RSS jobs are idempotent by revision and channel. Delivery requires matching live snapshot bytes, a working canonical article and its sitemap entry for website, and the matching feed GUID for RSS. Failed verification stays retryable until the queue limit. An uncertain Netlify build side effect remains fenced for reconciliation.

The first automatic Signal that is genuinely visible on the website and in RSS starts the 48-hour validation window. During that window check workflow and provider failures, successful discovery by desk, fresh verified releases and matching receipts, retry backlog and terminal failures, duplicate article routes and feed GUIDs, article metadata, sitemap coverage, and the absence of held material. Compare existing public URLs against the baseline and retain the legacy Notion pipeline until validation passes.
