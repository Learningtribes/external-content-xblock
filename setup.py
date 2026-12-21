"""Setup for External Content XBlock."""

import os

from setuptools import setup


def package_data(pkg, roots):
    """Declare all files under `roots` as package data for `pkg`."""
    data = []
    for root in roots:
        for dirname, _, files in os.walk(os.path.join(pkg, root)):
            for fname in files:
                data.append(os.path.relpath(os.path.join(dirname, fname), pkg))

    return {pkg: data}


setup(
    name='externality-xblock',
    version='0.2',
    description='External Web Content XBlock',
    license='MPL',
    python_requires='>=3.11',
    packages=[
        'externality',
    ],
    install_requires=[
        'Django>=4.2',
        'XBlock>=6.0',
        'web-fragments>=4.0',
    ],
    extras_require={
        'test': [
            'webob>=1.8,<2',
        ],
    },
    entry_points={
        'xblock.v1': [
            'externality = externality:ExternalContentXBlock',
        ]
    },
    package_data=package_data("externality", ["static", "public", "templates"]),
)