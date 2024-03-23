#!/usr/bin/env python

import random
from cf import *
from utils import *


### initiate
#  https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/using-cfn-listing-event-history.html

cf = CF()

iEvents = cf.stack_status() # type: ignore

iTypes = [
    'AWS::CloudFormation::Stack',
    'AWS::IAM::Role',
    'AWS::S3::Bucket',
    'AWS::Lambda:Function'
]

iIds = [
    'my-stack',
    'test-stack',
    'foo-stack',
    'bar-stack'
]

iKeys = {
    'EventId': 'Event',
    'ResourceType': 'Type',
    'LogicalResourceId': 'Resource',
    'ResourceStatus': 'Status',
    'Timestamp': 'TS', 
    'StackName': 'Stack',
    # 'StackId': 'StackId',
    'ResourceStatusReason': 'Reason',
}

'''
aws cloudformation list-stacks \
    --stack-status-filter CREATE_COMPLETE

aws cloudformation describe-stacks \
    --stack-name myteststack

aws cloudformation describe-stack-events \
    --stack-name myteststack

aws cloudformation list-stack-resources \
    --stack-name myteststack
'''
COLORED = True
res = {'Events': []}
iRange = 10

iPath = [
    'CREATE_STACK',
    'UPDATE_STACK',
    'DELETE_STACK',
    'IMPORT_STACK',
]
iStatus = cf.status_transition()
iPathIndex = 0
mi = MyIndex(levels=2)
for action in iPath:
    ppwide(f'{mi.set(0)}. {action}')
    tStates = []
    for obj in iStatus[action]:
        for sObj in obj: 
            if sObj not in tStates: tStates.append(sObj)
        print(f'  {mi.set(1)}. {textwrap.fill(str(obj), width=90, subsequent_indent=" "*8)}')
    
    print()
    print(
        iColor(f'{len(tStates)} Unique States:', 'Green'), 
        textwrap.fill(str(tStates), 74, subsequent_indent=' '*8, break_on_hyphens=False)
    )
    print()

# sysExit('Done!')

res = []
for i in range(iRange):
    iRand = random.randrange(start=1, stop=5)
    ts = get_tdelta(get_dtutc(), hours=iRand) # type: ignore
    myStatus = iStatus[iPath[iPathIndex]][iRand-1]
    StackName = iIds[rand(0, len(iIds)-1)] + '-' + str(i)
    rs = {
        'StackName': StackName,
        'StackStatus': myStatus[-1],
        'TemplateDescription': lorem.sentence(),
        'ResourceType': iTypes[rand(0, len(iTypes)-1)],
        'LogicalResourceId': StackName,
        'ResourceStatus': myStatus,
        'Timestamp': ts,
        'ResourceStatusReason': lorem.sentence(),
    }
    res.append(rs)

printll('Result')
ppjson(res)
