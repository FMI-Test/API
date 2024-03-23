#!/usr/bin/env python
# wsgi.py 

# Activate venv:
# source ./venv/bin/activate

from utils import *
from app import * 

if __name__ == "__main__":
    if isLocal(): 
        app.run(debug=True)
    else:
        app.run()
