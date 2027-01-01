#!/usr/bin/python3
# holder.py
# -*- coding: utf-8 -*-
#
# The python script in this file makes the various parts of a precession
# planisphere.
#
# Copyright (C) 2014-2027 Dominic Ford <https://dcford.org.uk/>
#
# This code is free software; you can redistribute it and/or modify it under
# the terms of the GNU General Public License as published by the Free Software
# Foundation; either version 3 of the License, or (at your option) any later
# version.
#
# You should have received a copy of the GNU General Public License along with
# this file; if not, write to the Free Software Foundation, Inc., 51 Franklin
# Street, Fifth Floor, Boston, MA  02110-1301, USA

# ----------------------------------------------------------------------------

"""
Render the holder for the precession planisphere.
"""

from math import pi, sin, cos, atan2, asin, hypot
from numpy import arange
from typing import Dict, List, Tuple

from constants import radius, transform, pos
from constants import unit_deg, unit_rev, unit_cm, unit_mm, inclination_ecliptic, r_1, r_2, fold_gap, \
    central_hole_size, line_width_base
from graphics_context import BaseComponent, GraphicsContext
from settings import fetch_command_line_arguments
from text import text


class Holder(BaseComponent):
    """
    Render the holder for the precession planisphere.
    """

    def default_filename(self) -> str:
        """
        Return the default filename to use when saving this component.
        """
        return "holder"

    def bounding_box(self, settings: dict) -> Dict[str, float]:
        """
        Return the bounding box of the canvas area used by this component.

        :param settings:
            A dictionary of settings required by the renderer.
        :return:
         Dictionary with the elements 'x_min', 'x_max', 'y_min' and 'y_max' set
        """

        h: float = r_1 + fold_gap

        return {
            'x_min': -r_1 - 4 * unit_mm,
            'x_max': r_1 + 4 * unit_mm,
            'y_min': -r_2 - h - 4 * unit_mm,
            'y_max': h + 1.2 * unit_cm
        }

    def do_rendering(self, settings: dict, context: GraphicsContext) -> None:
        """
        This method is required to actually render this item.

        :param settings:
            A dictionary of settings required by the renderer.
        :param context:
            A GraphicsContext object to use for drawing
        :return:
            None
        """

        is_southern: bool = settings['southern']
        latitude: float = 90 - inclination_ecliptic
        language: str = settings['language']
        cardinal_name: str = "north" if not is_southern else "south"

        context.set_font_size(0.9)

        a: float = 6 * unit_cm
        h: float = r_1 + fold_gap

        # Draw dotted line for folding the bottom of the planisphere
        context.begin_path()
        context.move_to(x=-r_1, y=0)
        context.line_to(x=r_1, y=0)
        context.stroke(dotted=True)

        # Draw the rectangular back and lower body of the planisphere
        context.begin_path()
        context.move_to(x=-r_1, y=a)
        context.line_to(x=-r_1, y=-a)
        context.move_to(x=r_1, y=a)
        context.line_to(x=r_1, y=-a)
        context.stroke(dotted=False)

        # Draw the curved upper part of the body of the planisphere
        theta: float = unit_rev / 2 - atan2(r_1, h - a)
        context.begin_path()
        context.arc(centre_x=0, centre_y=-h, radius=r_2, arc_from=-theta - pi / 2, arc_to=theta - pi / 2)
        context.move_to(x=-r_2 * sin(theta), y=-h - r_2 * cos(theta))
        context.line_to(x=-r_1, y=-a)
        context.move_to(x=r_2 * sin(theta), y=-h - r_2 * cos(theta))
        context.line_to(x=r_1, y=-a)
        context.stroke()

        # Shade the viewing window which needs to be cut out
        x0: Tuple[float, float] = (0, h)
        context.begin_path()
        i: int
        az: float
        for i, az in enumerate(arange(0, 360.5, 1)):
            pp: Tuple[float, float] = transform(alt=0, az=az, latitude=latitude)
            r: float = radius(dec=pp[1] / unit_deg, latitude=latitude)
            p: Dict[str, float] = pos(r=r, t=pp[0])
            if i == 0:
                context.move_to(x0[0] + p['x'], -x0[1] + p['y'])
            else:
                context.line_to(x0[0] + p['x'], -x0[1] + p['y'])
        context.stroke()
        context.fill(color=(0, 0, 0, 0.2))

        # Display instructions for cutting out the viewing window
        instructions: str = text[language]["cut_out_instructions"]
        context.set_color(color=(0, 0, 0, 1))
        context.text_wrapped(text=instructions,
                             width=4 * unit_cm, justify=0,
                             x=0, y=-h - r_1 * 0.35,
                             h_align=0, v_align=0, rotation=0)

        # Cardinal points
        def cardinal(dir: str, ang: float) -> None:
            """
            Write the name of a cardinal point at the edge of the viewing window, aligned with the horizon.

            :param dir:
                The text to write, e.g. "N".
            :param ang:
                The azimuth of the cardinal point, degrees.
            :return:
                None
            """
            pp: Tuple[float, float] = transform(alt=0, az=ang - 0.01, latitude=latitude)
            r: float = radius(dec=pp[1] / unit_deg, latitude=latitude)
            p: Dict[str, float] = pos(r, pp[0])

            pp2: Tuple[float, float] = transform(alt=0, az=ang + 0.01, latitude=latitude)
            r2: float = radius(dec=pp2[1] / unit_deg, latitude=latitude)
            p2: Dict[str, float] = pos(r=r2, t=pp2[0])

            p3: List[float] = [p2[i] - p[i] for i in ('x', 'y')]
            tr: float = -unit_rev / 4 - atan2(p3[0], p3[1])

            context.text(text=dir, x=x0[0] + p['x'], y=-x0[1] + p['y'],
                         h_align=0, v_align=1, gap=unit_mm, rotation=tr)

        # Write the cardinal points around the horizon of the viewing window
        context.set_font_style(bold=True)

        # Omit the label at the top of the viewing window, which would collide with the label for the year 2000
        ra_hour_omit: int = 18 if not is_southern else 6

        for ra_hour in range(0, 24, 3):
            if ra_hour != ra_hour_omit:
                txt: str = "RA {:.0f}h".format(float(ra_hour))
                cardinal(txt, (180 - ra_hour * 180 / 12) if not is_southern else (0 - ra_hour * 180 / 12))

        context.set_font_style(bold=False)

        # Clock face, which lines up with the date scale on the star wheel
        theta: float = unit_rev / 25772 * 6000  # Cover 6000 years on either side of J2000
        dash: float = unit_rev / 25772 * 500  # Draw fat dashes at 500 minute intervals

        # Outer edge of dashed scale
        r_3: float = r_2 - 2 * unit_mm

        # Inner edge of dashed scale
        r_4: float = r_2 - 3 * unit_mm

        # Radius of dashes for marking hours
        r_5: float = r_2 - 4 * unit_mm

        # Radius of text marking hours
        r_6: float = r_2 - 5.5 * unit_mm

        # Inner and outer curves around dashed scale
        context.begin_path()
        context.arc(centre_x=0, centre_y=-h, radius=r_3, arc_from=-theta - pi / 2, arc_to=theta - pi / 2)
        context.begin_sub_path()
        context.arc(centre_x=0, centre_y=-h, radius=r_4, arc_from=-theta - pi / 2, arc_to=theta - pi / 2)
        context.stroke()

        # Draw a fat dashed line with one dash every 500 years
        for i in arange(-theta, theta, 2 * dash):
            context.begin_path()
            context.arc(centre_x=0, centre_y=-h, radius=(r_3 + r_4) / 2, arc_from=i - pi / 2, arc_to=i + dash - pi / 2)
            context.stroke(line_width=(r_3 - r_4) / line_width_base)

        # Write the years
        for year in arange(-4000, 8000, 1000):
            txt: str = "{:d}{}".format(abs(year), "CE" if (year >= 0) else "BCE")
            t: float = unit_rev / 25772 * (year - 2000) * (-1 if is_southern else 1)

            # Stroke a dash and write the number of the hour
            context.begin_path()
            context.move_to(x=r_3 * sin(t), y=-h - r_3 * cos(t))
            context.line_to(x=r_5 * sin(t), y=-h - r_5 * cos(t))
            context.stroke(line_width=1)
            context.text(text=txt, x=r_6 * sin(t), y=-h - r_6 * cos(t), h_align=0, v_align=0, gap=0, rotation=t)

        # Back edge
        b: float = unit_cm
        t1: float = atan2(h - a, r_1)
        t2: float = asin(b / hypot(r_1, h - a))
        context.begin_path()
        context.move_to(x=-r_1, y=a)
        context.line_to(x=-b * sin(t1 + t2), y=h + b * cos(t1 + t2))
        context.move_to(x=r_1, y=a)
        context.line_to(x=b * sin(t1 + t2), y=h + b * cos(t1 + t2))
        context.arc(centre_x=0, centre_y=h, radius=b, arc_from=unit_rev / 2 - (t1 + t2) - pi / 2,
                    arc_to=unit_rev / 2 + (t1 + t2) - pi / 2)
        context.stroke(line_width=1)

        # Big bold title
        context.set_font_size(3.0)
        txt = text[language]['title']
        context.set_font_style(bold=True)
        context.text(
            text=txt,
            x=0, y=-3.9 * unit_cm,
            h_align=0, v_align=0, gap=0, rotation=0)
        context.set_font_style(bold=False)

        # First column of instructions
        context.set_font_size(1)
        context.text_wrapped(
            text=text[language]['instructions_1'],
            x=-5.0 * unit_cm, y=-3.0 * unit_cm, width=4.5 * unit_cm, justify=-1,
            h_align=0, v_align=1, rotation=0)

        # Second column of instructions
        context.text_wrapped(
            text=text[language]['instructions_2'].format(cardinal=cardinal_name),
            x=0, y=-3.0 * unit_cm, width=4.5 * unit_cm, justify=-1,
            h_align=0, v_align=1, rotation=0)

        # Third column of instructions
        context.text_wrapped(
            text=text[language]['instructions_3'],
            x=5.0 * unit_cm, y=-3.0 * unit_cm, width=4.5 * unit_cm, justify=-1,
            h_align=0, v_align=1, rotation=0)

        # Write explanatory text on the back of the planisphere
        context.text_wrapped(
            text=[line.format(cardinal=cardinal_name) for line in text[language]['instructions_4']],
            x=0, y=6.2 * unit_cm, width=12 * unit_cm, justify=-1,
            h_align=0, v_align=1, rotation=0.5 * unit_rev)

        # Display web link and copyright text
        txt: str = text[language]['more_info']
        context.set_font_size(0.9)
        context.text(text=txt, x=0, y=-0.5 * unit_cm, h_align=0, v_align=0, gap=0, rotation=0)
        context.set_font_size(0.9)
        context.text(text=txt, x=0, y=0.5 * unit_cm, h_align=0, v_align=0, gap=0, rotation=pi)

        # Draw central hole
        context.begin_path()
        context.circle(centre_x=0, centre_y=h, radius=central_hole_size)
        context.stroke()


# Do it right away if we're run as a script
if __name__ == "__main__":
    # Fetch command line arguments passed to us
    arguments = fetch_command_line_arguments(default_filename=Holder().default_filename(), allow_southern=True)

    # Render the holder for the planisphere
    Holder(settings={
        'southern': arguments['southern'],
        'language': 'en'
    }).render_to_file(
        filename=arguments['filename'],
        img_format=arguments['img_format']
    )
