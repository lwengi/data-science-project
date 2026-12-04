"""Validate input provenance, saved execution and the local submission deliverables."""
from pathlib import Path
from datetime import datetime, timezone
import csv
import hashlib
import json
import sys


ROOT = Path(__file__).resolve().parents[1]


def main():
    checks = []

    def check(name, passed, detail):
        checks.append({'check': name, 'passed': bool(passed), 'detail': detail})

    required = ['README.md', 'requirements.txt', 'config.json',
                'notebooks/CA_Earthquake_Improved.ipynb', 'docs/DATA_DICTIONARY.md',
                'docs/VISUAL_DESIGN_REVIEW.md', 'src/methodology_analysis.py',
                'src/run_analysis.py', 'results/analysis_report.html',
                'results/asia_pacific_comparison/analysis_report.html']
    missing = [name for name in required if not (ROOT/name).is_file()]
    check('Required local deliverables', not missing, {'missing': missing})
    entries = 0
    bad_sources = []
    for path in sorted((ROOT/'data/manifests').glob('*.json')):
        for row in json.loads(path.read_text()):
            entries += 1
            source = ROOT/row['relative_path']
            if not source.is_file():
                bad_sources.append({'file': row['relative_path'], 'issue': 'missing'})
                continue
            if hashlib.sha256(source.read_bytes()).hexdigest() != row['sha256']:
                bad_sources.append({'file': row['relative_path'], 'issue': 'SHA-256 mismatch'})
            expected = row.get('expected_count', row.get('expected_rows'))
            if expected is not None and row.get('downloaded_rows') != expected:
                bad_sources.append({'file': row['relative_path'], 'issue': 'manifest row mismatch'})
            if expected is not None and source.suffix == '.csv':
                with source.open(newline='', encoding='utf-8-sig') as stream:
                    actual = sum(1 for _ in csv.DictReader(stream))
                if actual != expected:
                    bad_sources.append({'file': row['relative_path'], 'issue': 'actual row mismatch'})
    check('Manifest input counts and SHA-256 hashes', entries == 140 and not bad_sources,
          {'manifest_entries': entries, 'issues': bad_sources})

    # Verify the five original California inputs and their legacy reference, too.
    source_manifest = json.loads((ROOT/'data/source_provenance.json').read_text())
    source_issues = []
    legacy_entries = source_manifest if isinstance(source_manifest, list) else source_manifest.get('files', [])
    for row in legacy_entries:
        relative = row.get('relative_path', row.get('path', row.get('file')))
        digest = row.get('sha256')
        if relative and digest:
            source = ROOT/relative.replace('\\', '/')
            if not source.is_file() or hashlib.sha256(source.read_bytes()).hexdigest() != digest:
                source_issues.append(relative)
    check('Original snapshot provenance', not source_issues,
          {'checked_entries': len(legacy_entries), 'issues': source_issues})

    notebook = json.loads((ROOT/'notebooks/CA_Earthquake_Improved.ipynb').read_text())
    code = [c for c in notebook['cells'] if c['cell_type'] == 'code']
    errors = [o.get('ename', 'error') for c in code for o in c.get('outputs', [])
              if o['output_type'] == 'error']
    counts = [c.get('execution_count') for c in code]
    images = sum('image/png' in o.get('data', {}) for c in code for o in c.get('outputs', []))
    execution = notebook.get('metadata', {}).get('execution_validation', {})
    check('Saved Notebook execution', len(code) == 55 and counts == list(range(1, 56)) and not errors,
          {'code_cells': len(code), 'errors': errors, 'inline_png_outputs': images,
           'execution_record': execution})
    reviews = [c for c in notebook['cells'] if c['cell_type'] == 'markdown'
               and c.get('metadata', {}).get('final_archive_design_review')]
    headings = ['01 — Effective visual design', '02 — Is it truthful?',
                '03 — Is it functional?', '04 — Is it beautiful?', '05 — Is it insightful?']
    incomplete = [c.get('metadata', {}).get('figure_path') for c in reviews
                  if not all(h in ''.join(c['source']) for h in headings)]
    review_paths = {c['metadata']['figure_path'] for c in reviews}
    pngs = set(str(p.relative_to(ROOT)) for directory in [ROOT/'results/figures',
                     ROOT/'results/asia_pacific_comparison/figures'] for p in directory.glob('*.png'))
    check('Twenty figure-specific five-question Markdown reviews',
          len(reviews) == 20 and review_paths == pngs and not incomplete,
          {'reviews': len(reviews), 'incomplete': incomplete,
           'uncovered_figures': sorted(pngs-review_paths)})
    missing_svgs = [p for p in pngs if not (ROOT/p).with_suffix('.svg').is_file()]
    check('PNG and SVG figure pairs', len(pngs) == 20 and not missing_svgs,
          {'png_figures': len(pngs), 'missing_svg': missing_svgs})
    record_counts = {}
    expected_counts = {
        'data/processed/earthquakes_clean.csv': 60332,
        'data/processed/california_region/usgs_comcat_1990_2023_m4_5.csv': 547,
        'data/processed/asia_pacific/usgs_comcat_1990_2023_m4_5.csv': 122507,
    }
    for name in expected_counts:
        with (ROOT/name).open(newline='', encoding='utf-8-sig') as stream:
            record_counts[name] = sum(1 for _ in csv.DictReader(stream))
    check('Cleaned snapshot record counts', record_counts == expected_counts, record_counts)
    unwanted = [str(p.relative_to(ROOT)) for p in ROOT.rglob('*') if p.is_file()
                 and any(part == '__MACOSX' or part == '.ipynb_checkpoints' or part == '__pycache__'
                         or part == '.DS_Store' or part.startswith('._') for part in p.relative_to(ROOT).parts)
                 and '.venv' not in p.relative_to(ROOT).parts]
    check('No submission cache or macOS metadata files', not unwanted, {'unwanted': unwanted})
    report = {
        'checked_at_utc': datetime.now(timezone.utc).isoformat(),
        'local_deliverables_passed': all(row['passed'] for row in checks),
        'public_github_repository': 'Excluded from this preparation; team must supply separately.',
        'checks': checks,
    }
    destination = ROOT/'docs/FINAL_ARCHIVE_VALIDATION.json'
    destination.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
    for row in checks:
        print(('PASS' if row['passed'] else 'FAIL') + ': ' + row['check'])
    print('Report:', destination)
    return 0 if report['local_deliverables_passed'] else 1


if __name__ == '__main__':
    sys.exit(main())
