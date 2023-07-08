#!/usr/bin/env python3
# models.py

from flask_restplus import fields, marshal
import json

# https://flask-restplus.readthedocs.io/en/stable/marshalling.html
data_model = api.model('DataModel', {
    'Count': fields.String, 
    'Datetime': fields.String, 
    'Duration': fields.String, 
    'Items': {},
    'Map': {},
    'POP': fields.String,
    'Timestamp': fields.Integer,
})