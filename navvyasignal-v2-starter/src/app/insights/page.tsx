export const revalidate = 900;
import type { Metadata } from 'next';
import { getStories } from '@/lib/notion';
import { publishedStories } from '@/lib/v2Editorial';
import EditorialArchive from '@/components/EditorialArchive';
import { title as marketTitle, description as marketDescription, route as marketRoute } from './uae-real-estate-q3-2026-supply-meets-gravity/metadata';
export const metadata: Metadata = { title: 'Insights', description: 'Cross-desk analysis, market intelligence and perspectives.', alternates: { canonical: '/insights' } };
export default async function Page() {
 const entries=publishedStories(await getStories()).filter(s=>s.contentType==='Cross-Desk').map(s=>({title:s.title,brief:s.brief,category:s.category,date:s.createdAt,href:'/signals/'+s.id}));
 entries.push({title:marketTitle,brief:marketDescription,category:'UAE & Middle East · Market analysis',date:'2026-12-01',href:marketRoute});
 return <EditorialArchive title="Insights" description="Cross-desk analysis, market intelligence and perspectives." entries={entries}/>;
}
