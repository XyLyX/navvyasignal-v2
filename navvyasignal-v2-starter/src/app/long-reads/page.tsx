import type { Metadata } from 'next';
import Link from 'next/link';
import { getStories } from '@/lib/notion';
import { publishedStories } from '@/lib/v2Editorial';
export const metadata: Metadata = { title: 'Long Reads', description: 'In-depth NavvyaSignal reporting.', alternates: { canonical: '/long-reads' } };
export default async function LongReads() {
 const stories = publishedStories(await getStories()).filter(s => s.contentType === 'Long Read');
 return <main className="container inner signal-feed-page"><header className="intelligence-page-hero"><h1>Long Reads</h1><p>In-depth intelligence and analysis.</p></header>{stories.length ? <ul>{stories.map(s => <li key={s.id}><h2><Link href={'/signals/'+s.id}>{s.title}</Link></h2><p>{s.brief}</p></li>)}</ul> : <p>No approved long reads are available yet.</p>}</main>;
}
