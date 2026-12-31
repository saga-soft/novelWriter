"""
novelWriter - Wrap Layout Tests
===============================

This file is a part of novelWriter.

Copyright (C) 2026 Veronica Berglyd Olsen and novelWriter contributors.

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful, but
WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU
General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program. If not, see <https://www.gnu.org/licenses/>.
"""  # noqa

from __future__ import annotations

import pytest

from PyQt6.QtCore import QRect, QSize, Qt
from PyQt6.QtWidgets import QHBoxLayout, QWidget
from pytestqt.qtbot import QtBot

from novelwriter.extensions.wraplayout import NWrapLayout


@pytest.mark.gui
def testNWrapLayout_Main(qtbot: QtBot):
    """Test the NWrapLayout class."""
    parent = QWidget()
    qtbot.addWidget(parent)

    # An empty layout only needs space for the margins
    layout = NWrapLayout(10, 5)
    layout.setContentsMargins(4, 3, 2, 1)
    assert layout.count() == 0
    assert layout.sizeHint() == QSize(6, 4)
    assert layout.minimumSize() == QSize(6, 4)
    assert layout.heightForWidth(100) == 4

    # Add three sections of different sizes
    widgets: list[QWidget] = []
    for width, height in ((100, 20), (80, 30), (60, 20)):
        widget = QWidget(parent)
        widget.setFixedSize(width, height)
        box = QHBoxLayout()
        box.setContentsMargins(0, 0, 0, 0)
        box.addWidget(widget)
        layout.addLayout(box)
        widgets.append(widget)
    parent.setLayout(layout)
    parent.show()

    assert layout.count() == 3
    assert layout.itemAt(3) is None
    assert layout.expandingDirections() == Qt.Orientation(0)
    assert layout.hasHeightForWidth() is True
    assert layout.sizeHint() == QSize(266, 34)
    assert layout.minimumSize() == QSize(106, 34)

    # Height depends on the number of rows
    assert layout.heightForWidth(266) == 34
    assert layout.heightForWidth(265) == 59
    assert layout.heightForWidth(106) == 84

    # All on one row, vertically centred
    parent.resize(266, 100)
    assert widgets[0].geometry() == QRect(4, 8, 100, 20)
    assert widgets[1].geometry() == QRect(114, 3, 80, 30)
    assert widgets[2].geometry() == QRect(204, 8, 60, 20)

    # The last one wraps
    parent.resize(265, 100)
    assert widgets[0].geometry() == QRect(4, 8, 100, 20)
    assert widgets[1].geometry() == QRect(114, 3, 80, 30)
    assert widgets[2].geometry() == QRect(4, 38, 60, 20)

    # All on separate rows
    parent.resize(106, 100)
    assert widgets[0].geometry() == QRect(4, 3, 100, 20)
    assert widgets[1].geometry() == QRect(4, 28, 80, 30)
    assert widgets[2].geometry() == QRect(4, 63, 60, 20)

    # Rows are mirrored for right-to-left
    parent.resize(266, 100)
    parent.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
    layout.setGeometry(parent.rect())
    x = [w.x() for w in widgets]
    assert x[0] > x[1] > x[2]

    # Take items
    assert layout.takeAt(3) is None
    assert layout.takeAt(2) is not None
    assert layout.count() == 2

    # qtbot.stop()
