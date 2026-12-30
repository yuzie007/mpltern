"""
Configuration for the order of gallery sections and examples.
Paths are relative to the conf.py file.
"""

from sphinx_gallery.sorting import ExplicitOrder, FileNameSortKey

# Gallery sections shall be displayed in the following order.
examples_order = [
    '../examples/introductory',
    '../examples/intermediate',
    '../examples/statistics',
    '../examples/axis_and_tick',
    '../examples/limits',
    '../examples/transforms',
    '../examples/triangle',
    '../examples/miscellaneous',
]

# Provide the following for use in conf.py
sectionorder = ExplicitOrder(examples_order)
subsectionorder = FileNameSortKey
