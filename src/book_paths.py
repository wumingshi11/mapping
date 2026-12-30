"""Use a single Markdown directory as the input and PDF destination."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
config = ROOT / 'book-root.txt'
source = Path(config.read_text(encoding='utf-8-sig').strip()) if config.exists() else ROOT / 'output' / 'markdown'
if not source.is_absolute():
    source = ROOT / source
source = source.resolve()
if not (source / 'README.md').is_file():
    raise FileNotFoundError(source / 'README.md')
extra = [(source / 'reading' / f'{i}.md').is_file() for i in range(11, 15)]
if any(extra) and not all(extra):
    raise ValueError('附录文件不完整，请核对 reading/11.md 至 14.md')
has_appendix = all(extra)
pdf = source / '三维重建与混合建图.pdf'
