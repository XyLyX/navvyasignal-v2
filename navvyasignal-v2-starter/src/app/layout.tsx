import type { Metadata } from 'next';
import Link from 'next/link';
import './globals.css';
import './midnight-signal.css';
const isProduction = process.env.NEXT_PUBLIC_V2_PRODUCTION === 'true';
const channelCandidate = 'https://whatsapp.com/channel/0029VbDPeHH47Xe2oj9oSL3C';
const whatsappChannel = channelCandidate && /^https:\/\/whatsapp\.com\/channel\/[a-zA-Z0-9]+\/?$/.test(channelCandidate) ? channelCandidate : null;
export const metadata: Metadata = {
 metadataBase: new URL(isProduction ? 'https://navvyasignal.com' : 'https://navvyasignal-v2-preview.netlify.app'),
 title: { default: 'NavvyaSignal — Global Intelligence', template: '%s | NavvyaSignal' },
 description: 'Independent global intelligence, analysis and cross-desk reporting.',
 robots: { index: isProduction, follow: isProduction },
 icons: { icon: [{ url: '/navvyasignal-mark-20260929.png', type: 'image/png', sizes: '1254x1254' }], apple: '/navvyasignal-mark-20260929.png' },
 openGraph: {
  type: 'website', siteName: 'NavvyaSignal', title: 'NavvyaSignal — Global Intelligence',
  description: 'Independent global intelligence, analysis and cross-desk reporting.',
  images: [{ url: '/navvyasignal-social-card-20260929.png', width: 1733, height: 908, alt: 'NavvyaSignal logo' }],
 },
 twitter: { card: 'summary_large_image', images: ['/navvyasignal-social-card-20260929.png'] },
};
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
 return <html lang="en"><body><header className="mast"><div className="container"><Link href="/" className="brand"><span className="brand-copy">NAVVYA<span>SIGNAL</span><small>INDEPENDENT GLOBAL INTELLIGENCE</small></span></Link><nav><Link href="/">Home</Link><Link href="/signals">Signals</Link><Link href="/insights">Insights</Link><Link href="/long-reads">Long Reads</Link><Link href="/watchlist">Watchlist</Link><Link href="/network">Network</Link><a href="/#desks">Desks</a><Link href="/about">About</Link>{isProduction && <Link href="/strategic-outlook">Strategic Outlook</Link>}</nav></div></header>{children}<footer className="footer"><div className="container footer-inner"><div><strong>NAVVYASIGNAL</strong><p>Independent global intelligence</p>{!isProduction && <small>V2 preview · Production remains on Framer.</small>}</div><nav aria-label="Information and policies"><Link href="/about">About Us</Link><Link href="/methodology">Methodology</Link><Link href="/editorial-ai-policy">Editorial &amp; AI Policy</Link><Link href="/contact">Contact Us</Link><Link href="/network">The Navvya Network</Link><Link href="/old-archives-v1">Old Archives — Version 1</Link><a href="/unverified-signals">Unverified Signals</a><a href="mailto:hello@navvyasignal.com?subject=Daily%20Brief%20subscription%20request">Subscribe to Daily Brief</a>{whatsappChannel && <a href={whatsappChannel} target="_blank" rel="noopener noreferrer">Join our WhatsApp Channel ↗</a>}<a href="mailto:hello@navvyasignal.com">hello@navvyasignal.com</a><div className="footer-social" aria-label="Official NavvyaSignal social media"><a href="https://www.linkedin.com/in/navvya-signal-72319a409" target="_blank" rel="noopener noreferrer">LinkedIn ↗</a><a href="https://x.com/NavvyaSignal" target="_blank" rel="noopener noreferrer">X ↗</a><a href="https://www.facebook.com/share/195cxkkjkS/" target="_blank" rel="noopener noreferrer">Facebook ↗</a><a href="https://www.instagram.com/beingnavvyn/" target="_blank" rel="noopener noreferrer">Instagram ↗</a><a href="https://www.threads.com/@beingnavvyn" target="_blank" rel="noopener noreferrer">Threads ↗</a></div><div className="footer-social" aria-label="Share NavvyaSignal"><a href="https://www.linkedin.com/sharing/share-offsite/?url=https%3A%2F%2Fnavvyasignal.com" target="_blank" rel="noopener noreferrer">Share on LinkedIn ↗</a><a href="https://twitter.com/intent/tweet?url=https%3A%2F%2Fnavvyasignal.com" target="_blank" rel="noopener noreferrer">Share on X ↗</a><a href="https://api.whatsapp.com/send?text=https%3A%2F%2Fnavvyasignal.com" target="_blank" rel="noopener noreferrer">Share on WhatsApp ↗</a></div></nav></div></footer></body></html>;
}
