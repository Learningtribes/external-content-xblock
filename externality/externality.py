"""
When creating a course in Studio, it is possible to integrate content
from external tools such as Genially, Articulate, Padlet ... and many more.
Right now, you should copy and paste an iframe code or create it by
yourself (in HTML format) on a text or Raw HTML component.
"""

import logging

from django.template import Context, Template
from xblock.core import XBlock
from xblock.exceptions import JsonHandlerError
from xblock.fields import String, Scope
from xblock.fragment import Fragment

from .config import SUPPORTED_EXTERNAL_RESOURCES, SupportedExternalResources
from .resources import resource_string


log = logging.getLogger(__name__)


class ExternalContentXBlock(XBlock):
    """XBlock module of External Web Content Editor / Publisher."""

    display_name = String(
        help='The name of the component seen by the learners.',
        display_name='Display Name',
        default='External Web Content',
        scope=Scope.settings,
    )

    iframe_url = String(
        display_name='iFrame Code',
        help='Paste here your iFrame Code from the authoring tool, {link_start}more...{link_end}',
        default="",
        scope=Scope.settings,
    )

    has_author_view = True

    def render_template(self, template_path, context=None):
        """Evaluate a template by resource path, applying the provided context."""
        SupportedExternalResources.assign_externality_handle(self)
        template = Template(resource_string(template_path))
        return template.render(Context(context or {}))

    def xblock_field_list(self, field_names):
        """Handy helper for getting a dictionary of fields."""
        xblock = self
        return [
            {
                'name': field,
                'value': getattr(xblock, field),
                'help': getattr(xblock.__class__, field).help,
                'display_name': getattr(xblock.__class__, field).display_name,
                'type': type(getattr(xblock.__class__, field)).__name__,
            }
            for field in field_names
        ]

    def student_view(self, context=None):
        """Primary learner view."""
        frag = Fragment()
        frag.add_content(
            self.render_template(
                'templates/html/externality.html',
                {
                    'self': self,
                    'fields': self.xblock_field_list(['display_name', 'iframe_url']),
                    'display_name': self.display_name,
                },
            )
        )
        frag.add_css(resource_string('static/css/externality.css'))
        frag.add_javascript(resource_string('static/js/src/externality.js'))
        frag.initialize_js('ExternalContentXBlock')
        return frag

    def author_view(self, context=None):
        """View of Studio Courses page."""
        frag = Fragment()
        if self.iframe_url:
            template_context = {
                'self': self,
                'fields': self.xblock_field_list(['display_name', 'iframe_url']),
            }
        else:
            template_context = {
                'self': self,
                'external_resources': SUPPORTED_EXTERNAL_RESOURCES,
                'usd_svg': resource_string('static/images/dollar.svg'),
            }
        frag.add_content(
            self.render_template('templates/html/author_externality.html', template_context)
        )
        frag.add_css(resource_string('static/css/externality.css'))
        frag.add_javascript(resource_string('static/js/src/externality.js'))
        frag.initialize_js('ExternalContentXBlock')
        return frag

    def studio_view(self, context=None):
        """Studio edit view with custom form."""
        frag = Fragment()
        frag.add_content(
            self.render_template(
                'templates/html/studio-externality.html',
                {'self': self, 'fields': self.xblock_field_list(['display_name', 'iframe_url'])},
            )
        )
        frag.add_css(resource_string('static/css/externality.css'))
        frag.add_javascript(resource_string('static/js/src/studio-externality.js'))
        frag.initialize_js('StudioExternalContentXBlock')
        return frag

    @XBlock.json_handler
    def publish_completion(self, data, dispatch):  # pylint: disable=unused-argument
        """
        Entry point for completion for student_view.

        Parameters:
            data: JSON dict with key "completion" (float in [0.0, 1.0])
            dispatch: Ignored.
        """
        completion_service = self.runtime.service(self, 'completion')

        if completion_service is None:
            raise JsonHandlerError(500, "No completion service found")
        if not completion_service.completion_tracking_enabled():
            raise JsonHandlerError(404, "Completion tracking is not enabled and API calls are unexpected")
        if not isinstance(data['completion'], (int, float)):
            message = "Invalid completion value {}. Must be a float in range [0.0, 1.0]"
            raise JsonHandlerError(400, message.format(data['completion']))
        if not 0.0 <= data['completion'] <= 1.0:
            message = "Invalid completion value {}. Must be in range [0.0, 1.0]"
            raise JsonHandlerError(400, message.format(data['completion']))

        self.runtime.publish(self, "completion", data)
        return {'result': 'ok'}

    @XBlock.json_handler
    def studio_submit(self, submissions, suffix=''):
        del suffix
        if submissions['iframe_url'] == "":
            return {
                'result': 'error',
                'message': 'You should give a valid URL',
            }
        log.info('Received submissions: %s', submissions)
        self.display_name = submissions['display_name']
        self.iframe_url = submissions['iframe_url']
        return {'result': 'success'}

    @staticmethod
    def workbench_scenarios():
        """A canned scenario for display in the workbench."""
        return [
            (
                "ExternalContentXBlock",
                """<externality/>
             """,
            ),
            (
                "Multiple ExternalContentXBlock",
                """<vertical_demo>
                <externality/>
                <externality/>
                <externality/>
                </vertical_demo>
             """,
            ),
        ]