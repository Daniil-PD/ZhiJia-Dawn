"""Checked records. Legacy plain JSON is accepted after schema validation."""
import os,json,hashlib
from plan import upgrade

warnings={}

def credentials(pair):
    if type(pair)!=list or len(pair)!=2:raise ValueError('wifi')
    name,pw=pair
    if type(name)!=str or type(pw)!=str or not 1<=len(name.encode())<=32 or (pw and not 8<=len(pw.encode())<=63):
        raise ValueError('wifi')
    return pair

def deadline(n):
    if type(n)!=int or n<0:raise ValueError('deadline')
    return n

def profile(value):
    if (type(value)!=list or len(value)!=2 or type(value[0])!=int
            or value[0] not in (0,1,2) or type(value[1])!=int
            or not 1<=value[1]<=(255 if value[0]==0 else 127)):
        raise ValueError('profile')
    return value

checks={'profile':profile,'schedule':upgrade,'wifi':credentials,'until':deadline}

def read(name,suffix):
    path=name+suffix
    if os.stat(path)[6]>2048:raise ValueError('size')
    with open(path) as f:data=json.load(f)
    if type(data)==dict and 'payload' in data:
        raw=data['payload']
        if hashlib.sha256(raw.encode()).digest().hex()!=data['sha256']:
            raise ValueError('checksum')
        data=json.loads(raw)
    return checks[name](data)

def load(name,default):
    damaged=False
    for suffix in ('','.old','.new'):
        try:
            data=read(name,suffix)
            if suffix:warnings[name]='backup'
            return data
        except OSError as e:
            if not e.args or e.args[0]!=2:damaged=True
        except Exception:damaged=True
    if damaged:warnings[name]='invalid'
    return default

def save(name,value):
    checks[name](value)
    try:
        if read(name,'')==value:
            warnings.pop(name,None)
            return
        good=True
    except Exception:good=False
    raw=json.dumps(value)
    with open(name+'.new','w') as f:
        json.dump({'payload':raw,'sha256':hashlib.sha256(raw.encode()).digest().hex()},f)
    os.sync()
    if read(name,'.new')!=value:raise ValueError('verify')
    if not good and name=='schedule':
        try:read(name,'.old')
        except Exception:
            with open(name+'.old','w') as f:
                json.dump({'payload':raw,'sha256':hashlib.sha256(raw.encode()).digest().hex()},f)
            os.sync()
    if good:
        # Never rotate a damaged primary over a valid backup.
        os.rename(name,name+'.old')
    os.rename(name+'.new',name)
    os.sync()
    warnings.pop(name,None)
