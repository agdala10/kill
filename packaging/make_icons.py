#!/usr/bin/env python3
"""Generate the PNG icon from the SVG using GdkPixbuf (librsvg loader)."""
import os
import sys

import gi
gi.require_version('GdkPixbuf', '2.0')
from gi.repository import GdkPixbuf

source = sys.argv[1]
target_dir = sys.argv[2]
os.makedirs(target_dir, exist_ok=True)
pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_size(source, 256, 256)
pixbuf.savev(os.path.join(target_dir, 'kill.png'), 'png', [], [])
print('Generated:', os.path.join(target_dir, 'kill.png'))
