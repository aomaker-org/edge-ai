"""
Timeline Intelligence Workbench
Extraction Providers:
- BaseExtractor (interface)
- RegexRuleExtractor (Local deterministic extraction without LLM)
- LocalLLMExtractor (Ollama / llama.cpp / OpenAI-compatible endpoint)
"""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from abc import ABC, abstractmethod
from datetime import date
from typing import Any, Dict, List, Optional

from timeline_workbench.core.models import EventMarker, Relationship, Timeline, TimelineItem, parse_date


class BaseExtractor(ABC):
    """Abstract interface for all text-to-timeline extractors."""

    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def extract(self, text: str, title: str = "Extracted Timeline") -> Timeline:
        """Extract structured Timeline from raw text."""
        pass


class RegexRuleExtractor(BaseExtractor):
    """
    Deterministic rule-based extractor.
    Extracts entities, lifespans, date ranges, and common patterns WITHOUT needing an LLM.
    Ensures the application is 100% functional out-of-the-box offline.
    """

    @property
    def name(self) -> str:
        return "Deterministic Pattern Extractor"

    def extract(self, text: str, title: str = "Extracted Timeline") -> Timeline:
        timeline = Timeline(title=title, description="Extracted via deterministic pattern matcher.")
        lines = [line.strip() for line in text.strip().splitlines() if line.strip()]

        # Pattern 1: Tabular or arrow lifespans
        # e.g.: "Dad      1933-06-06 -> Present"
        # e.g.: "Fred: 1964 to 2020"
        # e.g.: "Apollo Program (1961 - 1972)"
        range_regex = re.compile(
            r"^(?P<name>[A-Za-z0-9\s\.\,\'\-]+?)[\:\t\s\(]+"
            r"(?P<start>\d{4}(?:-\d{2}(?:-\d{2})?)?)"
            r"(?:\s*(?:–|-|→|->|to)\s*(?P<end>\d{4}(?:-\d{2}(?:-\d{2})?)?|present|now|ongoing))?"
            r"[\)]?(?:\s*[\:\-]\s*(?P<notes>.*))?$",
            re.IGNORECASE
        )

        # Pattern 2: Natural text sentences
        # e.g.: "Fred was born on 1964-06-05 and lives in Portland."
        # e.g.: "Linux was created in 1991."
        born_regex = re.compile(
            r"\b(?P<name>[A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)?)\s+(?:was\s+born\s+(?:on|in)\s+)"
            r"(?P<start>\d{4}(?:-\d{2}(?:-\d{2})?)?)"
            r"(?:.*?(?:died|passed\s+away)\s+(?:on|in)\s+(?P<end>\d{4}(?:-\d{2}(?:-\d{2})?)?))?",
            re.IGNORECASE
        )

        item_count = 0
        found_ids = set()

        for line in lines:
            m = range_regex.match(line)
            if m:
                name = m.group("name").strip(" -:()")
                start_str = m.group("start")
                end_str = m.group("end")
                notes = (m.group("notes") or "").strip()
                
                # Check category heuristic
                cat = "person"
                if any(w in name.lower() for w in ["project", "mission", "program"]):
                    cat = "project"
                elif any(w in name.lower() for w in ["inc", "corp", "company", "ltd"]):
                    cat = "company"
                elif any(w in name.lower() for w in ["war", "battle", "revolution"]):
                    cat = "event"

                try:
                    start_d = parse_date(start_str)
                    if start_d:
                        item_count += 1
                        item_id = f"item_{item_count}_{re.sub(r'[^a-zA-Z0-9]', '', name).lower()}"
                        if item_id not in found_ids:
                            found_ids.add(item_id)
                            timeline.add_item(TimelineItem(
                                id=item_id,
                                name=name,
                                category=cat,
                                start_date=start_d,
                                end_date=parse_date(end_str),
                                notes=notes
                            ))
                            continue
                except Exception:
                    pass

            # Sentence fallback
            m2 = born_regex.search(line)
            if m2:
                name = m2.group("name").strip()
                start_str = m2.group("start")
                end_str = m2.group("end")
                try:
                    start_d = parse_date(start_str)
                    if start_d:
                        item_count += 1
                        item_id = f"item_{item_count}_{re.sub(r'[^a-zA-Z0-9]', '', name).lower()}"
                        if item_id not in found_ids:
                            found_ids.add(item_id)
                            timeline.add_item(TimelineItem(
                                id=item_id,
                                name=name,
                                category="person",
                                start_date=start_d,
                                end_date=parse_date(end_str),
                                notes=line
                            ))
                except Exception:
                    pass

        return timeline


class LocalLLMExtractor(BaseExtractor):
    """
    LLM Plugin: sends unstructured text to a local Ollama or OpenAI-compatible endpoint.
    Extracts rich entities, lifespans, events, and relationships into valid JSON.
    """

    def __init__(
        self,
        endpoint_url: str = "http://127.0.0.1:11434/v1/chat/completions",
        model: str = "llama3:latest",
        api_key: str = "local"
    ):
        self.endpoint_url = endpoint_url
        self.model = model
        self.api_key = api_key

    @property
    def name(self) -> str:
        return f"Local LLM Extractor ({self.model})"

    def extract(self, text: str, title: str = "LLM Extracted Timeline") -> Timeline:
        system_prompt = (
            "You are a Timeline Intelligence Information Extraction Engine. "
            "Extract structured timeline entities, events, and relationships from the provided text. "
            "Respond ONLY with a valid JSON object matching this schema:\n"
            "{\n"
            '  "title": "Timeline Title",\n'
            '  "description": "Short description",\n'
            '  "items": [\n'
            '    {\n'
            '      "id": "unique_id",\n'
            '      "name": "Entity Name",\n'
            '      "category": "person|project|company|technology|event|custom",\n'
            '      "start_date": "YYYY-MM-DD or YYYY",\n'
            '      "end_date": "YYYY-MM-DD, YYYY, or null if ongoing",\n'
            '      "notes": "brief context",\n'
            '      "events": [\n'
            '        {"id": "ev1", "name": "Event Name", "date": "YYYY-MM-DD", "description": ""}\n'
            '      ]\n'
            '    }\n'
            '  ],\n'
            '  "relationships": [\n'
            '    {"source_id": "id1", "target_id": "id2", "relation_type": "parent-of|married-to|worked-on"}\n'
            '  ]\n'
            "}"
        )

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Extract timeline entities from this text:\n\n{text}"}
            ],
            "temperature": 0.1,
            "response_format": {"type": "json_object"}
        }

        req = urllib.request.Request(
            self.endpoint_url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}"
            }
        )

        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                resp_data = json.loads(resp.read().decode("utf-8"))
                content = resp_data["choices"][0]["message"]["content"]
                parsed_json = json.loads(content)
                return Timeline.from_dict(parsed_json)
        except Exception as e:
            # Graceful fallback: return deterministic extraction with a note
            fallback = RegexRuleExtractor().extract(text, title=f"{title} (Rule Fallback)")
            fallback.description += f" [LLM unavailable: {e}]"
            return fallback
