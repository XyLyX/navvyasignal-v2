import { getStories } from '@/lib/notion';
import { v2ArticleRoutes } from '@/lib/v2Editorial';
import { desks } from '@/lib/desks';
export const dynamic = 'force-static';
const escapeXml = (s: string) => s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&apos;');
export async function GET() {
  const stories = v2ArticleRoutes(await getStories()).filter(s => s.ready && s.id !== 'ci-static-fixture');
  const paths = ['/', '/signals', '/insights', '/long-reads', '/insights/uae-real-estate-q3-2026-supply-meets-gravity', '/strategic-outlook', '/watchlist', '/about', '/methodology', ...desks.map(d => '/desks/'+encodeURIComponent(d.slug)), ...stories.map(s => '/signals/'+encodeURIComponent(s.id))];
  const xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+[...new Set(paths)].map(p=>'<url><loc>'+escapeXml('https://navvyasignal.com'+p)+'</loc></url>').join('')+'</urlset>';
  return new Response(xml,{headers:{'Content-Type':'application/xml; charset=utf-8'}});
}
