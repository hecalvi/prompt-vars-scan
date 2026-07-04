'''Extract and check prompt template variables.'''
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

VAR_RE = re.compile(r'[{][{][ ]*([A-Za-z_][A-Za-z0-9_]*)[ ]*[}][}]')


@dataclass
class ScanResult:
    path: Path
    declared: set[str] = field(default_factory=set)
    references: dict[str, list[int]] = field(default_factory=dict)

    @property
    def unused(self) -> list[str]:
        return sorted(self.declared.difference(self.references))

    @property
    def undeclared(self) -> list[str]:
        if not self.declared:
            return []
        return sorted(set(self.references).difference(self.declared))

    @property
    def has_issues(self) -> bool:
        return bool(self.unused or self.undeclared)


def _clean_name(raw: str) -> str | None:
    token = raw.strip().strip(chr(39)).strip(chr(34))
    if not token:
        return None
    if not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', token):
        return None
    return token


def split_front_matter(text: str) -> tuple[str, str, int]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != '---':
        return '', text, 0
    for index in range(1, len(lines)):
        if lines[index].strip() == '---':
            front = chr(10).join(lines[1:index])
            body = chr(10).join(lines[index + 1:])
            return front, body, index + 1
    return '', text, 0


def parse_declared(front: str) -> set[str]:
    names: set[str] = set()
    in_vars = False
    for raw in front.splitlines():
        stripped = raw.strip()
        if stripped.startswith('vars:'):
            rest = stripped[5:].strip()
            in_vars = True
            if rest.startswith('[') and rest.endswith(']'):
                for part in rest[1:-1].split(','):
                    name = _clean_name(part)
                    if name:
                        names.add(name)
                in_vars = False
            continue
        if not in_vars:
            continue
        if not stripped:
            continue
        if stripped.startswith('- '):
            name = _clean_name(stripped[2:])
            if name:
                names.add(name)
            continue
        if raw[:1] not in (' ', chr(9)):
            in_vars = False
    return names


def scan_text(text: str, path: Path) -> ScanResult:
    front, body, offset = split_front_matter(text)
    result = ScanResult(path=path, declared=parse_declared(front))
    for line_number, line in enumerate(body.splitlines(), start=offset + 1):
        for match in VAR_RE.finditer(line):
            result.references.setdefault(match.group(1), []).append(line_number)
    return result


def scan_paths(paths: Iterable[Path]) -> list[ScanResult]:
    results: list[ScanResult] = []
    for path in paths:
        results.append(scan_text(path.read_text(encoding='utf-8'), path))
    return results


def format_text(results: Iterable[ScanResult]) -> str:
    lines: list[str] = []
    for result in results:
        for name in result.unused:
            lines.append(f'{result.path}: unused: {name}')
        for name in result.undeclared:
            locations = result.references.get(name, [])
            where = ', '.join(str(line) for line in locations)
            lines.append(f'{result.path}: undeclared: {name} (line {where})')
    return chr(10).join(lines)


def format_json(results: Iterable[ScanResult]) -> str:
    import json
    payload = []
    for result in results:
        payload.append({
            'path': str(result.path),
            'declared': sorted(result.declared),
            'referenced': sorted(result.references),
            'unused': result.unused,
            'undeclared': result.undeclared,
        })
    return json.dumps(payload, indent=2, sort_keys=True)


def has_issues(results: Iterable[ScanResult]) -> bool:
    return any(result.has_issues for result in results)
