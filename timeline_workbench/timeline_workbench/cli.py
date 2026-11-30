"""
Timeline Intelligence Workbench
Terminal Review Workflow & Interactive CLI.
Human-in-the-loop review: Inspect, Edit, Re-extract, Render, Export.
"""

from __future__ import annotations

import argparse
import os
import sys
from datetime import date
from pathlib import Path
from typing import List, Optional

from timeline_workbench.core.models import EventMarker, Relationship, Timeline, TimelineItem, parse_date
from timeline_workbench.extractors.regex_extractor import LocalLLMExtractor, RegexRuleExtractor
from timeline_workbench.overlays.prime_age import FamilyAgeOverlay, PrimeAgeOverlay
from timeline_workbench.renderers.svg_renderer import HTMLRenderer, SVGRenderer


def print_banner() -> None:
    print("=" * 72)
    print("        TIMELINE INTELLIGENCE WORKBENCH (Local-First Engine)")
    print("=" * 72)


def display_items_table(timeline: Timeline) -> None:
    print(f"\nTimeline: {timeline.title} ({len(timeline.items)} items)")
    print("-" * 72)
    print(f"{'#':<3} {'Name':<18} {'Category':<12} {'Lifespan / Duration':<25} {'Notes'}")
    print("-" * 72)
    for idx, it in enumerate(timeline.items, 1):
        end_str = it.end_date.isoformat() if it.end_date else "Present"
        span = f"{it.start_date.isoformat()} → {end_str}"
        notes = (it.notes[:20] + "...") if len(it.notes) > 20 else it.notes
        print(f"{idx:<3} {it.name:<18} {it.category:<12} {span:<25} {notes}")
    print("-" * 72)


def manual_add_item(timeline: Timeline) -> None:
    print("\n--- Manual Timeline Item Entry ---")
    name = input("Entity Name: ").strip()
    if not name:
        print("Canceled (Name cannot be empty).")
        return
    cat = input("Category [person/project/company/technology/event] (default: person): ").strip() or "person"
    start_str = input("Start Date (YYYY, YYYY-MM, or YYYY-MM-DD): ").strip()
    try:
        start_d = parse_date(start_str)
        if not start_d:
            print("Invalid start date.")
            return
    except Exception as e:
        print(f"Error parsing date: {e}")
        return

    end_str = input("End Date (YYYY-MM-DD or leave empty for Present/Ongoing): ").strip()
    end_d = parse_date(end_str) if end_str else None
    notes = input("Notes/Description: ").strip()

    item_id = f"item_{len(timeline.items)+1}_{name.lower().replace(' ', '_')}"
    item = TimelineItem(
        id=item_id,
        name=name,
        category=cat,
        start_date=start_d,
        end_date=end_d,
        notes=notes
    )
    timeline.add_item(item)
    print(f"Successfully added '{name}' to timeline.")


def edit_item(timeline: Timeline) -> None:
    display_items_table(timeline)
    choice = input("Enter item # to edit (or 'c' to cancel): ").strip()
    if choice.lower() == 'c' or not choice.isdigit():
        return
    idx = int(choice) - 1
    if 0 <= idx < len(timeline.items):
        item = timeline.items[idx]
        print(f"\nEditing '{item.name}' (leave blank to keep current):")
        new_name = input(f"Name [{item.name}]: ").strip()
        if new_name:
            item.name = new_name
        new_cat = input(f"Category [{item.category}]: ").strip()
        if new_cat:
            item.category = new_cat
        new_start = input(f"Start [{item.start_date.isoformat()}]: ").strip()
        if new_start:
            parsed = parse_date(new_start)
            if parsed:
                item.start_date = parsed
        new_end = input(f"End [{item.end_date.isoformat() if item.end_date else 'Present'}]: ").strip()
        if new_end:
            item.end_date = parse_date(new_end)
        new_notes = input(f"Notes [{item.notes}]: ").strip()
        if new_notes:
            item.notes = new_notes
        print(f"Updated item #{choice}.")
    else:
        print("Invalid item index.")


def export_all(timeline: Timeline, output_prefix: str = "timeline") -> None:
    out_dir = Path("./output")
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. JSON
    json_path = out_dir / f"{output_prefix}.json"
    json_path.write_text(timeline.to_json(), encoding="utf-8")
    print(f"  [Export] JSON -> {json_path}")

    # 2. Overlays
    prime_overlay = PrimeAgeOverlay()
    prime_res = prime_overlay.analyze(timeline)
    
    family_overlay = FamilyAgeOverlay()
    family_res = family_overlay.analyze(timeline)

    # 3. SVG
    svg_renderer = SVGRenderer()
    svg_content = svg_renderer.render(timeline)
    svg_path = out_dir / f"{output_prefix}.svg"
    svg_path.write_text(svg_content, encoding="utf-8")
    print(f"  [Export] SVG  -> {svg_path}")

    # 4. HTML
    html_renderer = HTMLRenderer(svg_renderer)
    html_content = html_renderer.render(timeline, overlays_data={"prime_age": prime_res.data, "family": family_res.data})
    html_path = out_dir / f"{output_prefix}.html"
    html_path.write_text(html_content, encoding="utf-8")
    print(f"  [Export] HTML -> {html_path}")


def terminal_review_loop(timeline: Timeline, original_text: str = "") -> None:
    """Core review loop giving the human user total inspection and control."""
    while True:
        display_items_table(timeline)
        print("\nControls:")
        print("  [Y] Accept and Export (SVG, HTML, JSON)")
        print("  [A] Add manual item")
        print("  [E] Edit existing item")
        print("  [D] Delete item")
        print("  [P] Prime-Age & Overlap Intelligence Analysis")
        print("  [R] Re-extract from text")
        print("  [Q] Quit without saving")
        
        choice = input("\nSelect action (Y/A/E/D/P/R/Q) [Y]: ").strip().upper()
        if choice in ("", "Y"):
            print("\nGenerating visualization exports...")
            export_all(timeline)
            print("\n>>> Done! Timeline visual artifacts ready in ./output/ <<<")
            break
        elif choice == "A":
            manual_add_item(timeline)
        elif choice == "E":
            edit_item(timeline)
        elif choice == "D":
            idx_str = input("Enter item # to delete: ").strip()
            if idx_str.isdigit() and 1 <= int(idx_str) <= len(timeline.items):
                removed = timeline.items.pop(int(idx_str) - 1)
                print(f"Deleted '{removed.name}'.")
        elif choice == "P":
            print("\n--- Running Intelligence Overlays ---")
            prime_ov = PrimeAgeOverlay()
            res = prime_ov.analyze(timeline)
            for ann in res.annotations:
                print(ann)
            input("\nPress Enter to return to review menu...")
        elif choice == "R":
            if not original_text:
                print("No original text provided to re-extract.")
                continue
            extractor = RegexRuleExtractor()
            timeline = extractor.extract(original_text, timeline.title)
            print("Re-extracted timeline items using deterministic rules.")
        elif choice == "Q":
            print("Exiting.")
            break


def main() -> None:
    parser = argparse.ArgumentParser(description="Timeline Intelligence Workbench")
    parser.add_argument("--file", "-f", help="Path to input text or JSON file")
    parser.add_argument("--text", "-t", help="Raw input string to extract from")
    parser.add_argument("--llm", action="store_true", help="Use local LLM (Ollama) instead of rule extractor")
    parser.add_argument("--demo", action="store_true", help="Load built-in family history demonstration dataset")
    parser.add_argument("--non-interactive", action="store_true", help="Export directly without terminal review prompt")
    parser.add_argument("--output", "-o", default="timeline", help="Base filename for exported artifacts")
    
    args = parser.parse_args()
    print_banner()

    timeline: Optional[Timeline] = None
    raw_text = ""

    if args.demo:
        print("Loading Demonstration Family Dataset...")
        raw_text = """
        Dad      1933-06-06 -> Present
        Fred     1964-06-05 -> Present
        Wife     1972-04-04 -> Present
        Son      2014-03-16 -> Present
        """
        extractor = RegexRuleExtractor()
        timeline = extractor.extract(raw_text, title="Family Chronology & Generations")
        # Add sample relationships
        timeline.add_relationship(Relationship("item_1_dad", "item_2_fred", "parent-of"))
        timeline.add_relationship(Relationship("item_2_fred", "item_4_son", "parent-of"))
        timeline.add_relationship(Relationship("item_3_wife", "item_4_son", "parent-of"))
        # Add events
        fred = timeline.get_item("item_2_fred")
        if fred:
            fred.events.append(EventMarker("ev1", "Born", date(1964, 6, 5)))
            fred.events.append(EventMarker("ev2", "Son Born", date(2014, 3, 16)))
            fred.events.append(EventMarker("ev3", "Prime Alignment", date(2025, 6, 5)))

    elif args.file:
        file_path = Path(args.file)
        if not file_path.exists():
            print(f"Error: File '{args.file}' not found.")
            sys.exit(1)
        if file_path.suffix.lower() == ".json":
            timeline = Timeline.from_json(file_path.read_text(encoding="utf-8"))
        else:
            raw_text = file_path.read_text(encoding="utf-8")
            extractor = LocalLLMExtractor() if args.llm else RegexRuleExtractor()
            timeline = extractor.extract(raw_text, title=file_path.stem.title())
    elif args.text:
        raw_text = args.text
        extractor = LocalLLMExtractor() if args.llm else RegexRuleExtractor()
        timeline = extractor.extract(raw_text, title="Extracted Timeline")
    else:
        print("\nEnter or paste text below (type EOF on a new line or press Ctrl+Z / Ctrl+D to finish):")
        lines = []
        try:
            while True:
                line = input()
                if line.strip() == "EOF":
                    break
                lines.append(line)
        except EOFError:
            pass
        raw_text = "\n".join(lines)
        if not raw_text.strip():
            print("No text received. Initializing empty timeline.")
            timeline = Timeline(title="New Timeline")
        else:
            extractor = LocalLLMExtractor() if args.llm else RegexRuleExtractor()
            timeline = extractor.extract(raw_text, title="Extracted Timeline")

    if args.non_interactive:
        export_all(timeline, output_prefix=args.output)
    else:
        terminal_review_loop(timeline, original_text=raw_text)


if __name__ == "__main__":
    main()
