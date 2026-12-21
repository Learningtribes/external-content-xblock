"""Unit tests for ExternalContentXBlock."""

import json
import unittest
import warnings
from unittest.mock import Mock

from web_fragments.fragment import Fragment

from tests.utils import json_post, make_block, make_request


class ExternalContentXBlockTest(unittest.TestCase):
    def setUp(self):
        super().setUp()
        self.block = make_block({
            'display_name': 'Test External',
            'iframe_url': '<iframe src="https://example.com"></iframe>',
        })

    def test_student_view_returns_web_fragment(self):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always', DeprecationWarning)
            fragment = self.block.student_view()

        self.assertIsInstance(fragment, Fragment)
        self.assertIn('externalityxblock_block', fragment.body_html())
        self.assertIn('Test External', fragment.body_html())
        self.assertIn('https://example.com', fragment.body_html())
        resource_data = ''.join(
            resource.data or '' for resource in fragment.resources if resource.data
        )
        self.assertIn('ExternalContentXBlock', resource_data)
        self.assertIn('externalityxblock_block', resource_data)
        deprecation_sources = {
            getattr(w.category, '__name__', str(w.category))
            for w in caught
            if issubclass(w.category, DeprecationWarning)
        }
        self.assertEqual(deprecation_sources, set())

    def test_author_view_with_iframe_renders_embed(self):
        fragment = self.block.author_view()
        self.assertIn('https://example.com', fragment.body_html())

    def test_author_view_without_iframe_lists_providers(self):
        block = make_block({'display_name': 'Empty', 'iframe_url': ''})
        fragment = block.author_view()
        body = fragment.body_html()
        self.assertIn('Canva', body)
        self.assertIn('Genially', body)

    def test_studio_view_includes_edit_form(self):
        fragment = self.block.studio_view()
        self.assertEqual(fragment.js_init_fn, 'StudioExternalContentXBlock')
        self.assertIn('iframe_url', fragment.body_html())

    def test_studio_submit_rejects_empty_iframe(self):
        payload, status = json_post('studio_submit', self.block, {
            'display_name': 'Name',
            'iframe_url': '',
        })
        self.assertEqual(status, 200)
        self.assertEqual(payload['result'], 'error')

    def test_studio_submit_persists_fields(self):
        payload, status = json_post('studio_submit', self.block, {
            'display_name': 'Updated',
            'iframe_url': '<iframe src="https://updated.example"></iframe>',
        })
        self.assertEqual(status, 200)
        self.assertEqual(payload['result'], 'success')
        self.assertEqual(self.block.display_name, 'Updated')
        self.assertIn('updated.example', self.block.iframe_url)

    def test_publish_completion_without_service(self):
        self.block.runtime.service = Mock(return_value=None)
        response = self.block.handle(
            'publish_completion',
            make_request(json.dumps({'completion': 1.0})),
        )
        self.assertEqual(response.status_code, 500)

    def test_publish_completion_when_tracking_disabled(self):
        completion_service = Mock()
        completion_service.completion_tracking_enabled.return_value = False
        self.block.runtime.service = Mock(return_value=completion_service)
        response = self.block.handle(
            'publish_completion',
            make_request(json.dumps({'completion': 1.0})),
        )
        self.assertEqual(response.status_code, 404)

    def test_publish_completion_rejects_invalid_value(self):
        completion_service = Mock()
        completion_service.completion_tracking_enabled.return_value = True
        self.block.runtime.service = Mock(return_value=completion_service)
        response = self.block.handle(
            'publish_completion',
            make_request(json.dumps({'completion': 'bad'})),
        )
        self.assertEqual(response.status_code, 400)

    def test_publish_completion_publishes_event(self):
        completion_service = Mock()
        completion_service.completion_tracking_enabled.return_value = True
        self.block.runtime.service = Mock(return_value=completion_service)
        payload, status = json_post('publish_completion', self.block, {'completion': 0.5})
        self.assertEqual(status, 200)
        self.assertEqual(payload, {'result': 'ok'})
        self.block.runtime.publish.assert_called_once_with(
            self.block, 'completion', {'completion': 0.5}
        )


if __name__ == '__main__':
    unittest.main()