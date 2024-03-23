#!/usr/bin/env python3

'''
Purpose: API call demo for request & response
'''

from utils import *

data = {
    'Requests': [
        {
            'Status': 'Denied',
            'Account': 1111,
            'Alias': 'AAAA',
            'SKU': 'A SKU',
            'BU': 'A BU',
            'Owners': [
                {
                    'FullName': 'John Due',
                    'SSO': 123,
                    'Title': 'John\'s title',
                    'Mail': 'john.due@domain.com'
                }
            ]
        },
        {
            'Status': 'Granted',
            'Account': 2222,
            'Alias': 'BBBB',
            'SKU': 'B SKU',
            'BU': 'B BU',
            'Owners': [
                {
                    'FullName': 'Jean Due',
                    'SSO': 456,
                    'Title': 'Jean\'s title',
                    'Mail': 'jean.due@domain.com'
                }
            ]
        },
        {
            'Status': 'Requested',
            'Account': 3333,
            'Alias': 'CCCC',
            'SKU': 'C SKU',
            'BU': 'C BU',
            'Owners': [
                {
                    'FullName': 'Jean Due',
                    'SSO': 456,
                    'Title': 'Jean\'s title',
                    'Mail': 'jean.due@domain.com'
                }
            ]
        }
    ],
    'Request': {
        'SSO': 222,
        'FullName': 'John Smith',
        'Datetime': iso8601Time()
    }
}


ppwide('Lambda response Demo')

printll('Lambda request / data / raw')
ppjson(data)
wline()

printll('Lambda response data / raw')
req = api_req(200, 'Denied', data)
ppjson(req)

printll('Lambda response data / api_res(res, full=True)')
res = api_res(req, full=True)
ppjson(res)

printll('Lambda response data / api_res(res, full=False)')
res = api_res(req, full=False)
ppjson(res)

printll('Lambda response data / json loads / format')
blue_green_dict_print(res['Request'], ' : ')
wline()

COLS = {
    '#': 5,
    'Status': 10,
    'Data': 50
}

print(
    justr('', COLS['#']),
    justl('Status', COLS['Status']),
    justl('Data', COLS['Data'])
)

wline()

for i, r in enumerate(res['Requests']):
    stat = r['Status']
    r.pop('Status')
    r.pop('Owners')

    if stat.lower() == 'granted':
        color = 'Green'

    if stat.lower() == 'denied':
        color = 'Red'

    if stat.lower() == 'requested':
        color = 'Yellow'

    print(
        justr(f'{i+1}.', COLS['#']),
        iColor(justl(stat, COLS['Status']), color),
        justl(r, COLS['Data'])
    )
