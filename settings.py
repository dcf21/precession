# settings.py
# -*- coding: utf-8 -*-
#
# The python script in this file makes the various parts of a precession
# planisphere.
#
# Copyright (C) 2014-2027 Dominic Ford <https://dcford.org.uk/>
#
# This code is free software; you can redistribute it and/or modify it under
# the terms of the GNU General Public License as published by the Free Software
# Foundation; either version 2 of the License, or (at your option) any later
# version.
#
# You should have received a copy of the GNU General Public License along with
# this file; if not, write to the Free Software Foundation, Inc., 51 Franklin
# Street, Fifth Floor, Boston, MA  02110-1301, USA

# ----------------------------------------------------------------------------

"""
Define a common command-line interface which is shared between all the scripts.
"""

import argparse

from typing import Dict, Union


def fetch_command_line_arguments(default_filename: str = '',
                                 allow_southern: bool = False) -> Dict[str, Union[str, bool]]:
    """
    Read input parameters from the command line

    :param default_filename:
        The filename to use for the output, without a file type suffix, if none is specified on the command line.
    :param allow_southern:
        Boolean flag indicating whether to offer the command-line option <--southern>. This should only be set by
        scripts whose output is different for the northern and southern hemispheres.
    :return:
        Dictionary of command-line arguments
    """

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--format', dest='img_format', choices=["pdf", "png", "svg"], default="png",
                        help="The image format to create.")
    parser.add_argument('--output', dest='filename', default=default_filename,
                        help="Filename for output, without a file type suffix.")
    parser.add_argument('--theme', dest='theme', choices=["default", "dark"], default="default",
                        help="Color theme to be used in the precession planisphere.")
    if allow_southern:
        parser.add_argument('--southern', dest='southern', action='store_true',
                            help="Render this component for the southern hemisphere, rather than the northern.")
    parser.set_defaults(southern=False)
    args = parser.parse_args()

    return {
        "img_format": args.img_format,
        "filename": args.filename,
        "theme": args.theme,
        "southern": args.southern
    }
