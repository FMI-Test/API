#!/usr/bin/env python

import datetime

from datetime import date, datetime, timezone, timedelta
from utils import *

class CF:
    def __init__(self) -> None:
        pass
        
    def tdelta(self, **kwargs):
        return get_tdelta(get_dtutc(), **kwargs) # type: ignore

    def some_times(self):
        now = get_dtutc()
        return {
            'CreationTime' : self.tdelta(hours=24),
            'LastUpdatedTime' : self.tdelta(hours=12),
            'DeletionTime' : now,
            'LastCheckTimestamp': now,
        }
      
    def list_stacks(self):
        return {
            'StackSummaries': [
                {
                    'StackId': 'string',
                    'StackName': 'string',
                    'TemplateDescription': 'string',
                    'CreationTime': self.some_times()['CreationTime'],
                    'LastUpdatedTime': self.some_times()['LastUpdatedTime'],
                    'DeletionTime': self.some_times()['DeletionTime'],
                    'StackStatus': 'string',
                    'StackStatusReason': 'string',
                    'ParentId': 'string',
                    'RootId': 'string',
                    'DriftInformation': {
                        'StackDriftStatus': 'DRIFTED'',''IN_SYNC'',''UNKNOWN'',''NOT_CHECKED',
                        'LastCheckTimestamp': self.some_times()['DeletionTime']
                    }
                },
            ],
            'NextToken': 'string'
        }
    
    def describe_stacks(self):
        return {
            'Stacks': [
                {
                    'StackId': 'string',
                    'StackName': 'string',
                    'ChangeSetId': 'string',
                    'Description': 'string',
                    'Parameters': [
                        {
                            'ParameterKey': 'string',
                            'ParameterValue': 'string',
                            'UsePreviousValue': True,
                            'ResolvedValue': 'string'
                        },
                    ],
                    'CreationTime': self.some_times()['CreationTime'],
                    'LastUpdatedTime': self.some_times()['LastUpdatedTime'],
                    'DeletionTime': self.some_times()['DeletionTime'],
                    'RollbackConfiguration': {
                        'RollbackTriggers': [
                            {
                                'Arn': 'string',
                                'Type': 'string'
                            },
                        ],
                        'MonitoringTimeInMinutes': 123
                    },
                    'StackStatus': 'CREATE_IN_PROGRESS',
                    'StackStatusReason': 'string',
                    'DisableRollback': False,
                    'NotificationARNs': [
                        'string',
                    ],
                    'TimeoutInMinutes': 123,
                    'Capabilities': [
                        'CAPABILITY_IAM'
                    ],
                    'Outputs': [
                        {
                            'OutputKey': 'string',
                            'OutputValue': 'string',
                            'Description': 'string',
                            'ExportName': 'string'
                        },
                    ],
                    'RoleARN': 'string',
                    'Tags': [
                        {
                            'Key': 'string',
                            'Value': 'string'
                        },
                    ],
                    'EnableTerminationProtection': False,
                    'ParentId': 'string',
                    'RootId': 'string',
                    'DriftInformation': {
                        'StackDriftStatus': 'UNKOWN',
                        'LastCheckTimestamp': self.some_times()['LastCheckTimestamp']
                    }
                },
            ],
            'NextToken': 'string'
        }
    
    def deescribe_stack_events(self):
        return {
            'StackEvents': [
                {
                    'StackId': 'string',
                    'EventId': 'string',
                    'StackName': 'string',
                    'LogicalResourceId': 'string',
                    'PhysicalResourceId': 'string',
                    'ResourceType': 'string',
                    'Timestamp': get_dtutc(),
                    'ResourceStatus': 'CREATE_COMPLETE',
                    'ResourceStatusReason': 'string',
                    'ResourceProperties': 'string',
                    'ClientRequestToken': 'string',
                    'HookType': 'string',
                    'HookStatus': 'HOOK_IN_PROGRESS',
                    'HookStatusReason': 'string',
                    'HookInvocationPoint': 'PRE_PROVISION',
                    'HookFailureMode': 'FAIL'
                },
            ],
            'NextToken': 'string'
        }
    
    def list_stack_resources(self):
        return {
            'StackResourceSummaries': [
                {
                    'LogicalResourceId': 'string',
                    'PhysicalResourceId': 'string',
                    'ResourceType': 'string',
                    'LastUpdatedTimestamp': self.some_times()['LastUpdatedTimestamp'],
                    'ResourceStatus': 'CREATE_IN_PROGRESS',
                    'ResourceStatusReason': 'string',
                    'DriftInformation': {
                        'StackResourceDriftStatus': 'IN_SYNC',
                        'LastCheckTimestamp': self.some_times()['LastCheckTimestamp']
                    },
                    'ModuleInfo': {
                        'TypeHierarchy': 'string',
                        'LogicalIdHierarchy': 'string'
                    }
                },
            ],
            'NextToken': 'string'
        }
    # static
    def stack_status(self):
        return ['CREATE_COMPLETE', 'CREATE_FAILED', 'CREATE_IN_PROGRESS', 'DELETE_COMPLETE', 'DELETE_FAILED', 'DELETE_IN_PROGRESS', 'DELETE_SKIPPED', 'IMPORT_COMPLETE', 'IMPORT_IN_PROGRESS', 'IMPORT_ROLLBACK_COMPLETE', 'IMPORT_ROLLBACK_FAILED', 'IMPORT_ROLLBACK_IN_PROGRESS', 'REVIEW_IN_PROGRESS', 'ROLLBACK_COMPLETE', 'ROLLBACK_FAILED', 'ROLLBACK_IN_PROGRESS', 'UPDATE_COMPLETE', 'UPDATE_COMPLETE_CLEANUP_IN_PROGRESS', 'UPDATE_FAILED', 'UPDATE_IN_PROGRESS', 'UPDATE_ROLLBACK_COMPLETE', 'UPDATE_ROLLBACK_COMPLETE_CLEANUP_IN_PROGRESS', 'UPDATE_ROLLBACK_FAILED', 'UPDATE_ROLLBACK_IN_PROGRESS']

    def stack_drift_status(self):
        return ['DRIFTED','IN_SYNC','UNKNOWN','NOT_CHECKED']
    
    def capabilities(self):
        return ['CAPABILITY_IAM', 'CAPABILITY_NAMED_IAM', 'CAPABILITY_AUTO_EXPAND']

    def hook_statue(self):
        return ['HOOK_IN_PROGRESS','HOOK_COMPLETE_SUCCEEDED','HOOK_COMPLETE_FAILED','HOOK_FAILED']    

    def hook_faliure_mode(self):
        return ['FAIL','WARN']
    
    # https://medium.com/nerd-for-tech/cloudformation-status-transition-ea402050c7aa
    def status_transition(self):
        return {
            'CREATE_STACK': [
                ['CREATE_STACK', 'REVIEW_IN_PROGRESS', 'CREATE_IN_PROGRESS', 'CREATE_COMPLETE'],
                ['CREATE_STACK', 'REVIEW_IN_PROGRESS', 'CREATE_IN_PROGRESS', 'CREATE_FAILED'],
                ['CREATE_STACK', 'REVIEW_IN_PROGRESS', 'ROLLBACK_IN_PROGRESS','ROLLBACK_COMPLETE'],
                ['CREATE_STACK', 'REVIEW_IN_PROGRESS', 'ROLLBACK_IN_PROGRESS','ROLLBACK_FAILED'],
            ],
            'IMPORT_STACK': [
                ['IMPORT_STACK', 'REVIEW_IN_PROGRESS', 'IMPORT_IN_PROGRESS', 'IMPORT_COMPLETE'],
                ['IMPORT_STACK', 'REVIEW_IN_PROGRESS', 'IMPORT_IN_PROGRESS', 'IMPORT_FAILED'],
                ['IMPORT_STACK', 'REVIEW_IN_PROGRESS', 'IMPORT_ROLLBACK_IN_PROGRESS','IMPORT_ROLLBACK_COMPLETE'],
                ['IMPORT_STACK', 'REVIEW_IN_PROGRESS', 'IMPORT_ROLLBACK_IN_PROGRESS','IMPORT_ROLLBACK_FAILED'],
            ],
            'UPDATE_STACK': [ # CHANGE_SET
                ['UPDATE_STACK', 'REVIEW_IN_PROGRESS', 'UPDATE_IN_PROGRESS', 'UPDATE_COMPLETE_CLEANUP_IN_PROGRESS', 'UPDATE_COMPLETE'],
                ['UPDATE_STACK', 'REVIEW_IN_PROGRESS', 'UPDATE_IN_PROGRESS', 'UPDATE_COMPLETE_CLEANUP_IN_PROGRESS', 'UPDATE_ROLLBACK_IN_PROGRESS', 'UPDATE_ROLLBACK_FAILED'],
                ['UPDATE_STACK', 'REVIEW_IN_PROGRESS', 'UPDATE_IN_PROGRESS', 'UPDATE_COMPLETE_CLEANUP_IN_PROGRESS', 'UPDATE_ROLLBACK_IN_PROGRESS', 'UPDATE_ROLLBACK_COMPLETE_CLEANUP_IN_PROGRESS','ROLLBACK_COMPLETE'],
                ['UPDATE_STACK', 'REVIEW_IN_PROGRESS', 'UPDATE_IN_PROGRESS', 'UPDATE_ROLLBACK_IN_PROGRESS', 'UPDATE_ROLLBACK_FAILED'],
                ['UPDATE_STACK', 'REVIEW_IN_PROGRESS', 'UPDATE_IN_PROGRESS', 'UPDATE_ROLLBACK_IN_PROGRESS', 'UPDATE_ROLLBACK_COMPLETE_CLEANUP_IN_PROGRESS','ROLLBACK_COMPLETE'],
                ['UPDATE_STACK', 'REVIEW_IN_PROGRESS', 'UPDATE_IN_PROGRESS', 'UPDATE_ROLLBACK_IN_PROGRESS', 'UPDATE_ROLLBACK_COMPLETE_CLEANUP_IN_PROGRESS','UPDATE_ROLLBACK_FAILED'],
                ['UPDATE_STACK', 'REVIEW_IN_PROGRESS', 'UPDATE_IN_PROGRESS', 'UPDATE_FAILED'],
            ],
            'DELETE_STACK': [
                ['DELETE_STACK', 'REVIEW_IN_PROGRESS', 'DELETE_IN_PROGRESS', 'DELETE_COMPLETE'],
                ['DELETE_STACK', 'REVIEW_IN_PROGRESS', 'DELETE_IN_PROGRESS', 'DELETE_FAILED'],
                ['DELETE_STACK', 'REVIEW_IN_PROGRESS', 'DELETE_IN_PROGRESS', 'DELETE_SKIPPED'],
            ],
        }

        keys = []
        for key in data:
            keys.append(key)
        
        return data[keys[random.randint(0, len(keys) - 1)]]

