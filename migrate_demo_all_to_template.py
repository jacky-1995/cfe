import os
import shutil

SRC = r"d:\jacky\CFE\MonitorBusDemo"
DST = r"d:\jacky\CFE\MonitorBusTemplate"
INCLUDE_DIRS = ('controller','handler','protocol','processor','view','util','bean')
copy_count = 0
errors = []

for root, dirs, files in os.walk(SRC):
    rel = os.path.relpath(root, SRC)
    parts = rel.split(os.sep)
    if parts[0] not in INCLUDE_DIRS:
        continue
    dst_dir = os.path.join(DST, rel)
    os.makedirs(dst_dir, exist_ok=True)
    for f in files:
        if not f.endswith('.py'):
            continue
        src_file = os.path.join(root, f)
        dst_file = os.path.join(dst_dir, f)
        try:
            shutil.copy2(src_file, dst_file)
            copy_count += 1
        except Exception as e:
            errors.append((src_file, str(e)))

print(f'Copied {copy_count} files.')
if errors:
    print('Errors:')
    for s,e in errors:
        print(s, '->', e)
