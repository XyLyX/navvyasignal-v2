import Link from 'next/link';
export type ArchiveEntry = { title:string; brief:string; category:string; date:string; href:string };
export default function EditorialArchive({title,description,entries}:{title:string;description:string;entries:ArchiveEntry[]}) {
 const ordered=[...entries].sort((a,b)=>Date.parse(b.date)-Date.parse(a.date)||a.href.localeCompare(b.href));
 return <main className="container inner editorial-archive">
  <header className="archive-heading"><p className="eyebrow">NAVVYASIGNAL · EDITORIAL</p><h1>{title}</h1><p>{description}</p></header>
  {ordered.length ? <section aria-label={`Published ${title}`} className="archive-list">{ordered.map((entry,index)=><article className={index===0?'archive-entry archive-lead':'archive-entry'} key={entry.href}>
   <div className="archive-meta"><span>{index===0?'LATEST · ':''}{entry.category}</span><time dateTime={entry.date}>{new Intl.DateTimeFormat('en-GB',{day:'numeric',month:'short',year:'numeric',timeZone:'Asia/Dubai'}).format(new Date(entry.date))}</time></div>
   <h2><Link href={entry.href}>{entry.title}</Link></h2><p className="archive-deck">{entry.brief}</p><Link className="archive-read" href={entry.href}>Read full article →</Link>
  </article>)}</section>:<p className="empty">No approved articles are available yet.</p>}
 </main>;
}
