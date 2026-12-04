import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import type { Story } from './notion';

export function readV3Snapshot(env: Record<string,string|undefined> = process.env): Story[] {
  if (env.V3_SNAPSHOT_ENABLED !== '1') return [];
  const raw = env.V3_PUBLIC_SNAPSHOT_FILE ? readFileSync(env.V3_PUBLIC_SNAPSHOT_FILE, 'utf8') : env.V3_PUBLIC_SNAPSHOT;
  if (!raw || createHash('sha256').update(raw).digest('hex') !== env.V3_PUBLIC_SNAPSHOT_HASH) throw new Error('V3 snapshot integrity failure');
  const snapshot = JSON.parse(raw);
  if (snapshot.schema !== 'v3-preview-1' || !Array.isArray(snapshot.entries)) throw new Error('Invalid V3 snapshot');
  const seen = new Set<string>();
  const categories: Record<string,string> = {europe:'Europe Desk',north_america:'North America Desk',india_subcontinent:'India Desk',uae_middle_east:'West Asia Desk'};
  return snapshot.entries.map((e: any): Story => {
    if (!/^signal-[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/.test(e.slug) || seen.has(e.slug) || !categories[e.region] || typeof e.headline !== 'string' || !e.headline.trim() || !Number.isFinite(Date.parse(e.approved_at)) || !Array.isArray(e.claims) || !e.claims.length) throw new Error('Invalid V3 entry');
    seen.add(e.slug);
    const sources = new Set<string>();
    const brief = e.claims.map((c: any) => {
      if (typeof c.text !== 'string' || !c.text.trim() || !Array.isArray(c.sources) || !c.sources.length) throw new Error('Invalid V3 claim');
      for (const s of c.sources) { if (typeof s !== 'string' || new URL(s).protocol !== 'https:' || new URL(s).username || new URL(s).password) throw new Error('Invalid V3 source'); sources.add(s); }
      return c.text;
    }).join('\n\n');
    return {id:e.slug,title:e.headline,brief,body:[...sources].join('\n'),category:categories[e.region],contentType:'Signal',today:false,homepageDate:null,homepagePriority:null,watchlist:false,watchStatus:'',nextReview:null,createdAt:new Date(e.approved_at).toISOString(),ready:true,coverageThemes:[]};
  });
}
