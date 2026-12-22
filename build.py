#!/usr/bin/env python3
from __future__ import annotations

import sys
from collections.abc import Mapping
from typing import Any
from pathlib import Path
import os
import subprocess
import yaml

SRC_DIR = Path(__file__).parent
BUILD_DIR = Path(os.getenv("BUILD_DIR", Path(__file__).parent / "build"))

NODE_SHAPES = {
    "have": ("[", "]"),
    "topic": ("{", "}"),
    "value": ("(", ")"),
}

IDSRC_URL_BASE = {
    "dblp": "https://dblp.org/rec/",
    "doi": "https://doi.org/",
}

NODE_TY_NAME = {
    "topic": "Process",
    "have": "Artifact",
    "value": "Value",
}

class InputError(ValueError):
    pass


def resolve_reference[T](lookup: Mapping[str, T], ref_id: str, kind: str, location: str) -> T:
    try:
        return lookup[ref_id]
    except KeyError:
        raise InputError(f"{location} references unknown {kind} ID {ref_id!r}") from None


def mm_escape(s: str) -> str:
    return f"\"{s.replace('"', '#quot;')}\""

def render_xrefs(refs: set[tuple[str, str]], node_lookup: Mapping[str, Any], pub_lookup: Mapping[str, Any]):
    chunks = []
    for kind, refid in sorted(refs):
        match kind:
            case "node":
                nodety = refid.split('-', 1)[0]
                ty_txt = NODE_TY_NAME[nodety]
                chunks.append(f"""
                <li>{ty_txt}: <a href="#node-{refid}">{node_lookup[refid]['label']}</a></li>
                """)
            case "pub":
                chunks.append(f"""
                <li>Publication: <a href="#pub-{refid}">{pub_lookup[refid]['title']}</a></li>
                """)
                pass
            case _:
                raise ValueError("need node or pub, got " + kind)
    return '\n'.join(chunks)

def main() -> None:
    BUILD_DIR.mkdir(exist_ok=True)

    with open(SRC_DIR / "graph.yaml") as fp:
        graph_src = yaml.safe_load(fp)
    for node in graph_src['nodes']:
        node['cxrefs'] = set()
    pubs_src = []
    for path in sorted((SRC_DIR / "pubs").glob("**/*.yaml")):
        with open(path) as fp:
            pubs_src.append(yaml.safe_load(fp) | {"cxrefs": set()})
    node_lookup = {}
    for node in graph_src['nodes']:
        if node['id'] in node_lookup:
            raise InputError(f"Node ID {node['id']} is duplicated")
        node_lookup[node['id']] = node
    pub_lookup = {}
    for pub in pubs_src:
        if pub['id'] in pub_lookup:
            raise InputError(f"Pub ID {pub['id']} is duplicated")
        pub_lookup[pub['id']] = pub

    for edge_number, edge in enumerate(graph_src['edges'], start=1):
        location = f"graph.yaml edge {edge_number}"
        source = resolve_reference(node_lookup, edge['src'], 'node', f"{location} source")
        destination = resolve_reference(node_lookup, edge['dst'], 'node', f"{location} destination")
        source['cxrefs'].add(('node', edge['dst']))
        destination['cxrefs'].add(('node', edge['src']))
    for pub in pubs_src:
        pubid = pub['id']
        for contrib_number, contrib in enumerate(pub['contributions'], start=1):
            location = f"Publication {pubid!r}, contribution {contrib_number}"
            nodes = contrib.get('nodes', [])
            edges = contrib.get('edges', [])
            if not nodes and not edges:
                raise InputError(f"{location} must reference at least one node or edge")
            for xref in contrib.get('xrefs', []):
                # pub['cxrefs'].add(('pub', xref['id']))
                referenced_pub = resolve_reference(pub_lookup, xref['id'], 'publication', location)
                referenced_pub['cxrefs'].add(('pub', pubid))
            for node in nodes:
                # pub['cxrefs'].add(('node', node))
                referenced_node = resolve_reference(node_lookup, node, 'node', location)
                referenced_node['cxrefs'].add(('pub', pubid))
            for edge_number, edge in enumerate(edges, start=1):
                edge_location = f"{location}, edge {edge_number}"
                source = resolve_reference(node_lookup, edge['src'], 'node', f"{edge_location} source")
                destination = resolve_reference(node_lookup, edge['dst'], 'node', f"{edge_location} destination")
                # pub['cxrefs'].add(('node', edge['src']))
                source['cxrefs'].add(('pub', pubid))
                # pub['cxrefs'].add(('node', edge['dst']))
                destination['cxrefs'].add(('pub', pubid))

    nodes_chunks = []
    for node in graph_src['nodes']:
        nodety = node['id'].split('-', 1)[0]
        nodes_chunks.append(f"""
            <article id="node-{node['id']}">
                <h2>{NODE_TY_NAME[nodety]}: {node['label']}</h2>
                <p>{node['description']}</p>
                {f"""
                <h3>See Also</h3>
                <ul>
                {render_xrefs(node['cxrefs'], node_lookup, pub_lookup)}
                </ul>
                """ if node['cxrefs'] else ""}
            </article>
        """)

    pubs_chunks = []
    for pub in pubs_src:
        pub_id = pub["id"]
        pub_idsrc, pub_idval = pub_id.split('-', 1)
        contrib_chunks = []
        for contrib in pub['contributions']:
            component_chunks = []
            xref_chunks = []
            for node in contrib.get('nodes', []):
                component_chunks.append(f"""
                    <li>
                        <a href="#node-{node}">
                            {node_lookup[node]["label"]}
                        </a>
                    </li>
                """)
            for edge in contrib.get('edges', []):
                component_chunks.append(f"""
                    <li>
                        <a href="#node-{edge['src']}">
                            {node_lookup[edge['src']]["label"]}
                        </a>
                        <span class="arrow">--&gt;</span>
                        <a href="#node-{edge['dst']}">
                            {node_lookup[edge['dst']]["label"]}
                        </a>
                    </li>
                """)
            for xref in contrib.get('xrefs', []):
                xref_chunks.append(f"""
                    <li>
                        <h5><a href="#pub-{xref['id']}">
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
                    {
                    f"""<h4>See also</h4>
                    <ul>
                        {'\n'.join(xref_chunks)}
                    </ul>""" if xref_chunks else ""
                    }
                </li>
            """)
        pubs_chunks.append(f"""
            <article id="pub-{pub_id}">
                <h2><a href="{IDSRC_URL_BASE[pub_idsrc]}{pub_idval}">{pub["title"]}</a></h2>
                {f"<p>{pub["description"]}</p>" if "description" in pub else ""}
                <h3>Contributions</h3>
                <ol>
                    {'\n'.join(contrib_chunks)}
                </ol>
                {f"""
                <h3>See Also</h3>
                <ul>
                {render_xrefs(pub['cxrefs'], node_lookup, pub_lookup)}
                </ul>
                """ if pub['cxrefs'] else ""}
            </article>
        """)

    with open(BUILD_DIR / "big_graph.mm", "w") as fp:
        fp.write("flowchart TD\n")
        for node in graph_src["nodes"]:
            node_id = node["id"]
            node_kind = node_id.split('-', 1)[0]
            lbl_start, lbl_end = NODE_SHAPES[node_kind]
            lbl_txt = f"<a href=#node-{node['id']}><div id=graphnode-{node['id']}>{node["label"]}</div></a>"
            fp.write(f"{node_id}{lbl_start}{mm_escape(lbl_txt)}{lbl_end}\n")
        for edge in graph_src["edges"]:
            caveat = edge.get("caveat", None)
            caveat_txt = "" if caveat is None else f"|{caveat}|"
            fp.write(f"{edge['src']} -->{caveat_txt} {edge['dst']}\n")

    p = subprocess.run([
        "mmdc",
        "-i", BUILD_DIR / "big_graph.mm",
        "-o", BUILD_DIR / "big_graph.svg",
        "-c", SRC_DIR / "mm-config.json",
        "-b", "#111111",
        "-I", "big-graph"
    ] + sys.argv[1:])
    if p.returncode != 0:
        sys.exit(p.returncode)

    html = Path.read_text(SRC_DIR / "template.html")
    svg = Path.read_text(BUILD_DIR / "big_graph.svg")

    section_replacements = {
        "graph": svg,
        "nodes": '\n'.join(nodes_chunks),
        "pubs": '\n'.join(pubs_chunks),
    }

    for k, v in section_replacements.items():
        html = html.replace(f"<section id=\"{k}\"></section>", f"<section id=\"{k}\">{v}</section>")

    (BUILD_DIR / "index.html").write_text(html)
    with open(BUILD_DIR / "index.html", "w") as fp:
        fp.write(html)

    static = BUILD_DIR / "static"
    if not static.exists(follow_symlinks=False):
        static.symlink_to(SRC_DIR / "static")

if __name__ == '__main__':
    try:
        main()
    except InputError as error:
        sys.exit(str(error))
