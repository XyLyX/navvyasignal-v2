import type { Metadata } from 'next';
import Link from 'next/link';
import ShareLinks from '@/components/ShareLinks';
import { title, description, route, original } from './metadata';
import styles from './article.module.css';

export const metadata: Metadata = {
  title,
  description,
  alternates: { canonical: original },
  openGraph: { title, description, type: 'article', url: route, publishedTime: '2026-12-01' },
};

export default function UaeRealEstateInsight() {
  return <main className="container inner signal-article">
    <p className="eyebrow">NAVVYASIGNAL · INSIGHTS</p>
    <p className="kicker">UAE &amp; Middle East · Market analysis</p>
    <h1>{title}</h1>
    <p className="signal-date">By Navvin · <time dateTime="2026-12-01">1 December 2026</time></p>
    <p>Originally published in <a href={original}>OM4Biz Insights</a>.</p>
    <section className="signal-body" aria-label="Market analysis">
      <p>Nearly 40,000 homes were scheduled for Q4 2026 completion across Dubai, Abu Dhabi and the Northern Emirates. About 85% of that pipeline was in Dubai.</p>
      <p>That concentration is what caught my attention in Colliers’ Q3 report. In Dubai, apartments became cheaper to rent and buy over the quarter. In Abu Dhabi, residential rents held broadly steady following the June cap on increases, while some prime offices on Al Maryah Island saw rents rise. In Sharjah, a waterfront project sold all 2,683 homes even as new launches slowed across the Northern Emirates.</p>
      
      <h2>Dubai | Where new supply is already changing negotiations</h2>
      <p>Colliers recorded approximately <strong>15,250 residential completions in Q3</strong>. Apartment completions reached 11,600, up 26% from Q2, while villa completions reached 3,650, up 49%. It identified a further <strong>34,000 homes and 660,000 sq ft of office space</strong> scheduled for delivery by year-end.</p>
      <div className={styles.table}><table>
      <thead><tr><th scope="col">Dubai residential metric</th><th scope="col">Apartments</th><th scope="col">Villas</th></tr></thead>
      <tbody>
      <tr><th scope="row">Rents, quarter-on-quarter</th><td className="num">−4%</td><td className="num">−3%</td></tr>
      <tr><th scope="row">Average sale prices, quarter-on-quarter</th><td className="num">−4%</td><td className="num">−2%</td></tr>
      <tr><th scope="row">Q3 completions</th><td className="num">11,600</td><td className="num">3,650</td></tr>
      </tbody></table></div>
      <p>Ready-property sales activity picked up from Q2 lows even as overall sales conditions stayed subdued. Colliers found that rent declines were concentrated where substantial supply had recently arrived or was planned. If comparable units nearby are available now, tenants have a credible basis to ask for a lower effective rent or better payment terms. The same negotiation is harder in a building with few vacancies and limited substitutes.</p>
      <p>Off-plan office sales held up amid limited Grade A availability, even as some occupiers deferred expansion or sought more flexible leases. CBRE separately put Dubai office occupancy at about <strong>95%</strong> in Q3. Cautious expansion plans can coexist with tight availability in the buildings companies most want to occupy.</p>
      
      <h2>Abu Dhabi and Al Ain | Steady residential rents, tight prime offices</h2>
      <p>Abu Dhabi temporarily reduced the annual rental increase cap from <strong>5% to 0%</strong> in June. In Q3, Colliers recorded broadly flat apartment rents quarter-on-quarter and a <strong>2% rise year-on-year</strong>. Villa rents were steady on both measures. Landlords used incentives and flexible payment terms to retain tenants, particularly in larger homes.</p>
      <p>Average sale prices for completed homes were broadly flat over the quarter, with apartments still <strong>11% above</strong> Q3 2025 and villas <strong>3% above</strong>. Colliers recorded about <strong>6,000 residential transactions</strong> across the market and projected <strong>1,900 Q4 deliveries</strong>, following roughly 450 in Q3.</p>
      <p>On <strong>Al Maryah Island</strong>, where ADGM’s separate regulatory framework applies, Colliers reported Grade A office waiting lists and rent increases approaching <strong>5% in some cases</strong>. CBRE estimated about <strong>96% office occupancy</strong> across Abu Dhabi.</p>
      <p>In <strong>Al Ain</strong>, apartment rents averaged <strong>1% higher over the quarter and 3% higher over the year</strong>, largely because newly delivered homes entered at higher rents. Villa rents were flat, and office and retail rents were broadly steady on the quarter. The mix of properties can lift the average even while increases on covered leases are capped. The <strong>2,200 villas</strong> planned across two phases at Al Daher are scheduled for <strong>2028</strong>.</p>
      
      <h2>Northern Emirates | Sharjah leads deliveries while Ras Al Khaimah rents ease</h2>
      <p>Around <strong>2,500 homes</strong> were completed across the Northern Emirates in Q3. Sharjah accounted for about <strong>95%</strong> of them. Colliers identified another <strong>4,000 homes</strong> scheduled for Q4. New launches slowed to around 2,500 units from 4,600 in Q2. The announcement of Azizi Florence, a master plan for around 10,700 homes in Umm Fanain, added to Sharjah’s longer-term development pipeline.</p>
      <p>Alef announced in September that it had sold all <strong>2,683 homes at Linar</strong> in Al Mamzar. In October, Aldar agreed an <strong>AED 1.1 billion forward purchase</strong> of more than <strong>1,100 homes</strong> from Arada at Aljada, with delivery scheduled for <strong>Q4 2029</strong>. Linar shows how quickly buyers took up a specific waterfront project. Aljada shows an institutional investor committing to future rental stock in an established master community.</p>
      <p>In <strong>Ras Al Khaimah</strong>, apartment rents fell <strong>2% quarter-on-quarter</strong> as tenants gained more choice. Apartment sale prices remained <strong>2% above Q3 2025</strong>, even as sales activity slowed. For an owner underwriting rental income, the near-term leasing figures deserve as much attention as the annual change in sale prices.</p>
      
      <h2>The Q4 pipeline at a glance</h2>
      <div className={styles.table}><table>
      <thead><tr><th scope="col">Market</th><th scope="col">Scheduled residential completions</th><th scope="col">Share of listed pipeline</th></tr></thead>
      <tbody>
      <tr><th scope="row">Dubai</th><td className="num">~34,000</td><td className="num">85.2%</td></tr>
      <tr><th scope="row">Northern Emirates</th><td className="num">~4,000</td><td className="num">10.0%</td></tr>
      <tr><th scope="row">Abu Dhabi</th><td className="num">~1,900</td><td className="num">4.8%</td></tr>
      <tr><th scope="row">Combined</th><td className="num">~39,900</td><td className="num">100%</td></tr>
      </tbody></table></div>
      <p><em>Shares are calculated from Colliers’ rounded market estimates. Actual handovers depend on delivery schedules.</em></p>
      
      <h2>What I’m watching heading into 2027</h2>
      <ul>
      <li><strong>Tenants and landlords.</strong> Compare effective rents on similar units in the same building or community. For landlords, weigh a renewal concession against the cost of a vacant month. For tenants, compare any saving with the full cost of moving.</li>
      <li><strong>Residential investors.</strong> Underwrite against achievable rent after vacancy, service charges and maintenance. For off-plan purchases, stress-test cash flow if handover slips or several nearby buildings begin leasing at once.</li>
      <li><strong>Office occupiers.</strong> Check availability by building, grade and move-in date. A large delivery pipeline can coexist with a shortage of the specific space a business needs.</li>
      </ul>
      <div className="note"><p>The number I’ll watch in Q1 2027 is <strong>how much of the scheduled stock reaches the market, and how quickly it leases</strong>. That will show where competing homes are putting pressure on rents, where tenants can negotiate better terms, and where scarcity still gives owners pricing power.</p></div>
      
      <h2>Sources</h2>
      <ul className="signal-sources">
      <li><a href="https://www.zawya.com/en/press-release/research-studies/colliers-q3-2026-report-abu-dhabi-rents-stabilise-as-premium-projects-lead-uae-market-activity-2650840">Colliers Q3 2026 market report release</a></li>
      <li><a href="https://www.cbre.ae/insights/figures/uae-real-estate-market-review-q3-2026">CBRE UAE Real Estate Market Review, Q3 2026</a></li>
      <li><a href="https://adrec.gov.ae/en/news/press-release-26---rental-freeze-update">ADREC announcement on the temporary annual rental cap</a></li>
      <li><a href="https://www.alefgroup.ae/?p=17137">Alef Group’s Linar sell-out announcement</a></li>
      <li><a href="https://www.aldar.com/en/news-and-media/aldar-marks-first-entry-to-sharjah-with-aed-1-1-billion-acquistion-of-nine-residential-buildings-from-arada-in-aljada">Aldar’s Aljada forward-purchase announcement</a></li>
      </ul>
    </section>
    <ShareLinks title={title} url={`https://navvyasignal.com${route}`} />
    <p><Link href="/insights">← Back to Insights</Link></p>
  </main>;
}
