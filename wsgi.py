#!/usr/bin/env python3
# wsgi.py 

# Activate venv:
# source ./venv/bin/activate

from app import * 

if __name__ == "__main__":
    if isLocal(): 
        app.run(debug=True)
    else:
        app.run()
