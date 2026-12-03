create role navvyasignal_v3_export nologin nosuperuser nocreatedb nocreaterole noinherit nobypassrls;
grant usage on schema editorial_v3 to navvyasignal_v3_export;
grant select on editorial_v3.stories, editorial_v3.revisions, editorial_v3.assessments, editorial_v3.approvals, editorial_v3.exclusions to navvyasignal_v3_export;
create policy export_read on editorial_v3.stories for select to navvyasignal_v3_export using (true);
create policy export_read on editorial_v3.revisions for select to navvyasignal_v3_export using (true);
create policy export_read on editorial_v3.assessments for select to navvyasignal_v3_export using (true);
create policy export_read on editorial_v3.approvals for select to navvyasignal_v3_export using (true);
create policy export_read on editorial_v3.exclusions for select to navvyasignal_v3_export using (true);
-- Reuse the existing verifier login for private shadow export only; no new secret or write grant.
grant navvyasignal_v3_export to navvyasignal_v3_verify_runtime with inherit false, set true;
