import importlib,os,sys
F={}
for m in ('spec1','spec2','spec3','spec4','spec5','spec6'):
    if os.path.exists(f'scripts/{m}.py'):
        M=importlib.import_module(m)
        F.update(getattr(M,'F2',{}));F.update({k:v for k,v in vars(M).items() if callable(v) and getattr(v,'__module__','')==m and not k.startswith('_')})
