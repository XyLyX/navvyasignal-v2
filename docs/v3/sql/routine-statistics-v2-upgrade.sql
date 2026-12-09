-- Applied to production editorial_v3; preserves existing approval records.
begin;
alter policy verifier_assessment_insert on editorial_v3.assessments with check (actor=current_user and (decision in ('manual_review','rejected') or (decision='auto_eligible' and policy_version in ('routine-statistics-v1','routine-statistics-v2') and evidence->>'all_supported'='true' and evidence->>'headline_verdict'='supported' and evidence#>>'{eligibility,rule}'=policy_version)));
create or replace function editorial_v3.routine_source(p_story uuid) returns boolean language sql stable set search_path to 'pg_catalog' as $f$
select count(*)=1 and coalesce(bool_and(canonical_url ~ '^https://(ec[.]europa[.]eu/eurostat/web/products-euro-indicators/w/[0-9]+-[0-9]{8}-[a-z]+|www[.]bea[.]gov/news/[0-9]{4}/(us-international-trade-goods-and-services|gross-domestic-product|personal-income-and-outlays)[a-z0-9-]*|www[.]bls[.]gov/news[.]release/(cpi|ppi|empsit|realer|prod2|eci)[.]nr0[.]htm)$' and source_published_at between now()-interval '4 days' and now()),false) from editorial_v3.sources where story_id=p_story
$f$;
do $d$ declare f text; begin select pg_get_functiondef('editorial_v3.guard_approval()'::regprocedure) into f; f:=replace(f,'a.policy_version=''routine-statistics-v1''','a.policy_version in (''routine-statistics-v1'',''routine-statistics-v2'')'); f:=replace(f,'a.evidence#>>''{eligibility,rule}''=''routine-statistics-v1''','a.evidence#>>''{eligibility,rule}''=a.policy_version'); execute f; end $d$;
commit;
