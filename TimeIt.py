#!/usr/bin/env python3
# TimeIt.py 

import base64
import datetime
import json
import sys
import time
import unicodedata

from datetime import datetime, timedelta 
from os import path

class TimeIt:

    def _init_(self): 
        self.start = time.time()
        self.data = [{'Desc': 'Timer Start', 'Took': 0, 'TS': self.start}]
        self.debug = True if (len(sys.argv)>1 and sys.argv[1] == 'debug') else False

    def myPrint(self, data=''):
        if self.debug: print(data)

    def set(self, desc='Timer'):
        rs = sorted(self.data, key=lambda x: (x['TS']))
        count = len(self.data)
        ts= time.time()
        to = self.data [count-1] ['TS']
        took = str(round ((ts - to) * 1000,3))
        self.data.append({'Desc': str(desc), 'Took': took, 'TS':ts})
        return took
    
    def toLen(self,s,l,d=' ',a='r'):
        """
        s=character/number
        l-length
        d=repeated character
        a=alignment r gor right and anything else for left
        """
        c = str(s)
        while len(c)<l:
            c = d + c if a=='r' else c + d
        return c

    def get(self, out=False):
        rs = sorted(self.data, key=lambda x: (x['TS']))
        total = rs[len (rs)-1] ['TS'] - rs[0]['TS']
        self.myPrint(self.toLen('TS',25,' ')+self.toLen('Took ms',10,)+'      Desc')
        self.myPrint(self.toLen('-',73,'-'))
        for r in rs:
            self.myPrint(self.toLen(r['TS'],25)+self.toLen(r['Took'], 10)+'      '+r['Desc'])
        self.myPrint(self.toLen('-',73,'-'))
        self.myPrint('Took ms : '+str(total*1000))
        
        return self.data
