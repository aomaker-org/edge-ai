"""
Timeline Intelligence Workbench
SVG and HTML Renderers: history-book aesthetic, publication-ready vector rendering.
"""

from __future__ import annotations

import html
from datetime import date
from typing import Dict, List, Optional, Tuple

from timeline_workbench.core.models import EventMarker, Timeline, TimelineItem


# High quality History-Book color palette
CATEGORY_COLORS: Dict[str, str] = {
    "person": "#2B5C8F",        # Deep classic navy
    "project": "#2E7D32",       # Forest green
    "company": "#C25923",       # Warm terracotta
    "technology": "#6A1B9A",    # Rich imperial purple
    "event": "#D84315",         # Burnt sienna
    "organization": "#00838F",  # Deep teal
    "product": "#AD1457",       # Crimson maroon
    "place": "#5D4037",         # Vintage umber
    "relationship": "#455A64",   # Slate blue-gray
    "custom": "#37474F",        # Charcoal slate
}

DEFAULT_COLOR = "#4A5568"


class SVGRenderer:
    """
    Renders structured Timeline objects into standalone, responsive, high-resolution SVGs
    resembling classic history-book or academic timeline plates.
    """

    def __init__(
        self,
        width: int = 1200,
        row_height: int = 48,
        label_width: int = 220,
        margin_top: int = 100,
        margin_bottom: int = 80,
        margin_right: int = 80,
        background_color: str = "#FBF9F5",  # Warm antique parchment
        grid_color: str = "#E5DFD5",
        text_color: str = "#2C2621",
    ):
        self.width = width
        self.row_height = row_height
        self.label_width = label_width
        self.margin_top = margin_top
        self.margin_bottom = margin_bottom
        self.margin_right = margin_right
        self.background_color = background_color
        self.grid_color = grid_color
        self.text_color = text_color

    def _calculate_year_range(self, timeline: Timeline) -> Tuple[int, int]:
        if not timeline.items:
            now_year = date.today().year
            return now_year - 10, now_year + 5
        min_year = min(item.start_date.year for item in timeline.items)
        max_year = max(item.effective_end().year for item in timeline.items)
        # Pad margins to look comfortable
        span = max(1, max_year - min_year)
        pad = max(1, int(span * 0.05))
        return min_year - pad, max_year + pad + 1

    def _year_to_x(self, target_date: date, min_year: int, max_year: int, plot_width: int) -> float:
        fraction = (target_date.year - min_year) + (target_date.timetuple().tm_yday / 366.0)
        total_span = max(1.0, float(max_year - min_year))
        return self.label_width + (fraction / total_span) * plot_width

    def render(self, timeline: Timeline, overlays: Optional[List[dict]] = None) -> str:
        """Render the complete SVG markup."""
        min_year, max_year = self._calculate_year_range(timeline)
        plot_width = self.width - self.label_width - self.margin_right
        total_rows = len(timeline.items)
        height = self.margin_top + (total_rows * self.row_height) + self.margin_bottom

        svg_parts: List[str] = []
        svg_parts.append(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {height}" '
            f'width="100%" height="100%" style="font-family: \'Georgia\', \'Cambria\', serif; '
            f'background-color: {self.background_color}; border: 1px solid #D5CEBE; border-radius: 6px;">'
        )

        # Definitions: drop shadows, gradients, markers
        svg_parts.append("""
        <defs>
            <filter id="subtle-shadow" x="-5%" y="-10%" width="110%" height="130%">
                <feDropShadow dx="0" dy="2" stdDeviation="2" flood-color="#000000" flood-opacity="0.12" />
            </filter>
            <marker id="arrow" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                <path d="M 0 1 L 10 5 L 0 9 z" fill="#718096" />
            </marker>
            <linearGradient id="ongoing-fade" x1="0%" y1="0%" x2="100%" y2="0%">
                <stop offset="70%" stop-color="#2B5C8F" stop-opacity="1"/>
                <stop offset="100%" stop-color="#2B5C8F" stop-opacity="0.3"/>
            </linearGradient>
        </defs>
        """)

        # Title and Header Plate
        title_escaped = html.escape(timeline.title)
        desc_escaped = html.escape(timeline.description)
        svg_parts.append(
            f'<text x="{self.label_width}" y="42" font-size="24" font-weight="bold" fill="{self.text_color}" '
            f'letter-spacing="0.5">{title_escaped}</text>'
        )
        if desc_escaped:
            svg_parts.append(
                f'<text x="{self.label_width}" y="64" font-size="13" font-style="italic" fill="#6B6258">'
                f'{desc_escaped}</text>'
            )

        # Time Grid Columns (Decades / Centuries)
        span_years = max_year - min_year
        step = 10 if span_years <= 100 else (20 if span_years <= 200 else 50)
        start_grid_year = (min_year // step) * step

        svg_parts.append('<g class="grid-lines">')
        curr_year = start_grid_year
        while curr_year <= max_year:
            if curr_year >= min_year:
                gx = self._year_to_x(date(curr_year, 1, 1), min_year, max_year, plot_width)
                # Vertical grid line
                svg_parts.append(
                    f'<line x1="{gx:.1f}" y1="{self.margin_top - 20}" x2="{gx:.1f}" y2="{height - self.margin_bottom + 15}" '
                    f'stroke="{self.grid_color}" stroke-width="1.2" stroke-dasharray="3 3"/>'
                )
                # Year label on top header axis
                svg_parts.append(
                    f'<text x="{gx:.1f}" y="{self.margin_top - 26}" font-size="12" font-weight="600" fill="#7A6F64" '
                    f'text-anchor="middle">{curr_year}</text>'
                )
                # Year label on bottom footer axis
                svg_parts.append(
                    f'<text x="{gx:.1f}" y="{height - self.margin_bottom + 32}" font-size="12" font-weight="600" fill="#7A6F64" '
                    f'text-anchor="middle">{curr_year}</text>'
                )
            curr_year += step
        svg_parts.append('</g>')

        # Base Axis line
        axis_y = self.margin_top - 16
        svg_parts.append(
            f'<line x1="{self.label_width}" y1="{axis_y}" x2="{self.label_width + plot_width}" y2="{axis_y}" '
            f'stroke="#A89F91" stroke-width="1.5"/>'
        )

        # Render Rows
        for idx, item in enumerate(timeline.items):
            row_y = self.margin_top + (idx * self.row_height)
            bar_y = row_y + 10
            bar_height = 20

            # Alternating subtle row tint
            if idx % 2 == 1:
                svg_parts.append(
                    f'<rect x="20" y="{row_y - 4}" width="{self.width - 40}" height="{self.row_height}" '
                    f'fill="#000000" fill-opacity="0.015" rx="3"/>'
                )

            # Left Label Column (Name & Lifespan/Dates)
            name_escaped = html.escape(item.name)
            end_label = item.end_date.strftime("%Y") if item.end_date else "Present"
            date_range = f"{item.start_date.strftime('%Y')} – {end_label}"
            
            svg_parts.append(
                f'<text x="{self.label_width - 16}" y="{bar_y + 14}" font-size="13" font-weight="bold" '
                f'fill="{self.text_color}" text-anchor="end">{name_escaped}</text>'
            )
            svg_parts.append(
                f'<text x="{self.label_width - 16}" y="{bar_y + 26}" font-size="10" fill="#8C8275" '
                f'text-anchor="end">{date_range}</text>'
            )

            # Bar Coordinates
            x_start = self._year_to_x(item.start_date, min_year, max_year, plot_width)
            x_end = self._year_to_x(item.effective_end(), min_year, max_year, plot_width)
            bar_w = max(4.0, x_end - x_start)
            color = CATEGORY_COLORS.get(item.category.lower(), DEFAULT_COLOR)

            # Item Bar
            if item.is_ongoing:
                svg_parts.append(
                    f'<rect x="{x_start:.1f}" y="{bar_y}" width="{bar_w:.1f}" height="{bar_height}" '
                    f'fill="{color}" rx="4" filter="url(#subtle-shadow)"/>'
                )
                # Ongoing forward chevron pointer
                cx = x_start + bar_w
                svg_parts.append(
                    f'<polygon points="{cx:.1f},{bar_y} {cx + 8:.1f},{bar_y + bar_height/2} {cx:.1f},{bar_y + bar_height}" '
                    f'fill="{color}"/>'
                )
            else:
                svg_parts.append(
                    f'<rect x="{x_start:.1f}" y="{bar_y}" width="{bar_w:.1f}" height="{bar_height}" '
                    f'fill="{color}" rx="4" filter="url(#subtle-shadow)"/>'
                )

            # Internal Bar Label if bar is wide enough
            if bar_w > 90:
                duration_yrs = item.duration_years()
                dur_text = f"{duration_yrs:.0f} yrs" if duration_yrs >= 1 else f"{item.duration_days()} days"
                svg_parts.append(
                    f'<text x="{x_start + 10:.1f}" y="{bar_y + 14}" font-size="11" font-weight="600" '
                    f'fill="#FFFFFF" opacity="0.95">{dur_text}</text>'
                )

            # Event Markers attached to this item
            for ev in item.events:
                ev_x = self._year_to_x(ev.date, min_year, max_year, plot_width)
                ev_name = html.escape(ev.name)
                # Event diamond marker
                svg_parts.append(
                    f'<polygon points="{ev_x:.1f},{bar_y - 6} {ev_x + 5:.1f},{bar_y - 1} '
                    f'{ev_x:.1f},{bar_y + 4} {ev_x - 5:.1f},{bar_y - 1}" fill="#D84315" stroke="#FFFFFF" stroke-width="1.2"/>'
                )
                svg_parts.append(
                    f'<text x="{ev_x:.1f}" y="{bar_y - 8}" font-size="9" font-weight="bold" fill="#742A2A" '
                    f'text-anchor="middle">{ev.date.year}: {ev_name}</text>'
                )

        # Render Relationships as connecting bezier arcs
        for rel in timeline.relationships:
            src = timeline.get_item(rel.source_id)
            tgt = timeline.get_item(rel.target_id)
            if src and tgt:
                s_idx = timeline.items.index(src)
                t_idx = timeline.items.index(tgt)
                y1 = self.margin_top + (s_idx * self.row_height) + 20
                y2 = self.margin_top + (t_idx * self.row_height) + 20
                x1 = self._year_to_x(src.start_date, min_year, max_year, plot_width)
                x2 = self._year_to_x(tgt.start_date, min_year, max_year, plot_width)
                
                # Curve control points
                mid_x = (x1 + x2) / 2 - 25
                svg_parts.append(
                    f'<path d="M {x1:.1f} {y1:.1f} Q {mid_x:.1f} {(y1+y2)/2:.1f} {x2:.1f} {y2:.1f}" '
                    f'fill="none" stroke="#718096" stroke-width="1.2" stroke-dasharray="4 2" opacity="0.6"/>'
                )

        # Legend Plate in bottom right
        legend_y = height - 40
        legend_x = self.label_width
        svg_parts.append('<g class="legend" font-size="11" fill="#5A524A">')
        active_cats = sorted(list({item.category.lower() for item in timeline.items}))
        cur_lx = legend_x
        for cat in active_cats:
            col = CATEGORY_COLORS.get(cat, DEFAULT_COLOR)
            svg_parts.append(f'<rect x="{cur_lx}" y="{legend_y}" width="12" height="12" rx="2" fill="{col}"/>')
            svg_parts.append(f'<text x="{cur_lx + 16}" y="{legend_y + 10}">{cat.title()}</text>')
            cur_lx += 95
        svg_parts.append('</g>')

        svg_parts.append('</svg>')
        return "\n".join(svg_parts)


class HTMLRenderer:
    """Wraps SVG rendering in a clean, interactive responsive HTML page."""

    def __init__(self, svg_renderer: Optional[SVGRenderer] = None):
        self.svg_renderer = svg_renderer or SVGRenderer()

    def render(self, timeline: Timeline, overlays_data: Optional[dict] = None) -> str:
        svg_content = self.svg_renderer.render(timeline)
        
        # Build tabular items list for review in HTML
        rows_html: List[str] = []
        for it in timeline.items:
            end_str = it.end_date.isoformat() if it.end_date else "Present"
            rows_html.append(f"""
            <tr>
                <td><strong>{html.escape(it.name)}</strong></td>
                <td><span class="badge {it.category.lower()}">{it.category}</span></td>
                <td>{it.start_date.isoformat()}</td>
                <td>{end_str}</td>
                <td>{it.duration_years():.1f} yrs</td>
                <td>{html.escape(it.notes)}</td>
            </tr>
            """)

        prime_insights_html = ""
        if overlays_data and "prime_age" in overlays_data:
            pa = overlays_data["prime_age"]
            prime_insights_html = f"""
            <div class="card insights-card">
                <h3>Prime-Age Intelligence & Patterns</h3>
                <p><strong>Alignment Date:</strong> {pa.get('target_date', '')}</p>
                <p><strong>Simultaneous Prime Count:</strong> {pa.get('prime_count', 0)}</p>
                <ul>
                    {"".join(f"<li><strong>{html.escape(p['name'])}</strong>: Age {p['age']} (Prime!)</li>" for p in pa.get('primes', []))}
                </ul>
            </div>
            """

        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{html.escape(timeline.title)} - Timeline Intelligence Workbench</title>
    <style>
        :root {{
            --bg-color: #F7F5EE;
            --card-bg: #FFFFFF;
            --text-color: #2D3748;
            --border-color: #E2E8F0;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Georgia, serif;
            background-color: var(--bg-color);
            color: var(--text-color);
            margin: 0;
            padding: 30px;
        }}
        .container {{
            max-width: 1300px;
            margin: 0 auto;
        }}
        .header {{
            margin-bottom: 24px;
        }}
        h1 {{
            margin: 0 0 8px 0;
            font-size: 28px;
            color: #1A202C;
        }}
        p.subtitle {{
            margin: 0;
            color: #718096;
            font-size: 15px;
        }}
        .svg-card {{
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 8px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.05);
            padding: 20px;
            margin-bottom: 30px;
            overflow-x: auto;
        }}
        .card {{
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 24px;
            box-shadow: 0 2px 6px rgba(0,0,0,0.03);
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 14px;
        }}
        th, td {{
            text-align: left;
            padding: 10px 12px;
            border-bottom: 1px solid var(--border-color);
        }}
        th {{
            background: #F8FAFC;
            color: #4A5568;
            font-weight: 600;
        }}
        .badge {{
            display: inline-block;
            padding: 2px 8px;
            border-radius: 12px;
            font-size: 11px;
            font-weight: bold;
            text-transform: uppercase;
            color: white;
            background: #4A5568;
        }}
        .badge.person {{ background: #2B5C8F; }}
        .badge.project {{ background: #2E7D32; }}
        .badge.company {{ background: #C25923; }}
        .badge.technology {{ background: #6A1B9A; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{html.escape(timeline.title)}</h1>
            <p class="subtitle">{html.escape(timeline.description or "Timeline Intelligence Workbench Visualization")}</p>
        </div>

        <div class="svg-card">
            {svg_content}
        </div>

        {prime_insights_html}

        <div class="card">
            <h3>Structured Timeline Entities</h3>
            <table>
                <thead>
                    <tr>
                        <th>Entity Name</th>
                        <th>Category</th>
                        <th>Start Date</th>
                        <th>End Date</th>
                        <th>Duration</th>
                        <th>Notes</th>
                    </tr>
                </thead>
                <tbody>
                    {"".join(rows_html)}
                </tbody>
            </table>
        </div>
    </div>
</body>
</html>
"""
