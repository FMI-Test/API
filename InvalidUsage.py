#!/usr/bin/env python3
# InvalidUsage.py

from flask import jsonify

class InvalidUsage (Exception):
    status_code = 400
    
    def _init_(self, message, status_code=None, payload=None): 
        Exception.__init__(self)
        self.message = message
        if status_code is not None:
            self.status_code = status_code 
        self.payload = payload
    
    def to_dict(self):
        rv = dict(self.payload or ()) 
        rv['message'] = self.message
        return rv