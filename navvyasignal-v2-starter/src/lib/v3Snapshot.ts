import { createHash } from 'node:crypto';
import { readFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';
import { cwd } from 'node:process';
import type { Story } from './notion';

export function readV3Snapshot(env: Record<string,string|undefined> = process.env): Story[] {
  const bundled = join(cwd(), 'public', 'v3-approved', 'snapshot.json');
  const useBundled = env.V3_SNAPSHOT_ENABLED === undefined && existsSync(bundled);
  if (env.V3_SNAPSHOT_ENABLED !== '1' && !useBundled) return [];
  const raw = useBundled ? readFileSync(bundled, 'utf8') : env.V3_PUBLIC_SNAPSHOT_FILE ? readFileSync(env.V3_PUBLIC_SNAPSHOT_FILE, 'utf8') : env.V3_PUBLIC_SNAPSHOT;
  const expected = useBundled ? readFileSync(bundled.replace(/\.json$/, '.sha256'), 'utf8').trim() : env.V3_PUBLIC_SNAPSHOT_HASH;
  if (!raw || createHash('sha256').update(raw).digest('hex') !== expected) throw new Error('V3 snapshot integrity failure');
  return parseV3Snapshot(raw);
}

export function parseV3Snapshot(raw: string): Story[] {
  const snapshot = JSON.parse(raw);
  if (snapshot.schema !== 'v3-preview-1' || !Array.isArray(snapshot.entries)) throw new Error('Invalid V3 snapshot');
  const seen = new Set<string>();
  const categories: Record<string,string> = {europe:'Europe Desk',north_america:'North America Desk',india_subcontinent:'India Desk',uae_middle_east:'West Asia Desk'};
  return snapshot.entries.map((e: any): Story => {
    if (!/^signal-[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/.test(e.slug) || seen.has(e.slug) || !categories[e.region] || typeof e.headline !== 'string' || !e.headline.trim() || !Number.isFinite(Date.parse(e.approved_at)) || !Array.isArray(e.claims) || !e.claims.length) throw new Error('Invalid V3 entry');
    seen.add(e.slug);
    const format = e.format ?? 'signal';
    if (!['signal', 'insight', 'long_read', 'briefing'].includes(format)) throw new Error('Invalid V3 format');
    const sources = new Set<string>();
    const paragraphs: string[] = e.claims.map((c: any) => {
      if (typeof c.text !== 'string' || !c.text.trim() || !Array.isArray(c.sources) || !c.sources.length) throw new Error('Invalid V3 claim');
      for (const s of c.sources) { if (typeof s !== 'string' || new URL(s).protocol !== 'https:' || new URL(s).username || new URL(s).password) throw new Error('Invalid V3 source'); sources.add(s); }
      return c.text;
    });
    const brief = (format === 'long_read' ? paragraphs.slice(0, 2) : paragraphs).join('\n\n');
    const contentType = format === 'long_read' ? 'Long Read' : format === 'insight' ? 'Cross-Desk' : format === 'briefing' ? 'Briefing' : 'Signal';
    return {id:e.slug,title:e.headline,brief,body:[...sources].join('\n'),category:categories[e.region],contentType,today:format === 'signal',homepageDate:new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Dubai',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date(e.approved_at)),homepagePriority:null,watchlist:false,watchStatus:'',nextReview:null,createdAt:new Date(e.approved_at).toISOString(),longReadBlocks:format === 'long_read' || format === 'briefing' ? paragraphs.map(text => ({kind:'paragraph',text})) : undefined,ready:true,coverageThemes:[]};
  });
}

export async function readRuntimeV3Snapshot(env: Record<string,string|undefined> = process.env): Promise<Story[]> {
  if (env.V3_RUNTIME_ENABLED !== '1') return readV3Snapshot(env);
  const url = env.V3_RUNTIME_SUPABASE_URL;
  const key = env.V3_RUNTIME_PUBLIC_KEY;
  if (!url || !key || !/^https:\/\/[a-z0-9]+\.supabase\.co$/.test(url)) throw new Error('Runtime snapshot configuration missing or invalid');
  const response = await fetch(url + '/rest/v1/navvyasignal_runtime_snapshot?id=eq.1&select=payload,digest', {
    headers: {apikey:key}, next: {revalidate:900}, signal:AbortSignal.timeout(15000)
  });
  if (!response.ok) throw new Error('Runtime snapshot read failed');
  const rows = await response.json();
  if (!Array.isArray(rows) || rows.length !== 1 || typeof rows[0].payload !== 'string' || createHash('sha256').update(rows[0].payload).digest('hex') !== rows[0].digest) throw new Error('Runtime snapshot integrity failure');
  return parseV3Snapshot(rows[0].payload);
}
