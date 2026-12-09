import { createHash } from 'node:crypto';
import { getStories, getLongReadBlocks } from '@/lib/notion';
export const dynamic = 'force-static';
export async function GET() {
 const stories = await getStories();
 const entries = (await Promise.all(stories.map(async s => {
 const full = ['Cross-Desk','Long Read','Briefing'].includes(s.contentType) && !s.id.startsWith('signal-') ? (s.longReadBlocks ?? await getLongReadBlocks(s.id)) : undefined;
 return ({
  id: s.id,
  digest: createHash('sha256').update(JSON.stringify([
   s.title,s.brief,s.body,s.category,s.contentType,s.today,s.homepageDate,
   s.homepagePriority,s.watchlist,s.watchStatus,s.nextReview,s.createdAt,s.ready,s.coverageThemes,...(full ? [full.map(b=>[b.kind,b.text])] : [])
  ])).digest('hex')
 }); }))).sort((a,b) => a.id.localeCompare(b.id));
 return Response.json({ version: 1, entries }, { headers: { 'Cache-Control': 'no-cache' } });
}
