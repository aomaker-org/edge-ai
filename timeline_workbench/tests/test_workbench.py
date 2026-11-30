"""Comprehensive unit tests for Timeline Intelligence Workbench (Pure Standard Library unittest)."""

import json
import unittest
from datetime import date

from timeline_workbench.core.models import EventMarker, Relationship, Timeline, TimelineItem, parse_date
from timeline_workbench.extractors.regex_extractor import RegexRuleExtractor
from timeline_workbench.overlays.prime_age import FamilyAgeOverlay, PrimeAgeOverlay, is_prime
from timeline_workbench.renderers.svg_renderer import HTMLRenderer, SVGRenderer


class TestTimelineWorkbench(unittest.TestCase):

    def test_parse_date(self):
        self.assertEqual(parse_date("2025-06-05"), date(2025, 6, 5))
        self.assertEqual(parse_date("2025-06"), date(2025, 6, 1))
        self.assertEqual(parse_date("2025"), date(2025, 1, 1))
        self.assertIsNone(parse_date("Present"))
        self.assertIsNone(parse_date("now"))
        self.assertIsNone(parse_date(None))

    def test_timeline_item_lifespan_and_age(self):
        item = TimelineItem(
            id="fred",
            name="Fred",
            category="person",
            start_date=date(1964, 6, 5),
            end_date=None
        )
        self.assertTrue(item.is_ongoing)
        # On 2025-06-05, Fred is exactly 61 years old
        self.assertEqual(item.age_at(date(2025, 6, 5)), 61)
        # Day before 61st birthday, Fred is 60
        self.assertEqual(item.age_at(date(2025, 6, 4)), 60)

    def test_regex_extraction(self):
        sample_text = """
        Dad      1933-06-06 -> Present
        Fred     1964-06-05 -> Present
        Wife     1972-04-04 -> Present
        Son      2014-03-16 -> Present
        Apollo Project (1961 - 1972): Lunar program
        """
        extractor = RegexRuleExtractor()
        timeline = extractor.extract(sample_text, title="Test Timeline")
        
        self.assertEqual(len(timeline.items), 5)
        names = [it.name for it in timeline.items]
        self.assertIn("Dad", names)
        self.assertIn("Fred", names)
        self.assertIn("Wife", names)
        self.assertIn("Son", names)
        self.assertIn("Apollo Project", names)
        
        apollo = [it for it in timeline.items if it.name == "Apollo Project"][0]
        self.assertEqual(apollo.category, "project")
        self.assertEqual(apollo.start_date, date(1961, 1, 1))
        self.assertEqual(apollo.end_date, date(1972, 1, 1))

    def test_prime_numbers(self):
        primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61]
        for p in primes:
            self.assertTrue(is_prime(p))
        non_primes = [0, 1, 4, 6, 8, 9, 10, 12, 15, 21, 25, 27, 49, 60]
        for np in non_primes:
            self.assertFalse(is_prime(np))

    def test_prime_age_overlay(self):
        timeline = Timeline(title="Prime Age Test")
        timeline.add_item(TimelineItem("fred", "Fred", "person", date(1964, 6, 5)))
        timeline.add_item(TimelineItem("wife", "Wife", "person", date(1972, 4, 4)))
        timeline.add_item(TimelineItem("son", "Son", "person", date(2014, 3, 16)))
        timeline.add_item(TimelineItem("dad", "Dad", "person", date(1933, 6, 6)))

        overlay = PrimeAgeOverlay()
        # At 2025-06-05:
        # Fred: 2025 - 1964 = 61 (PRIME)
        # Wife: 2025 - 1972 = 53 (PRIME)
        # Son:  2025 - 2014 = 11 (PRIME)
        # Dad:  2025 - 1933 = 92 (NOT PRIME)
        res = overlay.analyze(timeline, target_date=date(2025, 6, 5))
        
        self.assertEqual(res.data["prime_count"], 3)
        prime_names = {p["name"]: p["age"] for p in res.data["primes"]}
        self.assertEqual(prime_names["Fred"], 61)
        self.assertEqual(prime_names["Wife"], 53)
        self.assertEqual(prime_names["Son"], 11)

    def test_family_age_overlay(self):
        timeline = Timeline(title="Family Overlap Test")
        timeline.add_item(TimelineItem("fred", "Fred", "person", date(1964, 6, 5)))
        timeline.add_item(TimelineItem("son", "Son", "person", date(2014, 3, 16)))
        
        overlay = FamilyAgeOverlay()
        res = overlay.analyze(timeline, as_of=date(2025, 6, 5))
        self.assertEqual(res.data["ages"]["Fred"], 61)
        self.assertEqual(res.data["ages"]["Son"], 11)
        self.assertEqual(len(res.data["pairwise"]), 1)
        self.assertGreater(res.data["pairwise"][0]["shared_overlap_days"], 4000)

    def test_svg_and_html_renderers(self):
        timeline = Timeline(title="Renderer Test", description="Testing SVG generation")
        timeline.add_item(TimelineItem("dad", "Dad", "person", date(1933, 6, 6), None))
        timeline.add_item(TimelineItem("fred", "Fred", "person", date(1964, 6, 5), None))
        
        svg_renderer = SVGRenderer(width=1000)
        svg_out = svg_renderer.render(timeline)
        self.assertIn("<svg", svg_out)
        self.assertIn("</svg>", svg_out)
        self.assertIn("Dad", svg_out)
        self.assertIn("Fred", svg_out)

        html_renderer = HTMLRenderer(svg_renderer)
        html_out = html_renderer.render(timeline)
        self.assertIn("<!DOCTYPE html>", html_out)
        self.assertIn("<table", html_out)
        self.assertIn("Renderer Test", html_out)

    def test_json_roundtrip(self):
        timeline = Timeline(title="Roundtrip Test")
        item = TimelineItem("item1", "Project X", "project", date(2020, 1, 1), date(2024, 1, 1), notes="Classified")
        item.events.append(EventMarker("ev1", "Kickoff", date(2020, 2, 1)))
        timeline.add_item(item)
        timeline.add_relationship(Relationship("item1", "item1", "self-referential"))

        json_str = timeline.to_json()
        loaded = Timeline.from_json(json_str)

        self.assertEqual(loaded.title, "Roundtrip Test")
        self.assertEqual(len(loaded.items), 1)
        self.assertEqual(loaded.items[0].name, "Project X")
        self.assertEqual(len(loaded.items[0].events), 1)
        self.assertEqual(loaded.items[0].events[0].name, "Kickoff")
        self.assertEqual(len(loaded.relationships), 1)


if __name__ == "__main__":
    unittest.main()

