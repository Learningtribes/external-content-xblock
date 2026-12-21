"""Test helpers for externality XBlock unit tests."""

import json
from unittest.mock import Mock

from webob import Request
from xblock.field_data import DictFieldData
from xblock.test.tools import TestRuntime

from externality.externality import ExternalContentXBlock


def make_request(body='', method='POST'):
    request = Request.blank('/')
    if body:
        request.body = body.encode('utf-8')
    request.method = method
    return request


def json_post(handler_name, block, payload):
    response = block.handle(handler_name, make_request(json.dumps(payload)))
    return json.loads(response.body.decode('utf-8')), response.status_code


def make_block(field_data=None):
    runtime = TestRuntime()
    runtime.publish = Mock()
    usage_id = 'block-v1:org+course+run+type@externality+block@externality1'
    return ExternalContentXBlock(
        runtime,
        DictFieldData(field_data or {}),
        usage_id,
    )