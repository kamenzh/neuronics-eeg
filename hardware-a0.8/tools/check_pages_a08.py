#!/usr/bin/env python3
"""Checks the current A0.8 pages against the data files. Read-only.

    python -B hardware-a0.8/tools/check_pages_a08.py               check the pages
    python -B hardware-a0.8/tools/check_pages_a08.py --self-test   prove that it finds deliberate faults

Per page: every local link and heading link works, the hold is stated at the top, the counts and the
board hash equal the files, and no statement of an older revision is left. Everything below the
history heading of a page is only checked for links.
"""
import collections
import csv
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# page: heading where its history starts
PAGES = {
    'README.md': None, 'AGENTS.md': None, 'docs/CONTEXT.md': '## Historical A0.5', 'docs/STATUS.md': '## History',
    'docs/DECISIONS.md': '## A0.8 RC2 decisions', 'docs/A0_8_ARCHITECTURE.md': '### Old statements that are no longer true',
    'hardware-a0.8/README.md': None, 'hardware-a0.8/ASSEMBLY.md': None, 'hardware-a0.8/BENCH.md': None,
    'hardware-a0.8/ORDER_SPECIFICATION.md': None, 'hardware-a0.8/VERIFICATION.md': '## History',
    'hardware-a0.8/harness/HARNESS.md': None, 'hardware-a0.8/bom/BUYING_DELTA.md': None,
    'docs/reviews/a0.8-rc3.1/README.md': None, 'docs/reviews/a0.8-rc3.1/POWER.md': None,
    'docs/reviews/a0.8-rc3/SPI_TIMING.md': None, 'docs/reviews/a0.8-rc3/MECHANICS.md': None,
}
LINKS_ONLY = ('docs/reviews/a0.8-rc3/README.md', 'docs/reviews/a0.8-rc3/POWER.md', 'docs/reviews/a0.8-rc2/SUPERSEDED.md', 'docs/START_HERE.md', 'docs/NEXT_STEPS.md', 'docs/WORKSPACE.md',
              'docs/PROCUREMENT.md', 'docs/CONTROLLER_AND_ELECTRODES.md', 'hardware/README.md', 'firmware/README.md', 'software/README.md')
# Sentences that must be there, filled with numbers counted from the files.
FACTS = [
    ('README.md', 'base {base}, expansion {exp}, stack {stack}, with {codes} part numbers'),
    ('docs/STATUS.md', 'base {base}, expansion {exp}, stack {stack}, {codes} part numbers'),
    ('docs/STATUS.md', '| {parts}, {nets}, {tracks:,}, {vias} |'),
    ('docs/STATUS.md', '`{pcb}`'), ('hardware-a0.8/VERIFICATION.md', '`{pcb}`'), ('hardware-a0.8/VERIFICATION.md', '`{pcb_lf}`'),
    ('hardware-a0.8/VERIFICATION.md', '`{bare_zip}`'), ('hardware-a0.8/VERIFICATION.md', '`{hand_zip}`'),
    ('hardware-a0.8/ASSEMBLY.md', '| Fitted parts | {base} | {exp} |'),
    ('hardware-a0.8/ASSEMBLY.md', 'One stack has {stack} fitted parts with {codes} part numbers'),
    ('hardware-a0.8/ASSEMBLY.md', 'Parts per stage: base {base_stages}. Expansion {exp_stages}.'),
    ('hardware-a0.8/harness/HARNESS.md', 'The {links} links to solder'), ('hardware-a0.8/harness/HARNESS.md', 'The {tests} checks without power'),
    ('hardware-a0.8/bom/BUYING_DELTA.md', '| **{codes}** |'), ('hardware-a0.8/bom/BUYING_DELTA.md', '| **{stack}** |'),
    ('docs/reviews/a0.8-rc3.1/README.md', '**{base}, {exp}, {base}**'), ('docs/reviews/a0.8-rc3.1/README.md', '**{stack}**'),
    ('docs/reviews/a0.8-rc3.1/README.md', '| {parts}, {nets}, {tracks:,}, {vias} |'), ('hardware-a0.8/README.md', '| {nets}, {tracks:,}, {vias} |'),
    ('hardware-a0.8/README.md', 'base {base}, expansion {exp}, stack {stack}'), ('docs/PROCUREMENT.md', '({codes} part numbers, {stack} fitted parts)'),
    ('docs/reviews/a0.8-rc3/README.md', 'Corrected by RC3.1'), ('docs/reviews/a0.8-rc3/POWER.md', 'Corrected by RC3.1'),
    ('docs/reviews/a0.8-rc3/MECHANICS.md', 'Corrected by RC3.1'),
]
# (old statement, what is true now, words that mark the line as a remark about the past)
OLD = r'RC1|RC2|RC3(?!\.1)|3E|Baseline'
STALE = [
    (r'GPIO1[45]\b', 'RUN_OK is GPIO1, DRDY2 is GPIO2', r'RC2|no (header )?pins|bare pads'),
    (r'\bESQ\b|ESQ-1', 'the sockets are SSQ', r'RC2|Gone|only for wave|wave soldering'),
    (r'\b(201|202|130|331|216|145|361|218|147|365) (fitted )?parts\b|\b(62|67|74|75) (part numbers|codes)\b', '219, 148, 367 parts and 76 codes', OLD),
    (r'\b(base 218|expansion 147|stack 365)\b|\b3,014\b', '219, 148, 367 parts and 3,016 tracks', OLD),
    (r'(?<!\d)11\.16|(?<!\d)12\.64', 'the gap is 11.46 to 12.34 mm', OLD),
    (r'(?i)C119[^|.]{0,40}\b33 ?nF|\b33 ?nF[^|.]{0,40}C119', 'only 47 nF is approved for C119', r'(?i)\bnot?\b|withdrawn|never'),
    (r'(?i)host[^|.]{0,40}\b5 V[^|.]{0,20}\bsupply|own floating 5 V', 'the host supply is 8.5 V', OLD),
    (r'(?i)\bbatter', 'batteries are on hold', r'(?i)hold|\bno\b|\bnot\b|later|history'),
    (r'7\.2 to 10\.2 ?V', 'the supply is 8.0 to 9.0 V', r'RC2'),
    (r'684648c8|1365bfed|9f188a80|1c4f9fe6', 'an old board hash', OLD),
    (r'ESP32-P4|\bP4\b', 'the controller is the ESP32-S3-Zero', r'(?i)A0\.5|history|older'),
    (r'R166[^|.]{0,20}\b3(\.0)? ?M', 'R166 is 2.4 Mohm', r'3E|first'),
    (r'(?i)(ready|released|free|approved) (to|for) (be )?(order|fabrication|production)', 'ORDER HOLD / NO-GO', r'(?i)\bnot\b'),
]


def rows(path):
    with open(path, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def facts():
    a08 = ROOT / 'hardware-a0.8'
    board = (a08 / 'kicad/neuronic_a08.kicad_pcb').read_bytes()
    text = board.replace(b'\r\n', b'\n').decode('utf-8')
    stages = {k: rows(a08 / f'assembly/stages-a08-{n}.csv') for k, n in (('base', 'base'), ('exp', 'expansion'))}
    per = {k: collections.Counter(int(r['Step'].split('.')[0]) for r in v) for k, v in stages.items()}
    package = a08 / 'fabrication/A0.8'
    digest = {k: hashlib.sha256((package / f'Neuronic-A0.8-{n}.zip').read_bytes()).hexdigest()
              for k, n in (('bare_zip', 'bare-board-review'), ('hand_zip', 'hand-assembly'))}
    pads = re.findall(r'\n\t\(footprint (.*?)\n\t\)(?=\n)', text, re.S)
    return dict(base=len(stages['base']), exp=len(stages['exp']), stack=len(stages['base']) + len(stages['exp']),
                codes=sum(int(r['Qty 12 ch (slots 1-2)']) > 0 for r in rows(a08 / 'bom/bom-a08-purchasing.csv')),
                base_stages=', '.join(str(per['base'][n]) for n in range(1, 7)),
                exp_stages=', '.join(str(per['exp'][n]) for n in range(1, 7)),
                parts=sum('board_only' not in b for b in pads), pcb=hashlib.sha256(board).hexdigest(),
                pcb_lf=hashlib.sha256(board.replace(b'\r\n', b'\n')).hexdigest(), **digest,
                nets=len(set(re.findall(r'\(net "((?:[^"\\]|\\.)+)"\)', text))),
                tracks=len(re.findall(r'\n\t\((?:segment|arc)\n', text)), vias=len(re.findall(r'\n\t\(via\n', text)),
                links=len(rows(a08 / 'harness/carrier_solder_list.csv')), tests=len(rows(a08 / 'harness/continuity_test.csv')))


def anchors(text):
    """GitHub heading names of one page."""
    seen, out = collections.Counter(), set()
    for h in re.findall(r'^#{1,6} (.*)$', re.sub(r'```.*?```', '', text, flags=re.S), re.M):
        h = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', h)
        name = re.sub(r'[^\w\- ]', '', re.sub(r'[`*]', '', h).strip().lower()).replace(' ', '-')
        out.add(name if not seen[name] else f'{name}-{seen[name]}')
        seen[name] += 1
    return out


def check(changed=None):
    changed, out, n = changed or {}, [], 0

    def text(page):
        return changed.get(page) or (ROOT / page).read_text(encoding='utf-8')
    for page in (*PAGES, *LINKS_ONLY):
        body = re.sub(r'```.*?```', '', text(page), flags=re.S)
        for link in re.findall(r'\[[^\]]*\]\(([^)\s]+)\)', body):
            if re.match(r'[a-z]+:', link):
                continue
            n += 1
            path, _, name = link.partition('#')
            target = ((ROOT / page).parent / path).resolve() if path else ROOT / page
            if not target.exists():
                out.append(f'{page}: link {link} leads nowhere')
            elif name and target.suffix == '.md' and name not in anchors(text(target.relative_to(ROOT.resolve()).as_posix())):
                out.append(f'{page}: no heading for {link}')
    known = facts()
    for page, sentence in FACTS:
        n += 1
        if sentence.format(**known) not in text(page):
            out.append(f'{page}: "{sentence.format(**known)}" is not there')
    for page, history in PAGES.items():
        body = text(page)
        if history:
            if '\n' + history not in body:
                out.append(f'{page}: heading "{history}" is missing')
            body = body.split('\n' + history)[0]
        if 'ORDER HOLD / NO-GO' not in '\n'.join(body.splitlines()[:8]):
            out.append(f'{page}: the hold is not stated at the top')
        for number, line in enumerate(body.splitlines(), 1):
            n += 1
            for sentence in re.split(r'(?<=[.!?]) ', line):
                for old, now, past in STALE:
                    if re.search(old, sentence) and not re.search(past, sentence):
                        out.append(f'{page}:{number}: "{re.search(old, sentence)[0]}", but {now}')
    return out, n


FAULTS = [
    ('RUN_OK back on GPIO14', 'AGENTS.md', 'goes from `TP10` to **GPIO1**', 'goes from `TP10` to **GPIO14**', 'RUN_OK is GPIO1'),
    ('one part too few', 'README.md', 'base 219,', 'base 218,', 'is not there'),
    ('RC2 parts count', 'hardware-a0.8/README.md', '\n', '\nA stack has 331 parts.\n', '219, 148, 367'),
    ('RC3 parts count', 'hardware-a0.8/ASSEMBLY.md', '\n', '\nA stack has 365 parts.\n', '219, 148, 367'),
    ('gap limit of RC3', 'hardware-a0.8/VERIFICATION.md', '11.46 to 12.34', '11.16 to 12.64', 'the gap is'),
    ('reserve value for C119', 'hardware-a0.8/BENCH.md', '\n', '\nIf it fails, set C119 to 33 nF.\n', 'only 47 nF'),
    ('old host supply', 'docs/CONTEXT.md', 'its own floating supply of 8.5 V', 'its own floating 5 V supply', 'the host supply is 8.5 V'),
    ('RC3 record without its note', 'docs/reviews/a0.8-rc3/POWER.md', 'Corrected by RC3.1', 'Final', 'is not there'),
    ('old board hash', 'docs/STATUS.md', 'pcb', None, 'is not there'),
    ('old ZIP hash', 'hardware-a0.8/VERIFICATION.md', 'hand_zip', None, 'is not there'),
    ('stage count', 'hardware-a0.8/ASSEMBLY.md', 'base 34, 36,', 'base 33, 37,', 'Parts per stage'),
    ('missing test in the harness page', 'hardware-a0.8/harness/HARNESS.md', 'The 131 checks', 'The 130 checks', '131'),
    ('dead link', 'hardware-a0.8/BENCH.md', '](ASSEMBLY.md', '](ASSEMBLE.md', 'leads nowhere'),
    ('dead heading', 'hardware-a0.8/ASSEMBLY.md', 'BENCH.md#test-e-stack', 'BENCH.md#test-f-stack', 'no heading'),
    ('hold removed', 'hardware-a0.8/ORDER_SPECIFICATION.md', 'ORDER HOLD / NO-GO', 'Status', 'not stated at the top'),
    ('old sockets', 'docs/CONTEXT.md', 'Samtec SSQ sockets', 'Samtec ESQ sockets', 'the sockets are SSQ'),
    ('battery instruction', 'hardware-a0.8/BENCH.md', '\n', '\nConnect the battery to J12.\n', 'batteries are on hold'),
    ('old controller', 'docs/CONTEXT.md', 'a Waveshare ESP32-S3-Zero', 'a Waveshare ESP32-P4', 'the controller is the ESP32-S3-Zero'),
    ('release claim', 'docs/STATUS.md', 'It is a finished design under review.', 'It is released for production.', 'NO-GO'),
]


def self_test():
    good = 0
    for name, page, old, new, words in FAULTS:
        body = (ROOT / page).read_text(encoding='utf-8')
        if new is None:                          # a hash that no longer fits the file
            old, new = facts()[old], '0' * 64
        found = [p for p in check({page: body.replace(old, new, 1)})[0] if words in p] if old in body else []
        good += bool(found)
        print(f"{'PASS' if found else 'FAIL'} {name}")
    print(f"page-faults {'PASS' if good == len(FAULTS) else 'FAIL'}: {good}/{len(FAULTS)}")
    return good == len(FAULTS)


if __name__ == '__main__':
    problems, count = check()
    for p in problems:
        print('FAIL', p)
    print(f"pages {'FAIL' if problems else 'PASS'}: {len(problems)} problems, {count} links, numbers and lines")
    ok = not problems
    if '--self-test' in sys.argv:
        ok = self_test() and ok
    sys.exit(0 if ok else 1)
