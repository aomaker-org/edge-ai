"""
Timeline Intelligence Workbench
Overlay Framework & Analytics:
- Base Overlay interface
- Family / Age Analytics Overlay
- Prime-Age Discovery & Alignment Overlay
"""

from __future__ import annotations

import math
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any, Dict, List, Optional, Tuple

from timeline_workbench.core.models import Timeline, TimelineItem


def is_prime(n: int) -> bool:
    """Return True if integer n is a prime number."""
    if n <= 1:
        return False
    if n <= 3:
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True


@dataclass
class OverlayResult:
    """Standardized metrics container returned by an Overlay plugin."""
    overlay_name: str
    summary: str
    data: Dict[str, Any]
    annotations: List[str]


class BaseOverlay(ABC):
    """Abstract base class for all Timeline Intelligence Overlays."""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Name of the overlay plugin."""
        pass

    @abstractmethod
    def analyze(self, timeline: Timeline, **kwargs) -> OverlayResult:
        """Run analytical computations against the timeline."""
        pass


class FamilyAgeOverlay(BaseOverlay):
    """
    Computes ages, age differences, and mutual shared lifetime overlaps
    across all person entities on the timeline.
    """

    @property
    def name(self) -> str:
        return "Family & Age Dynamics"

    def analyze(self, timeline: Timeline, as_of: Optional[date] = None) -> OverlayResult:
        target_date = as_of or date.today()
        people = [item for item in timeline.items if item.category.lower() == "person"]

        ages: Dict[str, Optional[int]] = {}
        for p in people:
            ages[p.name] = p.age_at(target_date)

        # Pairwise age difference & overlap
        pairwise_diffs: List[Dict[str, Any]] = []
        for i in range(len(people)):
            for j in range(i + 1, len(people)):
                p1, p2 = people[i], people[j]
                diff_days = abs((p1.start_date - p2.start_date).days)
                diff_years = diff_days / 365.2425
                
                # Shared overlap interval
                overlap_start = max(p1.start_date, p2.start_date)
                overlap_end = min(p1.effective_end(), p2.effective_end())
                overlap_days = max(0, (overlap_end - overlap_start).days)

                pairwise_diffs.append({
                    "pair": (p1.name, p2.name),
                    "age_difference_years": round(diff_years, 1),
                    "shared_overlap_days": overlap_days,
                    "shared_overlap_years": round(overlap_days / 365.2425, 1)
                })

        annotations = [
            f"Analyzed {len(people)} individuals as of {target_date.isoformat()}."
        ]
        for name, age in ages.items():
            if age is not None:
                annotations.append(f"{name}: {age} years old")

        return OverlayResult(
            overlay_name=self.name,
            summary=f"Family lifetime and overlap analysis across {len(people)} people.",
            data={
                "target_date": target_date.isoformat(),
                "ages": ages,
                "pairwise": pairwise_diffs
            },
            annotations=annotations
        )


class PrimeAgeOverlay(BaseOverlay):
    """
    Identifies individuals at prime ages, finds simultaneous prime age alignments,
    and searches for peak prime occupancy across historical or future dates.
    """

    @property
    def name(self) -> str:
        return "Prime-Age Intelligence"

    def analyze(self, timeline: Timeline, target_date: Optional[date] = None, scan_years: int = 50) -> OverlayResult:
        as_of = target_date or date.today()
        people = [item for item in timeline.items if item.category.lower() == "person"]

        # 1. Immediate snapshot at target_date
        current_primes = []
        for p in people:
            age = p.age_at(as_of)
            if age is not None and is_prime(age):
                current_primes.append({"id": p.id, "name": p.name, "age": age})

        # 2. Historical & Future Scan for Peak Prime Alignment
        # Find dates where the maximum number of people simultaneously share prime ages
        if not people:
            return OverlayResult(
                overlay_name=self.name,
                summary="No people entities found for prime-age analysis.",
                data={"prime_count": 0, "primes": []},
                annotations=["Add people entities with start_date to enable prime analysis."]
            )

        min_birth = min(p.start_date for p in people)
        max_end = max(p.effective_end() for p in people)

        # Sample at birthday milestones (since ages only change on birthdays)
        candidate_dates = set()
        for p in people:
            # Check every birthday between birth and end
            for yr in range(p.start_date.year, max_end.year + 2):
                try:
                    candidate_dates.add(date(yr, p.start_date.month, p.start_date.day))
                except ValueError:
                    # Leap day handling
                    candidate_dates.add(date(yr, 2, 28))

        peak_date: Optional[date] = None
        peak_count = 0
        peak_details: List[Dict[str, Any]] = []

        top_alignments: List[Dict[str, Any]] = []

        for cand in sorted(list(candidate_dates)):
            primes_at_cand = []
            for p in people:
                age = p.age_at(cand)
                if age is not None and is_prime(age):
                    primes_at_cand.append({"name": p.name, "age": age})
            
            count = len(primes_at_cand)
            if count > peak_count:
                peak_count = count
                peak_date = cand
                peak_details = primes_at_cand

            if count >= 2:
                top_alignments.append({
                    "date": cand.isoformat(),
                    "count": count,
                    "details": primes_at_cand
                })

        annotations = [
            f"Snapshot on {as_of.isoformat()}: {len(current_primes)} simultaneous prime ages.",
        ]
        for cp in current_primes:
            annotations.append(f"  * {cp['name']} = age {cp['age']} (PRIME)")

        if peak_date:
            annotations.append(
                f"Historical Peak Alignment: {peak_date.isoformat()} with {peak_count} simultaneous prime ages."
            )
            for pd in peak_details:
                annotations.append(f"  * {pd['name']} = age {pd['age']}")

        return OverlayResult(
            overlay_name=self.name,
            summary=f"Found {len(current_primes)} people with prime ages at {as_of.isoformat()}; peak is {peak_count}.",
            data={
                "target_date": as_of.isoformat(),
                "prime_count": len(current_primes),
                "primes": current_primes,
                "peak_alignment": {
                    "date": peak_date.isoformat() if peak_date else None,
                    "count": peak_count,
                    "details": peak_details
                },
                "all_high_alignments": top_alignments[:10]
            },
            annotations=annotations
        )
