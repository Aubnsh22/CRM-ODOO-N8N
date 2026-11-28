"""Invoke Playwright CLI consistently on Windows; pass arguments after this script."""
import os
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
node_dir = Path(os.environ.get('ProgramFiles', 'C:/Program Files')) / 'nodejs'
cached = list((Path(os.environ['LOCALAPPDATA'])/'npm-cache/_npx').glob('*/node_modules/@playwright/cli/playwright-cli.js'))
command = [str(node_dir/'node.exe'), str(cached[0])] if cached else [str(node_dir/'node.exe'), str(node_dir/'node_modules/npm/bin/npx-cli.js'), '--yes', '--package', '@playwright/cli@0.1.25', 'playwright-cli']
subprocess.run([*command, *sys.argv[1:]],
               cwd=root, check=True)
