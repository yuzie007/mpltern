from sphinx_gallery.scrapers import matplotlib_scraper


def matplotlib_svg_scraper(block, block_vars, gallery_conf, **kwargs):
    """Save the figures in the gallery in the SVG format.

    https://sphinx-gallery.github.io/stable/advanced.html
    """
    return matplotlib_scraper(block, block_vars, gallery_conf, format='svg', **kwargs)
