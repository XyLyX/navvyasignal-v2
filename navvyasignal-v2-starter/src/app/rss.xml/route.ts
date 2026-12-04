import { getStories } from '@/lib/notion';
import { publishedStories } from '@/lib/v2Editorial';
export const dynamic = 'force-static';
const esc = (s: string) => s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
export async function GET() {
 const stories = publishedStories(await getStories()).filter(s=>s.id !== 'ci-static-fixture').slice(0,100);
 const items = stories.map(s=>{const url='https://navvyasignal.com/signals/'+encodeURIComponent(s.id);return '<item><title>'+esc(s.title)+'</title><link>'+url+'</link><guid>'+url+'</guid><description>'+esc(s.brief)+'</description><pubDate>'+new Date(s.createdAt).toUTCString()+'</pubDate></item>';}).join('');
 return new Response('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>NavvyaSignal</title><link>https://navvyasignal.com/</link><description>Latest approved intelligence</description>'+items+'</channel></rss>',{headers:{'Content-Type':'application/rss+xml; charset=utf-8'}});
}
