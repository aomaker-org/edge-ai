#!/usr/bin/env python3
"""
cards_latex.py - Parses telemetry and system cards into LaTeX / tcolorbox document.
"""
import re
import sys
from dataclasses import dataclass, field
from typing import List, Dict, Optional
import click

@dataclass
class CardItem:
    title: str
    subtitle: Optional[str] = None
    metrics: Dict[str, str] = field(default_factory=dict)
    tags: List[str] = field(default_factory=list)
    raw_lines: List[str] = field(default_factory=list)

def escape_latex(s: str) -> str:
    chars = {
        '&': r'\&',
        '%': r'\%',
        '$': r'\$',
        '#': r'\#',
        '_': r'\_',
        '{': r'\{',
        '}': r'\}',
        '~': r'\textasciitilde{}',
        '^': r'\textasciicircum{}',
        '\\': r'\textbackslash{}',
        '°': r'$^\circ$',
    }
    pattern = re.compile('|'.join(re.escape(k) for k in chars.keys()))
    return pattern.sub(lambda m: chars[m.group(0)], s)

def parse_ascii_cards(text: str) -> List[CardItem]:
    cards: List[CardItem] = []
    
    # Split text on horizontal separator lines of format +---+
    # or |-----+
    raw_blocks = re.split(r'\+[-+]+\+', text)
    
    for raw in raw_blocks:
        lines = [line.strip('| \r\n') for line in raw.splitlines() if line.strip('| \r\n')]
        if not lines:
            continue
        
        # If block contains internal borders, split further
        sub_blocks = []
        cur = []
        for l in lines:
            if re.match(r'^[+-]+$', l):
                if cur:
                    sub_blocks.append(cur)
                    cur = []
            else:
                cur.append(l)
        if cur:
            sub_blocks.append(cur)
            
        for chunk in sub_blocks:
            if not chunk:
                continue
            title = chunk[0]
            subtitle = None
            metrics = {}
            tags = []
            raw_lines = []
            
            for line in chunk[1:]:
                line_str = line.strip()
                if line_str.startswith('CPU:') or line_str.startswith('Model:'):
                    subtitle = line_str
                elif ':' in line_str:
                    parts = line_str.split(':', 1)
                    k = parts[0].lstrip('- *').strip()
                    v = parts[1].strip()
                    tag_match = re.findall(r'\[(.*?)\]', v)
                    if tag_match:
                        for t in tag_match:
                            tags.append(t.strip())
                        v = re.sub(r'\[(.*?)\]', '', v).strip()
                    metrics[k] = v
                else:
                    raw_lines.append(line_str)
            
            if metrics or subtitle:
                cards.append(CardItem(
                    title=title,
                    subtitle=subtitle,
                    metrics=metrics,
                    tags=tags,
                    raw_lines=raw_lines
                ))
    return cards

def generate_latex_document(cards: List[CardItem], title: str = "Fleet Telemetry & Status Cards") -> str:
    tex = []
    tex.append(r"""\documentclass[10pt,a4paper]{article}
\usepackage[margin=1.5cm]{geometry}
\usepackage[utf8]{inputenc}
\usepackage{xcolor}
\usepackage{tcolorbox}
\usepackage{tabularx}
\usepackage{helvet}
\renewcommand{\familydefault}{\sfdefault}

\definecolor{cardbg}{HTML}{F8FAFC}
\definecolor{cardframe}{HTML}{CBD5E1}
\definecolor{headblue}{HTML}{1E293B}
\definecolor{tagblue}{HTML}{0284C7}
\definecolor{taggreen}{HTML}{16A34A}
\definecolor{metriclbl}{HTML}{64748B}
\definecolor{metricval}{HTML}{0F172A}

\tcbuselibrary{skins,raster}

\tcbset{
    telemetrycard/.style={
        enhanced,
        colback=cardbg,
        colframe=cardframe,
        arc=3mm,
        boxrule=1pt,
        left=10pt, right=10pt, top=10pt, bottom=10pt,
        shadow={1mm}{-1mm}{0mm}{black!10}
    }
}

\begin{document}
\begin{center}
    {\LARGE \textbf{""" + escape_latex(title) + r"""}} \\[4pt]
    {\color{metriclbl} \today}
\end{center}
\vspace{10pt}

\begin{tcbraster}[raster columns=1, raster equal height]
""")

    for c in cards:
        tex.append(r"""\begin{tcolorbox}[telemetrycard]
\begin{minipage}{\textwidth}
    {\large \textbf{\color{headblue}""" + escape_latex(c.title) + r"""}}""")
        
        if c.subtitle:
            tex.append(r""" \\
    {\small \color{metriclbl} """ + escape_latex(c.subtitle) + r"""}""")
        
        tex.append(r"""
\end{minipage}
\vspace{6pt}
\hrule
\vspace{6pt}

\begin{tabularx}{\textwidth}{@{}l X r@{}}
""")
        for k, v in c.metrics.items():
            tex.append(f"    {{\\color{{metriclbl}} \\textbf{{{escape_latex(k)}}}}} & : {escape_latex(v)} & \\\\")

        tex.append(r"""\end{tabularx}
""")
        if c.tags:
            tex.append(r"\vspace{6pt}" + "\n")
            for t in c.tags:
                tex.append(r"\colorbox{tagblue!15}{\small \textbf{\color{tagblue} " + escape_latex(t) + r"}} ")
            tex.append("\n")

        tex.append(r"""\end{tcolorbox}
\vspace{6pt}
""")

    tex.append(r"""\end{tcbraster}
\end{document}
""")
    return "\n".join(tex)

@click.command()
@click.argument('input_file', type=click.Path(exists=True))
@click.option('-o', '--output', default='cards.tex', help='Output LaTeX file path.')
@click.option('--title', default='Fleet Telemetry & Status Cards', help='Document title.')
def main(input_file: str, output: str, title: str):
    """Convert ASCII/Markdown cards into LaTeX document."""
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    cards = parse_ascii_cards(content)
    if not cards:
        click.echo("No card blocks found in input.", err=True)
        sys.exit(1)
        
    click.echo(f"Parsed {len(cards)} cards from {input_file}.")
    tex = generate_latex_document(cards, title=title)
    with open(output, 'w', encoding='utf-8') as f:
        f.write(tex)
    click.echo(f"Wrote LaTeX card sheet to {output}.")

if __name__ == '__main__':
    main()
