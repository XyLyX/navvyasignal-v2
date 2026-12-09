export const revalidate = 900;
import type { Metadata } from 'next';
import { getStories } from '@/lib/notion';
import { publishedStories } from '@/lib/v2Editorial';
import EditorialArchive from '@/components/EditorialArchive';

export const metadata: Metadata = { title: 'Long Reads', description: 'In-depth reporting, context and analysis across our regional desks.', alternates: { canonical: '/long-reads' } };
export default async function Page() {
 const entries=publishedStories(await getStories()).filter(s=>s.contentType==='Long Read').map(s=>({title:s.title,brief:s.brief,category:s.category,date:s.createdAt,href:'/signals/'+s.id}));
 
 return <EditorialArchive title="Long Reads" description="In-depth reporting, context and analysis across our regional desks." entries={entries}/>;
}
