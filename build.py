#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path
import os
import subprocess
import yaml

SRC_DIR = Path(__file__).parent
BUILD_DIR = Path(os.getenv("BUILD_DIR", Path(__file__).parent / "build"))

shapes = {
    "have": ("[", "]"),
    "topic": ("{", "}"),
    "value": ("(", ")"),
}

IDSRC_URL_BASE = {
    "dblp": "https://dblp.org/rec/",
    "doi": "https://doi.org/",
}

def mm_escape(s: str) -> str:
    return f"\"{s.replace('"', '#quot;')}\""

def main():
    BUILD_DIR.mkdir(exist_ok=True)

    with open(SRC_DIR / "graph.yaml") as fp:
        graph_src = yaml.safe_load(fp)
    papers_src = []
    for path in sorted((SRC_DIR / "papers").glob("**/*.yaml")):
        with open(path) as fp:
            papers_src.append(yaml.safe_load(fp))
    node_lookup = {node['id']: node for node in graph_src['nodes']}
    pub_lookup = {pub['id']: pub for pub in papers_src}

    papers_chunks = []
    for paper in papers_src:
        paper_id = paper["id"]
        paper_idsrc, paper_idval = paper_id.split(':', 1)
        contrib_chunks = []
        for contrib in paper['contributions']:
            component_chunks = []
            xref_chunks = []
            for node in contrib.get('nodes', []):
                component_chunks.append(f"""
                    <li>
                        <a href="#node:{node}">
                            {node_lookup[node]["label"]}
                        </a>
                    </li>
                """)
            for edge in contrib.get('edges', []):
                component_chunks.append(f"""
                    <li>
                        <a href="#node:{edge['src']}">
                            {node_lookup[edge['src']]["label"]}
                        </a>
                        <span class="arrow">--&gt;</span>
                        <a href="#node:{edge['dst']}">
                            {node_lookup[edge['dst']]}
                        </a>
                    </li>
                """)
            for xref in contrib.get('xrefs', []):
                xref_chunks.append(f"""
                    <li>
                        <h5><a href="#pub:{xref['id']}">
                            {pub_lookup[xref['id']]['title']}
                        </a></h5>
                        <p>
                            {xref['description']}
                        </p>
                    </li>
                """)

            contrib_chunks.append(f"""
                <li data-refs="">
                    <p>
                        {contrib["description"]}
                    </p>
                    <h4>Relevant Components</h4>
                    <ul>
                        {'\n'.join(component_chunks)}
                    </ul>
                    <h4>See also</h4>
                    <ul>
                        {'\n'.join(xref_chunks)}
                    </ul>
                </li>
            """)
        papers_chunks.append(f"""
            <article>
                <h2><a href="{IDSRC_URL_BASE[paper_idsrc]}{paper_idval}">{paper["title"]}</a></h2>
                {f"<p>{paper["description"]}</p>" if "description" in paper else ""}
                <h3>Contributions</h3>
                <ol>
                    {'\n'.join(contrib_chunks)}
                </ol>
            </article>
        """)

    with open(BUILD_DIR / "big_graph.mm", "w") as fp:
        fp.write("flowchart TD\n")
        for node in graph_src["nodes"]:
            node_id = node["id"]
            node_kind = node_id.split(':', 1)[0]
            lbl_start, lbl_end = shapes[node_kind]
            lbl_txt = f"<div id=\"node:{node['id']}\"><h2>{node["label"]}</h2><p>{node["description"]}</p></div>"
            fp.write(f"{node_id}{lbl_start}{mm_escape(lbl_txt)}{lbl_end}\n")
        for edge in graph_src["edges"]:
            caveat = edge.get("caveat", None)
            caveat_txt = "" if caveat is None else f"|{caveat}|"
            fp.write(f"{edge['src']} -->{caveat_txt} {edge['dst']}\n")

    p = subprocess.run(["mmdc", "-i", BUILD_DIR / "big_graph.mm", "-o", BUILD_DIR / "big_graph.svg"])
    if p.returncode != 0:
        sys.exit(p.returncode)

    template = Path.read_text(SRC_DIR / "template.html")
    svg = Path.read_text(BUILD_DIR / "big_graph.svg")

    html = template.replace("<svg>PLACEHOLDER</svg>", svg).replace("<article>PLACEHOLDER</article>", '\n'.join(papers_chunks))
    (BUILD_DIR / "index.html").write_text(html)
    with open(BUILD_DIR / "index.html", "w") as fp:
        fp.write(html)

if __name__ == '__main__':
    main()
