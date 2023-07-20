# Flask Restplus API

# Install AWS CLI V2
[Install AWS CLI V2](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html) 

## Install Boto3
[Install Boto3](https://boto3.amazonaws.com/v1/documentation/api/latest/guide/quickstart.html)  

## Setup Virtual Environemnt

```bash
# OSX
python -m pip install --user virtualenv # osx
sudo pip install --upgrade virtualenv 
pip install virtualenv
python -m venv venv
source venv/bin/activate
pip install --upgrade pip
sudo pip install -r requirements.txt

# check venv
pip -V

# activate venv
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# deactivate venv
deactivate

# Check System aliases
alias
```
# Versions
pip freeze | egrep 'Flask|flask|Werk|its|Jinja|jmespath|MarkupSafe|virtual|util|py|Py' 

# Run app
pyhton wsgi.py

# TODO:
# Done: update utils.py isLocal()
# Done: update utils.py with arg parser
```