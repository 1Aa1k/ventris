#!/usr/bin/env python3
"""Snapshot the CSUM ROBUSTA-3A public dashboard (the decode oracle).

https://ddp.csum.umontpellier.fr/rob3a/public is server-rendered HTML. It shows
only the LAST two beacons, no history and no JSON for the values (the only
JSON endpoint, `meta?format=json`, lists contributing callsigns). So the oracle
is built by polling: every --every seconds fetch the page, parse both beacon
panes into flat {"SECTION.KEY[.SUB]": "value unit"} dicts, and append a line to
--out (JSONL) whenever either pane changed. Raw HTML of each change is kept in
--html-dir so a parser fix can be replayed.

  pane "csum": "Last CSUM Beacon" (GENERAL.measurement_date = onboard time)
  pane "ham":  "Last HAM Radio Beacon" (GENERAL.timestamp = ground receive time,
               GENERAL.received_callsign = uploading station)

Usage:
  robusta3a_dash.py poll --out out/robusta3a/dash.jsonl --every 300
  robusta3a_dash.py parse page.html
"""

import argparse
import datetime
import json
import pathlib
import sys
import time
import urllib.request

from bs4 import BeautifulSoup

URL = 'https://ddp.csum.umontpellier.fr/rob3a/public'
UA = 'satdecode-research (SatNOGS decoder work)'
PANES = {'beacon1': 'csum', 'beacon2': 'ham'}


def _text(node):
    return ' '.join(node.get_text(' ').split())


def parse_pane(pane):
    """Flatten one beacon pane. Sub-values look like 'NAME: <strong>v u</strong>'."""
    out = {}
    section, key = '?', None
    # Section titles are <h5> siblings inside one card, so walk in document order.
    for node in pane.find_all(['h5', 'div']):
        if node.name == 'h5':
            section, key = _text(node), None
            continue
        cls = node.get('class') or []
        if 'box' not in cls:
            continue
        if 'alert-secondary' in cls:
            key = _text(node)
            continue
        if 'alert-light' not in cls or key is None:
            continue
        strongs = node.find_all('strong')
        if not strongs:
            out[f'{section}.{key}'] = _text(node)
            continue
        # sub-fields: label text 'NAME:' precedes each <strong>
        for st in strongs:
            prev = st.find_previous(string=lambda s: s.strip().endswith(':'))
            label = prev.strip().rstrip(':').strip() if prev is not None else ''
            out[f'{section}.{key}.{label}'] = _text(st)
    return out


def parse(html):
    soup = BeautifulSoup(html, 'html.parser')
    return {name: parse_pane(soup.find(id=pid)) for pid, name in PANES.items()
            if soup.find(id=pid) is not None}


def fetch():
    req = urllib.request.Request(URL, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode('utf-8', 'replace')


def poll(args):
    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    html_dir = pathlib.Path(args.html_dir)
    html_dir.mkdir(parents=True, exist_ok=True)
    last = None
    if out.exists():
        lines = out.read_text().splitlines()
        if lines:
            last = json.loads(lines[-1])['panes']
    deadline = time.time() + args.hours * 3600
    while time.time() < deadline:
        now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        try:
            html = fetch()
            panes = parse(html)
        except Exception as err:   # network blips: log, keep polling
            print(f'{now} fetch failed: {err}', file=sys.stderr, flush=True)
            time.sleep(args.every)
            continue
        if panes != last:
            (html_dir / f'{now}.html').write_text(html)
            with out.open('a') as fh:
                fh.write(json.dumps({'fetched': now, 'panes': panes}) + '\n')
            print(f'{now} new snapshot', flush=True)
            last = panes
        time.sleep(args.every)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('poll')
    p.add_argument('--out', default='out/robusta3a/dash.jsonl')
    p.add_argument('--html-dir', default='out/robusta3a/dash_html')
    p.add_argument('--every', type=int, default=300)
    p.add_argument('--hours', type=float, default=24)
    q = sub.add_parser('parse')
    q.add_argument('html')
    args = ap.parse_args()
    if args.cmd == 'poll':
        poll(args)
    else:
        print(json.dumps(parse(open(args.html).read()), indent=1))


if __name__ == '__main__':
    main()
