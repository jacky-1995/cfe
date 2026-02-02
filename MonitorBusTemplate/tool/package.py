import os
import shutil


def package():
    """Placeholder packaging: collects python files into dist/ for simple bundling."""
    root = os.path.dirname(os.path.dirname(__file__))
    out = os.path.join(root, 'dist')
    if os.path.exists(out):
        shutil.rmtree(out)
    shutil.copytree(root, out, ignore=shutil.ignore_patterns('dist','__pycache__','*.pyc','*.log'))
    print('packaged to', out)
