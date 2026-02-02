import sys, os
print('cwd:', os.getcwd())
print('sys.path[0]:', sys.path[0])
print('listdir:', os.listdir('.'))
print('__init__ exists:', os.path.exists(os.path.join('processor','__init__.py')))
try:
    import processor
    print('imported processor:', processor)
except Exception as e:
    print('import error:', e)
