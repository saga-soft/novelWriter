"""
novelWriter - Custom Layout: Wrap Layout
========================================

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

from PyQt6.QtCore import QRect, QSize, Qt
from PyQt6.QtWidgets import QLayout, QLayoutItem, QStyle


class NWrapLayout(QLayout):
    """Custom: Row Layout with Wrapping.

    Child layouts are placed in a row at their preferred size, and are
    moved to a new row when they don't fit the available width.
    """

    def __init__(self, hSpace: int, vSpace: int) -> None:
        super().__init__()
        self._items: list[QLayoutItem] = []
        self._hSpace = hSpace
        self._vSpace = vSpace

    ##
    #  Methods
    ##

    def addLayout(self, layout: QLayout) -> None:
        """Add a child layout."""
        self.addChildLayout(layout)
        self.addItem(layout)

    ##
    #  Layout Interface
    ##

    def addItem(self, item: QLayoutItem | None) -> None:
        """Add a layout item."""
        if item:  # pragma: no branch
            self._items.append(item)
            self.invalidate()

    def count(self) -> int:
        """Return the number of items."""
        return len(self._items)

    def itemAt(self, index: int) -> QLayoutItem | None:
        """Return the item at an index, if it exists."""
        return self._items[index] if 0 <= index < len(self._items) else None

    def takeAt(self, index: int) -> QLayoutItem | None:
        """Remove and return the item at an index, if it exists."""
        return self._items.pop(index) if 0 <= index < len(self._items) else None

    def expandingDirections(self) -> Qt.Orientation:
        """Never claim more space than needed."""
        return Qt.Orientation(0)

    def hasHeightForWidth(self) -> bool:
        """Signal that the height depends on the wrapping."""
        return True

    def heightForWidth(self, width: int) -> int:
        """Return the height needed for a given width."""
        margins = self.contentsMargins()
        rows = self._wrapItems(width - margins.left() - margins.right())
        height = sum(h for h, _ in rows) + self._vSpace * max(len(rows) - 1, 0)
        return height + margins.top() + margins.bottom()

    def sizeHint(self) -> QSize:
        """Return the size of all items on a single row."""
        sizes = [item.sizeHint() for item in self._items]
        width = sum(s.width() for s in sizes) + self._hSpace * max(len(sizes) - 1, 0)
        height = max((s.height() for s in sizes), default=0)
        return QSize(width, height).grownBy(self.contentsMargins())

    def minimumSize(self) -> QSize:
        """Return the size of the largest item."""
        size = QSize(0, 0)
        for item in self._items:
            size = size.expandedTo(item.minimumSize())
        return size.grownBy(self.contentsMargins())

    def setGeometry(self, rect: QRect) -> None:
        """Position all items within the layout area."""
        super().setGeometry(rect)
        area = rect.marginsRemoved(self.contentsMargins())
        parent = self.parentWidget()
        direction = parent.layoutDirection() if parent else Qt.LayoutDirection.LeftToRight
        y = area.y()
        for height, row in self._wrapItems(area.width()):
            x = area.x()
            for item, width in row:
                item.setGeometry(QStyle.visualRect(direction, area, QRect(x, y, width, height)))
                x += width + self._hSpace
            y += height + self._vSpace

    ##
    #  Internal Functions
    ##

    def _wrapItems(self, available: int) -> list[tuple[int, list[tuple[QLayoutItem, int]]]]:
        """Split items into rows of height, and items with width."""
        rows = []
        row = []
        used = 0
        height = 0
        for item in self._items:
            size = item.sizeHint()
            width = max(min(size.width(), available), item.minimumSize().width())
            if row and used + self._hSpace + width > available:
                rows.append((height, row))
                row = []
                used = 0
                height = 0
            used += width + (self._hSpace if row else 0)
            height = max(height, size.height())
            row.append((item, width))
        if row:
            rows.append((height, row))
        return rows
