#!/usr/bin/env python3
# oas-slicer-api-enhancer.py

from datetime import datetime, timedelta
from dateutil.parser import parse 

import datetime
import dateutil.parser as dp
import json
import oas
import os
import requests

def utc_now():
    return datetime.datetime.utcnow().isoformat()+'Z'

def utc_now_tz():
    return datetime.datetime. utcnow().replace(tzinfo=datetime.timezone.utc).isoformat()

def local_time():
    return datetime.datetime.now().isoformat()

def dt2ts(dt):
    return dp.parse(dt).strftime('%s.%f')

def dt_diff(start, end):
    return float(dt2ts (end))-float (dt2ts (start))

def read_json_file(file):
    try:
        with open(file) as f:
            res = json. load (f)
    except Exception as e:
        print(file+' Read Error: '+str(e))
    res = {}

    return res


start = utc_now()
schema = 'http://'
host = 'localhost:5100'
basePath = '/gr2/api/tar'
fullPath = schema+host+basePath
url = fullPath+'/swagger.json'
baseHttp = fullPath
baseHttps = fullPath.replace('http://', 'https://')
path = os.path.dirname(os.path.abspath(__file__))

r = requests.get(url)
obj = r.json()
obj['tags'] = read_json_file(path+'/oas/tags.json')
obj['schemes'] = read_json_file(path+'/oas/schemes.json')
obj['externalDocs'] = read_json_file(path+'/oas/externalDocs.json') 
obj['definitions'] = read_json_file(path+'/oas/definitions.json')

if 'host' not in obj:
    obj ['host'] = host

i = 0
res = {
    'total_items':0, 
    'items': []
}
resTxt = ''

verbs = ['get', 'post', 'put', 'delete'] 
tagsCounter = {}

for p in obj['paths']:
    oo = obj ['paths'][p]
    for v in verbs:
        if v in oo and 'description' in oo[v]:
            i = i + 1
            spc = ''
            while len(spc)+len(str(i))<6:
                spc = ' '+spc
            description= oo[v]['description'] 
            summary = oo[v]['description']
            tag = p[1:].replace('','').replace('}','')
            tag = tag.split('/')[0] if len(tag.split('/'))>1 else 'default'
            if p in ['/{pop}']:
                tag = 'pop'
            if p in ['/title-map-data', '/uplynk-account','/pops', '/oas','/endpoints', '/uplynk-accounts']: 
                tag = 'default'
            if '.' in summary:
                summary= summary.split('.')[0]
            if '\n' in summary:
                summary= summary.split('\n')[-1]
            resTxt = resTxt+spc+str(i)+'. '+tag+' '+v.upper()+' '+p+' | '+summary+'\n'
            res ['items'].append({'Verb':v.upper(), 'Path':p, 'Description': description, 'Summary': summary, 'Tag': tag})
            obj['paths'][p][v]['summary'] = summary
            obj ['paths'][p][v]['tags'] = [tag]
            if tag not in tagsCounter: 
                tagsCounter[tag] = 1
            else:
                tagsCounter[tag] = tagsCounter[tag] + 1           

res['total_items'] = len(res ['items'])
#print(json.dumps (obj, default=str, indent=2, separators=(',', ':')))
print(resTxt)

end = utc_now()

print('Datetime ------------------------------------------------------------------')
print('UTC Start ................', start)
print('UTC End ..................', end)
print('Local Time ...............', local_time())
print('UTC Start TS .............', dt2ts (start))
print('UTC End TS ...............', dt2ts(end))
print('UTC End - UTC Start ......', dt_diff(start, end))
print('Tags ----------------------------------------------------------------------')

print(json.dumps(obj['tags'], default=str, indent=2, separators=(',', ': ')))
print('Tagged Operations Summary -------------------------------------------------')
print(json.dumps(tagsCounter, default=str,indent=2, separators=(',', ':')))
res_file = 'swagger.json'
print('Updatting '+res_file)
try:
    with open(res_file, 'w') as f:
        json.dump(obj, f, default=str,indent=2, separators=(',', ':'))
except Exception as e:
    print('Write exception for '+res_file)
    print(str(e))
