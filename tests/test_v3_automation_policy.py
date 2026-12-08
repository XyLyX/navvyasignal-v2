import unittest
from datetime import datetime, timedelta, timezone

from v3_core.automation_policy import eligible_for_automation
from v3_core.draft_contract import Evidence


class RoutineApprovalTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 4, 18, tzinfo=timezone.utc)
        self.url = "https://ec.europa.eu/eurostat/web/products-euro-indicators/w/4-04122026-ap"
        self.draft = {"headline": "Eurostat reports retail trade figures",
                      "claims": [{"text": "Eurostat reported a 0.4% change."},
                                 {"text": "The figures refer to the euro area."}]}
        self.verdict = {"headlineVerdict": "supported",
                        "publicationRisk": "routine_official_statistics"}

    def eligible(self, age=0, url=None):
        url = url or self.url
        return eligible_for_automation(self.draft, [Evidence(url, "evidence")],
            [(url, self.now - timedelta(days=age))], self.verdict, "Retail trade", now=self.now)

    def test_routine_primary_statistics(self):
        self.assertTrue(self.eligible())

    def test_unapproved_route_and_old_source(self):
        self.assertFalse(self.eligible(url="https://ec.europa.eu/unrelated"))
        self.assertFalse(self.eligible(age=5))

    def test_sensitive_claim_disables_automation(self):
        self.draft["claims"][0]["text"] = "The report describes military spending."
        self.assertFalse(self.eligible())

    def test_uncertain_headline_disables_automation(self):
        self.verdict["headlineVerdict"] = "uncertain"
        self.assertFalse(self.eligible())

    def test_synthesis_requires_editorial_approval(self):
        self.draft["format"] = "insight"
        self.assertFalse(self.eligible())

    def test_us_statistical_release_routes(self):
        self.assertTrue(self.eligible(url="https://www.bea.gov/news/2026/us-international-trade-goods-and-services-october-2026"))
        self.assertTrue(self.eligible(url="https://www.bls.gov/news.release/cpi.nr0.htm"))
        self.assertFalse(self.eligible(url="https://www.bea.gov/news/2026/agency-announcement"))
        self.assertFalse(self.eligible(age=5, url="https://www.bls.gov/news.release/cpi.nr0.htm"))
