begin;
alter policy verifier_assessment_insert on editorial_v3.assessments with check (actor=current_user and (decision in ('manual_review','rejected') or (decision='auto_eligible' and policy_version in ('routine-statistics-v1','routine-statistics-v2','routine-statistics-v3') and evidence->>'all_supported'='true' and evidence->>'headline_verdict'='supported' and evidence#>>'{eligibility,rule}'=policy_version)));
do $d$ declare f text; begin
select pg_get_functiondef('editorial_v3.guard_approval()'::regprocedure) into f;
f:=replace(f,'''routine-statistics-v1'',''routine-statistics-v2''','''routine-statistics-v1'',''routine-statistics-v2'',''routine-statistics-v3''');
execute f;
select pg_get_functiondef('editorial_v3.routine_source(uuid)'::regprocedure) into f;
f:=replace(f,'[.]nr0[.]htm)$','[.]nr0[.]htm|www[.]sebi[.]gov[.]in/sebi_data/commondocs/[a-z]{3}-[0-9]{4}/Extension%20of%20timelines%20for%20compliance_p[.]pdf|www[.]mediaoffice[.]ae/en/news/[0-9]{4}/[a-z]+/[0-9]{2}-[0-9]{2}/[a-z0-9-]+-visits-gitex-global(-[0-9]{4})?)$');
execute f;
end $d$;
commit;