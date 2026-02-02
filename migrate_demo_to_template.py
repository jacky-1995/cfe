import os
import shutil

SRC = r"d:\jacky\CFE\MonitorBusDemo"
DST = r"d:\jacky\CFE\MonitorBusTemplate"
EXCLUDE_DIRS = {'__pycache__'}
EXCLUDE_FILES = {'app_rc.py'}
MAX_SIZE = 200 * 1024  # skip files larger than 200KB

copy_count = 0
skipped = []

for root, dirs, files in os.walk(SRC):
    # relative path
    rel = os.path.relpath(root, SRC)
    # skip excluded dirs
    parts = rel.split(os.sep)
    if any(p in EXCLUDE_DIRS for p in parts):
        continue
    # only consider top-level target dirs
    if parts[0] not in ('controller', 'handler', 'protocol', 'processor', 'view'):
        continue
    # ensure destination dir
    dst_dir = os.path.join(DST, rel)
    os.makedirs(dst_dir, exist_ok=True)
    for f in files:
        if not f.endswith('.py'):
            continue
        if f in EXCLUDE_FILES:
            skipped.append(os.path.join(root,f))
            continue
        src_file = os.path.join(root, f)
        try:
            size = os.path.getsize(src_file)
            if size > MAX_SIZE:
                skipped.append(src_file)
                continue
        except Exception:
            pass
        dst_file = os.path.join(dst_dir, f)
        try:
            shutil.copy2(src_file, dst_file)
            copy_count += 1
        except Exception as e:
            skipped.append(src_file + ' -> ' + str(e))

print(f'Copied {copy_count} files. Skipped {len(skipped)} entries.')
for s in skipped[:30]:
    print('SKIP:', s)
if len(skipped) > 30:
    print('... and', len(skipped)-30, 'more skipped')
