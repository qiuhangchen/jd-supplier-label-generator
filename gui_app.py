"""
JD Supplier Label Generator - GUI 应用
基于 PyQt5 的图形界面
"""

import sys
import os
import pathlib
import re
import warnings
from typing import Dict


APP_NAME = "京东供应商标签生成器"
APP_SLUG = "jd-supplier-label-generator"
APP_VERSION = "1.1.6"
GITHUB_REPOSITORY = "qiuhangchen/jd-supplier-label-generator"
GITHUB_RELEASES_URL = f"https://github.com/{GITHUB_REPOSITORY}/releases"
GITHUB_LATEST_RELEASE_API = f"https://api.github.com/repos/{GITHUB_REPOSITORY}/releases/latest"
USER_AGENT = f"{APP_SLUG}/{APP_VERSION}"


def beijing_now():
    """返回北京时间，不依赖操作系统本地时区设置。"""
    import datetime

    china_standard_time = datetime.timezone(datetime.timedelta(hours=8))
    return datetime.datetime.now(china_standard_time)


def beijing_date_mmdd():
    """返回北京时间当天日期，格式为 MMDD。"""
    return beijing_now().strftime("%m%d")


APP_STYLE_SHEET = """
QWidget {
    color: #1f2937;
    font-family: "Microsoft YaHei UI", "Microsoft YaHei", sans-serif;
    font-size: 13px;
}

QMainWindow, QWidget#appRoot {
    background: #f5f6f8;
}

QFrame#toolSwitcher {
    background: transparent;
    border: none;
}

QStackedWidget#toolPages,
QWidget#workspace,
QWidget#returnPickupWorkspace {
    background: #ffffff;
    border: none;
}

QLabel#mutedText {
    color: #6b7280;
}

QGroupBox {
    background: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 6px;
    margin-top: 16px;
    padding-top: 12px;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 16px;
    top: 2px;
    background: #eff6ff;
    border: 1px solid #dbeafe;
    border-radius: 6px;
    padding: 4px 10px;
    color: #1e40af;
    font-weight: 600;
}

QFrame#sectionCard {
    background: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 8px;
}

QLabel#sectionTitle {
    background: transparent;
    border: none;
    border-radius: 0;
    padding: 0;
    color: #111827;
    font-size: 15px;
    font-weight: 600;
}

QPushButton {
    background: #ffffff;
    border: 1px solid #d7dce2;
    border-radius: 6px;
    color: #374151;
    min-height: 20px;
    padding: 4px 12px;
}

QPushButton:hover {
    background: #ffffff;
    border-color: #d7dce2;
    color: #2563eb;
}

QPushButton:pressed {
    background: #eff6ff;
    border-color: #d7dce2;
    color: #2563eb;
}

QPushButton:disabled {
    background: #f3f4f6;
    border-color: #e5e7eb;
    color: #9ca3af;
}

QPushButton[role="primary"] {
    background: #2563eb;
    border-color: #2563eb;
    color: #ffffff;
    font-weight: 600;
}

QPushButton[role="primary"]:hover {
    background: #3b82f6;
    border-color: #3b82f6;
    color: #ffffff;
}

QPushButton[role="quiet"] {
    background: transparent;
}

QPushButton#topSettingsButton,
QPushButton#topSettingsButton:hover,
QPushButton#topSettingsButton:pressed {
    background: transparent;
    border: none;
    border-radius: 0;
    padding: 0;
}

QTabBar#toolTabs {
    background: transparent;
}

QTabBar#toolTabs::tab {
    background: transparent;
    border: 1px solid transparent;
    color: #374151;
    min-height: 22px;
    padding: 7px 18px;
}

QTabBar#toolTabs::tab:hover:!selected {
    background: transparent;
    color: #2563eb;
}

QTabBar#toolTabs::tab:selected {
    background: transparent;
    border-top: 2px solid transparent;
    border-left: 2px solid transparent;
    border-right: 2px solid transparent;
    border-bottom: 1px solid transparent;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    color: #1d4ed8;
    font-weight: 600;
}

QTabWidget#generationOptionsTabs::pane {
    background: transparent;
    border: none;
    top: -1px;
}

QTabBar#generationOptionsTabBar {
    background: transparent;
    border: none;
}

QTabBar#generationOptionsTabBar::tab {
    background: transparent;
    border: none;
    border-bottom: 2px solid transparent;
    color: #374151;
    min-height: 36px;
    margin-right: 28px;
    padding: 0;
}

QTabBar#generationOptionsTabBar::tab:hover:!selected {
    background: transparent;
    color: #2563eb;
}

QTabBar#generationOptionsTabBar::tab:selected {
    background: transparent;
    border-bottom: 2px solid transparent;
    color: #2563eb;
    font-weight: 600;
}

QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
    background: #ffffff;
    border: 1px solid #d7dce2;
    border-radius: 6px;
    min-height: 20px;
    padding: 4px 10px;
    selection-background-color: #dbeafe;
    selection-color: #1e3a8a;
}

QLineEdit:hover, QComboBox:hover, QSpinBox:hover, QDoubleSpinBox:hover {
    border-color: #9ca3af;
}

QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {
    border: 1px solid #3b82f6;
}

QComboBox {
    padding-right: 34px;
}

QComboBox:on {
    border-color: #3b82f6;
}

QComboBox[popupOpen="true"] {
    border-color: #3b82f6;
}

QComboBox::drop-down {
    background: transparent;
    border: none;
    width: 30px;
}

QComboBox[compact="true"] {
    padding-left: 8px;
    padding-right: 24px;
}

QComboBox[compact="true"]::drop-down {
    width: 22px;
}

QComboBox::down-arrow {
    image: url(__CHEVRON_DOWN__);
    width: 9px;
    height: 9px;
}

QComboBox::down-arrow:on {
    image: url(__CHEVRON_UP__);
}

QComboBox[popupOpen="true"]::down-arrow {
    image: url(__CHEVRON_UP__);
}

QComboBox QAbstractItemView {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    outline: 0;
    padding: 6px;
    selection-background-color: #eff6ff;
    selection-color: #2563eb;
}

QComboBox QAbstractItemView::item {
    min-height: 30px;
    padding: 6px 10px;
}

QComboBox QAbstractItemView::item:hover {
    background: #f8fafc;
    color: #2563eb;
}

QComboBox QAbstractItemView::item:selected {
    background: #eff6ff;
    color: #2563eb;
}

QFrame#modernComboWindow {
    background: transparent;
    border: none;
}

QFrame#modernComboPopup {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
}

#modernComboList {
    background: transparent;
    border: none;
    outline: none;
    padding: 4px 0;
}

#modernComboList::item {
    border: none;
    border-radius: 0;
    padding: 0 10px;
}

#modernComboList::item:hover {
    background: #f1f5f9;
    color: #2563eb;
}

#modernComboList::item:selected {
    background: #eff6ff;
    color: #2563eb;
}

QCheckBox {
    spacing: 7px;
}

QTableWidget {
    background: #ffffff;
    alternate-background-color: #fafafa;
    border: 1px solid #e5e7eb;
    border-radius: 9px;
    gridline-color: transparent;
    selection-background-color: #eff6ff;
    selection-color: #1e3a8a;
}

QHeaderView::section {
    background: #f9fafb;
    border: none;
    border-bottom: 1px solid #e5e7eb;
    color: #4b5563;
    font-weight: 600;
    padding: 9px 8px;
}

QTableCornerButton::section {
    background: #f9fafb;
    border: none;
    border-bottom: 1px solid #e5e7eb;
}

QTableWidget#mappingTable {
    border-radius: 8px;
}

QTableWidget#mappingTable QHeaderView {
    background: transparent;
    border: none;
}

QTableWidget#mappingTable QHeaderView::section:first {
    border-top-left-radius: 8px;
}

QTableWidget#mappingTable QHeaderView::section:last {
    border-top-right-radius: 8px;
}

QScrollBar:vertical {
    background: transparent;
    width: 10px;
    margin: 2px;
}

QScrollBar::handle:vertical {
    background: #cbd0d6;
    border-radius: 4px;
    min-height: 28px;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}

QProgressBar {
    background: #f3f4f6;
    border: none;
    border-radius: 6px;
    min-height: 12px;
    text-align: center;
}

QProgressBar::chunk {
    background: #2563eb;
    border-radius: 6px;
}

QDialog {
    background: #f5f6f8;
}
"""


def _version_key(version):
    """将三段式版本号转换为可比较的整数元组。"""
    try:
        return tuple(int(part) for part in str(version).lstrip('v').split('.'))
    except (TypeError, ValueError):
        return (0,)


def _app_base_dir():
    """安装包运行时以 exe 所在目录为基准；开发时为 gui_app.py 所在目录。单文件 exe 若旁无 templates 则用 _MEIPASS。"""
    if getattr(sys, "frozen", False):
        exe_dir = pathlib.Path(sys.executable).resolve().parent
        if (exe_dir / "templates").exists():
            return exe_dir
        return pathlib.Path(sys._MEIPASS)
    return pathlib.Path(__file__).resolve().parent

def _resource_base_dir():
    if getattr(sys, "frozen", False):
        return pathlib.Path(sys._MEIPASS)
    return pathlib.Path(__file__).resolve().parent

def _app_style_sheet():
    """生成开发环境和打包环境都可用的主题样式。"""
    arrow_path = (_resource_base_dir() / "assets" / "chevron-down.xpm").as_posix()
    arrow_up_path = (_resource_base_dir() / "assets" / "chevron-up.xpm").as_posix()
    return (
        APP_STYLE_SHEET
        .replace("__CHEVRON_DOWN__", arrow_path)
        .replace("__CHEVRON_UP__", arrow_up_path)
    )

# 禁用 PyQt5 的 DeprecationWarning
warnings.filterwarnings('ignore', category=DeprecationWarning)

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QFileDialog, QTableWidget, QTableWidgetItem,
    QLabel, QComboBox, QSpinBox, QMessageBox, QProgressBar,
    QTextEdit, QHeaderView, QDialog, QGridLayout, QLineEdit, QInputDialog,
    QCheckBox, QScrollArea, QGroupBox, QFrame, QListWidget, QListWidgetItem,
    QAbstractItemView, QSizePolicy, QStackedWidget, QTabBar, QTabWidget
)
from PyQt5.QtCore import (
    Qt, QThread, pyqtSignal, QSize, QTimer, QObject, QEvent, QPoint,
    QVariantAnimation, QEasingCurve, QRectF
)
from PyQt5.QtGui import (
    QFont, QColor, QIcon, QPainter, QPen, QBrush,
    QLinearGradient, QPainterPath
)
from main.common.config import ConfigManager
import webbrowser
from main.label.label_generator import LabelGenerator
from main.label.sku80 import barcode_cell_text, write_sku80_label
from main.label.carton_mark_generator import (
    CartonMarkGenerator,
    ShantouBCartonMarkGenerator,
    ShantouBValidationError,
)


class FadingTabBar(QTabBar):
    """选中项使用由上向下渐隐的蓝色轮廓。"""

    def paintEvent(self, event):
        index = self.currentIndex()
        if index < 0:
            super().paintEvent(event)
            return

        rect = self.tabRect(index).adjusted(1, 1, -1, 0)
        radius = 8

        # 先在轮廓内侧绘制白色背景，避免白色覆盖到渐隐描边区域。
        inner = rect.adjusted(2, 2, -2, 0)
        inner_radius = 6
        background_path = QPainterPath()
        background_path.moveTo(inner.left(), inner.bottom())
        background_path.lineTo(inner.left(), inner.top() + inner_radius)
        background_path.quadTo(
            inner.left(), inner.top(), inner.left() + inner_radius, inner.top()
        )
        background_path.lineTo(inner.right() - inner_radius, inner.top())
        background_path.quadTo(
            inner.right(), inner.top(), inner.right(), inner.top() + inner_radius
        )
        background_path.lineTo(inner.right(), inner.bottom())
        background_path.closeSubpath()

        background_painter = QPainter(self)
        background_painter.setRenderHint(QPainter.Antialiasing, True)
        background_painter.setPen(Qt.NoPen)
        background_painter.setBrush(QColor("#ffffff"))
        background_painter.drawPath(background_path)
        background_painter.end()

        # 再由 Qt 绘制 Tab 文字和未选中项。
        super().paintEvent(event)

        # 最后在白色背景外侧绘制由上向下渐隐的蓝色轮廓。
        gradient = QLinearGradient(0, rect.top(), 0, rect.bottom())
        gradient.setColorAt(0.0, QColor(59, 130, 246, 255))
        gradient.setColorAt(0.55, QColor(59, 130, 246, 150))
        gradient.setColorAt(1.0, QColor(59, 130, 246, 0))

        path = QPainterPath()
        path.moveTo(rect.left(), rect.bottom() + 1)
        path.lineTo(rect.left(), rect.top() + radius)
        path.quadTo(rect.left(), rect.top(), rect.left() + radius, rect.top())
        path.lineTo(rect.right() - radius, rect.top())
        path.quadTo(rect.right(), rect.top(), rect.right(), rect.top() + radius)
        path.lineTo(rect.right(), rect.bottom() + 1)

        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setBrush(Qt.NoBrush)
        painter.setPen(QPen(QBrush(gradient), 2))
        painter.drawPath(path)
        painter.end()


class ContentTopOuterGlow(QWidget):
    """在白色内容区外侧向上绘制灰色投影。"""

    HEIGHT = 10

    def __init__(self, tab_bar, parent):
        super().__init__(parent)
        self.tab_bar = tab_bar
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.setFixedHeight(self.HEIGHT)
        self.tab_bar.currentChanged.connect(lambda _index: self.update())
        parent.installEventFilter(self)
        self._sync_geometry()

    def _sync_geometry(self):
        parent = self.parentWidget()
        self.setGeometry(0, parent.height() - self.HEIGHT, parent.width(), self.HEIGHT)
        self.stackUnder(self.tab_bar)

    def eventFilter(self, watched, event):
        if watched is self.parentWidget() and event.type() in (
            QEvent.Resize, QEvent.Show
        ):
            self._sync_geometry()
        return super().eventFilter(watched, event)

    def paintEvent(self, event):
        index = self.tab_bar.currentIndex()
        if index < 0:
            return

        # 与 FadingTabBar 中蓝色外描边使用完全相同的水平边界。
        selected_rect = self.tab_bar.tabRect(index).adjusted(1, 0, -1, 0)
        selected_left = self.mapFromGlobal(
            self.tab_bar.mapToGlobal(selected_rect.topLeft())
        ).x()
        selected_right = self.mapFromGlobal(
            self.tab_bar.mapToGlobal(selected_rect.topRight())
        ).x() + 1
        selected_left = max(0, min(self.width(), selected_left))
        selected_right = max(0, min(self.width(), selected_right))

        gradient = QLinearGradient(0, 0, 0, self.height())
        gradient.setColorAt(0.0, QColor(15, 23, 42, 0))
        gradient.setColorAt(0.4, QColor(15, 23, 42, 4))
        gradient.setColorAt(0.75, QColor(15, 23, 42, 11))
        gradient.setColorAt(1.0, QColor(15, 23, 42, 22))

        painter = QPainter(self)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(gradient))
        if selected_left > 0:
            painter.drawRect(0, 0, selected_left, self.height())
        if selected_right < self.width():
            painter.drawRect(
                selected_right, 0, self.width() - selected_right, self.height()
            )
        painter.end()


class SlidingUnderlineTabBar(QTabBar):
    """使用平滑移动的蓝色下划线标记当前页签。"""

    TAB_GAP = 28

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setDrawBase(False)
        self._indicator_rect = QRectF()
        self._indicator_animation = QVariantAnimation(self)
        self._indicator_animation.setDuration(180)
        self._indicator_animation.setEasingCurve(QEasingCurve.OutCubic)
        self._indicator_animation.valueChanged.connect(self._update_indicator)
        self.currentChanged.connect(self._animate_indicator)

    def _tab_indicator_rect(self, index):
        if index < 0 or index >= self.count():
            return QRectF()
        tab_rect = self.tabRect(index)
        indicator_width = max(1, tab_rect.width() - self.TAB_GAP)
        return QRectF(tab_rect.left(), self.height() - 2, indicator_width, 2)

    def _update_indicator(self, value):
        self._indicator_rect = QRectF(value)
        self.update()

    def _animate_indicator(self, index):
        target = self._tab_indicator_rect(index)
        if target.isEmpty():
            return
        start = self._indicator_rect
        if start.isEmpty():
            self._indicator_rect = target
            self.update()
            return
        self._indicator_animation.stop()
        self._indicator_animation.setStartValue(start)
        self._indicator_animation.setEndValue(target)
        self._indicator_animation.start()

    def showEvent(self, event):
        super().showEvent(event)
        self._indicator_rect = self._tab_indicator_rect(self.currentIndex())

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self._indicator_animation.state() != QVariantAnimation.Running:
            self._indicator_rect = self._tab_indicator_rect(self.currentIndex())

    def paintEvent(self, event):
        super().paintEvent(event)
        if self._indicator_rect.isEmpty():
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor("#2563eb"))
        painter.drawRoundedRect(self._indicator_rect, 1, 1)
        painter.end()


class PointerCursorFilter(QObject):
    """统一按钮手型光标和 160ms 悬停颜色过渡。"""

    ANIMATION_DURATION = 160
    NORMAL_TEXT_COLOR = QColor("#374151")
    HOVER_TEXT_COLOR = QColor("#2563eb")
    NORMAL_PRIMARY_COLOR = QColor("#2563eb")
    HOVER_PRIMARY_COLOR = QColor("#3b82f6")

    def _is_primary(self, button):
        return button.property("role") == "primary"

    def _normal_color(self, button):
        if self._is_primary(button):
            return QColor(self.NORMAL_PRIMARY_COLOR)
        return QColor(self.NORMAL_TEXT_COLOR)

    def _ensure_animation(self, button):
        if hasattr(button, "_button_hover_animation"):
            return
        button._button_hover_color = self._normal_color(button)
        animation = QVariantAnimation(button)
        animation.setDuration(self.ANIMATION_DURATION)
        animation.setEasingCurve(QEasingCurve.OutCubic)
        animation.valueChanged.connect(
            lambda color, target=button: self._apply_animated_color(target, color)
        )
        button._button_hover_animation = animation

    def _apply_animated_color(self, button, color):
        button._button_hover_color = QColor(color)
        color_name = button._button_hover_color.name()
        if self._is_primary(button):
            button.setStyleSheet(
                "QPushButton, QPushButton:hover {"
                f"background: {color_name}; border-color: {color_name};"
                "color: #ffffff; font-weight: 600;"
                "}"
                "QPushButton:pressed {"
                "background: #2563eb; border-color: #2563eb; color: #ffffff;"
                "}"
                "QPushButton:disabled {"
                "background: #f3f4f6; border-color: #e5e7eb; color: #9ca3af;"
                "}"
            )
        else:
            button.setStyleSheet(
                "QPushButton, QPushButton:hover {"
                f"color: {color_name};"
                "}"
                "QPushButton:pressed { color: #2563eb; }"
                "QPushButton:disabled { color: #9ca3af; }"
            )

    def _animate_hover(self, button, hovering):
        self._ensure_animation(button)
        animation = button._button_hover_animation
        animation.stop()
        animation.setStartValue(button._button_hover_color)
        if hovering and button.property("toolNavigation") and button.isChecked():
            target = self.NORMAL_PRIMARY_COLOR
        elif hovering:
            target = (
                self.HOVER_PRIMARY_COLOR
                if self._is_primary(button)
                else self.HOVER_TEXT_COLOR
            )
        else:
            target = self._normal_color(button)
        animation.setEndValue(target)
        self._apply_animated_color(button, button._button_hover_color)
        animation.start()

    def eventFilter(self, obj, event):
        if isinstance(obj, QPushButton):
            event_type = event.type()
            if event_type in (QEvent.Polish, QEvent.Show, QEvent.EnabledChange):
                cursor = Qt.PointingHandCursor if obj.isEnabled() else Qt.ArrowCursor
                obj.setCursor(cursor)
            if event_type == QEvent.Enter and obj.isEnabled():
                self._animate_hover(obj, True)
            elif event_type == QEvent.Leave and obj.isEnabled():
                self._animate_hover(obj, False)
            elif event_type == QEvent.EnabledChange and hasattr(
                obj, "_button_hover_animation"
            ):
                obj._button_hover_animation.stop()
                normal_color = self._normal_color(obj)
                self._apply_animated_color(obj, normal_color)
        return super().eventFilter(obj, event)


class ElidedLabel(QLabel):
    """宽度不足时以省略号显示，并在悬停提示中保留完整文本。"""

    def __init__(self, text="", parent=None):
        super().__init__(parent)
        self._full_text = ""
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.setMinimumWidth(0)
        self.setText(text)

    def setText(self, text):
        self._full_text = str(text)
        self._refresh_elided_text()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._refresh_elided_text()

    def _refresh_elided_text(self):
        available_width = max(0, self.contentsRect().width())
        display_text = self.fontMetrics().elidedText(
            self._full_text, Qt.ElideRight, available_width
        )
        super().setText(display_text)
        self.setToolTip(self._full_text if display_text != self._full_text else "")


def install_pointer_cursors(app):
    """安装全局按钮光标行为，并由 QApplication 持有过滤器。"""
    cursor_filter = PointerCursorFilter(app)
    app.installEventFilter(cursor_filter)
    app._pointer_cursor_filter = cursor_filter


class ModernComboListWidget(QListWidget):
    """始终按鼠标所在行更新高亮的下拉列表。"""

    def mouseMoveEvent(self, event):
        super().mouseMoveEvent(event)
        item = self.itemAt(event.pos())
        if item:
            self.setCurrentItem(item)


class ModernComboBox(QComboBox):
    """使用自绘弹层的网页式下拉框，避免 Windows 原生菜单覆盖主题样式。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._modern_popup = None
        self.setCursor(Qt.PointingHandCursor)

    def _set_popup_state(self, is_open):
        self.setProperty("popupOpen", is_open)
        self.style().unpolish(self)
        self.style().polish(self)
        self.update()

    def showPopup(self):
        if self.count() == 0:
            return
        if self._modern_popup:
            if self._modern_popup.isVisible():
                return
            self._modern_popup.deleteLater()
            self._modern_popup = None

        popup = QFrame(None, Qt.Popup | Qt.FramelessWindowHint | Qt.NoDropShadowWindowHint)
        popup.setObjectName("modernComboWindow")
        popup.setAttribute(Qt.WA_TranslucentBackground, True)
        popup.setAttribute(Qt.WA_DeleteOnClose, True)

        popup_layout = QVBoxLayout(popup)
        popup_layout.setContentsMargins(0, 0, 0, 0)
        popup_layout.setSpacing(0)

        popup_panel = QFrame(popup)
        popup_panel.setObjectName("modernComboPopup")
        popup_panel.setAttribute(Qt.WA_StyledBackground, True)
        panel_layout = QVBoxLayout(popup_panel)
        panel_layout.setContentsMargins(1, 1, 1, 1)
        panel_layout.setSpacing(0)
        popup_layout.addWidget(popup_panel)

        option_list = ModernComboListWidget(popup_panel)
        option_list.setObjectName("modernComboList")
        option_list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        max_visible_items = 8
        option_list.setVerticalScrollBarPolicy(
            Qt.ScrollBarAsNeeded if self.count() > max_visible_items else Qt.ScrollBarAlwaysOff
        )
        option_list.setMouseTracking(True)
        option_list.viewport().setMouseTracking(True)
        option_list.viewport().setAttribute(Qt.WA_Hover, True)
        option_list.setCursor(Qt.PointingHandCursor)

        for index in range(self.count()):
            item = QListWidgetItem(self.itemText(index))
            item.setData(Qt.UserRole, index)
            item.setSizeHint(QSize(0, 34))
            option_list.addItem(item)

        option_list.setCurrentRow(self.currentIndex())
        option_list.itemPressed.connect(self._select_popup_item)
        option_list.itemActivated.connect(self._select_popup_item)
        panel_layout.addWidget(option_list)

        visible_items = min(self.count(), max_visible_items)
        popup_height = visible_items * 34 + 12
        popup.setFixedSize(self.width(), popup_height)
        popup_position = self.mapToGlobal(QPoint(0, self.height() + 4))
        available_screen = QApplication.desktop().availableGeometry(self)
        if popup_position.y() + popup_height > available_screen.bottom():
            popup_position = self.mapToGlobal(QPoint(0, -popup_height - 4))
        popup.move(popup_position)

        self._modern_popup = popup
        popup_token = id(popup)
        popup.destroyed.connect(
            lambda _object=None, token=popup_token: self._on_popup_destroyed(token)
        )
        self._set_popup_state(True)
        popup.show()
        popup.raise_()
        if self.count() <= max_visible_items:
            option_list.scrollToTop()
        else:
            option_list.scrollToItem(
                option_list.currentItem(), QAbstractItemView.PositionAtCenter
            )
        option_list.setFocus()

    def _select_popup_item(self, item):
        index = item.data(Qt.UserRole)
        if index is not None:
            self.setCurrentIndex(index)
        # 等当前鼠标事件处理结束后再销毁弹层，避免 Windows/Qt 在
        # itemClicked 回调中删除 QListWidget 导致进程异常退出。
        QTimer.singleShot(0, self.hidePopup)

    def _on_popup_destroyed(self, popup_token):
        if self._modern_popup and id(self._modern_popup) == popup_token:
            self._modern_popup = None
            self._set_popup_state(False)

    def hidePopup(self):
        if self._modern_popup:
            popup = self._modern_popup
            self._modern_popup = None
            self._set_popup_state(False)
            popup.close()
        else:
            self._set_popup_state(False)


class ExportThread(QThread):
    """导出线程"""
    finished = pyqtSignal()
    error = pyqtSignal(str)
    success = pyqtSignal(str)
    
    def __init__(self, gui_instance, export_folder, label_type, export_date, export_year, export_label, export_box, export_order):
        super().__init__()
        self.gui = gui_instance
        self.export_folder = export_folder
        self.label_type = label_type
        self.export_date = export_date
        self.export_year = export_year
        self.export_label = export_label
        self.export_box = export_box
        self.export_order = export_order
    
    def run(self):
        try:
            if self.export_label:
                self.gui.generate_labels_from_workbook(
                    self.export_folder, self.label_type, self.export_date, self.export_year
                )
            
            if self.export_box:
                self.gui.generate_carton_marks_from_workbook(
                    self.export_folder, self.label_type, self.export_date, self.export_year
                )
            
            if self.export_order:
                self.gui.generate_order_form(self.label_type, self.export_date, self.export_year)
            
            self.success.emit("导出完成")
        except Exception as e:
            self.error.emit(f"导出失败: {str(e)}")
        finally:
            self.finished.emit()


def _pick_download_url_from_assets(assets, tag_name):
    """根据当前系统从 assets 中选取直接下载链接。Windows -> .exe, macOS -> .dmg"""
    if not assets or not isinstance(assets, list):
        return None
    suffix = '.exe' if sys.platform == 'win32' else '.dmg' if sys.platform == 'darwin' else None
    if not suffix:
        return None
    v = tag_name.lstrip('v') if tag_name else ''
    for a in assets:
        name = (a.get('name') or '').lower()
        if name.endswith(suffix) and (
            'jd-supplier-label-generator' in name
            or 'jd supplier label generator' in name
        ):
            url = a.get('browser_download_url')
            if url:
                return url
    # 兜底：任意匹配后缀的 asset
    for a in assets:
        if (a.get('name') or '').lower().endswith(suffix):
            url = a.get('browser_download_url')
            if url:
                return url
    return None


def resolve_sheet_name(workbook, desired_name: str):
    """
    在工作簿中寻找与 desired_name 对应的实际工作表名。
    支持精确匹配、去空格大小写匹配以及子串匹配，提高对用户 Excel 表名微小差异的容错能力。

    返回匹配到的工作表名（workspace 中实际存在的名称），找不到则返回 None。
    """
    if not desired_name:
        return None

    # 精确匹配
    if desired_name in workbook.sheetnames:
        return desired_name

    normalized = lambda s: ''.join(str(s).split()).lower()
    target_norm = normalized(desired_name)

    # 严格等于（忽略空格与大小写）
    for name in workbook.sheetnames:
        if normalized(name) == target_norm:
            return name

    # 子串匹配（目标在名称内或名称在目标内）
    for name in workbook.sheetnames:
        n = name.lower()
        if target_norm in n.replace(' ', '') or n.replace(' ', '') in target_norm:
            return name

    return None


PLAIN_LABEL_TEMPLATE_NAME = "label_plain_60x40mm.pld"


def get_label_sheet_columns(worksheet):
    """按首行表头定位标签数据列，兼容省略 69码、SN 的表格。"""
    aliases = {
        "sku": {"商品编号", "商品编码", "sku"},
        "code80": {"80码"},
        "brand": {"品牌", "玩具店铺", "店铺"},
        "code69": {"69码", "69码编号"},
        "sn": {"sn", "sn码", "sn序列号"},
        "number": {"编号", "编码"},
    }
    result = {}
    for column in range(1, worksheet.max_column + 1):
        value = worksheet.cell(1, column).value
        header = "".join(str(value or "").split()).lower()
        for key, names in aliases.items():
            if key not in result and header in names:
                result[key] = column
                break
    return result


def unique_label_output_path(folder, filename, extension=".pld"):
    """返回不覆盖已有文件的路径；重名时依次追加 _2、_3。"""
    safe_name = re.sub(r'[<>:"/\\|?*]', "_", str(filename or "").strip())
    safe_name = safe_name.rstrip(". ") or "未命名"
    candidate = os.path.join(folder, f"{safe_name}{extension}")
    suffix = 2
    while os.path.exists(candidate):
        candidate = os.path.join(folder, f"{safe_name}_{suffix}{extension}")
        suffix += 1
    return candidate


class UpdateCheckThread(QThread):
    """后台检测更新线程，完成后发出 result 信号 (latest_version, release_url, direct_download_url) 或 (None, None, None)"""
    result = pyqtSignal(object, object, object)

    def __init__(self):
        super().__init__()

    def run(self):
        latest_version = None
        release_url = None
        direct_download_url = None
        try:
            import urllib.request
            import json
            import ssl
            github_api_url = GITHUB_LATEST_RELEASE_API
            ssl_context = ssl.create_default_context()
            ssl_context.check_hostname = False
            ssl_context.verify_mode = ssl.CERT_NONE
            request = urllib.request.Request(github_api_url)
            request.add_header('User-Agent', USER_AGENT)
            with urllib.request.urlopen(request, context=ssl_context, timeout=10) as response:
                data = json.loads(response.read().decode())
                latest_version = data.get('tag_name', '').lstrip('v')
                release_url = data.get('html_url', '') or GITHUB_RELEASES_URL
                assets = data.get('assets', [])
                direct_download_url = _pick_download_url_from_assets(assets, data.get('tag_name', ''))
        except Exception:
            pass
        self.result.emit(latest_version, release_url, direct_download_url)


class DownloadUpdateThread(QThread):
    """后台下载更新包，发出 progress(bytes_done, total) 和 finished(path) 或 error(msg)"""
    progress = pyqtSignal(int, int)
    finished_dl = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, url, save_path):
        super().__init__()
        self.url = url
        self.save_path = save_path

    def run(self):
        try:
            import urllib.request
            import ssl
            ssl_context = ssl.create_default_context()
            ssl_context.check_hostname = False
            ssl_context.verify_mode = ssl.CERT_NONE
            req = urllib.request.Request(self.url)
            req.add_header('User-Agent', USER_AGENT)
            with urllib.request.urlopen(req, context=ssl_context, timeout=30) as resp:
                total = int(resp.headers.get('Content-Length', 0) or 0)
                chunk_size = 65536
                done = 0
                with open(self.save_path, 'wb') as f:
                    while True:
                        chunk = resp.read(chunk_size)
                        if not chunk:
                            break
                        f.write(chunk)
                        done += len(chunk)
                        self.progress.emit(done, total if total > 0 else done)
                self.finished_dl.emit(self.save_path)
        except Exception as e:
            self.error.emit(str(e))


def _run_windows_installer(installer_path):
    import subprocess

    subprocess.Popen([
        installer_path,
        "/SP-",
        "/VERYSILENT",
        "/SUPPRESSMSGBOXES",
        "/NORESTART",
        "/CLOSEAPPLICATIONS",
    ])


def show_new_version_dialog(parent, current_version, latest_version, release_url, direct_download_url, config_manager):
    """显示发现新版本对话框：前往下载(直接链接) / 应用内下载并更新 / 忽略该版本"""
    msg = QMessageBox(parent)
    msg.setWindowTitle("有新版本")
    msg.setText(f"发现新版本: {latest_version}\n当前版本: {current_version}\n\n请选择下载方式：")
    go_btn = msg.addButton("前往下载", QMessageBox.AcceptRole)
    inapp_btn = None
    if direct_download_url:
        inapp_btn = msg.addButton("应用内下载并更新", QMessageBox.AcceptRole)
    ignore_btn = msg.addButton("忽略该版本", QMessageBox.RejectRole)
    msg.exec_()
    clicked = msg.clickedButton()
    if clicked == go_btn:
        url = direct_download_url if direct_download_url else release_url
        if url:
            webbrowser.open(url)
    elif clicked == inapp_btn and direct_download_url:
        _do_inapp_download_and_update(parent, direct_download_url, latest_version)
    elif clicked == ignore_btn and config_manager is not None:
        ignored = list(config_manager.get('ignored_versions', []))
        if latest_version not in ignored:
            ignored.append(latest_version)
            config_manager.set('ignored_versions', ignored)
            config_manager.save_config()


def _do_inapp_download_and_update(parent, download_url, version):
    """应用内下载更新包，显示进度，完成后执行更新（Windows 自动替换 exe 并重启）"""
    import tempfile
    suffix = '.exe' if sys.platform == 'win32' else '.dmg'
    fname = f"{APP_SLUG}-{version}{suffix}"
    save_path = os.path.join(tempfile.gettempdir(), fname)

    dlg = QDialog(parent)
    dlg.setWindowTitle("下载更新")
    dlg.setMinimumWidth(360)
    layout = QVBoxLayout(dlg)
    layout.setContentsMargins(16, 16, 16, 16)
    layout.setSpacing(8)
    label = QLabel("正在下载...")
    layout.addWidget(label)
    progress = QProgressBar()
    progress.setRange(0, 0)
    layout.addWidget(progress)

    def on_progress(done, total):
        if total > 0:
            progress.setRange(0, total)
            progress.setValue(done)
            label.setText(f"已下载: {done // 1024 // 1024} MB / {total // 1024 // 1024} MB")
        else:
            progress.setMaximum(0)
            label.setText(f"已下载: {done // 1024 // 1024} MB")

    def on_finished(path):
        dlg.accept()

        if sys.platform == 'win32':
            try:
                _run_windows_installer(path)
                QApplication.quit()
            except Exception as e:
                QMessageBox.warning(
                    parent,
                    "更新失败",
                    f"无法自动安装更新: {e}\n\n安装包位置: {path}"
                )
        elif sys.platform == 'darwin':
            import subprocess
            try:
                subprocess.Popen(['open', path])
            except Exception:
                pass
            QMessageBox.information(
                parent,
                "下载完成",
                f"已保存到: {path}\n请打开 DMG 并将应用拖入「应用程序」完成更新。"
            )
        else:
            QMessageBox.information(
                parent,
                "下载完成",
                f"已保存到: {path}\n请手动安装。"
            )

    def on_error(err_msg):
        dlg.reject()
        QMessageBox.warning(parent, "下载失败", f"下载失败: {err_msg}")

    thread = DownloadUpdateThread(download_url, save_path)
    thread.progress.connect(on_progress)
    thread.finished_dl.connect(on_finished)
    thread.error.connect(on_error)
    dlg._dl_thread = thread  # 保持引用，防止下载完成前被回收
    thread.start()
    dlg.exec_()


class PropellerFilenameDialog(QDialog):
    """螺旋桨文件名输入对话框 - 批量输入"""
    
    def __init__(self, parent, new_skus, existing_filenames):
        super().__init__(parent)
        self.setWindowTitle("输入螺旋桨文件名")
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint)
        self.setModal(True)
        self.setMinimumWidth(500)
        
        self.sku_inputs = {}  # 存储 SKU -> 输入框的映射
        self.existing_filenames = existing_filenames  # 已有的文件名集合
        
        layout = QVBoxLayout()
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(8)

        # 标签
        label = QLabel("请为以下螺旋桨输入文件名：")
        layout.addWidget(label)
        
        # 创建滚动区域用于多个输入框
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_widget = QWidget()
        scroll_layout = QVBoxLayout()
        
        # 为每个新SKU创建一行（商品编号 + 输入框）
        for sku in new_skus:
            row_layout = QHBoxLayout()
            
            # 左侧：商品编号标签
            sku_label = QLabel(sku)
            sku_label.setMinimumWidth(150)
            row_layout.addWidget(sku_label)
            
            # 右侧：输入框
            text_input = QLineEdit()
            text_input.setText(sku)  # 默认值为SKU本身
            row_layout.addWidget(text_input)
            
            self.sku_inputs[sku] = text_input
            scroll_layout.addLayout(row_layout)
        
        scroll_widget.setLayout(scroll_layout)
        scroll_area.setWidget(scroll_widget)
        layout.addWidget(scroll_area)
        
        # 确定按钮
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        ok_button = QPushButton("确定")
        ok_button.clicked.connect(self.validate_and_accept)
        button_layout.addWidget(ok_button)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
        self.adjustSize()
        self.setFixedSize(self.size())
    
    def validate_and_accept(self):
        """验证输入，检查是否有重名"""
        filenames = {}
        empty_skus = []
        duplicates_with_existing = []
        duplicates_within_new = []
        
        for sku, input_widget in self.sku_inputs.items():
            filename = input_widget.text().strip()
            
            if not filename:
                empty_skus.append(sku)
                continue
            
            # 检查是否与已有的映射重名
            if filename in self.existing_filenames:
                duplicates_with_existing.append(f"{sku} -> {filename}")
            
            # 检查是否与新增的其他文件名重复
            if filename in filenames.values():
                duplicates_within_new.append(f"{sku} -> {filename}")
            
            filenames[sku] = filename
        
        # 处理为空的情况
        if empty_skus:
            msg = "以下商品编号的文件名为空：\n" + "\n".join(empty_skus) + "\n\n是否跳过这些商品编号？"
            reply = QMessageBox.question(self, "文件名为空", msg)
            if reply != QMessageBox.Yes:
                return
            # 从sku_inputs中移除为空的项
            for sku in empty_skus:
                del self.sku_inputs[sku]
        
        # 检查与已有映射的重名
        if duplicates_with_existing:
            msg = "以下文件名与已有映射重名，请重新填写：\n" + "\n".join(duplicates_with_existing)
            QMessageBox.warning(self, "重名警告", msg)
            return
        
        # 检查新增文件名之间的重复
        if duplicates_within_new:
            msg = "以下文件名在新增的商品编号中重复，请重新填写：\n" + "\n".join(duplicates_within_new)
            QMessageBox.warning(self, "重复警告", msg)
            return
        
        # 验证通过，接受对话框
        self.accept()
    
    def get_filenames(self):
        """返回 SKU -> 文件名的映射"""
        result = {}
        for sku, input_widget in self.sku_inputs.items():
            result[sku] = input_widget.text()
        return result


class SupplierLabelGeneratorWindow(QMainWindow):
    """京东供应商标签与箱唛生成器主窗口。"""
    
    def __init__(self):
        super().__init__()
        self.config_manager = ConfigManager()
        
        self.setWindowTitle(APP_NAME)
        self.setObjectName("mainWindow")
        self.setFixedSize(420, 560)
        
        # Excel导入相关
        self.current_excel_file = None
        self.current_excel_workbook = None
        
        # 品牌-工作表映射关系
        self.sheet_mapping = self.load_sheet_mapping()
        
        # 应用版本和导出路径
        self.app_version = APP_VERSION
        self.export_path = self.config_manager.get('export_path', os.path.expanduser('~/Desktop'))
        self.sync_current_date = bool(
            self.config_manager.get('sync_current_date', True)
        )

        self.init_ui()
        # 主窗口高度随当前工具页的必要内容调整。
        self._fit_main_window_to_current_page()

        # 启动后延迟自动检查更新（不阻塞界面）
        QTimer.singleShot(1500, self.run_startup_update_check)
    
    def init_ui(self):
        """初始化 UI"""
        central_widget = QWidget()
        central_widget.setObjectName("appRoot")
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        switcher = QFrame()
        switcher.setObjectName("toolSwitcher")
        self.tool_switcher = switcher
        switcher_layout = QHBoxLayout(switcher)
        switcher_layout.setContentsMargins(16, 16, 16, 0)
        switcher_layout.setSpacing(8)

        self.tool_tabs = FadingTabBar()
        self.tool_tabs.setObjectName("toolTabs")
        self.tool_tabs.setExpanding(True)
        self.tool_tabs.setDrawBase(False)
        self.tool_tabs.addTab("标签箱唛生成")
        self.tool_tabs.addTab("预约取货制表")
        switcher_layout.addWidget(self.tool_tabs, 1)

        self.tool_pages = QStackedWidget()
        self.tool_pages.setObjectName("toolPages")
        self.tool_pages.addWidget(self.create_label_tool())
        self.tool_pages.addWidget(self.create_return_pickup_tool())
        self.content_top_shadow = ContentTopOuterGlow(
            self.tool_tabs, switcher
        )

        self.selected_tab_overlap = QFrame(central_widget)
        self.selected_tab_overlap.setStyleSheet(
            "background: #ffffff; border: none;"
        )
        self.selected_tab_overlap.setFixedHeight(2)
        self.selected_tab_overlap.setAttribute(
            Qt.WA_TransparentForMouseEvents, True
        )

        self.tool_tabs.currentChanged.connect(self.switch_tool_page)

        main_layout.addWidget(switcher)
        main_layout.addWidget(self.tool_pages, 1)
        self.selected_tab_overlap.raise_()
        QTimer.singleShot(0, self._update_selected_tab_overlap)
        self.switch_tool_page(0)

    def switch_tool_page(self, index):
        """切换主工具页面，并同步顶部 Tab。"""
        self.tool_pages.setCurrentIndex(index)
        if self.tool_tabs.currentIndex() != index:
            self.tool_tabs.setCurrentIndex(index)
        QTimer.singleShot(0, self._fit_main_window_to_current_page)
        QTimer.singleShot(0, self._update_selected_tab_overlap)

    def _fit_main_window_to_current_page(self):
        """两个工具页保持相同的紧凑窗口高度。"""
        if self.tool_pages.count() == 0:
            return
        compact_page = self.tool_pages.widget(0)
        target_height = (
            self.tool_switcher.sizeHint().height()
            + compact_page.sizeHint().height()
        )
        self.setFixedSize(420, target_height)

    def _update_selected_tab_overlap(self):
        """让页签白色背景向下重叠 1 像素，同时避开蓝色侧边。"""
        index = self.tool_tabs.currentIndex()
        if index < 0:
            self.selected_tab_overlap.hide()
            return

        inner_rect = self.tool_tabs.tabRect(index).adjusted(3, 0, -3, 0)
        left = self.tool_tabs.mapTo(
            self.centralWidget(), inner_rect.topLeft()
        ).x()
        content_top = self.tool_pages.mapTo(
            self.centralWidget(), QPoint(0, 0)
        ).y()
        self.selected_tab_overlap.setGeometry(
            left, content_top - 1, inner_rect.width(), 2
        )
        self.selected_tab_overlap.show()
        self.selected_tab_overlap.raise_()

    def create_return_pickup_tool(self):
        """创建预约取货制表工具页面。"""
        self.return_pickup_files = {}
        widget = QWidget()
        widget.setObjectName("returnPickupWorkspace")
        layout = QVBoxLayout(widget)
        layout.setSpacing(16)
        layout.setContentsMargins(16, 16, 16, 16)

        card_layout = QVBoxLayout()
        card_layout.setContentsMargins(0, 0, 0, 0)
        card_layout.setSpacing(12)

        title = QLabel("工作区")
        title.setObjectName("sectionTitle")

        self.return_file_name_label = ElidedLabel(
            "已导入 0/3，缺少退货订单明细、物流预约数据、机型表"
        )
        self.return_file_name_label.setObjectName("mutedText")
        self.return_file_name_label.setAlignment(
            Qt.AlignRight | Qt.AlignVCenter
        )
        self.return_file_name_label.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Preferred
        )

        title_layout = QHBoxLayout()
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(12)
        title_layout.addWidget(title, 0, Qt.AlignLeft)
        title_layout.addWidget(self.return_file_name_label, 1)
        card_layout.addLayout(title_layout)

        buttons_layout = QVBoxLayout()
        buttons_layout.setContentsMargins(0, 0, 0, 0)
        buttons_layout.setSpacing(8)

        self.return_import_btn = QPushButton("导入所需表格")
        self.return_import_btn.clicked.connect(self.import_return_pickup_files)
        self.return_import_btn.setToolTip(
            "选择退货订单明细、物流预约数据和机型表，可一次选择多个文件"
        )
        buttons_layout.addWidget(self.return_import_btn)

        self.return_export_btn = QPushButton("生成预约取货表")
        self.return_export_btn.setProperty("role", "primary")
        self.return_export_btn.setEnabled(False)
        self.return_export_btn.setToolTip("请先导入所需的 3 个工作表文件")
        self.return_export_btn.clicked.connect(self.generate_return_pickup_table)
        buttons_layout.addWidget(self.return_export_btn)
        card_layout.addLayout(buttons_layout)

        layout.addLayout(card_layout)
        layout.addStretch(1)
        return widget

    @staticmethod
    def _normalize_excel_id(value):
        """将 Excel 中可能被读成数字的业务编号统一为字符串。"""
        if value is None:
            return ""
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        text = str(value).strip()
        if text.endswith(".0") and text[:-2].isdigit():
            return text[:-2]
        return text

    def _classify_return_pickup_file(self, file_path):
        """根据表头识别三类预约取货来源文件。"""
        import openpyxl

        # 部分京东导出文件的工作表尺寸元数据不完整，普通模式才能读取完整表头。
        workbook = openpyxl.load_workbook(file_path, data_only=True)
        detected = set()
        for worksheet in workbook.worksheets:
            headers = {
                str(cell.value).strip()
                for cell in worksheet[1]
                if cell.value not in (None, "")
            }
            if {
                "退货单号", "商品编码", "实退数量", "退货机构"
            }.issubset(headers):
                detected.add("returns")
            if {"业务单号", "运单号"}.issubset(headers):
                detected.add("logistics")
            if {"SKU", "编码"}.issubset(headers):
                detected.add("models")
        workbook.close()
        if len(detected) != 1:
            return None
        return detected.pop()

    def _update_return_pickup_import_state(self):
        names = {
            "returns": "退货订单明细",
            "logistics": "物流预约数据",
            "models": "机型表",
        }
        missing = [
            label for key, label in names.items()
            if key not in self.return_pickup_files
        ]
        imported_count = 3 - len(missing)
        if not missing:
            status = "已导入 3/3 个工作表文件"
        else:
            status = f"已导入 {imported_count}/3，缺少{'、'.join(missing)}"
        self.return_file_name_label.setText(status)
        self.return_file_name_label.setToolTip("\n".join(
            f"{names[key]}：{os.path.basename(path)}"
            for key, path in self.return_pickup_files.items()
        ))
        ready = not missing
        self.return_export_btn.setEnabled(ready)
        self.return_export_btn.setToolTip(
            "" if ready else f"还需导入：{'、'.join(missing)}"
        )

    def import_return_pickup_files(self):
        """导入并自动识别预约取货制表所需的三个文件。"""
        try:
            import openpyxl  # noqa: F401
        except ImportError:
            QMessageBox.warning(
                self, "警告", "需要安装 openpyxl 库。请运行: pip install openpyxl"
            )
            return

        file_paths, _ = QFileDialog.getOpenFileNames(
            self,
            "选择退货订单明细、物流预约数据和机型表",
            "",
            "Excel 文件 (*.xlsx);;所有文件 (*)",
        )
        if not file_paths:
            return

        unrecognized = []
        failed = []
        for file_path in file_paths:
            try:
                file_type = self._classify_return_pickup_file(file_path)
                if file_type:
                    self.return_pickup_files[file_type] = file_path
                else:
                    unrecognized.append(os.path.basename(file_path))
            except Exception as error:
                failed.append(f"{os.path.basename(file_path)}：{error}")

        self._update_return_pickup_import_state()
        messages = []
        if unrecognized:
            messages.append("无法识别：" + "、".join(unrecognized))
        if failed:
            messages.append("读取失败：\n" + "\n".join(failed))
        if messages:
            QMessageBox.warning(self, "部分文件未导入", "\n\n".join(messages))

    def generate_return_pickup_table(self):
        """将三张来源表汇总为预约取货表。"""
        required = {"returns", "logistics", "models"}
        if not required.issubset(self.return_pickup_files):
            self._update_return_pickup_import_state()
            QMessageBox.warning(self, "警告", "请先导入所需的 3 个工作表文件")
            return

        default_name = "预约取货表.xlsx"
        default_path = os.path.join(self.export_path, default_name)
        output_path, _ = QFileDialog.getSaveFileName(
            self, "保存预约取货表", default_path, "Excel 文件 (*.xlsx)"
        )
        if not output_path:
            return
        if not output_path.lower().endswith(".xlsx"):
            output_path += ".xlsx"

        try:
            summary = self._build_return_pickup_workbook(output_path)
            message = (
                f"预约取货表已生成。\n\n"
                f"商品：{summary['sku_count']} 个\n"
                f"退货单：{summary['order_count']} 个\n"
                f"合计：{summary['total_quantity']} 件\n\n"
                f"保存位置：{output_path}"
            )
            if summary["missing_tracking"]:
                message += "\n\n以下退货单已保留，寄回快递单号留空：\n" + "\n".join(summary["missing_tracking"])
            if summary["order_date"] is None:
                message += "\n\n本批次没有可识别的物流下单时间，日期已留空。"
            if summary["missing_tracking"] or summary["order_date"] is None:
                QMessageBox.warning(self, "已生成，请核对预约信息", message)
            else:
                QMessageBox.information(self, "生成完成", message)
        except Exception as error:
            QMessageBox.critical(self, "生成失败", str(error))

    def _build_return_pickup_workbook(self, output_path):
        """执行预约取货表的数据关联、透视和格式化。"""
        import re
        from collections import defaultdict
        from datetime import date, datetime
        from decimal import Decimal, InvalidOperation

        import openpyxl
        from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
        from openpyxl.utils import get_column_letter

        def header_map(worksheet):
            return {
                str(worksheet.cell(1, column).value).strip(): column
                for column in range(1, worksheet.max_column + 1)
                if worksheet.cell(1, column).value not in (None, "")
            }

        def quantity(value):
            if value in (None, ""):
                return Decimal("0")
            try:
                return Decimal(str(value))
            except InvalidOperation as error:
                raise ValueError(f"无法识别实退数量：{value}") from error

        def excel_number_or_text(value):
            text = self._normalize_excel_id(value)
            return int(text) if text.isdigit() else text

        returns_wb = openpyxl.load_workbook(
            self.return_pickup_files["returns"], data_only=True
        )
        returns_ws = returns_wb.active
        returns_headers = header_map(returns_ws)
        required_return_headers = {
            "退货单号", "商品编码", "实退数量", "退货机构"
        }
        if not required_return_headers.issubset(returns_headers):
            raise ValueError("退货订单明细缺少必要字段。")

        rows = []
        order_first_seen = {}
        sku_first_seen = {}
        for row_index in range(2, returns_ws.max_row + 1):
            order_id = self._normalize_excel_id(
                returns_ws.cell(row_index, returns_headers["退货单号"]).value
            )
            sku = self._normalize_excel_id(
                returns_ws.cell(row_index, returns_headers["商品编码"]).value
            )
            institution = str(
                returns_ws.cell(row_index, returns_headers["退货机构"]).value or ""
            ).strip()
            if not order_id or not sku or not institution:
                continue
            qty = quantity(
                returns_ws.cell(row_index, returns_headers["实退数量"]).value
            )
            rows.append((order_id, sku, institution, qty))
            order_first_seen.setdefault(order_id, len(order_first_seen))
            sku_first_seen.setdefault(sku, len(sku_first_seen))
        returns_wb.close()
        if not rows:
            raise ValueError("退货订单明细中没有可生成的数据。")

        order_institution = {}
        for order_id, _, institution, _ in rows:
            existing = order_institution.setdefault(order_id, institution)
            if existing != institution:
                raise ValueError(f"退货单 {order_id} 对应了多个退货机构。")

        city_priority = {
            name: index for index, name in enumerate([
                "北京", "北京逆向", "成都", "德州", "广州", "广州逆向",
                "杭州", "上海", "沈阳", "武汉", "西安", "郑州"
            ])
        }
        orders = sorted(
            order_institution,
            key=lambda order_id: (
                city_priority.get(order_institution[order_id], 999),
                order_first_seen[order_id],
            ),
        )
        skus = sorted(sku_first_seen, key=sku_first_seen.get)

        logistics_wb = openpyxl.load_workbook(
            self.return_pickup_files["logistics"], data_only=True
        )
        logistics_ws = logistics_wb.active
        logistics_headers = header_map(logistics_ws)
        if not {"业务单号", "运单号"}.issubset(logistics_headers):
            raise ValueError("物流预约数据缺少业务单号或运单号字段。")
        tracking_map = {}
        source_date = None
        date_column = logistics_headers.get("下单时间")
        for row_index in range(2, logistics_ws.max_row + 1):
            business_id = self._normalize_excel_id(
                logistics_ws.cell(row_index, logistics_headers["业务单号"]).value
            )
            tracking_number = self._normalize_excel_id(
                logistics_ws.cell(row_index, logistics_headers["运单号"]).value
            )
            if business_id and tracking_number:
                tracking_map[business_id] = tracking_number
            if source_date is None and date_column and business_id in order_institution:
                value = logistics_ws.cell(row_index, date_column).value
                if isinstance(value, date):
                    source_date = value.date() if isinstance(value, datetime) else value
                elif isinstance(value, str):
                    match = re.match(r"\s*(\d{4})[-/](\d{1,2})[-/](\d{1,2})(?!\d)", value)
                    if match:
                        try:
                            source_date = date(*map(int, match.groups()))
                        except ValueError:
                            continue
        logistics_wb.close()

        models_wb = openpyxl.load_workbook(
            self.return_pickup_files["models"], data_only=True
        )
        models_ws = None
        models_headers = None
        for worksheet in models_wb.worksheets:
            candidate_headers = header_map(worksheet)
            if {"SKU", "编码"}.issubset(candidate_headers):
                models_ws = worksheet
                models_headers = candidate_headers
                break
        if models_ws is None:
            models_wb.close()
            raise ValueError("机型表中未找到 SKU 和编码字段。")
        model_map = {}
        for row_index in range(2, models_ws.max_row + 1):
            sku = self._normalize_excel_id(
                models_ws.cell(row_index, models_headers["SKU"]).value
            )
            model_code = models_ws.cell(row_index, models_headers["编码"]).value
            if sku and model_code not in (None, ""):
                model_map[sku] = str(model_code).strip()
        models_wb.close()

        missing_tracking = [
            f"{order_institution[order]}：{order}" for order in orders if order not in tracking_map
        ]
        missing_models = [sku for sku in skus if not model_map.get(sku)]
        if missing_models:
            raise ValueError("机型表缺少以下 SKU 的编码：\n" + "、".join(missing_models))

        pivot = defaultdict(Decimal)
        for order_id, sku, _, qty in rows:
            pivot[(sku, order_id)] += qty

        output_wb = openpyxl.Workbook()
        worksheet = output_wb.active
        worksheet.title = "Sheet1"

        duplicate_counts = defaultdict(int)
        warehouse_headers = []
        for order_id in orders:
            institution = order_institution[order_id]
            duplicate_counts[institution] += 1
            suffix = duplicate_counts[institution]
            warehouse_headers.append(
                institution if suffix == 1 else f"{institution}{suffix}"
            )
        headers = ["日期", "商品编码", "编号", "合计"] + warehouse_headers
        worksheet.append(headers)

        for sku in skus:
            quantities = [pivot[(sku, order_id)] for order_id in orders]
            total = sum(quantities, Decimal("0"))
            worksheet.append([
                source_date,
                excel_number_or_text(sku),
                model_map[sku],
                int(total) if total == total.to_integral() else float(total),
                *[
                    int(value) if value == value.to_integral() else float(value)
                    for value in quantities
                ],
            ])

        total_row = worksheet.max_row + 1
        column_totals = [
            sum((pivot[(sku, order_id)] for sku in skus), Decimal("0"))
            for order_id in orders
        ]
        grand_total = sum(column_totals, Decimal("0"))
        worksheet.append([
            source_date, "合计", None,
            int(grand_total) if grand_total == grand_total.to_integral() else float(grand_total),
            *[
                int(value) if value == value.to_integral() else float(value)
                for value in column_totals
            ],
        ])

        tracking_row = worksheet.max_row + 1
        worksheet.append([
            source_date, "寄回快递单号", None, None,
            *[tracking_map.get(order) for order in orders],
        ])
        order_row = worksheet.max_row + 1
        worksheet.append([
            source_date, "采购单号", None, None,
            *[excel_number_or_text(order) for order in orders],
        ])
        worksheet.merge_cells(start_row=total_row, start_column=2, end_row=total_row, end_column=3)
        worksheet.merge_cells(start_row=tracking_row, start_column=2, end_row=tracking_row, end_column=3)
        worksheet.merge_cells(start_row=order_row, start_column=2, end_row=order_row, end_column=3)

        dark_fill = PatternFill("solid", fgColor="FFF8CBAD")
        light_fill = PatternFill("solid", fgColor="FFFCE4D6")
        white_fill = PatternFill("solid", fgColor="FFFFFFFF")
        thin = Side(style="thin", color="FF000000")
        border = Border(left=thin, right=thin, top=thin, bottom=thin)
        center = Alignment(horizontal="center", vertical="center")
        center_wrap = Alignment(horizontal="center", vertical="center", wrap_text=True)

        for column in range(1, worksheet.max_column + 1):
            cell = worksheet.cell(1, column)
            cell.border = border
            cell.alignment = center_wrap if column >= 5 else center
            cell.fill = dark_fill if column <= 4 else light_fill
            cell.font = Font(
                name="微软雅黑", size=14 if column <= 4 else 12, bold=True,
                color="FF000000"
            )
            cell.number_format = "0"

        for row in range(2, total_row):
            worksheet.row_dimensions[row].height = 21
            for column in range(1, worksheet.max_column + 1):
                cell = worksheet.cell(row, column)
                cell.border = border
                cell.alignment = Alignment(
                    horizontal="left" if column == 3 else "center",
                    vertical="center",
                    wrap_text=True if column >= 5 else None,
                )
                if column == 1:
                    cell.font = Font(name="微软雅黑", size=10, color="FF000000")
                    cell.number_format = 'yyyy"年"m"月"d"日";@'
                elif column in (2, 3):
                    cell.font = Font(name="微软雅黑", size=10, color="FF000000")
                    if column == 2:
                        cell.number_format = '0_);[Red]\\(0\\)'
                elif column == 4:
                    cell.fill = dark_fill
                    cell.font = Font(name="微软雅黑", size=14, bold=True, color="FF000000")
                    cell.number_format = "0"
                else:
                    cell.fill = white_fill
                    cell.font = Font(
                        name="微软雅黑", size=12, bold=True,
                        color="FFFF0000" if cell.value else "FF000000"
                    )
                    cell.number_format = "0"

        for row in (total_row, tracking_row, order_row):
            worksheet.row_dimensions[row].height = 24.75
            for column in range(1, worksheet.max_column + 1):
                cell = worksheet.cell(row, column)
                cell.border = border
                cell.alignment = center
                if column == 1:
                    cell.font = Font(name="微软雅黑", size=10, color="FF000000")
                    cell.number_format = 'yyyy"年"m"月"d"日";@'
                elif column in (2, 3):
                    cell.fill = dark_fill
                    cell.font = Font(name="微软雅黑", size=18, bold=True, color="FF000000")
                    if column == 2:
                        cell.number_format = "0"
                elif column == 4:
                    cell.fill = dark_fill
                    cell.font = Font(name="微软雅黑", size=14 if row == total_row else 9,
                                     bold=True, color="FF000000")
                    cell.number_format = "0"
                elif row == total_row:
                    cell.fill = dark_fill
                    cell.font = Font(name="微软雅黑", size=16, bold=True, color="FF000000")
                    cell.number_format = "0"
                elif row == tracking_row:
                    cell.font = Font(name="微软雅黑", size=8, color="FF000000")
                else:
                    cell.fill = dark_fill
                    cell.font = Font(name="微软雅黑", size=8, bold=True, color="FFFF0000")

        worksheet.row_dimensions[1].height = 21
        widths = {"A": 14.75, "B": 14.375, "C": 19.125, "D": 12.875}
        for letter, width in widths.items():
            worksheet.column_dimensions[letter].width = width
        for column in range(5, worksheet.max_column + 1):
            worksheet.column_dimensions[get_column_letter(column)].width = 13

        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        output_wb.save(output_path)
        return {
            "sku_count": len(skus),
            "order_count": len(orders),
            "missing_tracking": missing_tracking,
            "order_date": source_date,
            "total_quantity": int(grand_total) if grand_total == grand_total.to_integral() else float(grand_total),
        }
    
    def show_app_settings(self):
        """显示应用设置对话框"""
        dialog = AppSettingsDialog(self, self.app_version, self.export_path, self.config_manager)
        dialog.exec_()
        # 对话框关闭时保存导出路径（无论是关闭还是确定）
        new_export_path = dialog.get_export_path()
        if new_export_path != self.export_path:
            self.export_path = new_export_path
            self.config_manager.set('export_path', self.export_path)
            self.config_manager.save_config()
    
    def run_startup_update_check(self):
        """启动后自动检查更新：在后台线程请求，若有新版本且未忽略则弹窗。"""
        self._update_thread = UpdateCheckThread()
        self._update_thread.result.connect(self._on_startup_update_result)
        self._update_thread.start()

    def _on_startup_update_result(self, latest_version, release_url, direct_download_url):
        if not latest_version or not release_url:
            return
        ignored = self.config_manager.get('ignored_versions', [])
        if latest_version in ignored:
            return
        if _version_key(latest_version) > _version_key(self.app_version):
            show_new_version_dialog(
                self, self.app_version, latest_version, release_url,
                direct_download_url or None, self.config_manager
            )

    def on_sn_prefix_changed(self, prefix):
        """品牌前缀改变时的处理"""
        # 年份下拉栏始终显示 2025/2026
        # 在预览和生成时根据前缀转换为相应格式
        pass
    
    def import_excel_file(self):
        """导入Excel文件"""
        try:
            import openpyxl
        except ImportError:
            QMessageBox.warning(self, "警告", "需要安装openpyxl库。请运行: pip install openpyxl")
            return
        
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择Excel文件", "", "Excel文件 (*.xlsx *.xls);;所有文件 (*)"
        )
        
        if not file_path:
            return
        
        try:
            # 获取文件名（不含路径和扩展名）
            import os
            file_name = os.path.basename(file_path)
            file_name_without_ext = os.path.splitext(file_name)[0]
            
            # 加载Excel文件，使用 data_only=True 显示公式的计算结果
            workbook = openpyxl.load_workbook(file_path, data_only=True)
            # 从文件名中检测类型
            detected_type = ""
            if "3C" in file_name_without_ext or "3c" in file_name_without_ext:
                detected_type = "3C"
            elif "玩具" in file_name_without_ext or "toy" in file_name_without_ext.lower():
                detected_type = "玩具"
            elif "螺旋桨" in file_name_without_ext or "propeller" in file_name_without_ext.lower():
                detected_type = "螺旋桨"
            
            if detected_type:
                # 自动选中下拉栏
                self.preview_type_combo.setCurrentText(detected_type)
            else:
                # 无法自动识别，弹出对话框让用户选择
                items = ["3C", "玩具"]
                selected_type, ok = QInputDialog.getItem(
                    self, "选择类型", "无法自动识别文件类型，请选择:", items, 0, False
                )
                if ok and selected_type:
                    detected_type = selected_type
                    self.preview_type_combo.setCurrentText(detected_type)
                else:
                    return
            
            self.current_excel_file = file_path
            self.current_excel_workbook = workbook
            
            print(f"[DEBUG] import_excel_file: detected_type={detected_type}")
            print(f"[DEBUG] sheet_mapping keys: {list(self.sheet_mapping.keys())}")
            print(f"[DEBUG] workbook.sheetnames: {workbook.sheetnames}")
            
            # 从表格中识别日期和年份
            detected_date, detected_year = self.extract_date_from_workbook(workbook, detected_type)
            print(f"[DEBUG] 识别结果: detected_date={detected_date}, detected_year={detected_year}")
            
            if detected_date and not self.sync_current_date:
                self.export_date_input.setText(detected_date)
            if detected_year:
                self.export_year_input.setText(detected_year)
            
            # 检查工作表是否匹配设置
            self.check_sheet_mapping(detected_type, workbook)
            
            # 更新文件名标签
            self.file_name_label.setText(f"已加载: {file_name}")
            self.open_excel_btn.setEnabled(True)
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"导入Excel文件失败: {str(e)}")

    def open_excel_file(self):
        """使用系统默认的表格软件打开当前工作表文件。"""
        if not self.current_excel_file or not os.path.isfile(self.current_excel_file):
            QMessageBox.warning(self, "提示", "请先导入工作表文件")
            return

        try:
            if sys.platform == "win32":
                os.startfile(self.current_excel_file)
            else:
                import subprocess
                command = ["open", self.current_excel_file] if sys.platform == "darwin" else ["xdg-open", self.current_excel_file]
                subprocess.Popen(command)
        except OSError as exc:
            QMessageBox.critical(self, "打开失败", f"无法打开工作表文件：{exc}")
    
    def extract_date_from_workbook(self, workbook, label_type):
        """从工作表中识别日期和年份，检查所有映射工作表的日期是否一致"""
        try:
            print(f"[DEBUG] extract_date_from_workbook: label_type={label_type}")
            
            # 根据类型获取对应的工作表
            if label_type not in self.sheet_mapping:
                print(f"[DEBUG] label_type 不在 sheet_mapping 中")
                return "", ""
            
            brands = self.sheet_mapping[label_type]
            print(f"[DEBUG] brands={brands}")
            
            if not brands:
                print(f"[DEBUG] brands 为空")
                return "", ""
            
            # 收集所有工作表的日期和年份
            all_dates = []
            all_years = []
            
            # 获取识别配置
            recognize_config = self.config_manager.get('recognize_config', {
                'sheet_name': '勿改动！机型',
                'row': 2,
                'column': 10  # J列
            })
            
            sheet_name = recognize_config.get('sheet_name', '勿改动！机型')
            row = recognize_config.get('row', 2)
            column = recognize_config.get('column', 10)
            
            # 检查是否有指定的工作表
            if sheet_name in workbook.sheetnames:
                # 从指定工作表的指定单元格读取日期
                lookup_ws = workbook[sheet_name]
                date_cell = lookup_ws.cell(row, column)
                if date_cell.value:
                    date_value = str(date_cell.value).strip()
                    print(f"[DEBUG] 从{sheet_name}工作表{row}行{column}列读取日期: {date_value}")
                    
                    if label_type == "3C":
                        # 3C: YYMMDD 格式，如 251208
                        if len(date_value) >= 6 and date_value.isdigit():
                            year_part = date_value[:2]  # 前2位是年份
                            date_part = date_value[2:6]  # 中间4位是MMDD
                            all_years.append(f"20{year_part}")
                            all_dates.append(date_part)
                            print(f"[DEBUG] 3C格式: 年份={year_part}, 日期={date_part}")
                    elif label_type == "玩具":
                        # 玩具: YYYYMMDD 格式，如 20261208
                        if len(date_value) >= 8 and date_value.isdigit():
                            year_part = date_value[:4]  # 前4位是年份
                            date_part = date_value[4:8]  # 后4位是MMDD
                            all_years.append(year_part)
                            all_dates.append(date_part)
                            print(f"[DEBUG] 玩具格式: 年份={year_part}, 日期={date_part}")
            
            # 如果没有找到日期，尝试从配货表中查找
            if not all_dates:
                for brand, sheets in brands.items():
                    for sheet_name in sheets:
                        if sheet_name not in workbook.sheetnames:
                            print(f"[DEBUG] 工作表不存在: {sheet_name}")
                            continue
                        
                        ws = workbook[sheet_name]
                        
                        # 从第 2 行开始查找 D 列的 SN 码
                        for row in range(2, min(20, ws.max_row + 1)):
                            sn_cell = ws.cell(row, 4)  # D 列
                            if sn_cell.value:
                                sn_value = sn_cell.value
                                sn_str = str(sn_value).strip()
                                
                                print(f"[DEBUG] 工作表: {sheet_name}, 行: {row}, SN: {sn_str}")
                                
                                # 如果是公式，尝试解析VLOOKUP公式
                                if sn_str.startswith("="):
                                    print(f"[DEBUG] 检测到公式: {sn_str}")
                                    sn_str = self.evaluate_vlookup_formula(sn_str, workbook, ws)
                                    if not sn_str:
                                        print(f"[DEBUG] 无法解析公式")
                                        continue
                                
                                # 从 SN 中提取日期
                                date = self.extract_date_from_sn(sn_str)
                                # 从 SN 中提取年份
                                year = self.extract_year_from_sn(sn_str, label_type)
                                print(f"[DEBUG] 提取的日期: {date}, 年份: {year}")
                                
                                if date:
                                    all_dates.append(date)
                                if year:
                                    all_years.append(year)
                                
                                # 找到第一个有效的日期后就停止
                                if date:
                                    break
                        
                        # 如果已经找到日期，就停止查找其他工作表
                        if all_dates:
                            break
            
            if not all_dates or not all_years:
                print(f"[DEBUG] 未找到有效的日期或年份")
                return "", ""
            
            # 检查所有日期是否一致
            unique_dates = set(all_dates)
            unique_years = set(all_years)
            
            print(f"[DEBUG] 所有日期: {all_dates}, 唯一日期: {unique_dates}")
            print(f"[DEBUG] 所有年份: {all_years}, 唯一年份: {unique_years}")
            
            if len(unique_dates) > 1 or len(unique_years) > 1:
                # 日期或年份不一致，弹窗提示
                date_str = ", ".join(unique_dates)
                year_str = ", ".join(unique_years)
                QMessageBox.warning(
                    self, 
                    "警告", 
                    f"不同工作表中的日期或年份不一致:\n日期: {date_str}\n年份: {year_str}\n请手动修改"
                )
                return "", ""
            
            # 日期和年份一致，返回第一个
            return all_dates[0], all_years[0]
        
        except Exception as e:
            print(f"[DEBUG] 从工作表中识别日期失败: {str(e)}")
            import traceback
            traceback.print_exc()
            return "", ""
    
    def evaluate_vlookup_formula(self, formula, workbook, current_sheet=None):
        """解析VLOOKUP公式并返回结果"""
        try:
            import re
            
            # 匹配 VLOOKUP 公式，支持列范围（如A:G）和单元格范围（如A1:G100）
            # 例如: =VLOOKUP(A2,'Sheet1'!A:G,7,0) 或 =VLOOKUP(A2,Sheet1!A1:G100,2,FALSE)
            pattern = r"=VLOOKUP\s*\(\s*([^,]+)\s*,\s*'?([^'!]+)'?\s*!\s*([A-Z]+(?::\s*[A-Z]+|\d+:[A-Z]+\d+))\s*,\s*(\d+)\s*,\s*([^)]+)\s*\)"
            match = re.match(pattern, formula, re.IGNORECASE)
            
            if not match:
                print(f"[DEBUG] 无法匹配VLOOKUP公式: {formula}")
                return ""
            
            lookup_value_ref = match.group(1).strip()
            lookup_sheet = match.group(2).strip()
            lookup_range = match.group(3).strip()
            col_index = int(match.group(4))
            
            print(f"[DEBUG] VLOOKUP参数: lookup_value_ref={lookup_value_ref}, lookup_sheet={lookup_sheet}, lookup_range={lookup_range}, col_index={col_index}")
            
            # 移除绝对引用符号
            lookup_value_ref = lookup_value_ref.replace('$', '')
            
            # 解析单元格引用（如 A2）
            cell_match = re.match(r'([A-Z]+)(\d+)', lookup_value_ref, re.IGNORECASE)
            if not cell_match:
                print(f"[DEBUG] 无法解析单元格引用: {lookup_value_ref}")
                return ""
            
            col_letter = cell_match.group(1)
            row_num = int(cell_match.group(2))
            
            # 获取当前工作表
            if current_sheet is None:
                current_sheet = workbook.active
            current_ws = current_sheet
            lookup_cell = current_ws[f"{col_letter}{row_num}"]
            lookup_value = lookup_cell.value
            
            print(f"[DEBUG] 查找值: {lookup_value}")
            
            # 获取查找表所在的工作表
            if lookup_sheet not in workbook.sheetnames:
                print(f"[DEBUG] 查找表工作表不存在: {lookup_sheet}")
                return ""
            
            lookup_ws = workbook[lookup_sheet]
            
            # 解析查找范围
            lookup_range_clean = lookup_range.replace('$', '').replace(' ', '')
            
            # 检查是否是列范围（如 A:G）
            if ':' in lookup_range_clean and not any(c.isdigit() for c in lookup_range_clean.split(':')[0]):
                # 列范围，如 A:G
                range_parts = lookup_range_clean.split(':')
                start_col = range_parts[0]
                end_col = range_parts[1]
                start_row = 1
                end_row = lookup_ws.max_row
            else:
                # 单元格范围，如 A1:G100
                range_match = re.match(r'([A-Z]+)(\d+):([A-Z]+)(\d+)', lookup_range_clean, re.IGNORECASE)
                if not range_match:
                    print(f"[DEBUG] 无法解析查找范围: {lookup_range}")
                    return ""
                
                start_col = range_match.group(1)
                start_row = int(range_match.group(2))
                end_col = range_match.group(3)
                end_row = int(range_match.group(4))
            
            # 转换列字母为数字
            start_col_num = ord(start_col.upper()) - ord('A') + 1
            
            print(f"[DEBUG] 查找范围: 行{start_row}-{end_row}, 列{start_col_num}")
            
            # 在查找表中查找值
            for row in range(start_row, end_row + 1):
                cell_value = lookup_ws.cell(row, start_col_num).value
                if cell_value == lookup_value:
                    # 找到匹配的行，返回指定列的值
                    result_cell = lookup_ws.cell(row, start_col_num + col_index - 1)
                    result = result_cell.value
                    print(f"[DEBUG] VLOOKUP结果: {result}")
                    return str(result).strip() if result else ""
            
            print(f"[DEBUG] 在查找表中未找到匹配值: {lookup_value}")
            return ""
        
        except Exception as e:
            print(f"[DEBUG] 解析VLOOKUP公式失败: {str(e)}")
            import traceback
            traceback.print_exc()
            return ""
    def extract_date_from_sn(self, sn):
        """从 SN 中提取日期（MMDD 格式）"""
        try:
            sn_str = str(sn).strip()
            if not sn_str:
                return ""
            
            print(f"[DEBUG] extract_date_from_sn: sn_str={sn_str}, len={len(sn_str)}")
            
            # 日期是倒数第 4~7 位（从右往左数）
            if len(sn_str) >= 7:
                date = sn_str[-7:-3]  # 倒数第 7 到 4 位
                print(f"[DEBUG] 提取的日期: {date}")
                # 验证日期格式（MMDD）
                if date.isdigit() and len(date) == 4:
                    return date
            
            return ""
        except Exception as e:
            print(f"[DEBUG] 从 SN 中提取日期失败: {str(e)}")
            return ""
    
    def extract_year_from_sn(self, sn, label_type):
        """从 SN 中提取年份"""
        try:
            sn_str = str(sn).strip()
            if not sn_str:
                return ""
            
            print(f"[DEBUG] extract_year_from_sn: sn_str={sn_str}, label_type={label_type}, len={len(sn_str)}")
            
            # 根据类型确定年份位置
            if label_type == "3C":
                # 3C（SG）：年份是倒数第 8~9 位（2 位）
                if len(sn_str) >= 9:
                    year = sn_str[-9:-7]  # 倒数第 9 到 8 位
                    print(f"[DEBUG] 3C 提取的年份: {year}")
                    if year.isdigit() and len(year) == 2:
                        # 转换为完整年份（25 -> 2025）
                        return f"20{year}"
            elif label_type == "玩具":
                # 玩具（NB）：年份是倒数第 8~11 位（4 位）
                if len(sn_str) >= 11:
                    year = sn_str[-11:-7]  # 倒数第 11 到 8 位
                    print(f"[DEBUG] 玩具提取的年份: {year}")
                    if year.isdigit() and len(year) == 4:
                        return year
            
            return ""
        except Exception as e:
            print(f"[DEBUG] 从 SN 中提取年份失败: {str(e)}")
            return ""
    
    def parse_sn(self, sn):
        """
        从SN序列号中解析出各个部分
        
        SG格式: SG + 序号(1-3位) + 年份(2位) + 日期(4位) + 批次(3位)
        NB格式: NB + 序号(1-3位) + 年份(4位) + 日期(4位) + 批次(3位)
        
        Args:
            sn: 完整的SN序列号，如 "SG001202601001" 或 "NB001202501001"
            
        Returns:
            dict: 包含 prefix, seq, year, date, batch 的字典
        """
        if not sn or len(sn) < 2:
            return None
        
        prefix = sn[:2]
        rest = sn[2:]
        
        try:
            if prefix in ["SG", "SN"]:
                # SG/SN: 序号(1-3位) + 年份(2位) + 日期(4位) + 批次(3位)
                # 从后往前: 批次(3) + 日期(4) + 年份(2) + 序号(剩余)
                batch = rest[-3:]
                date = rest[-7:-3]
                year = rest[-9:-7]
                seq = rest[:-9]
                
                return {
                    'prefix': prefix,
                    'seq': seq,
                    'year': year,
                    'date': date,
                    'batch': batch
                }
            elif prefix == "NB":
                # NB: 序号(1-3位) + 年份(4位) + 日期(4位) + 批次(3位)
                # 从后往前: 批次(3) + 日期(4) + 年份(4) + 序号(剩余)
                batch = rest[-3:]
                date = rest[-7:-3]
                year = rest[-11:-7]
                seq = rest[:-11]
                
                return {
                    'prefix': prefix,
                    'seq': seq,
                    'year': year,
                    'date': date,
                    'batch': batch
                }
        except:
            return None
        
        return None
    
    def on_type_changed(self, type_name):
        """筛选类型改变时的处理"""
        # 根据类型自动设置 SN 前缀
        if type_name == "3C":
            self.label_sn_prefix.blockSignals(True)
            self.label_sn_prefix.setCurrentText("SG")
            self.label_sn_prefix.blockSignals(False)
            # 启用69码和SN字段
            self.label_code69_label.setEnabled(True)
            self.label_code69_input.setEnabled(True)
            self.label_sn_label.setEnabled(True)
            self.label_sn_prefix.setEnabled(True)
            self.label_sn_seq.setEnabled(True)
            self.label_sn_year.setEnabled(True)
            self.label_sn_year.setText("2026")  # 恢复默认值
            self.label_sn_date.setEnabled(True)
            self.label_sn_batch.setEnabled(True)
            self.label_sn_batch.setText("001")  # 恢复默认值
        elif type_name == "玩具":
            self.label_sn_prefix.blockSignals(True)
            self.label_sn_prefix.setCurrentText("NB")
            self.label_sn_prefix.blockSignals(False)
            # 启用69码和SN字段
            self.label_code69_label.setEnabled(True)
            self.label_code69_input.setEnabled(True)
            self.label_sn_label.setEnabled(True)
            self.label_sn_prefix.setEnabled(True)
            self.label_sn_seq.setEnabled(True)
            self.label_sn_year.setEnabled(True)
            self.label_sn_year.setText("2026")  # 恢复默认值
            self.label_sn_date.setEnabled(True)
            self.label_sn_batch.setEnabled(True)
            self.label_sn_batch.setText("001")  # 恢复默认值
        elif type_name == "螺旋桨":
            # 禁用69码和SN字段，但保持日期启用
            self.label_code69_label.setEnabled(False)
            self.label_code69_input.setEnabled(False)
            self.label_code69_input.clear()
            self.label_sn_label.setEnabled(False)
            self.label_sn_prefix.setEnabled(False)
            self.label_sn_prefix.setCurrentIndex(-1)  # 空选
            self.label_sn_seq.setEnabled(False)
            self.label_sn_seq.clear()
            self.label_sn_year.setEnabled(False)
            self.label_sn_year.clear()  # 清空填写框
            self.label_sn_date.setEnabled(True)  # 日期保持启用
            self.label_sn_batch.setEnabled(False)
            self.label_sn_batch.clear()
    
    def on_box_type_changed(self, type_name):
        """箱唛筛选类型改变时的处理"""
        # 根据类型自动填充商家名称
        if type_name == "3C":
            self.box_vendor_input.setText("ststthmyyx")
        elif type_name == "玩具":
            self.box_vendor_input.setText("stsnb")
    
    @staticmethod
    def convert_year_format(year_str: str, prefix: str) -> str:
        """
        根据 SN 前缀转换年份格式
        
        Args:
            year_str: 年份字符串 (2025 或 2026)
            prefix: SN 前缀 (SG, SN, NB)
            
        Returns:
            转换后的年份字符串
        """
        if prefix in ["SG", "SN"]:
            # SG/SN: 2位年份 (25, 26)
            if year_str == "2025":
                return "25"
            elif year_str == "2026":
                return "26"
        elif prefix == "NB":
            # NB: 4位年份 (2025, 2026)
            return year_str
        
        return year_str
    
    def on_brand_changed(self, brand):
        """品牌改变时的处理"""
        # 品牌改变时不再改变前缀，前缀由筛选类型决定
        pass
    
    
    def create_label_tool(self):
        """创建标签箱唛工具页面"""
        widget = QWidget()
        widget.setObjectName("workspace")
        layout = QVBoxLayout(widget)
        layout.setSpacing(16)
        layout.setContentsMargins(16, 16, 16, 16)

        data_card_layout = QVBoxLayout()
        data_card_layout.setContentsMargins(0, 0, 0, 0)
        data_card_layout.setSpacing(12)
        data_title = QLabel("工作区")
        data_title.setObjectName("sectionTitle")

        self.file_name_label = ElidedLabel("尚未导入工作表文件")
        self.file_name_label.setObjectName("mutedText")
        self.file_name_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.file_name_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

        title_layout = QHBoxLayout()
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(12)
        title_layout.addWidget(data_title, 0, Qt.AlignLeft)
        title_layout.addWidget(self.file_name_label, 1)
        data_card_layout.addLayout(title_layout)

        data_layout = QGridLayout()
        data_layout.setContentsMargins(0, 0, 0, 0)
        data_layout.setHorizontalSpacing(8)
        data_layout.setVerticalSpacing(8)

        import_excel_btn = QPushButton("导入 Excel")
        import_excel_btn.clicked.connect(self.import_excel_file)
        data_layout.addWidget(import_excel_btn, 0, 0)

        self.open_excel_btn = QPushButton("打开工作表文件")
        self.open_excel_btn.setEnabled(False)
        self.open_excel_btn.clicked.connect(self.open_excel_file)
        data_layout.addWidget(self.open_excel_btn, 0, 1)

        add_label_btn = QPushButton("新增标签")
        add_label_btn.clicked.connect(self.show_label_dialog)
        data_layout.addWidget(add_label_btn, 1, 0)

        add_box_btn = QPushButton("新增箱唛")
        add_box_btn.clicked.connect(self.show_box_dialog)
        data_layout.addWidget(add_box_btn, 1, 1)

        mapping_settings_btn = QPushButton("应用设置")
        mapping_settings_btn.clicked.connect(self.show_sheet_mapping_dialog)
        data_layout.addWidget(mapping_settings_btn, 2, 0)

        export_btn = QPushButton("导出文件")
        export_btn.setProperty("role", "primary")
        export_btn.clicked.connect(self.export_label_box)
        data_layout.addWidget(export_btn, 2, 1)
        data_layout.setColumnStretch(0, 1)
        data_layout.setColumnStretch(1, 1)
        data_card_layout.addLayout(data_layout)
        layout.addLayout(data_card_layout)

        options_group = QFrame(widget)
        options_group.setObjectName("sectionCard")
        options_card_layout = QVBoxLayout(options_group)
        options_card_layout.setContentsMargins(16, 16, 16, 16)
        options_card_layout.setSpacing(12)
        options_title = QLabel("生成选项")
        options_title.setObjectName("sectionTitle")
        options_card_layout.addWidget(options_title, 0, Qt.AlignLeft)

        options_layout = QGridLayout()
        options_layout.setContentsMargins(0, 0, 0, 0)
        options_layout.setHorizontalSpacing(8)
        options_layout.setVerticalSpacing(8)

        options_layout.addWidget(QLabel("类型"), 0, 0)
        self.preview_type_combo = ModernComboBox()
        self.preview_type_combo.addItems(["3C", "玩具"])
        self.preview_type_combo.setCurrentText("3C")
        options_layout.addWidget(self.preview_type_combo, 0, 1)

        options_layout.addWidget(QLabel("年份"), 1, 0)
        self.export_year_input = QLineEdit()
        self.export_year_input.setPlaceholderText("YYYY")
        current_year = beijing_now().year
        self.export_year_input.setText(str(current_year))
        options_layout.addWidget(self.export_year_input, 1, 1)

        options_layout.addWidget(QLabel("日期"), 2, 0)
        self.export_date_input = QLineEdit()
        self.export_date_input.setPlaceholderText("MMDD")
        self.export_date_input.setText(beijing_date_mmdd())
        options_layout.addWidget(self.export_date_input, 2, 1)

        options_layout.addWidget(QLabel("生成内容"), 3, 0)
        output_layout = QHBoxLayout()
        output_layout.setSpacing(18)
        self.output_label_checkbox = QCheckBox("标签")
        self.output_label_checkbox.setChecked(True)
        output_layout.addWidget(self.output_label_checkbox)

        self.output_box_checkbox = QCheckBox("箱唛")
        self.output_box_checkbox.setChecked(True)
        output_layout.addWidget(self.output_box_checkbox)

        self.output_order_checkbox = QCheckBox("预定表")
        self.output_order_checkbox.setChecked(False)
        self.output_order_checkbox.stateChanged.connect(self.on_order_checkbox_changed)
        output_layout.addWidget(self.output_order_checkbox)
        output_layout.addStretch()
        options_layout.addLayout(output_layout, 3, 1)

        recognize_settings_btn = QPushButton("识别设置")
        recognize_settings_btn.clicked.connect(self.show_recognize_settings_dialog)
        options_layout.addWidget(recognize_settings_btn, 4, 1)
        options_layout.setColumnStretch(1, 1)
        options_card_layout.addLayout(options_layout)
        options_group.setVisible(False)
        layout.addStretch(1)
        return widget
    
    def show_recognize_settings_dialog(self):
        """显示识别设置对话框"""
        dialog = RecognizeSettingsDialog(self)
        dialog.exec_()
    
    def on_order_checkbox_changed(self):
        """预定表复选框改变时的处理"""
        if self.output_order_checkbox.isChecked():
            # 当预定表被勾选时，清空标签和箱唛的勾选
            self.output_label_checkbox.setChecked(False)
            self.output_box_checkbox.setChecked(False)
    
    def show_label_dialog(self):
        """显示标签生成对话框"""
        dialog = LabelDialog(self)
        dialog.exec_()
    
    def show_box_dialog(self):
        """显示箱唛生成对话框"""
        dialog = BoxDialog(self)
        dialog.exec_()
    
    def download_template(self):
        """下载模板"""
        try:
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment
        except ImportError:
            QMessageBox.warning(self, "警告", "需要安装openpyxl库。请运行: pip install openpyxl")
            return
        
        # 选择保存位置
        file_path, _ = QFileDialog.getSaveFileName(
            self, "保存模板", os.path.expanduser("~/Desktop/标签模板.xlsx"), "Excel文件 (*.xlsx)"
        )
        
        if not file_path:
            return
        
        try:
            # 创建新的工作簿
            workbook = openpyxl.Workbook()
            worksheet = workbook.active
            worksheet.title = "标签数据"
            
            # 添加表头
            headers = ["品牌", "产品名称", "SKU", "69码", "SN前缀", "序号", "年份", "日期", "批次", "文件名"]
            worksheet.append(headers)
            
            # 设置表头样式
            header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF")
            
            for cell in worksheet[1]:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal="center", vertical="center")
            
            # 设置列宽
            worksheet.column_dimensions['A'].width = 12
            worksheet.column_dimensions['B'].width = 20
            worksheet.column_dimensions['C'].width = 15
            worksheet.column_dimensions['D'].width = 15
            worksheet.column_dimensions['E'].width = 10
            worksheet.column_dimensions['F'].width = 10
            worksheet.column_dimensions['G'].width = 10
            worksheet.column_dimensions['H'].width = 10
            worksheet.column_dimensions['I'].width = 10
            worksheet.column_dimensions['J'].width = 20
            
            # 保存文件
            workbook.save(file_path)
            QMessageBox.information(self, "成功", f"模板已下载到: {file_path}")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"下载模板失败: {str(e)}")
    
    def export_label_box(self):
        """导出标签和箱唛文件"""
        print("[DEBUG] 开始导出...")
        
        # 检查是否导入了文件
        if not self.current_excel_file or not self.current_excel_workbook:
            QMessageBox.warning(self, "警告", "请先导入Excel文件")
            return
        
        # 检查是否选择了类型
        label_type = self.preview_type_combo.currentText()
        if not label_type:
            QMessageBox.warning(self, "警告", "请先选择类型")
            return
        
        print(f"[DEBUG] label_type={label_type}")
        
        # 检查是否输入了日期
        if self.sync_current_date:
            self.export_date_input.setText(beijing_date_mmdd())
        export_date = self.export_date_input.text().strip()
        if not export_date:
            QMessageBox.warning(self, "警告", "请输入日期（MMDD 格式）")
            return
        
        print(f"[DEBUG] export_date={export_date}")
        
        # 检查是否输入了年份
        export_year = self.export_year_input.text().strip()
        if not export_year:
            QMessageBox.warning(self, "警告", "请输入年份（YYYY 格式）")
            return
        
        print(f"[DEBUG] export_year={export_year}")
        
        # 检查是否勾选了输出内容
        export_label = self.output_label_checkbox.isChecked()
        export_box = self.output_box_checkbox.isChecked()
        export_order = self.output_order_checkbox.isChecked()
        
        print(f"[DEBUG] export_label={export_label}, export_box={export_box}, export_order={export_order}")
        
        if not export_label and not export_box and not export_order:
            QMessageBox.warning(self, "警告", "请至少勾选一个输出内容")
            return
        
        try:
            desktop_path = os.path.expanduser("~/Desktop")
            print(f"[DEBUG] desktop_path={desktop_path}")
            
            # 如果同时勾选标签和箱唛，放在同一个文件夹下
            if export_label and export_box:
                parent_folder_name = f"{export_date}-{label_type}标签箱唛"
                parent_folder = os.path.join(desktop_path, parent_folder_name)
                
                if not os.path.exists(parent_folder):
                    os.makedirs(parent_folder)
                
                # 标签文件夹
                label_folder_name = f"{export_date}-{label_type}标签"
                label_folder = os.path.join(parent_folder, label_folder_name)
                
                if not os.path.exists(label_folder):
                    os.makedirs(label_folder)
                
                print(f"[DEBUG] 开始生成标签到: {label_folder}")
                self.generate_labels_from_workbook(label_folder, label_type, export_date, export_year)
                print(f"[DEBUG] 标签生成完成")
                
                # 箱唛文件夹
                box_folder_name = f"{export_date}-{label_type}箱唛"
                box_folder = os.path.join(parent_folder, box_folder_name)
                
                if not os.path.exists(box_folder):
                    os.makedirs(box_folder)
                
                print(f"[DEBUG] 开始生成箱唛到: {box_folder}")
                self.generate_carton_marks_from_workbook(box_folder, label_type, export_date, export_year)
                print(f"[DEBUG] 箱唛生成完成")
            else:
                # 导出标签
                if export_label:
                    folder_name = f"{export_date}-{label_type}标签"
                    export_folder = os.path.join(desktop_path, folder_name)
                    
                    if not os.path.exists(export_folder):
                        os.makedirs(export_folder)
                    
                    print(f"[DEBUG] 开始生成标签到: {export_folder}")
                    self.generate_labels_from_workbook(export_folder, label_type, export_date, export_year)
                    print(f"[DEBUG] 标签生成完成")
                
                # 导出箱唛
                if export_box:
                    folder_name = f"{export_date}-{label_type}箱唛"
                    export_folder = os.path.join(desktop_path, folder_name)
                    
                    if not os.path.exists(export_folder):
                        os.makedirs(export_folder)
                    
                    print(f"[DEBUG] 开始生成箱唛到: {export_folder}")
                    self.generate_carton_marks_from_workbook(export_folder, label_type, export_date, export_year)
                    print(f"[DEBUG] 箱唛生成完成")
            
            # 导出预定表
            if export_order:
                print(f"[DEBUG] 开始生成预定表")
                self.generate_order_form(label_type, export_date, export_year)
                print(f"[DEBUG] 预定表生成完成")
            
            print("[DEBUG] 导出完成")
            QMessageBox.information(self, "成功", "导出完成")
        
        except Exception as e:
            print(f"[DEBUG] 导出出错: {str(e)}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "错误", f"导出出错: {str(e)}")
    
    def generate_labels_from_workbook(self, export_folder, label_type, export_date, export_year):
        """从工作表中读取数据并生成标签（使用 default 模板）"""
        try:
            print(f"[DEBUG] generate_labels_from_workbook 开始: export_folder={export_folder}, label_type={label_type}")
            
            import shutil
            import pathlib
            import re
            from main.label.label_generator import LabelGenerator
            
            # 获取 default 模板路径
            gui_dir = _app_base_dir()
            default_templates = {
                "label_12": gui_dir / "templates" / "label_12.pld",
                "label_13": gui_dir / "templates" / "label_13.pld",
                "label_14": gui_dir / "templates" / "label_14.pld",
                "label_15": gui_dir / "templates" / "label_15.pld",
                "label_16": gui_dir / "templates" / "label_16.pld",
                "label_no_69_12": gui_dir / "templates" / "label_no_69_12.pld",
                "label_no_69_13": gui_dir / "templates" / "label_no_69_13.pld",
                "label_no_69_14": gui_dir / "templates" / "label_no_69_14.pld",
                "label_no_69_15": gui_dir / "templates" / "label_no_69_15.pld",
                "label_no_69_16": gui_dir / "templates" / "label_no_69_16.pld",
                "label_plain": gui_dir / "templates" / PLAIN_LABEL_TEMPLATE_NAME,
                "label_sku_80": gui_dir / "templates" / "label_sku_80.pld",
            }
            
            print(f"[DEBUG] sheet_mapping keys: {list(self.sheet_mapping.keys())}")
            print(f"[DEBUG] label_type in sheet_mapping: {label_type in self.sheet_mapping}")
            
            # 获取对应类型的工作表
            if label_type not in self.sheet_mapping:
                print(f"[DEBUG] label_type 不在 sheet_mapping 中")
                return
            
            brands = self.sheet_mapping[label_type]
            print(f"[DEBUG] brands: {brands}")
            
            total_count = 0
            generated_count = 0
            skipped_rows = []
            
            print(f"[DEBUG] 开始遍历品牌...")
            for brand, sheets in brands.items():
                print(f"[DEBUG] 处理品牌: {brand}, sheets: {sheets}")

                for sheet_name in sheets:
                    resolved = resolve_sheet_name(self.current_excel_workbook, sheet_name)
                    if not resolved:
                        print(f"[DEBUG] 工作表未找到（跳过）: {sheet_name}")
                        continue
                    sheet_name = resolved

                    ws = self.current_excel_workbook[sheet_name]
                    if ws.sheet_state != "visible":
                        print(f"[DEBUG] 工作表已隐藏（跳过）: {sheet_name}")
                        continue
                    print(f"[DEBUG] 处理工作表: {sheet_name}")

                    columns = get_label_sheet_columns(ws)
                    missing_required = [key for key in ("sku", "brand", "number") if key not in columns]
                    if missing_required:
                        print(f"[DEBUG] 工作表缺少必要列 {missing_required}，跳过: {sheet_name}")
                        continue
                    has_code69_column = "code69" in columns
                    has_sn_column = "sn" in columns
                    
                    if len(sheets) > 1:
                        sheet_folder = os.path.join(export_folder, sheet_name)
                    else:
                        sheet_folder = os.path.join(export_folder, brand)
                    
                    if not os.path.exists(sheet_folder):
                        os.makedirs(sheet_folder)
                    
                    for row in range(2, ws.max_row + 1):
                        # 读取行数据
                        sku = barcode_cell_text(ws.cell(row, columns["sku"]).value)
                        code80 = (
                            barcode_cell_text(ws.cell(row, columns["code80"]).value)
                            if "code80" in columns else ""
                        )
                        brand_cell = str(ws.cell(row, columns["brand"]).value or "").strip()
                        raw_code69 = ws.cell(row, columns["code69"]).value if has_code69_column else None
                        code69 = "" if raw_code69 is None else str(raw_code69).strip()
                        sn_full = (
                            str(ws.cell(row, columns["sn"]).value or "").strip()
                            if has_sn_column else ""
                        )
                        template_filename = str(ws.cell(row, columns["number"]).value or "").strip()
                        
                        if not sku or not template_filename:
                            continue
                        
                        total_count += 1
                        
                        # 新变体可省略 69码、SN 两列；旧螺旋桨行则是两列都为空。
                        # 两种情况统一使用不含 69/SN 的通用模板，并以“编号”命名。
                        is_plain_label = (
                            (not has_code69_column and not has_sn_column)
                            or (not code69 and not sn_full)
                        )
                        is_no_69 = code69 == "0" and bool(sn_full)
                        
                        try:
                            if code80 not in ("", "/"):
                                output_path = unique_label_output_path(sheet_folder, template_filename)
                                write_sku80_label(
                                    default_templates["label_sku_80"], output_path,
                                    brand=brand_cell, number=template_filename, sku=sku,
                                    code80=code80, date=export_date,
                                )
                                generated_count += 1
                            elif is_plain_label:
                                # 不含 69码、SN 的通用标签；编号就是产品名称和目标文件名。
                                product_name = template_filename
                                seq_num = "1"
                                
                                template_path = default_templates["label_plain"]
                                if not template_path.exists():
                                    print(f"[DEBUG] 通用无编码模板不存在: {template_path}")
                                    skipped_rows.append(sku)
                                    continue
                                
                                generator = LabelGenerator(str(template_path))
                                generator.set_label_data(brand_cell, product_name, sku, "", "", export_date)
                                
                                output_path = unique_label_output_path(sheet_folder, template_filename)

                                # 在临时目录生成，避免同名“编号”先覆盖前一个文件。
                                import tempfile
                                with tempfile.TemporaryDirectory(prefix=".label_", dir=sheet_folder) as temp_dir:
                                    generated = generator.generate_pld(temp_dir, seq_num=seq_num)
                                    default_generated = os.path.join(temp_dir, f"{seq_num}.{product_name}.pld")
                                    if generated and os.path.exists(default_generated):
                                        shutil.move(default_generated, output_path)
                                    else:
                                        generated = False

                                if generated:
                                    
                                    generated_count += 1
                                    print(f"[DEBUG] 生成通用无编码标签: {output_path}")
                                else:
                                    print(f"[DEBUG] 行{row}：生成通用无编码标签失败")
                                    skipped_rows.append(sku)
                            else:
                                # 3C/玩具标签
                                # 编号格式：序号.产品名称（如 "180.JD-H36灰色+VR+1"）或 序号产品名称（如 "60JDx-901MaX+1"）
                                import re
                                
                                if "." in template_filename:
                                    # 有点号的格式：序号.产品名称
                                    parts = template_filename.split(".", 1)
                                    seq_num = parts[0]
                                    product_name = parts[1]
                                else:
                                    # 没有点号的格式：尝试用正则提取序号
                                    # 序号是开头的数字，后面跟着非数字字符
                                    match = re.match(r'^(\d+)([A-Za-z].*)', template_filename)
                                    if match:
                                        seq_num = match.group(1)
                                        product_name = match.group(2)
                                    else:
                                        # 无法识别序号，使用默认值
                                        seq_num = "1"
                                        product_name = template_filename
                                
                                print(f"[DEBUG] 行{row}：template_filename={template_filename}, seq_num={seq_num}, product_name={product_name}")
                                
                                # 从 D列 的 SN 码中提取信息
                                # SN 格式: SG/NB + 序号(1-3位) + 年份(2或4位) + 日期(4位) + 批次(3位)
                                if not sn_full:
                                    print(f"[DEBUG] 行{row}：D列SN码为空")
                                    skipped_rows.append(sku)
                                    continue
                                
                                sn_parts = self.parse_sn(sn_full)
                                
                                if not sn_parts:
                                    print(f"[DEBUG] 行{row}：无法解析SN码: {sn_full}")
                                    skipped_rows.append(sku)
                                    continue
                                
                                sn_prefix = sn_parts['prefix']
                                sn_date = sn_parts['date']
                                
                                # 选择合适的模板（根据 SN 前缀）
                                if sn_prefix == "NB":
                                    template_key = "label_13"  # 玩具用 label_13
                                else:
                                    template_key = "label_12"  # 3C 用 label_12

                                if is_no_69:
                                    template_key = template_key.replace("label_", "label_no_69_", 1)
                                
                                template_path = default_templates[template_key]
                                if not template_path.exists():
                                    print(f"[DEBUG] 模板不存在: {template_path}")
                                    skipped_rows.append(sku)
                                    continue
                                
                                generator = LabelGenerator(str(template_path))
                                generator.set_label_data(brand_cell, product_name, sku, code69, sn_full, sn_date)
                                
                                output_filename = f"{template_filename}.pld"
                                output_path = os.path.join(sheet_folder, output_filename)
                                
                                # 生成文件（不使用序号前缀）
                                if generator.generate_pld(sheet_folder, seq_num=seq_num, use_seq_prefix=False):
                                    # 获取生成的文件名（product_name.pld）
                                    generated_filename = f"{product_name}.pld"
                                    generated_path = os.path.join(sheet_folder, generated_filename)
                                    
                                    # 如果生成的文件名与目标文件名不同，则重命名
                                    if generated_path != output_path and os.path.exists(generated_path):
                                        shutil.move(generated_path, output_path)
                                    
                                    generated_count += 1
                                    print(f"[DEBUG] 生成标签: {output_path}")
                                else:
                                    print(f"[DEBUG] 行{row}：生成标签失败")
                                    skipped_rows.append(sku)
                        
                        except Exception as e:
                            print(f"[DEBUG] 行{row}生成标签失败: {str(e)}")
                            skipped_rows.append(f"{sku}（{e}）")
            
            # 显示统计信息
            self.show_export_summary(total_count, generated_count, {}, skipped_rows)
            

        except Exception as e:
            print(f"[DEBUG] 生成标签失败: {str(e)}")
            import traceback
            traceback.print_exc()
    
    def generate_carton_marks_from_workbook(self, export_folder, label_type, export_date, export_year):
        """从工作表中读取数据并生成箱唛"""
        try:
            import re
            
            # 常规箱唛工作表处理逻辑（原有逻辑）
            box_recognize_config = self.config_manager.get('box_recognize_config', {
                'sheet_name': '箱唛'
            })
            
            box_sheet_name = box_recognize_config['sheet_name']
            
            # 检查工作表是否存在
            resolved_box = resolve_sheet_name(self.current_excel_workbook, box_sheet_name)
            if not resolved_box:
                print(f"[DEBUG] 箱唛工作表不存在: {box_sheet_name}")
                return
            box_sheet_name = resolved_box
            
            ws = self.current_excel_workbook[box_sheet_name]
            
            print(f"[DEBUG] 处理箱唛工作表: {box_sheet_name}")
            
            # 第一阶段：扫描所有行，检测重复文件
            print(f"[DEBUG] 第一阶段：扫描重复文件...")
            duplicate_files = set()
            
            for row in range(1, ws.max_row + 1):
                seq_cell = ws.cell(row, 1)
                if not seq_cell.value:
                    continue
                
                try:
                    seq_num = int(str(seq_cell.value).strip())
                except (ValueError, TypeError):
                    continue
                
                b_col = 2
                c_col = 3
                
                required_cells = [
                    (row, c_col),
                    (row + 1, c_col),
                    (row + 2, c_col),
                    (row + 3, c_col)
                ]
                
                skip = False
                values = {}
                
                for check_row, check_col in required_cells:
                    cell = ws.cell(check_row, check_col)
                    if not cell.value:
                        skip = True
                        break
                    
                    cell_value = str(cell.value).strip()
                    if cell_value.startswith("#"):
                        skip = True
                        break
                    
                    values[check_row] = cell_value
                
                if skip:
                    continue
                
                po_number = values[row + 2]
                if not CartonMarkGenerator.is_valid_po_num(po_number):
                    continue
                
                city = values[row]
                city_match = re.match(r'^(.+?)(\d+)?$', city)
                city_base = city_match.group(1) if city_match else city
                city_suffix = city_match.group(2) if city_match else None
                
                city_code = None
                for code, info in CartonMarkGenerator.CITY_OPTIONS.items():
                    if info["label"] == city_base:
                        city_code = code
                        break
                
                # 新增：对于未在 CITY_OPTIONS 中配置的城市（例如“郑州”），使用通用编码“99”
                if not city_code:
                    city_code = "99"
                
                # 文件命名规则调整：
                #  - 原来：使用城市代码作为前缀，例如 3.广州箱唛 或 3.广州箱唛-2
                #  - 现在：使用箱唛工作表 A 列的“序号”作为前缀，并且后缀数字直接跟在城市名后面：
                #    例如 序号 3、城市“郑州2” -> 3.郑州2箱唛
                if city_suffix:
                    city_label_for_file = f"{city_base}{city_suffix}"
                else:
                    city_label_for_file = city_base
                output_filename = f"{seq_num}.{city_label_for_file}箱唛.pld"
                output_path = os.path.join(export_folder, output_filename)
                
                if os.path.exists(output_path):
                    duplicate_files.add(output_path)
            
            # 如果有重复文件，询问用户是否覆盖
            if duplicate_files:
                msg = f"检测到 {len(duplicate_files)} 个重复文件:\n\n"
                for i, file_path in enumerate(sorted(duplicate_files)):
                    if i < 5:
                        msg += f"  • {os.path.basename(file_path)}\n"
                if len(duplicate_files) > 5:
                    msg += f"  ... 还有 {len(duplicate_files) - 5} 个\n"
                msg += f"\n是否全部覆盖?"
                
                reply = QMessageBox.question(self, "重复文件提示", msg, QMessageBox.Yes | QMessageBox.No)
                if reply == QMessageBox.No:
                    QMessageBox.information(self, "已取消", "导出已取消")
                    return
            
            # 第二阶段：生成文件
            print(f"[DEBUG] 第二阶段：生成文件...")
            total_count = 0
            generated_count = 0
            skipped_rows = []
            
            for row in range(1, ws.max_row + 1):
                seq_cell = ws.cell(row, 1)
                if not seq_cell.value:
                    continue
                
                try:
                    seq_num = int(str(seq_cell.value).strip())
                except (ValueError, TypeError):
                    continue
                
                print(f"[DEBUG] 找到序号: {seq_num} (行 {row})")
                total_count += 1
                
                b_col = 2
                c_col = 3
                
                required_cells = [
                    (row, c_col),
                    (row + 1, c_col),
                    (row + 2, c_col),
                    (row + 3, c_col)
                ]
                
                skip = False
                values = {}
                
                for check_row, check_col in required_cells:
                    cell = ws.cell(check_row, check_col)
                    if not cell.value:
                        print(f"[DEBUG] 行{row}: 单元格({check_row},{check_col})为空，跳过")
                        skip = True
                        break
                    
                    cell_value = str(cell.value).strip()
                    
                    if cell_value.startswith("#"):
                        print(f"[DEBUG] 行{row}: 单元格({check_row},{check_col})是公式错误，跳过")
                        skip = True
                        break
                    
                    values[check_row] = cell_value
                
                if skip:
                    skipped_rows.append(f"序号{seq_num}")
                    continue
                
                po_number = values[row + 2]
                if not CartonMarkGenerator.is_valid_po_num(po_number):
                    print(f"[DEBUG] 行{row}: 采购单号'{po_number}'不是7到20位数字，跳过")
                    skipped_rows.append(f"序号{seq_num}(采购单号格式错误)")
                    continue
                
                city = values[row]
                supplier_code = values[row + 1]
                warehouse = values[row + 3]
                
                print(f"[DEBUG] 行{row}: 城市={city}, 供应商={supplier_code}, 采购单号={po_number}, 库房={warehouse}")
                
                city_match = re.match(r'^(.+?)(\d+)?$', city)
                city_base = city_match.group(1) if city_match else city
                city_suffix = city_match.group(2) if city_match else None
                
                city_code = None
                for code, info in CartonMarkGenerator.CITY_OPTIONS.items():
                    if info["label"] == city_base:
                        city_code = code
                        break
                
                # 新增：未在 CITY_OPTIONS 中配置的城市（例如“郑州”），不再视为错误，统一使用编码“99”
                if not city_code:
                    print(f"[DEBUG] 未在 CITY_OPTIONS 中找到城市'{city_base}'，使用通用编码 99")
                    city_code = "99"
                
                # 文件命名规则调整：
                #  - 原来：使用城市代码作为前缀，例如 3.广州箱唛 或 3.广州箱唛-2
                #  - 现在：使用箱唛工作表 A 列的“序号”作为前缀，后缀数字直接写在城市名里：
                #    例如 序号 3、城市“郑州2” -> 3.郑州2箱唛
                if city_suffix:
                    city_label_for_file = f"{city_base}{city_suffix}"
                else:
                    city_label_for_file = city_base
                output_filename = f"{seq_num}.{city_label_for_file}箱唛.pld"
                output_path = os.path.join(export_folder, output_filename)
                
                generator = CartonMarkGenerator()
                
                # 传入原始城市字段（可能包含后缀数字），用于生成新的“目的城市”展示文案
                if generator.generate_to_path(po_number, warehouse, city_code, supplier_code, output_path, city_raw=city):
                    generated_count += 1
                    print(f"[DEBUG] 生成箱唛: {output_path}")
                else:
                    print(f"[DEBUG] 生成箱唛失败: {output_path}")
                    skipped_rows.append(f"序号{seq_num}(生成失败)")
            
            # 显示统计信息（只统计常规箱唛）
            msg = f"箱唛导出统计:\n\n"
            msg += f"应该生成: {total_count} 个\n"
            msg += f"实际生成: {generated_count} 个\n"
            msg += f"被跳过: {len(skipped_rows)} 个\n"
            
            if skipped_rows:
                msg += f"\n被跳过的箱唛:\n"
                for item in skipped_rows[:10]:
                    msg += f"  • {item}\n"
                if len(skipped_rows) > 10:
                    msg += f"  ... 还有 {len(skipped_rows) - 10} 个\n"
            
            QMessageBox.information(self, "箱唛导出完成", msg)

            # 常规箱唛导出完成后，额外处理汕头B仓箱唛工作表（如果存在）
            shantou_sheet = None
            for name in self.current_excel_workbook.sheetnames:
                if name.strip().lower() == "汕头b仓箱唛".lower():
                    shantou_sheet = name
                    break

            if shantou_sheet:
                ws_shantou = self.current_excel_workbook[shantou_sheet]
                self._generate_shantou_b_carton_marks(ws_shantou, export_folder)
        
        except Exception as e:
            print(f"[DEBUG] 生成箱唛失败: {str(e)}")
            import traceback
            traceback.print_exc()

    def _generate_shantou_b_carton_marks(self, ws, export_folder):
        """汕头B仓箱唛专用生成逻辑"""
        try:
            print("[DEBUG] 使用汕头B仓箱唛模板生成箱唛")
            total_count = 0
            generated_count = 0
            skipped_rows = []

            for row in range(1, ws.max_row + 1):
                seq_cell = ws.cell(row, 1)
                if not seq_cell.value:
                    continue

                try:
                    seq_num = int(str(seq_cell.value).strip())
                except (ValueError, TypeError):
                    continue

                # 参照用户提供的模板结构：
                #  A列: 序号
                #  B列: 第 row 行 -> 城市（如“汕头”）
                #  C列: row+1 行 -> 供应商
                #       row+2 行 -> 入库库房
                #       row+3 行 -> EPL采购单号（EPL+数字，位数不超过模板上限）
                #       row+4 行 -> 需求单号（PR+数字，位数不超过模板上限）
                #       row+5 行 -> 产品规格
                city_cell = ws.cell(row, 2)  # 城市在第2列（B列）
                supplier_cell = ws.cell(row + 1, 3)
                inbound_wh_cell = ws.cell(row + 2, 3)
                epl_purchase_no_cell = ws.cell(row + 3, 3)
                demand_no_cell = ws.cell(row + 4, 3)
                spec_cell = ws.cell(row + 5, 3)

                cells = [city_cell, supplier_cell, inbound_wh_cell, spec_cell]
                if any(c is None or c.value is None or str(c.value).strip() == "" for c in cells):
                    skipped_rows.append(f"序号{seq_num}(必填项缺失)")
                    continue

                city = str(city_cell.value).strip()
                supplier = str(supplier_cell.value).strip()
                inbound_warehouse = str(inbound_wh_cell.value).strip()
                demand_no = str(demand_no_cell.value or "").strip()
                product_spec = str(spec_cell.value).strip()
                epl_purchase_no = str(epl_purchase_no_cell.value or "").strip()

                # 为空时提示，但允许替换
                empty_fields = []
                if not demand_no:
                    empty_fields.append("需求单号")
                if not epl_purchase_no:
                    empty_fields.append("EPL采购单号")
                if empty_fields:
                    QMessageBox.information(
                        self,
                        "字段为空",
                        f"序号 {seq_num} 的 {', '.join(empty_fields)} 为空，将使用空值替换。",
                    )

                try:
                    generator = ShantouBCartonMarkGenerator()
                    if generator.generate(
                        seq_num=seq_num,
                        city=city,
                        supplier=supplier,
                        inbound_warehouse=inbound_warehouse,
                        demand_no=demand_no,
                        epl_purchase_no=epl_purchase_no,
                        product_spec=product_spec,
                        output_dir=export_folder,
                    ):
                        generated_count += 1
                    else:
                        skipped_rows.append(f"序号{seq_num}(生成失败)")
                except ShantouBValidationError as e:
                    QMessageBox.critical(
                        self,
                        "格式校验失败",
                        str(e),
                    )
                    skipped_rows.append(f"序号{seq_num}({e.field_name}格式错误)")

                total_count += 1

            # 显示统计信息
            msg = f"箱唛导出统计(汕头B仓):\n\n"
            msg += f"应该生成: {total_count} 个\n"
            msg += f"实际生成: {generated_count} 个\n"
            msg += f"被跳过: {len(skipped_rows)} 个\n"

            if skipped_rows:
                msg += f"\n被跳过的箱唛:\n"
                for item in skipped_rows[:10]:
                    msg += f"  • {item}\n"
                if len(skipped_rows) > 10:
                    msg += f"  ... 还有 {len(skipped_rows) - 10} 个\n"

            QMessageBox.information(self, "箱唛导出完成", msg)
        except Exception as e:
            print(f"[DEBUG] 汕头B仓箱唛生成失败: {str(e)}")
            import traceback
            traceback.print_exc()
    
    def generate_propeller_labels(self, export_folder, export_date):
        """生成螺旋桨标签"""
        try:
            import shutil
            
            # 获取螺旋桨映射
            propeller_mapping = self.sheet_mapping.get("螺旋桨", {})
            
            # 获取模板文件夹
            template_dir = str(_app_base_dir() / "templates" / "标签模板" / "螺旋桨")
            
            if not os.path.exists(template_dir):
                print(f"[DEBUG] 螺旋桨模板文件夹不存在: {template_dir}")
                return
            
            # 遍历映射，复制文件
            for sku, template_filename in propeller_mapping.items():
                # 查找模板文件
                template_file = os.path.join(template_dir, template_filename)
                
                if not os.path.exists(template_file):
                    print(f"[DEBUG] 螺旋桨模板文件不存在: {template_file}")
                    continue
                
                # 生成输出文件名
                output_filename = template_filename
                output_path = os.path.join(export_folder, output_filename)
                
                # 检查文件是否已存在
                if os.path.exists(output_path):
                    print(f"[DEBUG] 文件已存在: {output_path}")
                    continue
                
                # 复制模板
                shutil.copy(template_file, output_path)
                
                # 修改模板中的日期
                self.modify_propeller_template(output_path, export_date)
                
                print(f"[DEBUG] 生成螺旋桨标签: {output_path}")
        
        except Exception as e:
            print(f"[DEBUG] 生成螺旋桨标签失败: {str(e)}")
            import traceback
            traceback.print_exc()
    
    def find_template_file(self, template_dir, product_name):
        """查找对应的模板文件"""
        try:
            if not os.path.exists(template_dir):
                return None
            
            # 遍历模板文件夹，查找包含产品名称的文件
            for filename in os.listdir(template_dir):
                if product_name in filename and filename.endswith('.pld'):
                    return os.path.join(template_dir, filename)
            
            return None
        except Exception as e:
            print(f"[DEBUG] 查找模板文件失败: {str(e)}")
            return None
    
    def find_templates_by_prefix(self, template_dir, prefix):
        """根据前缀查找模板文件"""
        try:
            if not os.path.exists(template_dir):
                return []
            
            matching_files = []
            # 遍历模板文件夹，查找以前缀开头的文件
            for filename in os.listdir(template_dir):
                if filename.startswith(prefix) and filename.endswith('.pld'):
                    # 提取文件名（不含扩展名）
                    name_without_ext = filename[:-4]  # 去掉 .pld
                    matching_files.append(name_without_ext)
            
            return sorted(matching_files)
        except Exception as e:
            print(f"[DEBUG] 查找前缀模板失败: {str(e)}")
            return []
    
    def show_export_summary(self, total_count, generated_count, missing_templates, skipped_rows):
        """显示导出统计信息"""
        # 计算未生成的数量
        not_generated_count = total_count - generated_count - len(skipped_rows) - len(missing_templates)
        
        # 构建消息
        msg = f"导出统计:\n\n"
        msg += f"应该生成: {total_count} 个\n"
        msg += f"实际生成: {generated_count} 个\n"
        msg += f"被跳过: {len(skipped_rows)} 个\n"
        msg += f"未找到模板: {len(missing_templates)} 个\n"
        
        if skipped_rows:
            msg += f"\n被跳过的标签:\n"
            for item in skipped_rows[:10]:  # 最多显示10个
                msg += f"  • {item}\n"
            if len(skipped_rows) > 10:
                msg += f"  ... 还有 {len(skipped_rows) - 10} 个\n"
        
        if missing_templates:
            msg += f"\n未找到模板的标签:\n"
            for excel_name, templates in list(missing_templates.items())[:10]:  # 最多显示10个
                msg += f"  • {excel_name}\n"
            if len(missing_templates) > 10:
                msg += f"  ... 还有 {len(missing_templates) - 10} 个\n"
        
        QMessageBox.information(self, "导出完成", msg)
    
    def modify_template_date(self, template_path, export_date, export_year, label_type=None):
        """修改模板中的日期和SN码中的年份日期"""
        try:
            from main.label.pld_modifier import PLDModifier
            
            modifier = PLDModifier(template_path)
            
            if label_type == "3C":
                # 3C: 年份是2位数字 + 日期4位数字 = 6位总长
                year_2digit = export_year[-2:]  # 取最后2位
                new_datetime = year_2digit + export_date
                
                # 自动检测并替换年份+日期占位符
                modifier.replace_datetime_placeholder(new_datetime, encoding='gbk')
                
                # 替换单独的日期占位符（右上角）
                modifier.replace_date_placeholder(export_date, encoding='gbk')
                    
            elif label_type == "玩具":
                # 玩具: 年份是4位数字 + 日期4位数字 = 8位总长
                new_datetime = export_year + export_date
                
                # 自动检测并替换年份+日期占位符
                modifier.replace_datetime_placeholder(new_datetime, encoding='gbk')
                
                # 替换单独的日期占位符（右上角）
                modifier.replace_date_placeholder(export_date, encoding='gbk')
            
            # 保存修改
            modifier.save(template_path)
        except Exception as e:
            print(f"[DEBUG] 修改模板日期失败: {str(e)}")
    
    def modify_template(self, template_path, sn, export_date, export_year):
        """修改模板中的日期和 SN 码中的日期部分"""
        try:
            from main.label.pld_modifier import PLDModifier
            
            modifier = PLDModifier(template_path)
            
            # 替换 SN 码中的日期部分
            # SN 码的日期是倒数第 7~4 位
            sn_str = str(sn).strip()
            if len(sn_str) >= 7:
                # 构建新的 SN 码，替换日期部分
                new_sn = sn_str[:-7] + export_date + sn_str[-3:]
                modifier.replace_field(sn_str, new_sn, len(sn_str), encoding='gbk')
            
            # 替换模板中的日期（右上角的日期）
            modifier.replace_field("0000", export_date, 4, encoding='gbk')
            
            # 保存修改
            modifier.save(template_path)
        except Exception as e:
            print(f"[DEBUG] 修改模板失败: {str(e)}")
    
    def modify_propeller_template(self, template_path, export_date):
        """修改螺旋桨模板中的日期"""
        try:
            from main.label.pld_modifier import PLDModifier
            
            modifier = PLDModifier(template_path)
            
            # 替换模板中的日期（右上角的日期）
            modifier.replace_field("0000", export_date, 4, encoding='gbk')
            
            # 保存修改
            modifier.save(template_path)
        except Exception as e:
            print(f"[DEBUG] 修改螺旋桨模板失败: {str(e)}")
    
    def is_city_column(self, cell_str):
        """检查单元格是否是城市列（城市名或城市+数字）"""
        if not cell_str:
            return False
        
        # 检查是否包含城市基础名称
        for code, info in CartonMarkGenerator.CITY_OPTIONS.items():
            city_base = info["label"]
            if city_base in cell_str:
                # 检查是否是"城市"或"城市+数字"的格式
                # 例如："北京"、"北京2"
                remainder = cell_str.replace(city_base, "", 1).strip()
                if not remainder or remainder.isdigit():
                    return True
        
        return False
    
    def generate_order_form(self, label_type, export_date, export_year):
        """生成预定表"""
        try:
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment
            from datetime import datetime, timedelta
            import re
            
            # 获取对应类型的工作表
            if label_type not in self.sheet_mapping:
                print(f"[DEBUG] label_type 不在 sheet_mapping 中")
                return
            
            brands = self.sheet_mapping[label_type]
            
            # 创建新的工作簿
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "预定表"
            
            # 设置表头
            headers = [
                "商品编号", "销售场ID", "采购渠道ID", "ouid-供应商简码", 
                "开启有限/无限预订", "新增/删除", "配送中心名称", "配送中心编号", 
                "仓编号", "有限预订数量", "有限预订预计到货日期xxxx-xx-xx", 
                "预定超限原因", "备注", "填写时间"
            ]
            
            ws.append(headers)
            
            # 设置表头样式
            header_fill = PatternFill(start_color="D3D3D3", end_color="D3D3D3", fill_type="solid")
            header_font = Font(bold=True)
            for cell in ws[1]:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal="center", vertical="center")
            
            # 收集所有城市及其预计到货日期
            city_delivery_days = {}  # {city_full: days}
            
            # 第一步：扫描所有配货表，收集城市列（连续的城市列）
            all_cities = set()
            city_columns = {}  # {sheet_name: [(city_full, col_index), ...]}
            
            for brand, sheets in brands.items():
                for sheet_name in sheets:
                    resolved = resolve_sheet_name(self.current_excel_workbook, sheet_name)
                    if not resolved:
                        continue

                    ws_source = self.current_excel_workbook[resolved]
                    
                    # 从第1行查找城市列（从编号列往右查找）
                    # 假设编号在E列
                    col_idx = 5  # E列
                    cities_in_sheet = []
                    found_first_city = False
                    
                    for col in range(col_idx + 1, ws_source.max_column + 1):
                        cell_value = ws_source.cell(1, col).value
                        if not cell_value:
                            cell_str = ""
                        else:
                            cell_str = str(cell_value).strip()
                        
                        # 检查是否是城市列
                        if self.is_city_column(cell_str):
                            found_first_city = True
                            cities_in_sheet.append((cell_str, col))
                            all_cities.add(cell_str)
                        elif found_first_city:
                            # 已经找到第一个城市，现在遇到非城市，停止读取
                            break
                    
                    if cities_in_sheet:
                        city_columns[sheet_name] = cities_in_sheet
                        print(f"[DEBUG] 工作表 {sheet_name} 的城市列: {[c[0] for c in cities_in_sheet]}")
            
            # 第二步：弹窗让用户填写每个城市的预计到货日期
            if all_cities:
                dialog = OrderFormDeliveryDialog(sorted(all_cities), self)
                if dialog.exec_() == QDialog.Accepted:
                    city_delivery_days = dialog.get_delivery_days()
                else:
                    QMessageBox.information(self, "已取消", "预定表导出已取消")
                    return
            
            # 第三步：生成预定表数据
            current_time = datetime.now()
            
            # 先收集所有数据到列表
            all_rows = []
            
            for brand, sheets in brands.items():
                for sheet_name in sheets:
                    resolved = resolve_sheet_name(self.current_excel_workbook, sheet_name)
                    if not resolved:
                        continue

                    ws_source = self.current_excel_workbook[resolved]
                    
                    # 从第2行开始读取数据
                    for row in range(2, ws_source.max_row + 1):
                        # 获取商品编号（A列）
                        product_code = ws_source.cell(row, 1).value
                        if not product_code:
                            continue
                        
                        product_code = str(product_code).strip()
                        
                        # 验证商品编号是否为12位数字
                        if not (len(product_code) == 12 and product_code.isdigit()):
                            continue
                        
                        # 遍历该行的城市列，生成预定表行
                        if sheet_name in city_columns:
                            for city_full, col_idx in city_columns[sheet_name]:
                                quantity = ws_source.cell(row, col_idx).value
                                
                                # 如果数量为空或0，跳过
                                if not quantity:
                                    continue
                                
                                try:
                                    quantity = int(quantity)
                                    if quantity <= 0:
                                        continue
                                except (ValueError, TypeError):
                                    continue
                                
                                # 计算预计到货日期（YYYY/M/D格式）
                                delivery_days = city_delivery_days.get(city_full, 0)
                                delivery_date_obj = current_time + timedelta(days=delivery_days)
                                delivery_date = f"{delivery_date_obj.year}/{delivery_date_obj.month}/{delivery_date_obj.day}"
                                
                                # 填写时间（YYYY/M/D格式）
                                fill_time_formatted = f"{current_time.year}/{current_time.month}/{current_time.day}"
                                
                                # 添加行到列表
                                row_data = [
                                    product_code,           # 商品编号
                                    "",                     # 销售场ID
                                    "1001",                 # 采购渠道ID（固定1001）
                                    "",                     # ouid-供应商简码（不填）
                                    "有限预订",             # 开启有限/无限预订
                                    "新增",                 # 新增/删除
                                    city_full,              # 配送中心名称（城市名）
                                    "",                     # 配送中心编号（不填）
                                    "",                     # 仓编号
                                    quantity,               # 有限预订数量
                                    delivery_date,          # 有限预订预计到货日期
                                    "",                     # 预定超限原因
                                    "",                     # 备注
                                    fill_time_formatted     # 填写时间
                                ]
                                
                                all_rows.append(row_data)
            
            # 按城市排序（第7列是配送中心名称）
            all_rows.sort(key=lambda x: x[6])
            
            # 将排序后的数据写入工作表
            for row_data in all_rows:
                ws.append(row_data)
            
            # 调整列宽 - 只有商品编号列(A)适应文字，其他列保持默认
            from openpyxl.utils import get_column_letter
            
            # 只调整A列（商品编号）的列宽
            col_letter = 'A'
            max_length = 0
            
            for cell in ws[col_letter]:
                try:
                    if cell.value:
                        cell_length = len(str(cell.value))
                        if cell_length > max_length:
                            max_length = cell_length
                except:
                    pass
            
            # 根据内容自动调整A列列宽，加2作为边距
            adjusted_width = max_length + 2
            # 最小宽度为10
            adjusted_width = max(adjusted_width, 10)
            ws.column_dimensions[col_letter].width = adjusted_width
            
            # 保存文件到桌面
            desktop_path = os.path.expanduser("~/Desktop")
            output_filename = f"{export_date}-{label_type}预定表.xlsx"
            output_path = os.path.join(desktop_path, output_filename)
            
            wb.save(output_path)
            print(f"[DEBUG] 预定表已生成: {output_path}")
            QMessageBox.information(self, "成功", f"预定表已导出到: {output_filename}")
        
        except Exception as e:
            print(f"[DEBUG] 生成预定表失败: {str(e)}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "错误", f"生成预定表失败: {str(e)}")
    
    
    def load_sheet_mapping(self):
        """从配置文件加载映射关系"""
        import json
        default_mapping = self.init_sheet_mapping()
        
        try:
            saved_mapping = self.config_manager.get('sheet_mapping')
            if saved_mapping:
                return saved_mapping
        except Exception as e:
            print(f"[DEBUG] 加载映射失败: {str(e)}")
        
        return default_mapping
    
    def save_sheet_mapping(self):
        """保存映射关系到配置文件"""
        try:
            self.config_manager.set('sheet_mapping', self.sheet_mapping)
            self.config_manager.save_config()
            return True
        except Exception as e:
            print(f"[DEBUG] 保存映射失败: {str(e)}")
            return False
    
    def init_sheet_mapping(self):
        """初始化品牌-工作表映射关系"""
        return {
            "3C": {
                "外星人": ["外星人配货表"],
                "三只梨": ["梨配货表"],
                "兽": ["兽配货表"],
                "兽无人机": ["兽无人机拆1", "兽无人机拆2"]
            },
            "玩具": {
                "外星人": ["外仓库配货表"],
                "兽模型": ["兽仓库配货表"]
            }
        }
    
    def show_sheet_mapping_dialog(self):
        """显示生成选项与工作表映射的统一对话框。"""
        dialog = SheetMappingDialog(self, self.sheet_mapping)
        if dialog.exec_() == QDialog.Accepted:
            self.sheet_mapping = dialog.get_mapping()
            self.save_sheet_mapping()
    
    
    def check_sheet_mapping(self, label_type, workbook):
        """检查导入的Excel文件中是否包含所有设置的工作表"""
        if not label_type or label_type not in self.sheet_mapping:
            return
        
        # 获取所有非隐藏的工作表名称
        available_sheets = [sheet for sheet in workbook.sheetnames if not workbook[sheet].sheet_state == 'hidden']
        
        # 获取该类型下所有需要的工作表
        required_sheets = []
        for brand, sheets in self.sheet_mapping[label_type].items():
            required_sheets.extend(sheets)
        
        # 检查是否找到所有需要的工作表
        missing_sheets = [sheet for sheet in required_sheets if sheet not in available_sheets]
        found_sheets = [sheet for sheet in required_sheets if sheet in available_sheets]
        
        if missing_sheets:
            msg = f"类型: {label_type}\n\n找到的工作表:\n" + "\n".join(found_sheets) if found_sheets else "未找到任何工作表"
            msg += f"\n\n缺少的工作表:\n" + "\n".join(missing_sheets)
            QMessageBox.warning(self, "工作表检查", msg)
        else:
            QMessageBox.information(self, "工作表检查", f"类型: {label_type}\n\n已识别到所有设置的工作表")
    
    
    
    def generate_box(self):
        """生成箱唛文件"""
        import pathlib
        
        po_num = self.box_po_input.text().strip()
        warehouse = self.box_warehouse_input.text().strip()
        city_code = self.box_city_input.currentData()
        vendor_name = self.box_vendor_input.text().strip()  # 从文本框获取
        box_seq = self.box_seq_input.text().strip()  # 获取批次
        box_type = self.box_type_input.currentText()  # 获取类型
        
        # 验证输入
        if not all([po_num, warehouse, vendor_name]):
            QMessageBox.warning(self, "警告", "请填写所有必填项")
            return
        
        # 验证采购单号
        if not CartonMarkGenerator.is_valid_po_num(po_num):
            QMessageBox.warning(self, "警告", "采购单号必须是7到20位数字")
            return
        
        # 验证批次
        if not box_seq or not box_seq.isdigit():
            QMessageBox.warning(self, "警告", "批次必须是数字")
            return
        
        try:
            # 创建生成器（使用相对路径）
            generator = CartonMarkGenerator()
            
            # 根据类型确定子文件夹
            if box_type == "3C":
                box_type_folder = "3C箱唛"
            else:  # 玩具
                box_type_folder = "玩具箱唛"
            
            # 生成到templates/箱唛模板/{类型}文件夹
            import pathlib
            gui_dir = _app_base_dir()
            carton_mark_dir = gui_dir / "templates" / "箱唛模板" / box_type_folder
            carton_mark_dir.mkdir(parents=True, exist_ok=True)
            
            city_label = self.box_city_input.currentText()
            
            # 根据批次生成目标文件名
            if box_seq == "1":
                target_filename = f"{city_code}.{city_label}箱唛.pld"
            else:
                target_filename = f"{city_code}.{city_label}箱唛-{box_seq}.pld"
            target_path = carton_mark_dir / target_filename
            
            # 在生成前检查目标文件是否已存在
            if target_path.exists():
                QMessageBox.warning(self, "文件已存在", f"文件 {target_filename} 已存在，禁止覆盖。\n请使用不同的批次号。")
                return
            
            if generator.generate(po_num, warehouse, city_code, vendor_name, str(carton_mark_dir)):
                # BoxGenerator生成的文件名
                original_filename = f"{city_code}.{city_label}箱唛.pld"
                original_path = carton_mark_dir / original_filename
                
                # 如果需要重命名，则重命名文件
                if original_path != target_path and original_path.exists():
                    import shutil
                    shutil.move(str(original_path), str(target_path))
                
                QMessageBox.information(self, "成功", f"箱唛已生成: {target_path}")
                self.statusBar.showMessage(f"箱唛已生成: {target_path}")
            else:
                QMessageBox.critical(self, "失败", "生成箱唛失败，请检查输入数据")
        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            print(f"[DEBUG] 异常: {error_trace}")
            QMessageBox.critical(self, "错误", f"生成箱唛出错: {str(e)}")
    
    def generate_label(self):
        """生成标签文件"""
        brand = self.label_brand_input.currentText()  # 从下拉栏获取
        product = self.label_product_input.text().strip()
        sku = self.label_sku_input.text().strip()
        label_type = self.label_type_input.currentText()
        
        # 根据类型处理
        if label_type == "螺旋桨":
            # 螺旋桨类型：不需要69码和SN序列号
            code69 = ""
            sn = ""
            sn_seq = "1"  # 默认序号
            propeller_date = self.label_sn_date.text().strip()
            
            if not all([brand, product, sku, propeller_date]):
                QMessageBox.warning(self, "警告", "请填写所有必填项")
                return
            
            # 验证日期
            is_valid, error_msg = self.validate_date(propeller_date)
            if not is_valid:
                QMessageBox.warning(self, "警告", error_msg)
                return
            
            # 验证 SKU 长度
            sku_len = len(sku)
            if sku_len != 12:
                if sku_len < 12:
                    msg = f"SKU 长度不足。当前: {sku_len} 位，需要: 12 位\n\n是否继续生成？"
                else:
                    msg = f"SKU 长度超出。当前: {sku_len} 位，需要: 12 位\n\n是否继续生成？"
                
                reply = QMessageBox.warning(self, "SKU 长度警告", msg, QMessageBox.Yes | QMessageBox.No)
                if reply == QMessageBox.No:
                    return
            
            # 验证产品名称长度（限制 32 字节）
            product_bytes = product.encode('gbk', errors='ignore')
            if len(product_bytes) > 32:
                msg = f"产品名称过长。当前: {len(product_bytes)} 字节，限制: 32 字节\n\n是否继续生成？"
                reply = QMessageBox.warning(self, "产品名称长度警告", msg, QMessageBox.Yes | QMessageBox.No)
                if reply == QMessageBox.No:
                    return
            
            # 弹窗让用户输入文件名
            filename, ok = QInputDialog.getText(
                self, "输入文件名", "请输入螺旋桨标签文件名（不含.pld扩展名）：",
                text=product
            )
            
            if not ok or not filename.strip():
                return
            
            filename = filename.strip()
            
            try:
                # 获取螺旋桨模板路径（使用相对路径）
                import pathlib
                gui_dir = _app_base_dir()
                template_path = gui_dir / "templates" / PLAIN_LABEL_TEMPLATE_NAME
                
                if not template_path.exists():
                    error_msg = f"生成标签失败\n\n找不到螺旋桨模板文件。请确保模板文件存在于:\n{template_path}"
                    QMessageBox.critical(self, "失败", error_msg)
                    return
                
                print(f"[DEBUG] 使用螺旋桨模板文件: {template_path}")
                
                generator = LabelGenerator(str(template_path))
                generator.set_label_data(brand, product, sku, "", "", propeller_date)
                
                # 生成到templates/标签模板/3C标签文件夹（螺旋桨属于3C）
                label_dir = gui_dir / "templates" / "标签模板" / "3C标签"
                label_dir.mkdir(parents=True, exist_ok=True)
                
                # 检查文件是否已存在
                output_filename = f"{filename}.pld"
                file_path = label_dir / output_filename
                
                if file_path.exists():
                    QMessageBox.warning(self, "文件已存在", f"文件 {output_filename} 已存在，禁止覆盖。\n请使用不同的文件名。")
                    return
                
                # 生成文件
                if generator.generate_pld(str(label_dir), seq_num=sn_seq):
                    # 获取生成的默认文件名
                    default_filename = f"{sn_seq}.{product}.pld"
                    default_path = label_dir / default_filename
                    
                    # 重命名为用户指定的名称
                    if default_path.exists():
                        import shutil
                        shutil.move(str(default_path), str(file_path))
                    
                    QMessageBox.information(self, "成功", f"标签已生成: {file_path}")
                    self.statusBar.showMessage(f"标签已生成: {file_path}")
                else:
                    error_msg = f"生成标签失败\n\n请检查模板文件和输入数据"
                    QMessageBox.critical(self, "失败", error_msg)
            except Exception as e:
                import traceback
                error_trace = traceback.format_exc()
                print(f"[DEBUG] 异常: {error_trace}")
                QMessageBox.critical(self, "错误", f"生成标签出错: {str(e)}")
            return
        
        # 3C 和玩具类型的处理
        code69 = self.label_code69_input.text().strip()
        
        # 构建 SN
        sn_prefix = self.label_sn_prefix.currentText()
        sn_seq = self.label_sn_seq.text().strip()
        sn_year = self.label_sn_year.text().strip()  # 从填写框获取
        sn_date = self.label_sn_date.text().strip()
        sn_batch = self.label_sn_batch.text().strip()
        
        if not all([brand, product, sku, code69, sn_seq, sn_year, sn_date, sn_batch]):
            QMessageBox.warning(self, "警告", "请填写所有必填项")
            return
        
        # 验证输入
        if not sn_seq.isdigit() or not (1 <= int(sn_seq) <= 999):
            QMessageBox.warning(self, "警告", "序号必须是 1-999 之间的数字")
            return
        
        # 验证日期
        is_valid, error_msg = self.validate_date(sn_date)
        if not is_valid:
            QMessageBox.warning(self, "警告", error_msg)
            return
        
        if not sn_batch.isdigit() or not (1 <= int(sn_batch) <= 999):
            QMessageBox.warning(self, "警告", "批次号必须是 001-999 之间的数字")
            return
        
        # 验证 SKU 长度
        sku_len = len(sku)
        if sku_len != 12:
            if sku_len < 12:
                msg = f"SKU 长度不足。当前: {sku_len} 位，需要: 12 位\n\n是否继续生成？"
            else:
                msg = f"SKU 长度超出。当前: {sku_len} 位，需要: 12 位\n\n是否继续生成？"
            
            reply = QMessageBox.warning(self, "SKU 长度警告", msg, QMessageBox.Yes | QMessageBox.No)
            if reply == QMessageBox.No:
                return
        
        # 验证 69码长度
        code69_len = len(code69)
        if code69_len != 13:
            if code69_len < 13:
                msg = f"69码长度不足。当前: {code69_len} 位，需要: 13 位\n\n是否继续生成？"
            else:
                msg = f"69码长度超出。当前: {code69_len} 位，需要: 13 位\n\n是否继续生成？"
            
            reply = QMessageBox.warning(self, "69码长度警告", msg, QMessageBox.Yes | QMessageBox.No)
            if reply == QMessageBox.No:
                return
        
        # 验证产品名称长度（限制 32 字节）
        product_bytes = product.encode('gbk', errors='ignore')
        if len(product_bytes) > 32:
            msg = f"产品名称过长。当前: {len(product_bytes)} 字节，限制: 32 字节\n\n是否继续生成？"
            reply = QMessageBox.warning(self, "产品名称长度警告", msg, QMessageBox.Yes | QMessageBox.No)
            if reply == QMessageBox.No:
                return
        
        # 转换年份格式
        converted_year = self.convert_year_format(sn_year, sn_prefix)
        
        # 构建完整 SN
        sn = LabelGenerator.build_sn(sn_prefix, sn_seq, converted_year, sn_date, sn_batch)
        
        try:
            # 获取模板路径（使用相对路径）
            import pathlib
            gui_dir = _app_base_dir()
            template_path = gui_dir / "templates" / "pld_template.pld"
            
            # 如果默认模板不存在，尝试找任何 .pld 文件
            if not template_path.exists():
                pld_files = list((gui_dir / "templates").glob("label_*.pld"))
                if not pld_files:
                    error_msg = f"生成标签失败\n\n找不到模板文件。请确保模板文件存在于:\n{gui_dir / 'templates'}"
                    QMessageBox.critical(self, "失败", error_msg)
                    return
                template_path = pld_files[0]
            
            print(f"[DEBUG] 使用模板文件: {template_path}")
            
            generator = LabelGenerator(str(template_path))
            generator.set_label_data(brand, product, sku, code69, sn, sn_date)
            
            # 根据SN前缀判断类型
            if sn_prefix == "NB":
                label_type = "玩具标签"
            else:  # SG, SN 等都属于3C
                label_type = "3C标签"
            
            # 生成到templates/标签模板/{类型}文件夹
            label_dir = gui_dir / "templates" / "标签模板" / label_type
            label_dir.mkdir(parents=True, exist_ok=True)
            
            # 检查文件是否已存在
            filename = f"{sn_seq}.{product}.pld"
            file_path = label_dir / filename
            
            if file_path.exists():
                QMessageBox.warning(self, "文件已存在", f"文件 {filename} 已存在，禁止覆盖。\n请使用不同的序号或产品名称。")
                return
            
            if generator.generate_pld(str(label_dir), seq_num=sn_seq):
                QMessageBox.information(self, "成功", f"标签已生成: {file_path}")
                self.statusBar.showMessage(f"标签已生成: {file_path}")
            else:
                error_msg = f"生成标签失败\n\n请检查模板文件和输入数据"
                QMessageBox.critical(self, "失败", error_msg)
        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            print(f"[DEBUG] 异常: {error_trace}")
            QMessageBox.critical(self, "错误", f"生成标签出错: {str(e)}")
    
    def closeEvent(self, event):
        """窗口关闭事件"""
        event.accept()
    
    @staticmethod
    def validate_date(date_str: str) -> tuple[bool, str]:
        """
        验证日期格式 MMDD
        
        Args:
            date_str: 日期字符串 (MMDD 格式)
            
        Returns:
            (是否有效, 错误信息)
        """
        if not date_str or len(date_str) != 4 or not date_str.isdigit():
            return False, "日期必须是 MMDD 格式（4位数字）"
        
        month = int(date_str[:2])
        day = int(date_str[2:])
        
        # 验证月份
        if month < 1 or month > 12:
            return False, f"月份必须在 01-12 之间，当前: {month:02d}"
        
        # 每月的天数
        days_in_month = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
        
        # 简单的闰年判断（这里假设当前年份或通用规则）
        # 实际上应该根据具体年份判断，但由于 SN 中的年份可能是 2 位或 4 位
        # 我们使用通用规则：能被 4 整除的是闰年，除非能被 100 整除但不能被 400 整除
        # 为了简化，这里假设 2025, 2026 都不是闰年，但我们可以检查 2 月
        
        max_day = days_in_month[month - 1]
        
        # 特殊处理 2 月（假设可能是闰年）
        if month == 2:
            # 2025 不是闰年，2026 也不是闰年
            # 但为了通用性，我们允许 29 天
            max_day = 29
        
        if day < 1 or day > max_day:
            return False, f"日期 {month:02d} 月的天数必须在 01-{max_day:02d} 之间，当前: {day:02d}"
        
        return True, ""


class RecognizeSettingsDialog(QDialog):
    """识别设置对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_gui = parent
        self.setWindowTitle("识别设置")
        self.resize(480, 190)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.center_on_screen()
        
        # 初始化配置
        self.recognize_config = self.parent_gui.config_manager.get('recognize_config', {
            'sheet_name': '勿改动！机型',
            'row': 2,
            'column': 10  # J列
        })
        
        # 箱唛识别配置：如果Excel中有"箱唛"工作表，强制使用"箱唛"
        saved_box_config = self.parent_gui.config_manager.get('box_recognize_config', {
            'sheet_name': '箱唛'
        })
        
        if self.parent_gui.current_excel_workbook and "箱唛" in self.parent_gui.current_excel_workbook.sheetnames:
            self.box_recognize_config = {'sheet_name': '箱唛'}
        else:
            self.box_recognize_config = saved_box_config
        
        self.init_ui()
    
    def init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout()
        layout.setSpacing(8)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # 第一行：标签识别
        label_layout = QHBoxLayout()
        label_layout.setContentsMargins(0, 0, 0, 0)
        label_layout.setSpacing(5)
        label_layout.addWidget(QLabel("标签识别:"), 0)
        
        # 工作表选择
        label_layout.addWidget(QLabel("工作表:"), 0)
        self.sheet_combo = ModernComboBox()
        # 获取所有工作表名称
        if self.parent_gui.current_excel_workbook:
            self.sheet_combo.addItems(self.parent_gui.current_excel_workbook.sheetnames)
            # 设置当前值
            if self.recognize_config['sheet_name'] in self.parent_gui.current_excel_workbook.sheetnames:
                self.sheet_combo.setCurrentText(self.recognize_config['sheet_name'])
        self.sheet_combo.setMinimumWidth(120)
        label_layout.addWidget(self.sheet_combo, 0)
        
        # 工作表和单元格之间的间距
        label_layout.addSpacing(10)
        
        # 单元格选择
        label_layout.addWidget(QLabel("单元格:"), 0)
        self.cell_input = QLineEdit()
        # 将行列号转换为单元格序号（如 J2）
        col_letter = chr(64 + self.recognize_config['column'])  # 1->A, 2->B, ..., 10->J
        self.cell_input.setText(f"{col_letter}{self.recognize_config['row']}")
        self.cell_input.setPlaceholderText("如: J2")
        self.cell_input.setMaximumWidth(80)
        label_layout.addWidget(self.cell_input, 0)
        
        label_layout.addStretch()
        layout.addLayout(label_layout)
        
        # 第二行：箱唛识别
        box_layout = QHBoxLayout()
        box_layout.setContentsMargins(0, 0, 0, 0)
        box_layout.setSpacing(5)
        box_layout.addWidget(QLabel("箱唛识别:"), 0)
        
        # 工作表选择
        box_layout.addWidget(QLabel("工作表:"), 0)
        self.box_sheet_combo = ModernComboBox()
        # 获取所有工作表名称
        if self.parent_gui.current_excel_workbook:
            sheet_names = self.parent_gui.current_excel_workbook.sheetnames
            self.box_sheet_combo.addItems(sheet_names)
            # 强制选择"箱唛"工作表（如果存在，忽略前后空格）
            found_box = False
            for name in sheet_names:
                if name.strip() == "箱唛":
                    self.box_sheet_combo.setCurrentText(name)
                    found_box = True
                    break
            
            if not found_box:
                # 如果"箱唛"不存在，选择保存的配置或第一个工作表
                if self.box_recognize_config['sheet_name'] in sheet_names:
                    self.box_sheet_combo.setCurrentText(self.box_recognize_config['sheet_name'])
                elif sheet_names:
                    self.box_sheet_combo.setCurrentIndex(0)
        self.box_sheet_combo.setMinimumWidth(120)
        box_layout.addWidget(self.box_sheet_combo, 1)
        
        box_layout.addStretch()
        layout.addLayout(box_layout)
        
        # 按钮
        button_layout = QHBoxLayout()
        button_layout.setContentsMargins(0, 0, 0, 0)
        button_layout.setSpacing(10)
        
        reset_btn = QPushButton("恢复默认")
        reset_btn.clicked.connect(self.reset_to_default)
        button_layout.addWidget(reset_btn)
        
        button_layout.addStretch()
        
        ok_btn = QPushButton("确定")
        ok_btn.clicked.connect(self.accept)
        button_layout.addWidget(ok_btn)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
        self.resize(self.width(), self.sizeHint().height())
        self.center_on_screen()
        self.setFixedSize(self.size())
    
    def center_on_screen(self):
        """将对话框居中显示在父窗口上"""
        if self.parent_gui:
            parent_geometry = self.parent_gui.geometry()
            x = parent_geometry.x() + (parent_geometry.width() - self.width()) // 2
            y = parent_geometry.y() + (parent_geometry.height() - self.height()) // 2
            self.move(x, y)
    
    def accept(self):
        """保存设置并关闭对话框"""
        cell_text = self.cell_input.text().strip().upper()
        
        # 解析单元格序号（如 J2 -> column=10, row=2）
        import re
        match = re.match(r'([A-Z]+)(\d+)', cell_text)
        if match:
            col_letter = match.group(1)
            row_num = int(match.group(2))
            
            # 将列字母转换为数字
            col_num = 0
            for char in col_letter:
                col_num = col_num * 26 + (ord(char) - ord('A') + 1)
            
            self.recognize_config = {
                'sheet_name': self.sheet_combo.currentText(),
                'row': row_num,
                'column': col_num
            }
            
            self.box_recognize_config = {
                'sheet_name': self.box_sheet_combo.currentText()
            }
            
            self.parent_gui.config_manager.set('recognize_config', self.recognize_config)
            self.parent_gui.config_manager.set('box_recognize_config', self.box_recognize_config)
            super().accept()
        else:
            QMessageBox.warning(self, "错误", "单元格格式不正确，请使用如 J2 的格式")
    
    def reset_to_default(self):
        """恢复默认设置"""
        default_config = {
            'sheet_name': '勿改动！机型',
            'row': 2,
            'column': 10  # J列
        }
        default_box_config = {
            'sheet_name': '箱唛'
        }
        self.recognize_config = default_config
        self.box_recognize_config = default_box_config
        self.sheet_combo.setCurrentText(default_config['sheet_name'])
        
        # 恢复箱唛工作表默认值，处理可能带空格的工作表名称
        found_box = False
        if self.parent_gui.current_excel_workbook:
            for name in self.parent_gui.current_excel_workbook.sheetnames:
                if name.strip() == "箱唛":
                    self.box_sheet_combo.setCurrentText(name)
                    found_box = True
                    break
        
        if not found_box:
            # 如果找不到"箱唛"，尝试直接设置
            self.box_sheet_combo.setCurrentText(default_box_config['sheet_name'])
        
        col_letter = chr(64 + default_config['column'])
        self.cell_input.setText(f"{col_letter}{default_config['row']}")


def main():
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app_icon_path = _resource_base_dir() / "assets" / "favicon.ico"
    if app_icon_path.exists():
        app.setWindowIcon(QIcon(str(app_icon_path)))
    app.setStyle("Fusion")
    app.setFont(QFont("Microsoft YaHei UI", 10))
    app.setStyleSheet(_app_style_sheet())
    install_pointer_cursors(app)
    window = SupplierLabelGeneratorWindow()
    window.show()
    sys.exit(app.exec_())


class PropellerFileNameDialog(QDialog):
    """螺旋桨文件命名对话框"""
    
    def __init__(self, parent=None, existing_files=None):
        super().__init__(parent)
        self.existing_files = existing_files or []
        self.filename = None
        self.setWindowTitle("螺旋桨文件命名")
        self.resize(380, 150)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.center_on_screen()
        self.init_ui()
    
    def center_on_screen(self):
        """将窗口居中显示"""
        if self.parent():
            parent_geometry = self.parent().geometry()
            x = parent_geometry.x() + (parent_geometry.width() - self.width()) // 2
            y = parent_geometry.y() + (parent_geometry.height() - self.height()) // 2
            self.move(x, y)
        else:
            screen = self.screen()
            screen_geometry = screen.geometry()
            x = (screen_geometry.width() - self.width()) // 2
            y = (screen_geometry.height() - self.height()) // 2
            self.move(x, y)
    
    def init_ui(self):
        """初始化 UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(8)
        
        # 标签和输入框在同一行
        input_layout = QHBoxLayout()
        input_layout.setContentsMargins(0, 0, 0, 0)
        input_layout.setSpacing(5)
        
        label = QLabel("请命名文件:")
        input_layout.addWidget(label)
        
        self.filename_input = QLineEdit()
        self.filename_input.setPlaceholderText("例如: 螺旋桨1")
        input_layout.addWidget(self.filename_input)
        
        layout.addLayout(input_layout)
        
        # 按钮行
        button_layout = QHBoxLayout()
        button_layout.setContentsMargins(0, 0, 0, 0)
        button_layout.setSpacing(10)
        
        ok_btn = QPushButton("确定")
        ok_btn.clicked.connect(self.accept_filename)
        button_layout.addWidget(ok_btn)
        
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
        self.resize(self.width(), self.sizeHint().height())
        self.center_on_screen()
        self.setFixedSize(self.size())
        self.filename_input.setFocus()
    
    def accept_filename(self):
        """验证并接受文件名"""
        filename = self.filename_input.text().strip()
        
        if not filename:
            QMessageBox.warning(self, "警告", "文件名不能为空")
            return
        
        # 检查文件名是否已存在
        pld_filename = f"{filename}.pld"
        if pld_filename in self.existing_files:
            QMessageBox.warning(self, "警告", f"文件 {pld_filename} 已存在，请使用其他名称")
            return
        
        self.filename = filename
        self.accept()
    
    def get_filename(self):
        """获取输入的文件名"""
        return self.filename


class LabelDialog(QDialog):
    """标签生成对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_gui = parent
        self.excel_data = None  # 存储导入的Excel数据
        self.setWindowTitle("新增标签")
        self.resize(400, 480)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.center_on_screen()
        self.init_ui()
    
    def center_on_screen(self):
        """将窗口居中显示在父窗口上"""
        if self.parent_gui:
            parent_geometry = self.parent_gui.geometry()
            x = parent_geometry.x() + (parent_geometry.width() - self.width()) // 2
            y = parent_geometry.y() + (parent_geometry.height() - self.height()) // 2
            self.move(x, y)
        else:
            screen = self.screen()
            screen_geometry = screen.geometry()
            x = (screen_geometry.width() - self.width()) // 2
            y = (screen_geometry.height() - self.height()) // 2
            self.move(x, y)
    
    def init_ui(self):
        """初始化 UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(8)
        
        # 输入表单
        form_layout = QGridLayout()
        form_layout.setSpacing(8)
        form_layout.setContentsMargins(0, 0, 0, 0)
        form_layout.setColumnStretch(1, 1)
        
        # 筛选类型
        form_layout.addWidget(QLabel("类型:"), 0, 0)
        self.label_type_input = ModernComboBox()
        self.label_type_input.addItems(["3C", "玩具", "螺旋桨"])
        self.label_type_input.currentTextChanged.connect(self.on_type_changed)
        form_layout.addWidget(self.label_type_input, 0, 1)
        
        # 品牌
        form_layout.addWidget(QLabel("品牌:"), 1, 0)
        self.label_brand_input = ModernComboBox()
        form_layout.addWidget(self.label_brand_input, 1, 1)
        
        # 产品名称
        form_layout.addWidget(QLabel("产品名称:"), 2, 0)
        self.label_product_input = QLineEdit()
        self.label_product_input.setPlaceholderText("例如: JD-sg888+避障")
        form_layout.addWidget(self.label_product_input, 2, 1)
        
        # SKU
        form_layout.addWidget(QLabel("SKU:"), 3, 0)
        self.label_sku_input = QLineEdit()
        self.label_sku_input.setPlaceholderText("例如: 100140692276")
        form_layout.addWidget(self.label_sku_input, 3, 1)
        
        # 69码
        self.label_code69_label = QLabel("69码:")
        form_layout.addWidget(self.label_code69_label, 4, 0)
        self.label_code69_input = QLineEdit()
        self.label_code69_input.setPlaceholderText("例如: 6978030410332")
        form_layout.addWidget(self.label_code69_input, 4, 1)
        
        # SN序列号拆分为四行，窄窗口下也能完整显示
        self.label_sn_label = QLabel("SN类型:")
        form_layout.addWidget(self.label_sn_label, 5, 0)
        self.label_sn_prefix = ModernComboBox()
        self.label_sn_prefix.addItems(["SG", "NB"])
        form_layout.addWidget(self.label_sn_prefix, 5, 1)

        self.label_sn_seq_label = QLabel("SN序号:")
        form_layout.addWidget(self.label_sn_seq_label, 6, 0)
        self.label_sn_seq = QLineEdit()
        self.label_sn_seq.setPlaceholderText("1-999")
        self.label_sn_seq.setMaxLength(3)
        form_layout.addWidget(self.label_sn_seq, 6, 1)

        self.label_sn_year_label = QLabel("SN年份:")
        form_layout.addWidget(self.label_sn_year_label, 7, 0)
        self.label_sn_year = QLineEdit()
        self.label_sn_year.setPlaceholderText("YYYY")
        self.label_sn_year.setMaxLength(4)
        from datetime import datetime
        current_year = datetime.now().year
        self.label_sn_year.setText(str(current_year))
        form_layout.addWidget(self.label_sn_year, 7, 1)

        self.label_sn_date_label = QLabel("SN日期:")
        form_layout.addWidget(self.label_sn_date_label, 8, 0)
        self.label_sn_date = QLineEdit()
        self.label_sn_date.setPlaceholderText("MMDD")
        self.label_sn_date.setMaxLength(4)
        self.label_sn_date.setText(datetime.now().strftime("%m%d"))
        form_layout.addWidget(self.label_sn_date, 8, 1)
        
        # 批次行（与其他行左对齐）
        form_layout.addWidget(QLabel("批次:"), 9, 0)
        
        batch_layout = QHBoxLayout()
        batch_layout.setContentsMargins(0, 0, 0, 0)
        batch_layout.setSpacing(8)
        
        self.label_sn_batch = QLineEdit()
        self.label_sn_batch.setPlaceholderText("001-999")
        self.label_sn_batch.setMaxLength(3)
        self.label_sn_batch.setText("001")
        batch_layout.addWidget(self.label_sn_batch, 1)
        
        export_btn = QPushButton("导出")
        export_btn.setProperty("role", "primary")
        export_btn.setFixedWidth(88)
        export_btn.clicked.connect(self.export_labels)
        batch_layout.addWidget(export_btn)
        
        form_layout.addLayout(batch_layout, 9, 1)
        
        layout.addLayout(form_layout)
        
        # 初始化品牌列表
        self.on_type_changed("3C")
        
        # 初始化时启用所有表单控件
        self.enable_form_controls()
        
        self.setLayout(layout)
        self.resize(self.width(), self.sizeHint().height())
        self.center_on_screen()
        self.setFixedSize(self.size())
    
    def disable_form_controls(self):
        """禁用所有表单控件"""
        self.label_type_input.setEnabled(False)
        self.label_brand_input.setEnabled(False)
        self.label_product_input.setEnabled(False)
        self.label_sku_input.setEnabled(False)
        self.label_code69_label.setEnabled(False)
        self.label_code69_input.setEnabled(False)
        self.label_sn_label.setEnabled(False)
        self.label_sn_seq_label.setEnabled(False)
        self.label_sn_year_label.setEnabled(False)
        self.label_sn_date_label.setEnabled(False)
        self.label_sn_prefix.setEnabled(False)
        self.label_sn_seq.setEnabled(False)
        self.label_sn_year.setEnabled(False)
        self.label_sn_date.setEnabled(False)
        self.label_sn_batch.setEnabled(False)
    
    def enable_form_controls(self):
        """启用所有表单控件"""
        self.label_type_input.setEnabled(True)
        self.label_brand_input.setEnabled(True)
        self.label_product_input.setEnabled(True)
        self.label_sku_input.setEnabled(True)
        self.label_code69_input.setEnabled(True)
        self.label_sn_label.setEnabled(True)
        self.label_sn_seq_label.setEnabled(True)
        self.label_sn_year_label.setEnabled(True)
        self.label_sn_date_label.setEnabled(True)
        self.label_sn_prefix.setEnabled(True)
        self.label_sn_seq.setEnabled(True)
        self.label_sn_year.setEnabled(True)
        self.label_sn_date.setEnabled(True)
        self.label_sn_batch.setEnabled(True)
    
    def export_labels(self):
        """导出标签到桌面"""
        try:
            import pathlib
            import shutil
            
            # 先生成标签
            label_type = self.label_type_input.currentText()
            if not label_type:
                QMessageBox.warning(self, "警告", "请先选择类型")
                return
            
            # 生成标签并获取生成的文件路径
            generated_file = self.generate_label_and_get_path()
            if not generated_file:
                return
            
            # 目标文件夹（桌面）
            desktop_path = pathlib.Path(os.path.expanduser("~/Desktop"))
            # 螺旋桨标签放在 3C标签 文件夹下
            export_type = "3C标签" if label_type == "螺旋桨" else f"{label_type}标签"
            export_folder = desktop_path / export_type
            export_folder.mkdir(parents=True, exist_ok=True)
            
            # 检查目标文件是否已存在
            dest_file = export_folder / generated_file.name
            if dest_file.exists():
                QMessageBox.warning(
                    self, 
                    "文件已存在", 
                    f"文件 {generated_file.name} 已存在于桌面，禁止覆盖"
                )
                return
            
            # 复制文件到桌面
            shutil.copy2(str(generated_file), str(dest_file))
            
            QMessageBox.information(self, "成功", f"已导出标签到桌面: {export_folder}")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"导出失败: {str(e)}")
    
    def generate_label_and_get_path(self):
        """生成标签并返回生成的文件路径"""
        import pathlib
        
        # 如果导入了Excel，从Excel中读取数据
        if self.excel_data:
            # 从Excel中读取所有行数据（从第2行开始，跳过表头）
            try:
                ws = self.excel_data.active
                generated_files = []
                row_num = 2  # 从第2行开始，跳过表头
                
                # 遍历所有行
                while True:
                    brand = str(ws[f'A{row_num}'].value or "").strip()
                    product = str(ws[f'B{row_num}'].value or "").strip()
                    sku = str(ws[f'C{row_num}'].value or "").strip()
                    code69 = str(ws[f'D{row_num}'].value or "").strip()
                    sn_prefix = str(ws[f'E{row_num}'].value or "SG").strip()
                    sn_seq = str(ws[f'F{row_num}'].value or "").strip()
                    sn_year = str(ws[f'G{row_num}'].value or "").strip()
                    sn_date = str(ws[f'H{row_num}'].value or "").strip()
                    sn_batch = str(ws[f'I{row_num}'].value or "").strip()
                    custom_filename = str(ws[f'J{row_num}'].value or "").strip()  # 文件名列
                    
                    # 如果品牌为空，说明没有更多数据了
                    if not brand:
                        break
                    
                    # 如果69码为空，当作螺旋桨处理
                    if not code69:
                        # 螺旋桨类型
                        if not all([brand, product, sku, sn_date]):
                            QMessageBox.warning(self, "警告", f"第{row_num}行：螺旋桨必填项不完整")
                            return None
                        
                        # 验证日期
                        is_valid, error_msg = self.validate_date(sn_date)
                        if not is_valid:
                            QMessageBox.warning(self, "警告", f"第{row_num}行：{error_msg}")
                            return None
                        
                        try:
                            # 获取螺旋桨模板路径
                            gui_dir = _app_base_dir()
                            template_path = gui_dir / "templates" / PLAIN_LABEL_TEMPLATE_NAME
                            
                            if not template_path.exists():
                                raise Exception(f"找不到螺旋桨模板文件: {template_path}")
                            
                            generator = LabelGenerator(str(template_path))
                            generator.set_label_data(brand, product, sku, "", "", sn_date)
                            
                            # 生成到templates/标签模板/3C标签文件夹（螺旋桨属于3C）
                            label_dir = gui_dir / "templates" / "标签模板" / "3C标签"
                            label_dir.mkdir(parents=True, exist_ok=True)
                            
                            # 获取现有文件列表
                            existing_files = [f.name for f in label_dir.glob("*.pld")]
                            
                            # 弹窗让用户命名文件
                            dialog = PropellerFileNameDialog(self, existing_files)
                            if dialog.exec_() != QDialog.Accepted:
                                # 用户取消了
                                return None
                            
                            filename = dialog.get_filename()
                            if not filename:
                                return None
                            
                            # 生成文件（使用序号1作为默认）
                            if generator.generate_pld(str(label_dir), seq_num="1"):
                                # 生成的默认文件名
                                default_generated = label_dir / f"1.{product}.pld"
                                
                                # 最终输出文件名
                                output_filename = f"{filename}.pld"
                                output_path = label_dir / output_filename
                                
                                # 重命名生成的文件
                                if default_generated.exists():
                                    default_generated.rename(output_path)
                                
                                if output_path.exists():
                                    generated_files.append(output_path)
                                    
                                    # 添加映射到工作表映射设置
                                    if "螺旋桨" not in self.parent_gui.sheet_mapping:
                                        self.parent_gui.sheet_mapping["螺旋桨"] = {}
                                    
                                    # 使用 SKU 作为映射的 key，文件名作为 value
                                    self.parent_gui.sheet_mapping["螺旋桨"][sku] = filename
                                    self.parent_gui.save_sheet_mapping()
                                    
                                    # 弹窗提醒
                                    QMessageBox.information(self, "成功", f"已添加到螺旋桨映射:\nSKU: {sku}\n文件: {filename}")
                                else:
                                    raise Exception("生成的文件不存在")
                            else:
                                raise Exception("生成标签失败")
                        except Exception as e:
                            QMessageBox.critical(self, "错误", f"第{row_num}行生成螺旋桨标签失败: {str(e)}")
                            return None
                    else:
                        # 普通标签（3C/玩具）
                        if not all([brand, product, sku, code69, sn_prefix, sn_seq, sn_year, sn_date, sn_batch]):
                            QMessageBox.warning(self, "警告", f"第{row_num}行：必填项不完整")
                            return None
                        
                        # 验证输入
                        if not sn_seq.isdigit() or not (1 <= int(sn_seq) <= 999):
                            QMessageBox.warning(self, "警告", f"第{row_num}行：序号必须是1-999之间的数字")
                            return None
                        
                        is_valid, error_msg = self.validate_date(sn_date)
                        if not is_valid:
                            QMessageBox.warning(self, "警告", f"第{row_num}行：{error_msg}")
                            return None
                        
                        if not sn_batch.isdigit() or not (1 <= int(sn_batch) <= 999):
                            QMessageBox.warning(self, "警告", f"第{row_num}行：批次必须是1-999之间的数字")
                            return None
                        
                        try:
                            # 根据前缀转换年份格式
                            year_converted = self.parent_gui.convert_year_format(sn_year, sn_prefix)
                            
                            # 构建完整SN
                            sn = f"{sn_prefix}{sn_seq}{year_converted}{sn_date}{sn_batch}"
                            
                            # 获取模板路径
                            gui_dir = _app_base_dir()
                            template_path = gui_dir / "templates" / "label_12.pld"
                            
                            if not template_path.exists():
                                raise Exception(f"找不到模板文件: {template_path}")
                            
                            generator = LabelGenerator(str(template_path))
                            generator.set_label_data(brand, product, sku, code69, sn, sn_date)
                            
                            # 根据前缀判断类型
                            if sn_prefix == "NB":
                                label_type_folder = "玩具标签"
                            else:  # SG, SN 等都属于3C
                                label_type_folder = "3C标签"
                            
                            # 生成到templates/标签模板/{type}标签文件夹
                            label_dir = gui_dir / "templates" / "标签模板" / label_type_folder
                            label_dir.mkdir(parents=True, exist_ok=True)
                            
                            # 生成文件
                            if generator.generate_pld(str(label_dir), seq_num=sn_seq):
                                # 确定文件名
                                if custom_filename:
                                    # 使用自定义文件名
                                    output_filename = f"{custom_filename}.pld"
                                else:
                                    # 使用默认命名法
                                    output_filename = f"{sn_seq}.{product}.pld"
                                
                                generated_path = label_dir / output_filename
                                
                                # 如果使用自定义文件名，需要重命名生成的文件
                                if custom_filename:
                                    default_generated = label_dir / f"{sn_seq}.{product}.pld"
                                    if default_generated.exists():
                                        default_generated.rename(generated_path)
                                
                                if generated_path.exists():
                                    generated_files.append(generated_path)
                                else:
                                    raise Exception("生成的文件不存在")
                            else:
                                raise Exception("生成标签失败")
                        except Exception as e:
                            QMessageBox.critical(self, "错误", f"第{row_num}行生成标签失败: {str(e)}")
                            return None
                    
                    row_num += 1
                
                # 返回生成的文件列表
                if generated_files:
                    return generated_files
                else:
                    QMessageBox.warning(self, "警告", "没有有效的数据行")
                    return None
                
            except Exception as e:
                QMessageBox.critical(self, "错误", f"读取Excel数据失败: {str(e)}")
                return None
        else:
            # 从表单中读取数据
            brand = self.label_brand_input.currentText()
            product = self.label_product_input.text().strip()
            sku = self.label_sku_input.text().strip()
            label_type = self.label_type_input.currentText()
            
            # 根据类型处理
            if label_type == "螺旋桨":
                # 螺旋桨类型：不需要69码和SN序列号
                propeller_date = self.label_sn_date.text().strip()
                
                if not all([brand, product, sku, propeller_date]):
                    QMessageBox.warning(self, "警告", "请填写所有必填项")
                    return None
                
                # 验证日期
                is_valid, error_msg = self.validate_date(propeller_date)
                if not is_valid:
                    QMessageBox.warning(self, "警告", error_msg)
                    return None
                
                try:
                    # 获取螺旋桨模板路径
                    gui_dir = _app_base_dir()
                    template_path = gui_dir / "templates" / PLAIN_LABEL_TEMPLATE_NAME
                    
                    if not template_path.exists():
                        raise Exception(f"找不到螺旋桨模板文件: {template_path}")
                    
                    generator = LabelGenerator(str(template_path))
                    generator.set_label_data(brand, product, sku, "", "", propeller_date)
                    
                    # 生成到templates/标签模板/3C标签文件夹（螺旋桨属于3C）
                    label_dir = gui_dir / "templates" / "标签模板" / "3C标签"
                    label_dir.mkdir(parents=True, exist_ok=True)
                    
                    # 获取现有文件列表
                    existing_files = [f.name for f in label_dir.glob("*.pld")]
                    
                    # 弹窗让用户命名文件
                    dialog = PropellerFileNameDialog(self, existing_files)
                    if dialog.exec_() != QDialog.Accepted:
                        # 用户取消了
                        return None
                    
                    filename = dialog.get_filename()
                    if not filename:
                        return None
                    
                    # 生成文件（使用序号1作为默认）
                    if generator.generate_pld(str(label_dir), seq_num="1"):
                        # 生成的默认文件名
                        default_generated = label_dir / f"1.{product}.pld"
                        
                        # 最终输出文件名
                        output_filename = f"{filename}.pld"
                        output_path = label_dir / output_filename
                        
                        # 重命名生成的文件
                        if default_generated.exists():
                            default_generated.rename(output_path)
                        
                        if output_path.exists():
                            # 添加映射到工作表映射设置
                            if "螺旋桨" not in self.parent_gui.sheet_mapping:
                                self.parent_gui.sheet_mapping["螺旋桨"] = {}
                            
                            # 使用 SKU 作为映射的 key，文件名作为 value
                            self.parent_gui.sheet_mapping["螺旋桨"][sku] = filename
                            self.parent_gui.save_sheet_mapping()
                            
                            # 弹窗提醒
                            QMessageBox.information(self, "成功", f"已添加到螺旋桨映射:\nSKU: {sku}\n文件: {filename}")
                            
                            return output_path
                        else:
                            raise Exception("生成的文件不存在")
                    else:
                        raise Exception("生成标签失败")
                except Exception as e:
                    QMessageBox.critical(self, "错误", f"生成螺旋桨标签失败: {str(e)}")
                    return None
            else:
                # 普通标签（3C/玩具）
                code69 = self.label_code69_input.text().strip()
                sn_prefix = self.label_sn_prefix.currentText()
                sn_seq = self.label_sn_seq.text().strip()
                sn_year = self.label_sn_year.text().strip()
                sn_date = self.label_sn_date.text().strip()
                sn_batch = self.label_sn_batch.text().strip()
                
                if not all([brand, product, sku, code69, sn_prefix, sn_seq, sn_year, sn_date, sn_batch]):
                    QMessageBox.warning(self, "警告", "请填写所有必填项")
                    return None
                
                # 验证输入
                if not sn_seq.isdigit() or not (1 <= int(sn_seq) <= 999):
                    QMessageBox.warning(self, "警告", "序号必须是1-999之间的数字")
                    return None
                
                is_valid, error_msg = self.validate_date(sn_date)
                if not is_valid:
                    QMessageBox.warning(self, "警告", error_msg)
                    return None
                
                if not sn_batch.isdigit() or not (1 <= int(sn_batch) <= 999):
                    QMessageBox.warning(self, "警告", "批次必须是1-999之间的数字")
                    return None
                
                try:
                    # 根据前缀转换年份格式
                    year_converted = self.parent_gui.convert_year_format(sn_year, sn_prefix)
                    
                    # 构建完整SN
                    sn = f"{sn_prefix}{sn_seq}{year_converted}{sn_date}{sn_batch}"
                    
                    # 获取模板路径
                    gui_dir = _app_base_dir()
                    template_path = gui_dir / "templates" / "label_12.pld"
                    
                    if not template_path.exists():
                        raise Exception(f"找不到模板文件: {template_path}")
                    
                    generator = LabelGenerator(str(template_path))
                    generator.set_label_data(brand, product, sku, code69, sn, sn_date)
                    
                    # 根据前缀判断类型
                    if sn_prefix == "NB":
                        label_type_folder = "玩具标签"
                    else:  # SG, SN 等都属于3C
                        label_type_folder = "3C标签"
                    
                    # 生成到templates/标签模板/{type}标签文件夹
                    label_dir = gui_dir / "templates" / "标签模板" / label_type_folder
                    label_dir.mkdir(parents=True, exist_ok=True)
                    
                    # 生成文件
                    if generator.generate_pld(str(label_dir), seq_num=sn_seq):
                        # 获取生成的文件名
                        generated_filename = f"{sn_seq}.{product}.pld"
                        generated_path = label_dir / generated_filename
                        
                        if generated_path.exists():
                            return generated_path
                        else:
                            raise Exception("生成的文件不存在")
                    else:
                        raise Exception("生成标签失败")
                except Exception as e:
                    QMessageBox.critical(self, "错误", f"生成标签失败: {str(e)}")
                    return None
            try:
                # 根据前缀转换年份格式
                year_converted = self.parent_gui.convert_year_format(sn_year, sn_prefix)
                
                # 构建完整SN
                sn = f"{sn_prefix}{sn_seq}{year_converted}{sn_date}{sn_batch}"
                
                # 获取模板路径
                gui_dir = _app_base_dir()
                template_path = gui_dir / "templates" / "label_12.pld"
                
                if not template_path.exists():
                    raise Exception(f"找不到模板文件: {template_path}")
                
                generator = LabelGenerator(str(template_path))
                generator.set_label_data(brand, product, sku, code69, sn, sn_date)
                
                # 根据前缀判断类型
                if sn_prefix == "NB":
                    label_type_folder = "玩具标签"
                else:  # SG, SN 等都属于3C
                    label_type_folder = "3C标签"
                
                # 生成到templates/标签模板/{type}标签文件夹
                label_dir = gui_dir / "templates" / "标签模板" / label_type_folder
                label_dir.mkdir(parents=True, exist_ok=True)
                
                # 生成文件
                if generator.generate_pld(str(label_dir), seq_num=sn_seq):
                    # 获取生成的文件名
                    generated_filename = f"{sn_seq}.{product}.pld"
                    generated_path = label_dir / generated_filename
                    
                    if generated_path.exists():
                        return generated_path
                    else:
                        raise Exception("生成的文件不存在")
                else:
                    raise Exception("生成标签失败")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"生成标签失败: {str(e)}")
                return None
    
    
    @staticmethod
    def validate_date(date_str: str) -> tuple:
        """
        验证日期格式 MMDD
        
        Args:
            date_str: 日期字符串 (MMDD 格式)
            
        Returns:
            (是否有效, 错误信息)
        """
        if not date_str or len(date_str) != 4 or not date_str.isdigit():
            return False, "日期必须是 MMDD 格式（4位数字）"
        
        month = int(date_str[:2])
        day = int(date_str[2:])
        
        # 验证月份
        if month < 1 or month > 12:
            return False, f"月份必须在 01-12 之间，当前: {month:02d}"
        
        # 每月的天数
        days_in_month = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
        max_day = days_in_month[month - 1]
        
        # 验证天数
        if day < 1 or day > max_day:
            return False, f"天数必须在 01-{max_day:02d} 之间，当前: {day:02d}"
        
        return True, ""
    
    def generate_propeller_label(self, brand, product, sku, filename=None, propeller_date=None):
        """生成螺旋桨标签"""
        import pathlib
        
        # 如果没有指定文件名，使用产品名称
        if not filename:
            filename = product
        
        # 如果没有指定日期，使用当前日期
        if not propeller_date:
            from datetime import datetime
            propeller_date = datetime.now().strftime("%m%d")
        
        try:
            # 获取螺旋桨模板路径
            gui_dir = _app_base_dir()
            template_path = gui_dir / "templates" / PLAIN_LABEL_TEMPLATE_NAME
            
            if not template_path.exists():
                raise Exception(f"找不到螺旋桨模板文件: {template_path}")
            
            generator = LabelGenerator(str(template_path))
            generator.set_label_data(brand, product, sku, "", "", propeller_date)
            
            # 生成到templates/标签模板/3C标签文件夹（螺旋桨属于3C）
            label_dir = gui_dir / "templates" / "标签模板" / "3C标签"
            label_dir.mkdir(parents=True, exist_ok=True)
            
            # 检查文件是否已存在
            output_filename = f"{filename}.pld"
            file_path = label_dir / output_filename
            
            if file_path.exists():
                raise Exception(f"文件 {output_filename} 已存在，禁止覆盖")
            
            # 生成文件（使用序号1作为默认）
            if generator.generate_pld(str(label_dir), seq_num="1"):
                # 获取生成的默认文件名
                default_filename = f"1.{product}.pld"
                default_path = label_dir / default_filename
                
                # 重命名为用户指定的名称
                if default_path.exists():
                    import shutil
                    shutil.move(str(default_path), str(file_path))
            else:
                raise Exception("生成标签失败")
        except Exception as e:
            raise Exception(f"生成螺旋桨标签失败: {str(e)}")
    
    def generate_normal_label(self, brand, product, sku, code69, sn, filename=None):
        """生成普通标签（3C/玩具）"""
        import pathlib
        
        # 从SN中解析出序号和前缀
        sn_parts = self.parse_sn(sn)
        if sn_parts:
            seq = sn_parts['seq']
            prefix = sn_parts['prefix']
        else:
            # 解析失败，使用默认序号
            seq = "1"
            prefix = "SG"  # 默认为3C
        
        # 根据前缀判断类型
        if prefix == "NB":
            label_type = "玩具标签"
        else:  # SG, SN 等都属于3C
            label_type = "3C标签"
        
        try:
            # 获取模板路径
            gui_dir = _app_base_dir()
            template_path = gui_dir / "templates" / "pld_template.pld"
            
            # 如果默认模板不存在，尝试找任何 label_*.pld 文件
            if not template_path.exists():
                pld_files = list((gui_dir / "templates").glob("label_*.pld"))
                if not pld_files:
                    raise Exception(f"找不到模板文件")
                template_path = pld_files[0]
            
            # 获取SN中的日期
            if sn_parts:
                sn_date = sn_parts['date']
            else:
                from datetime import datetime
                sn_date = datetime.now().strftime("%m%d")
            
            generator = LabelGenerator(str(template_path))
            generator.set_label_data(brand, product, sku, code69, sn, sn_date)
            
            # 生成到templates/标签模板/{类型}文件夹
            label_dir = gui_dir / "templates" / "标签模板" / label_type
            label_dir.mkdir(parents=True, exist_ok=True)
            
            # 确定文件名
            if filename:
                # 使用自定义文件名
                output_filename = f"{filename}.pld"
                file_path = label_dir / output_filename
            else:
                # 使用默认格式：序号.产品名称.pld
                output_filename = f"{seq}.{product}.pld"
                file_path = label_dir / output_filename
            
            if file_path.exists():
                raise Exception(f"文件 {output_filename} 已存在，禁止覆盖")
            
            # 生成文件
            if generator.generate_pld(str(label_dir), seq_num=seq):
                # 如果使用自定义文件名，需要重命名
                if filename:
                    default_filename = f"{seq}.{product}.pld"
                    default_path = label_dir / default_filename
                    if default_path.exists():
                        import shutil
                        shutil.move(str(default_path), str(file_path))
            else:
                raise Exception("生成标签失败")
        except Exception as e:
            raise Exception(f"生成普通标签失败: {str(e)}")
    
    def on_type_changed(self, type_name):
        """类型改变时的处理"""
        # 更新品牌列表
        self.label_brand_input.blockSignals(True)
        self.label_brand_input.clear()
        
        if type_name == "螺旋桨":
            # 螺旋桨使用 3C 的品牌列表
            brands = list(self.parent_gui.sheet_mapping["3C"].keys())
            self.label_brand_input.addItems(brands)
        elif type_name in self.parent_gui.sheet_mapping:
            brands = list(self.parent_gui.sheet_mapping[type_name].keys())
            self.label_brand_input.addItems(brands)
        
        self.label_brand_input.blockSignals(False)
        
        # 根据类型设置SN前缀和启用/禁用字段
        if type_name == "3C":
            self.label_sn_prefix.setCurrentText("SG")
            self.label_code69_label.setEnabled(True)
            self.label_code69_input.setEnabled(True)
            self.label_sn_label.setEnabled(True)
            self.label_sn_seq_label.setEnabled(True)
            self.label_sn_year_label.setEnabled(True)
            self.label_sn_date_label.setEnabled(True)
            self.label_sn_prefix.setEnabled(True)
            self.label_sn_seq.setEnabled(True)
            self.label_sn_year.setEnabled(True)
            self.label_sn_date.setEnabled(True)
            self.label_sn_batch.setEnabled(True)
        elif type_name == "玩具":
            self.label_sn_prefix.setCurrentText("NB")
            self.label_code69_label.setEnabled(True)
            self.label_code69_input.setEnabled(True)
            self.label_sn_label.setEnabled(True)
            self.label_sn_seq_label.setEnabled(True)
            self.label_sn_year_label.setEnabled(True)
            self.label_sn_date_label.setEnabled(True)
            self.label_sn_prefix.setEnabled(True)
            self.label_sn_seq.setEnabled(True)
            self.label_sn_year.setEnabled(True)
            self.label_sn_date.setEnabled(True)
            self.label_sn_batch.setEnabled(True)
        elif type_name == "螺旋桨":
            self.label_code69_label.setEnabled(False)
            self.label_code69_input.setEnabled(False)
            self.label_code69_input.clear()
            self.label_sn_label.setEnabled(False)
            self.label_sn_seq_label.setEnabled(False)
            self.label_sn_year_label.setEnabled(False)
            self.label_sn_date_label.setEnabled(True)
            self.label_sn_prefix.setEnabled(False)
            self.label_sn_seq.setEnabled(False)
            self.label_sn_year.setEnabled(False)
            self.label_sn_date.setEnabled(True)
            self.label_sn_batch.setEnabled(False)
    
    def generate_label(self):
        """生成标签"""
        # 调用主窗口的generate_label方法
        self.parent_gui.label_type_input = self.label_type_input
        self.parent_gui.label_brand_input = self.label_brand_input
        self.parent_gui.label_product_input = self.label_product_input
        self.parent_gui.label_sku_input = self.label_sku_input
        self.parent_gui.label_code69_input = self.label_code69_input
        self.parent_gui.label_sn_prefix = self.label_sn_prefix
        self.parent_gui.label_sn_seq = self.label_sn_seq
        self.parent_gui.label_sn_year = self.label_sn_year
        self.parent_gui.label_sn_date = self.label_sn_date
        self.parent_gui.label_sn_batch = self.label_sn_batch
        
        self.parent_gui.generate_label()


class BoxDialog(QDialog):
    """箱唛生成对话框"""

    REGULAR_CITY_OPTIONS = [
        ("1", "北京"),
        ("2", "上海"),
        ("3", "广州"),
        ("4", "成都"),
        ("5", "武汉"),
        ("6", "沈阳"),
        ("7", "西安"),
        ("8", "德州"),
    ]
    SHANTOU_CITY_OPTION = ("shantou_b", "汕头")
    SHANTOU_SUPPLIER = "汕头市淘淘汇贸易有限公司"
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_gui = parent
        self.setWindowTitle("新增箱唛")
        self.resize(400, 320)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.center_on_screen()
        self.init_ui()
    
    def center_on_screen(self):
        """将窗口居中显示在父窗口上"""
        if self.parent_gui:
            parent_geometry = self.parent_gui.geometry()
            x = parent_geometry.x() + (parent_geometry.width() - self.width()) // 2
            y = parent_geometry.y() + (parent_geometry.height() - self.height()) // 2
            self.move(x, y)
        else:
            screen = self.screen()
            screen_geometry = screen.geometry()
            x = (screen_geometry.width() - self.width()) // 2
            y = (screen_geometry.height() - self.height()) // 2
            self.move(x, y)
    
    def init_ui(self):
        """初始化 UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(8)
        
        # 箱唛输入表单
        box_form_layout = QGridLayout()
        box_form_layout.setSpacing(8)
        box_form_layout.setContentsMargins(0, 0, 0, 0)
        
        # 筛选类型
        box_form_layout.addWidget(QLabel("类型:"), 0, 0)
        self.box_type_input = ModernComboBox()
        self.box_type_input.addItems(["3C", "玩具"])
        box_form_layout.addWidget(self.box_type_input, 0, 1)
        
        # 采购单号
        self.box_po_label = QLabel("采购单号:")
        box_form_layout.addWidget(self.box_po_label, 1, 0)
        self.box_po_input = QLineEdit()
        self.box_po_input.setPlaceholderText("7到20位数字")
        self.box_po_input.setMaxLength(20)
        box_form_layout.addWidget(self.box_po_input, 1, 1)
        
        # 目的仓
        self.box_warehouse_label = QLabel("目的仓:")
        box_form_layout.addWidget(self.box_warehouse_label, 2, 0)
        self.box_warehouse_input = QLineEdit()
        self.box_warehouse_input.setPlaceholderText("例如: 仓库A")
        box_form_layout.addWidget(self.box_warehouse_input, 2, 1)
        
        # 目的城市
        box_form_layout.addWidget(QLabel("目的城市:"), 3, 0)
        self.box_city_input = ModernComboBox()
        for code, label in self.REGULAR_CITY_OPTIONS + [self.SHANTOU_CITY_OPTION]:
            self.box_city_input.addItem(label, code)
        box_form_layout.addWidget(self.box_city_input, 3, 1)
        
        # 商家名称
        self.box_vendor_label = QLabel("商家名称:")
        box_form_layout.addWidget(self.box_vendor_label, 4, 0)
        self.box_vendor_input = QLineEdit()
        self.box_vendor_input.setPlaceholderText("根据类型自动填充，可手动修改")
        self.box_vendor_input.setText("ststthmyyx")
        box_form_layout.addWidget(self.box_vendor_input, 4, 1)

        # 汕头 B 仓专用字段，普通城市下隐藏
        self.box_demand_label = QLabel("需求单号:")
        self.box_demand_input = QLineEdit()
        self.box_demand_input.setPlaceholderText("PR+数字，可留空")
        self.box_demand_input.setMaxLength(23)
        box_form_layout.addWidget(self.box_demand_label, 5, 0)
        box_form_layout.addWidget(self.box_demand_input, 5, 1)
        self.box_demand_label.hide()
        self.box_demand_input.hide()
        
        # 批次和生成按钮
        self.box_seq_label = QLabel("批次:")
        box_form_layout.addWidget(self.box_seq_label, 6, 0)
        batch_button_layout = QHBoxLayout()
        batch_button_layout.setContentsMargins(0, 0, 0, 0)
        batch_button_layout.setSpacing(8)
        
        self.box_seq_input = QLineEdit()
        self.box_seq_input.setPlaceholderText("默认1")
        self.box_seq_input.setText("1")
        self.box_seq_input.setMaxLength(3)
        batch_button_layout.addWidget(self.box_seq_input, 1)
        
        export_btn = QPushButton("导出")
        export_btn.setProperty("role", "primary")
        export_btn.setFixedWidth(88)
        export_btn.clicked.connect(self.export_box)
        batch_button_layout.addWidget(export_btn)
        
        box_form_layout.addLayout(batch_button_layout, 6, 1)
        
        layout.addLayout(box_form_layout)
        self.setLayout(layout)
        self.box_type_input.currentTextChanged.connect(self.on_type_changed)
        self.box_city_input.currentTextChanged.connect(self.on_city_changed)
        self._apply_city_mode()
        self.resize(self.width(), self.sizeHint().height())
        self.center_on_screen()
        self.setFixedSize(self.size())

    def _is_shantou_mode(self):
        """仅 3C 类型下的汕头使用汕头 B 仓箱唛模式。"""
        return (
            self.box_type_input.currentText() == "3C"
            and self.box_city_input.currentData() == self.SHANTOU_CITY_OPTION[0]
        )

    def _set_city_options(self, include_shantou):
        """按类型更新目的城市，玩具不显示汕头。"""
        current_city = self.box_city_input.currentText()
        city_options = list(self.REGULAR_CITY_OPTIONS)
        if include_shantou:
            city_options.append(self.SHANTOU_CITY_OPTION)

        self.box_city_input.blockSignals(True)
        self.box_city_input.clear()
        for code, label in city_options:
            self.box_city_input.addItem(label, code)

        labels = [label for _, label in city_options]
        target_index = labels.index(current_city) if current_city in labels else 0
        self.box_city_input.setCurrentIndex(target_index)
        self.box_city_input.blockSignals(False)

    def _resize_to_content(self):
        """切换模式后调整高度，同时保持子窗口不可拖拽缩放。"""
        current_width = self.width()
        self.setMinimumSize(0, 0)
        self.setMaximumSize(16777215, 16777215)
        self.layout().invalidate()
        self.layout().activate()
        target_height = self.sizeHint().height()
        self.resize(current_width, target_height)
        self.setFixedSize(current_width, target_height)
        self.center_on_screen()

    def _apply_city_mode(self):
        """根据是否为汕头切换字段名称、默认值和额外行。"""
        shantou_mode = self._is_shantou_mode()

        self.box_po_label.setText("EPL采购单号:" if shantou_mode else "采购单号:")
        self.box_warehouse_label.setText("入库库房:" if shantou_mode else "目的仓:")
        self.box_vendor_label.setText("供应商:" if shantou_mode else "商家名称:")
        self.box_seq_label.setText("产品规格:" if shantou_mode else "批次:")

        self.box_demand_label.setVisible(shantou_mode)
        self.box_demand_input.setVisible(shantou_mode)

        if shantou_mode:
            self.box_po_input.setPlaceholderText("EPL+数字，可留空")
            self.box_po_input.setMaxLength(23)
            self.box_warehouse_input.setPlaceholderText("请输入入库库房")
            self.box_vendor_input.setPlaceholderText("请输入供应商")
            self.box_vendor_input.setText(self.SHANTOU_SUPPLIER)
            self.box_seq_input.setPlaceholderText("请输入产品规格")
            self.box_seq_input.setText("混箱")
            self.box_seq_input.setMaxLength(30)
            self.box_seq_input.setMaximumWidth(16777215)
        else:
            self.box_po_input.setPlaceholderText("7到20位数字")
            self.box_po_input.setMaxLength(20)
            self.box_warehouse_input.setPlaceholderText("例如: 仓库A")
            self.box_vendor_input.setPlaceholderText("根据类型自动填充，可手动修改")
            if self.box_type_input.currentText() == "玩具":
                self.box_vendor_input.setText("stsnb")
            else:
                self.box_vendor_input.setText("ststthmyyx")
            self.box_seq_input.setPlaceholderText("默认1")
            self.box_seq_input.setText("1")
            self.box_seq_input.setMaxLength(3)
            self.box_seq_input.setMaximumWidth(16777215)

        if self.layout():
            self._resize_to_content()
    
    def on_type_changed(self, type_name):
        """类型改变时的处理"""
        self._set_city_options(include_shantou=type_name == "3C")
        self._apply_city_mode()

    def on_city_changed(self, _city_name):
        """城市改变时切换普通箱唛或汕头 B 仓箱唛表单。"""
        self._apply_city_mode()
    
    def export_box(self):
        """导出箱唛到桌面"""
        try:
            import pathlib
            import shutil
            
            box_type = self.box_type_input.currentText()
            if not box_type:
                QMessageBox.warning(self, "警告", "请先选择类型")
                return
            
            # 生成箱唛并获取生成的文件路径
            generated_file = self.generate_box_and_get_path()
            if not generated_file:
                return
            
            # 目标文件夹（桌面）
            desktop_path = pathlib.Path(os.path.expanduser("~/Desktop"))
            export_folder = desktop_path / f"{box_type}箱唛"
            export_folder.mkdir(parents=True, exist_ok=True)
            
            # 检查目标文件是否已存在
            dest_file = export_folder / generated_file.name
            if dest_file.exists():
                QMessageBox.warning(
                    self, 
                    "文件已存在", 
                    f"文件 {generated_file.name} 已存在于桌面，禁止覆盖"
                )
                return
            
            # 复制文件到桌面
            shutil.copy2(str(generated_file), str(dest_file))
            
            QMessageBox.information(self, "成功", f"已导出箱唛到桌面: {export_folder}")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"导出失败: {str(e)}")
    
    def generate_box_and_get_path(self):
        """生成箱唛并返回生成的文件路径"""
        import pathlib

        if self._is_shantou_mode():
            return self._generate_shantou_box_and_get_path()
        
        po_num = self.box_po_input.text().strip()
        warehouse = self.box_warehouse_input.text().strip()
        city_code = self.box_city_input.currentData()
        vendor_name = self.box_vendor_input.text().strip()
        box_seq = self.box_seq_input.text().strip()
        box_type = self.box_type_input.currentText()
        
        # 验证输入
        if not all([po_num, warehouse, vendor_name]):
            QMessageBox.warning(self, "警告", "请填写所有必填项")
            return None
        
        # 验证采购单号
        if not CartonMarkGenerator.is_valid_po_num(po_num):
            QMessageBox.warning(self, "警告", "采购单号必须是7到20位数字")
            return None
        
        # 验证批次
        if not box_seq or not box_seq.isdigit():
            QMessageBox.warning(self, "警告", "批次必须是数字")
            return None
        
        try:
            import shutil
            
            # 根据类型确定子文件夹
            if box_type == "3C":
                box_type_folder = "3C箱唛"
            else:  # 玩具
                box_type_folder = "玩具箱唛"
            
            # 生成到templates/箱唛模板/{类型}文件夹
            gui_dir = _app_base_dir()
            carton_mark_dir = gui_dir / "templates" / "箱唛模板" / box_type_folder
            carton_mark_dir.mkdir(parents=True, exist_ok=True)
            
            city_label = self.box_city_input.currentText()
            
            # 根据批次生成目标文件名
            if box_seq == "1":
                target_filename = f"{city_code}.{city_label}箱唛.pld"
            else:
                target_filename = f"{city_code}.{city_label}箱唛-{box_seq}.pld"
            target_path = carton_mark_dir / target_filename
            
            # 在生成前检查目标文件是否已存在
            if target_path.exists():
                QMessageBox.warning(self, "文件已存在", f"文件 {target_filename} 已存在，禁止覆盖。\n请使用不同的批次号。")
                return None
            
            # 创建生成器并生成箱唛
            generator = CartonMarkGenerator()
            
            if generator.generate(po_num, warehouse, city_code, vendor_name, str(carton_mark_dir)):
                # 生成器生成的文件名
                original_filename = f"{city_code}.{city_label}箱唛.pld"
                original_path = carton_mark_dir / original_filename
                
                # 如果需要重命名（批次不是1），则重命名文件
                if original_path != target_path and original_path.exists():
                    shutil.move(str(original_path), str(target_path))
                
                return target_path
            else:
                QMessageBox.critical(self, "失败", "生成箱唛失败，请检查输入数据")
                return None
        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            print(f"[DEBUG] 异常: {error_trace}")
            QMessageBox.critical(self, "错误", f"生成箱唛出错: {str(e)}")
            return None

    def _generate_shantou_box_and_get_path(self):
        """使用现有汕头 B 仓模板生成手动新增的汕头箱唛。"""
        supplier = self.box_vendor_input.text().strip()
        inbound_warehouse = self.box_warehouse_input.text().strip()
        epl_purchase_no = self.box_po_input.text().strip()
        demand_no = self.box_demand_input.text().strip()
        product_spec = self.box_seq_input.text().strip()

        if not all([supplier, inbound_warehouse, product_spec]):
            QMessageBox.warning(self, "警告", "请填写供应商、入库库房和产品规格")
            return None

        try:
            carton_mark_dir = (
                _app_base_dir() / "templates" / "箱唛模板" / "3C箱唛"
            )
            carton_mark_dir.mkdir(parents=True, exist_ok=True)

            target_filename = "1.汕头B仓箱唛.pld"
            target_path = carton_mark_dir / target_filename
            if target_path.exists():
                QMessageBox.warning(
                    self,
                    "文件已存在",
                    f"文件 {target_filename} 已存在，禁止覆盖。",
                )
                return None

            generator = ShantouBCartonMarkGenerator()
            if generator.generate(
                seq_num=1,
                city="汕头",
                supplier=supplier,
                inbound_warehouse=inbound_warehouse,
                demand_no=demand_no,
                epl_purchase_no=epl_purchase_no,
                product_spec=product_spec,
                output_dir=str(carton_mark_dir),
            ):
                return target_path

            QMessageBox.critical(self, "失败", "生成汕头 B 仓箱唛失败，请检查输入数据")
            return None
        except ShantouBValidationError as e:
            QMessageBox.critical(self, "格式校验失败", str(e))
            return None
        except Exception as e:
            QMessageBox.critical(self, "错误", f"生成汕头 B 仓箱唛出错: {str(e)}")
            return None
    
    def generate_box(self):
        """生成箱唛（添加模板按钮）"""
        generated_file = self.generate_box_and_get_path()
        if generated_file:
            QMessageBox.information(self, "成功", f"箱唛已生成: {generated_file.name}")
    
    @staticmethod
    def validate_date(date_str: str) -> tuple:
        """
        验证日期格式 MMDD
        
        Args:
            date_str: 日期字符串 (MMDD 格式)
            
        Returns:
            (是否有效, 错误信息)
        """
        if not date_str or len(date_str) != 4 or not date_str.isdigit():
            return False, "日期必须是 MMDD 格式（4位数字）"
        
        month = int(date_str[:2])
        day = int(date_str[2:])
        
        # 验证月份
        if month < 1 or month > 12:
            return False, f"月份必须在 01-12 之间，当前: {month:02d}"
        
        # 每月的天数
        days_in_month = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
        max_day = days_in_month[month - 1]
        
        # 验证天数
        if day < 1 or day > max_day:
            return False, f"天数必须在 01-{max_day:02d} 之间，当前: {day:02d}"
        
        return True, ""


class SheetMappingDialog(QDialog):
    """生成选项与工作表映射设置对话框。"""

    VISIBLE_MAPPING_ROWS = 5
    MAPPING_ROW_HEIGHT = 38
    
    def __init__(self, parent=None, mapping=None):
        super().__init__(parent)
        self.parent_gui = parent
        import copy
        self.mapping = copy.deepcopy(mapping) if mapping else {}
        
        # 如果mapping为空，使用默认值
        if not self.mapping and parent:
            self.mapping = parent.init_sheet_mapping()

        self.recognize_config = self.parent_gui.config_manager.get(
            'recognize_config',
            {'sheet_name': '勿改动！机型', 'row': 2, 'column': 10}
        )
        self.box_recognize_config = self.parent_gui.config_manager.get(
            'box_recognize_config',
            {'sheet_name': '箱唛'}
        )
        
        # 全局锁定状态，每次打开都是锁定状态
        self.is_locked = True
        
        self.setWindowTitle("应用设置")
        self.resize(400, 650)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.center_on_screen()
        self.init_ui()
        self.update_lock_state()
    
    def center_on_screen(self):
        """将窗口居中显示在父窗口上"""
        if self.parent_gui:
            parent_geometry = self.parent_gui.geometry()
            x = parent_geometry.x() + (parent_geometry.width() - self.width()) // 2
            y = parent_geometry.y() + (parent_geometry.height() - self.height()) // 2
            self.move(x, y)
        else:
            screen = self.screen()
            screen_geometry = screen.geometry()
            x = (screen_geometry.width() - self.width()) // 2
            y = (screen_geometry.height() - self.height()) // 2
            self.move(x, y)
    
    def init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(16, 8, 16, 16)
        layout.setSpacing(8)

        self.options_tabs = QTabWidget()
        self.options_tabs.setObjectName("generationOptionsTabs")
        self.options_tabs.setDocumentMode(True)
        options_tab_bar = SlidingUnderlineTabBar()
        options_tab_bar.setObjectName("generationOptionsTabBar")
        self.options_tabs.setTabBar(options_tab_bar)

        generation_page = QWidget()
        generation_page_layout = QVBoxLayout(generation_page)
        generation_page_layout.setContentsMargins(0, 8, 0, 0)
        generation_page_layout.setSpacing(8)

        mapping_page = QWidget()
        mapping_page_layout = QVBoxLayout(mapping_page)
        mapping_page_layout.setContentsMargins(0, 8, 0, 0)
        mapping_page_layout.setSpacing(8)

        version_page = QWidget()
        version_page_layout = QVBoxLayout(version_page)
        version_page_layout.setContentsMargins(0, 8, 0, 0)
        version_page_layout.setSpacing(8)

        version_layout = QGridLayout()
        version_layout.setHorizontalSpacing(8)
        version_layout.setVerticalSpacing(8)
        version_layout.addWidget(QLabel("当前版本:"), 0, 0)
        version_layout.addWidget(QLabel(self.parent_gui.app_version), 0, 1)
        version_layout.addWidget(QLabel("软件更新:"), 1, 0)
        check_update_btn = QPushButton("检测更新")
        check_update_btn.clicked.connect(self.check_for_updates)
        version_layout.addWidget(check_update_btn, 1, 1)
        maker_label = QLabel("Made by qiuhangchen")
        maker_label.setObjectName("mutedText")
        maker_label.setAlignment(Qt.AlignHCenter | Qt.AlignVCenter)
        version_layout.addWidget(maker_label, 2, 0, 1, 2)
        version_layout.setColumnStretch(1, 1)
        version_page_layout.addLayout(version_layout)
        version_page_layout.addStretch(1)

        generation_layout = QGridLayout()
        generation_layout.setHorizontalSpacing(8)
        generation_layout.setVerticalSpacing(8)

        generation_layout.addWidget(QLabel("类型:"), 0, 0)
        self.generation_type_combo = ModernComboBox()
        self.generation_type_combo.addItems(["3C", "玩具"])
        self.generation_type_combo.setCurrentText(
            self.parent_gui.preview_type_combo.currentText()
        )
        generation_layout.addWidget(self.generation_type_combo, 0, 1)

        generation_layout.addWidget(QLabel("年份:"), 1, 0)
        self.generation_year_input = QLineEdit(
            self.parent_gui.export_year_input.text()
        )
        self.generation_year_input.setPlaceholderText("YYYY")
        generation_layout.addWidget(self.generation_year_input, 1, 1)

        generation_layout.addWidget(QLabel("日期:"), 2, 0)
        generation_date_layout = QHBoxLayout()
        generation_date_layout.setContentsMargins(0, 0, 0, 0)
        generation_date_layout.setSpacing(8)
        self.generation_date_input = QLineEdit(
            self.parent_gui.export_date_input.text()
        )
        self.generation_date_input.setPlaceholderText("MMDD")
        generation_date_layout.addWidget(self.generation_date_input, 1)
        self.sync_current_date_checkbox = QCheckBox("同步当天日期")
        self.sync_current_date_checkbox.setChecked(
            self.parent_gui.sync_current_date
        )
        self.sync_current_date_checkbox.toggled.connect(
            self._on_sync_current_date_changed
        )
        generation_date_layout.addWidget(self.sync_current_date_checkbox)
        generation_layout.addLayout(generation_date_layout, 2, 1)
        self._on_sync_current_date_changed(
            self.sync_current_date_checkbox.isChecked()
        )

        generation_output_layout = QHBoxLayout()
        generation_output_layout.setSpacing(18)
        generation_output_layout.setAlignment(Qt.AlignVCenter)
        self.generation_label_checkbox = QCheckBox("标签")
        self.generation_box_checkbox = QCheckBox("箱唛")
        self.generation_order_checkbox = QCheckBox("预定表")
        self.generation_label_checkbox.setChecked(
            self.parent_gui.output_label_checkbox.isChecked()
        )
        self.generation_box_checkbox.setChecked(
            self.parent_gui.output_box_checkbox.isChecked()
        )
        self.generation_order_checkbox.setChecked(
            self.parent_gui.output_order_checkbox.isChecked()
        )
        self.generation_order_checkbox.stateChanged.connect(
            self._on_generation_order_changed
        )
        generation_output_layout.addWidget(self.generation_label_checkbox)
        generation_output_layout.addWidget(self.generation_box_checkbox)
        generation_output_layout.addWidget(self.generation_order_checkbox)
        generation_output_layout.addStretch()

        generation_layout.addWidget(QLabel("标签识别工作表:"), 4, 0)
        self.recognize_sheet_combo = ModernComboBox()
        sheet_names = (
            self.parent_gui.current_excel_workbook.sheetnames
            if self.parent_gui.current_excel_workbook else []
        )
        self.recognize_sheet_combo.addItems(sheet_names)
        if self.recognize_config.get('sheet_name') in sheet_names:
            self.recognize_sheet_combo.setCurrentText(
                self.recognize_config.get('sheet_name')
            )
        generation_layout.addWidget(self.recognize_sheet_combo, 4, 1)

        generation_layout.addWidget(QLabel("标签识别单元格:"), 5, 0)
        self.recognize_cell_input = QLineEdit()
        column_number = int(self.recognize_config.get('column', 10))
        column_letters = ""
        while column_number:
            column_number, remainder = divmod(column_number - 1, 26)
            column_letters = chr(65 + remainder) + column_letters
        self.recognize_cell_input.setText(
            f"{column_letters or 'J'}{self.recognize_config.get('row', 2)}"
        )
        self.recognize_cell_input.setPlaceholderText("如 J2")
        generation_layout.addWidget(self.recognize_cell_input, 5, 1)

        generation_layout.addWidget(QLabel("箱唛识别工作表:"), 6, 0)
        self.box_recognize_sheet_combo = ModernComboBox()
        self.box_recognize_sheet_combo.addItems(sheet_names)
        box_sheet_name = self.box_recognize_config.get('sheet_name', '箱唛')
        for sheet_name in sheet_names:
            if sheet_name.strip() == '箱唛':
                box_sheet_name = sheet_name
                break
        if box_sheet_name in sheet_names:
            self.box_recognize_sheet_combo.setCurrentText(box_sheet_name)
        generation_layout.addWidget(self.box_recognize_sheet_combo, 6, 1)

        generation_content_label = QLabel("生成内容:")
        generation_content_label.setAlignment(Qt.AlignVCenter)
        generation_layout.addWidget(generation_content_label, 7, 0)
        generation_layout.addLayout(generation_output_layout, 7, 1)
        generation_layout.setRowMinimumHeight(
            7, self.generation_type_combo.sizeHint().height()
        )

        generation_layout.addWidget(QLabel("导出路径:"), 8, 0)
        export_path_layout = QHBoxLayout()
        export_path_layout.setContentsMargins(0, 0, 0, 0)
        export_path_layout.setSpacing(8)
        self.export_path_input = QLineEdit(self.parent_gui.export_path)
        self.export_path_input.setReadOnly(True)
        export_path_layout.addWidget(self.export_path_input, 1)
        browse_export_path_btn = QPushButton("浏览")
        browse_export_path_btn.clicked.connect(self.browse_export_path)
        export_path_layout.addWidget(browse_export_path_btn)
        generation_layout.addLayout(export_path_layout, 8, 1)

        # “生成选项”页没有确定按钮，所有项目修改后立即生效并保存。
        self.generation_type_combo.currentTextChanged.connect(
            self._save_generation_options
        )
        self.generation_year_input.editingFinished.connect(
            self._save_generation_options
        )
        self.generation_date_input.editingFinished.connect(
            self._save_generation_options
        )
        self.generation_label_checkbox.toggled.connect(
            self._save_generation_options
        )
        self.generation_box_checkbox.toggled.connect(
            self._save_generation_options
        )
        self.generation_order_checkbox.toggled.connect(
            self._save_generation_options
        )
        self.recognize_sheet_combo.currentTextChanged.connect(
            self._save_generation_options
        )
        self.recognize_cell_input.editingFinished.connect(
            self._save_generation_options
        )
        self.box_recognize_sheet_combo.currentTextChanged.connect(
            self._save_generation_options
        )

        version_row_height = self.generation_type_combo.sizeHint().height()
        for row in range(3):
            version_layout.setRowMinimumHeight(row, version_row_height)

        generation_layout.setColumnStretch(1, 1)
        generation_page_layout.addLayout(generation_layout)
        generation_page_layout.addStretch(1)
        
        # 类型选择和锁定按钮
        type_layout = QHBoxLayout()
        type_layout.addWidget(QLabel("工作表类型:"))
        self.type_combo = ModernComboBox()
        self.type_combo.addItems(["3C", "玩具"])
        self.type_combo.currentTextChanged.connect(self.on_type_changed)
        type_layout.addWidget(self.type_combo)
        type_layout.addStretch()
        
        # 锁定/解锁按钮
        self.lock_btn = QPushButton("解锁")
        self.lock_btn.setMaximumWidth(60)
        self.lock_btn.clicked.connect(self.toggle_lock)
        type_layout.addWidget(self.lock_btn)
        
        mapping_page_layout.addLayout(type_layout, 0)
        
        # 品牌和工作表映射表
        self.mapping_table = QTableWidget()
        self.mapping_table.setObjectName("mappingTable")
        self.mapping_table.setColumnCount(2)
        self.mapping_table.setHorizontalHeaderLabels(["品牌/商品编号", "工作表/模板文件名"])
        self.mapping_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self.mapping_table.setColumnWidth(0, 120)
        self.mapping_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        # 隐藏行号（序号列）
        self.mapping_table.verticalHeader().setVisible(False)
        # 禁止编辑
        self.mapping_table.setEditTriggers(QTableWidget.NoEditTriggers)
        # 允许选择单元格
        self.mapping_table.setSelectionBehavior(QTableWidget.SelectItems)
        self.mapping_table.itemClicked.connect(self.on_table_item_clicked)
        self.mapping_table.itemDoubleClicked.connect(self.on_table_item_double_clicked)
        mapping_page_layout.addWidget(self.mapping_table, 1)
        
        # 按钮行
        button_layout = QHBoxLayout()
        
        self.add_btn = QPushButton("新增")
        self.add_btn.clicked.connect(self.add_mapping)
        button_layout.addWidget(self.add_btn)
        
        self.delete_btn = QPushButton("删除")
        self.delete_btn.clicked.connect(self.delete_mapping)
        button_layout.addWidget(self.delete_btn)
        
        button_layout.addStretch()
        
        self.reset_btn = QPushButton("恢复默认")
        self.reset_btn.clicked.connect(self.reset_defaults)
        button_layout.addWidget(self.reset_btn)
        
        self.ok_btn = QPushButton("确定")
        self.ok_btn.clicked.connect(self.save_and_close)
        button_layout.addWidget(self.ok_btn)
        
        mapping_page_layout.addLayout(button_layout, 0)

        self.options_tabs.addTab(generation_page, "生成选项")
        self.options_tabs.addTab(mapping_page, "工作表设置")
        self.options_tabs.addTab(version_page, "版本信息")
        layout.addWidget(self.options_tabs)
        
        self.setLayout(layout)
        
        # 初始化显示
        self.on_type_changed("3C")
        self._fit_table_to_visible_rows()
        self.layout().activate()
        self.resize(self.width(), self.sizeHint().height())
        self.center_on_screen()
        self.setFixedSize(self.size())

    def _fit_table_to_visible_rows(self):
        """让表格区域刚好容纳表头和八行映射。"""
        self.mapping_table.ensurePolished()
        header_height = self.mapping_table.horizontalHeader().sizeHint().height()
        frame_height = self.mapping_table.frameWidth() * 2
        visible_rows_height = self.VISIBLE_MAPPING_ROWS * self.MAPPING_ROW_HEIGHT
        self.mapping_table.setFixedHeight(
            header_height + visible_rows_height + frame_height
        )

    def _on_generation_order_changed(self):
        """预定表与标签、箱唛保持互斥。"""
        if self.generation_order_checkbox.isChecked():
            self.generation_label_checkbox.setChecked(False)
            self.generation_box_checkbox.setChecked(False)

    def _on_sync_current_date_changed(self, checked):
        """同步北京时间当天日期，并控制日期输入框是否可编辑。"""
        if checked:
            self.generation_date_input.setText(beijing_date_mmdd())
        self.generation_date_input.setEnabled(not checked)
        self.parent_gui.sync_current_date = bool(checked)
        self.parent_gui.export_date_input.setText(
            beijing_date_mmdd()
            if checked else self.generation_date_input.text().strip()
        )
        self.parent_gui.config_manager.set(
            'sync_current_date', self.parent_gui.sync_current_date
        )
        self.parent_gui.config_manager.save_config()

    def _save_generation_options(self, *_args):
        """立即应用并保存“生成选项”页当前值。"""
        self.parent_gui.preview_type_combo.setCurrentText(
            self.generation_type_combo.currentText()
        )
        self.parent_gui.export_year_input.setText(
            self.generation_year_input.text().strip()
        )
        generation_date = (
            beijing_date_mmdd()
            if self.sync_current_date_checkbox.isChecked()
            else self.generation_date_input.text().strip()
        )
        self.parent_gui.export_date_input.setText(generation_date)
        self.parent_gui.output_label_checkbox.setChecked(
            self.generation_label_checkbox.isChecked()
        )
        self.parent_gui.output_box_checkbox.setChecked(
            self.generation_box_checkbox.isChecked()
        )
        self.parent_gui.output_order_checkbox.setChecked(
            self.generation_order_checkbox.isChecked()
        )

        cell_text = self.recognize_cell_input.text().strip().upper()
        match = re.fullmatch(r'([A-Z]+)(\d+)', cell_text)
        if match:
            column_number = 0
            for char in match.group(1):
                column_number = column_number * 26 + ord(char) - ord('A') + 1
            self.parent_gui.config_manager.set('recognize_config', {
                'sheet_name': (
                    self.recognize_sheet_combo.currentText()
                    or self.recognize_config.get('sheet_name', '勿改动！机型')
                ),
                'row': int(match.group(2)),
                'column': column_number,
            })

        self.parent_gui.config_manager.set('box_recognize_config', {
            'sheet_name': (
                self.box_recognize_sheet_combo.currentText()
                or self.box_recognize_config.get('sheet_name', '箱唛')
            )
        })
        new_export_path = self.export_path_input.text().strip()
        if new_export_path:
            self.parent_gui.export_path = new_export_path
            self.parent_gui.config_manager.set('export_path', new_export_path)
        self.parent_gui.config_manager.save_config()

    def on_type_changed(self, type_name):
        """类型改变时更新表格"""
        try:
            self.mapping_table.setRowCount(0)
            
            # 根据类型禁用或启用"恢复默认"按钮
            if type_name == "螺旋桨":
                self.reset_btn.setEnabled(False)
            else:
                self.reset_btn.setEnabled(True)
            
            if not self.mapping or type_name not in self.mapping:
                return
            
            row = 0
            for key, value in self.mapping[type_name].items():
                # 对于螺旋桨，key 是商品编号，value 是模板文件名
                # 对于 3C 和玩具，key 是品牌，value 是工作表列表
                
                if type_name == "螺旋桨":
                    # 螺旋桨映射：商品编号 -> 模板文件名
                    self.mapping_table.insertRow(row)
                    
                    # 商品编号列
                    key_item = QTableWidgetItem(key)
                    key_item.setFlags(key_item.flags() & ~Qt.ItemIsEditable)
                    self.mapping_table.setItem(row, 0, key_item)
                    
                    # 模板文件名列
                    value_item = QTableWidgetItem(value)
                    value_item.setFlags(value_item.flags() & ~Qt.ItemIsEditable)
                    
                    self.mapping_table.setItem(row, 1, value_item)
                    
                    self.mapping_table.setRowHeight(row, self.MAPPING_ROW_HEIGHT)
                    
                    row += 1
                else:
                    # 3C 和玩具映射：品牌 -> 工作表列表
                    sheets = value
                    if isinstance(sheets, list):
                        for sheet in sheets:
                            self.mapping_table.insertRow(row)
                            
                            # 品牌列（每行都显示品牌名）
                            brand_item = QTableWidgetItem(key)
                            brand_item.setFlags(brand_item.flags() & ~Qt.ItemIsEditable)
                            self.mapping_table.setItem(row, 0, brand_item)
                            
                            # 工作表列
                            sheet_item = QTableWidgetItem(sheet)
                            sheet_item.setFlags(sheet_item.flags() & ~Qt.ItemIsEditable)
                            self.mapping_table.setItem(row, 1, sheet_item)
                            
                            self.mapping_table.setRowHeight(row, self.MAPPING_ROW_HEIGHT)
                            
                            row += 1
                    else:
                        # 如果不是列表，当作单个工作表处理
                        self.mapping_table.insertRow(row)
                        brand_item = QTableWidgetItem(key)
                        brand_item.setFlags(brand_item.flags() & ~Qt.ItemIsEditable)
                        self.mapping_table.setItem(row, 0, brand_item)
                        sheet_item = QTableWidgetItem(sheets)
                        sheet_item.setFlags(sheet_item.flags() & ~Qt.ItemIsEditable)
                        self.mapping_table.setItem(row, 1, sheet_item)
                        
                        self.mapping_table.setRowHeight(row, self.MAPPING_ROW_HEIGHT)
                        
                        row += 1
        except Exception as e:
            print(f"[DEBUG] on_type_changed error: {str(e)}")
    
    def add_mapping(self):
        """新增映射"""
        type_name = self.type_combo.currentText()
        
        if type_name == "螺旋桨":
            # 螺旋桨映射：商品编号 -> 模板文件名
            sku, ok = self.show_input_dialog("新增商品编号", "请输入商品编号:")
            if not ok or not sku.strip():
                return
            
            sku = sku.strip()
            
            template_file, ok = self.show_input_dialog("新增模板文件名", "请输入模板文件名:")
            if not ok or not template_file.strip():
                return
            
            template_file = template_file.strip()
            
            if type_name not in self.mapping:
                self.mapping[type_name] = {}
            
            self.mapping[type_name][sku] = template_file
        else:
            # 3C 和玩具映射：品牌 -> 工作表列表
            brand, ok = self.show_input_dialog("新增品牌", "请输入品牌名称:")
            if not ok or not brand.strip():
                return
            
            brand = brand.strip()
            
            sheets_text, ok = self.show_input_dialog("新增工作表", "请输入工作表名称(多个用逗号分隔):")
            if not ok or not sheets_text.strip():
                return
            
            sheets = [s.strip() for s in sheets_text.split(",")]
            
            if type_name not in self.mapping:
                self.mapping[type_name] = {}
            
            self.mapping[type_name][brand] = sheets
        
        self.on_type_changed(type_name)
    
    def show_input_dialog(self, title, label_text, default_text=""):
        """显示自定义输入对话框，只有保存按钮"""
        dialog = QDialog(self)
        dialog.setWindowTitle(title)
        dialog.setWindowFlags(dialog.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint)
        dialog.setModal(True)
        dialog.setMinimumWidth(350)
        
        layout = QVBoxLayout()
        
        # 标签
        label = QLabel(label_text)
        layout.addWidget(label)
        
        # 输入框和保存按钮在同一行
        input_layout = QHBoxLayout()
        text_input = QLineEdit()
        text_input.setText(default_text)
        input_layout.addWidget(text_input)
        
        save_button = QPushButton("保存")
        save_button.setMaximumWidth(60)
        save_button.clicked.connect(dialog.accept)
        input_layout.addWidget(save_button)
        
        layout.addLayout(input_layout)
        dialog.setLayout(layout)
        
        ok = dialog.exec() == QDialog.DialogCode.Accepted
        return text_input.text(), ok
    
    def delete_mapping(self):
        """删除映射"""
        # 如果被锁定，不允许删除
        if self.is_locked:
            return
        
        type_name = self.type_combo.currentText()
        current_row = self.mapping_table.currentRow()
        
        if current_row < 0:
            QMessageBox.warning(self, "警告", "请先选择要删除的行")
            return
        
        # 获取当前行的第一列和第二列
        col0_item = self.mapping_table.item(current_row, 0)
        col1_item = self.mapping_table.item(current_row, 1)
        
        if not col0_item or not col1_item:
            return
        
        col0_text = col0_item.text()
        col1_text = col1_item.text()
        
        if not col0_text or type_name not in self.mapping or col0_text not in self.mapping[type_name]:
            return
        
        # 弹窗确认删除
        reply = QMessageBox.question(self, "确认删除", f"确定要删除 {col0_text} 的映射吗?")
        if reply != QMessageBox.Yes:
            return
        
        if type_name == "螺旋桨":
            # 螺旋桨映射：直接删除商品编号
            del self.mapping[type_name][col0_text]
        else:
            # 3C 和玩具映射：从品牌的工作表列表中删除该工作表
            sheets = self.mapping[type_name][col0_text]
            if isinstance(sheets, list) and col1_text in sheets:
                sheets.remove(col1_text)
                
                # 如果该品牌没有工作表了，删除整个品牌
                if not sheets:
                    del self.mapping[type_name][col0_text]
        
        # 保存映射
        self.parent_gui.sheet_mapping = self.mapping
        self.parent_gui.save_sheet_mapping()
        
        self.on_type_changed(type_name)
    
    def reset_defaults(self):
        """恢复默认设置"""
        reply = QMessageBox.question(self, "确认", "确定要恢复默认设置吗?")
        if reply == QMessageBox.Yes:
            self.mapping = self.parent_gui.init_sheet_mapping()
            self.on_type_changed(self.type_combo.currentText())
    
    def on_table_item_clicked(self, item):
        """表格项点击时的处理"""
        # 这个方法现在不需要做任何事，因为下拉框已经在表格中
        pass
    
    def on_table_item_double_clicked(self, item):
        """表格项双击时的处理 - 编辑映射"""
        # 如果被锁定，不允许编辑
        if self.is_locked:
            return
        
        row = item.row()
        col = item.column()
        type_name = self.type_combo.currentText()
        
        # 获取当前行的品牌/商品编号和工作表/模板文件名
        col0_item = self.mapping_table.item(row, 0)
        col1_item = self.mapping_table.item(row, 1)
        
        if not col0_item or not col1_item:
            return
        
        old_key = col0_item.text()
        old_value = col1_item.text()
        
        if type_name == "螺旋桨":
            # 螺旋桨映射：编辑商品编号或模板文件名
            if col == 0:
                # 编辑商品编号
                new_key, ok = self.show_input_dialog("编辑商品编号", "请输入新的商品编号:", old_key)
                if ok and new_key.strip() and new_key != old_key:
                    new_key = new_key.strip()
                    if new_key in self.mapping[type_name]:
                        QMessageBox.warning(self, "警告", "该商品编号已存在")
                        return
                    # 更新映射
                    self.mapping[type_name][new_key] = self.mapping[type_name].pop(old_key)
                    self.on_type_changed(type_name)
            elif col == 1:
                # 编辑模板文件名
                new_value, ok = self.show_input_dialog("编辑模板文件名", "请输入新的模板文件名:", old_value)
                if ok and new_value.strip() and new_value != old_value:
                    new_value = new_value.strip()
                    self.mapping[type_name][old_key] = new_value
                    self.on_type_changed(type_name)
        else:
            # 3C 和玩具映射：编辑品牌或工作表
            if col == 0:
                # 编辑品牌
                new_key, ok = self.show_input_dialog("编辑品牌", "请输入新的品牌名称:", old_key)
                if ok and new_key.strip() and new_key != old_key:
                    new_key = new_key.strip()
                    if new_key in self.mapping[type_name]:
                        QMessageBox.warning(self, "警告", "该品牌已存在")
                        return
                    # 更新映射
                    self.mapping[type_name][new_key] = self.mapping[type_name].pop(old_key)
                    self.on_type_changed(type_name)
            elif col == 1:
                # 编辑工作表
                new_value, ok = self.show_input_dialog("编辑工作表", "请输入新的工作表名称:", old_value)
                if ok and new_value.strip() and new_value != old_value:
                    new_value = new_value.strip()
                    # 从旧工作表列表中删除，添加新工作表
                    sheets = self.mapping[type_name][old_key]
                    if isinstance(sheets, list):
                        if old_value in sheets:
                            sheets.remove(old_value)
                        if new_value not in sheets:
                            sheets.append(new_value)
                    self.on_type_changed(type_name)
    
    def toggle_lock(self):
        """切换全局锁定状态"""
        self.is_locked = not self.is_locked
        self.update_lock_state()
    
    def update_lock_state(self):
        """更新锁定状态下的UI"""
        # 更新按钮文本和状态
        if self.is_locked:
            self.lock_btn.setText("解锁")
        else:
            self.lock_btn.setText("锁定")
        
        # 禁用/启用所有控件
        self.type_combo.setEnabled(not self.is_locked)
        self.mapping_table.setEnabled(not self.is_locked)
        self.add_btn.setEnabled(not self.is_locked)
        self.delete_btn.setEnabled(not self.is_locked)
        self.reset_btn.setEnabled(not self.is_locked)
        self.ok_btn.setEnabled(not self.is_locked)
        
        # 设置表格单元格的背景色
        if self.is_locked:
            # 锁定时，所有单元格变灰色
            for row in range(self.mapping_table.rowCount()):
                for col in range(self.mapping_table.columnCount()):
                    item = self.mapping_table.item(row, col)
                    if item:
                        item.setBackground(QColor(200, 200, 200))
                    # 下拉框也要变灰色
                    widget = self.mapping_table.cellWidget(row, col)
                    if widget:
                        widget.setEnabled(False)
        else:
            # 解锁时，恢复正常颜色
            for row in range(self.mapping_table.rowCount()):
                for col in range(self.mapping_table.columnCount()):
                    item = self.mapping_table.item(row, col)
                    if item:
                        item.setBackground(QColor(255, 255, 255))
                    # 下拉框恢复可用
                    widget = self.mapping_table.cellWidget(row, col)
                    if widget:
                        widget.setEnabled(True)
    
    def browse_export_path(self):
        """选择统一的文件导出目录。"""
        folder_path = QFileDialog.getExistingDirectory(
            self, "选择导出路径", self.export_path_input.text()
        )
        if folder_path:
            self.export_path_input.setText(folder_path.replace('/', '\\'))
            self._save_generation_options()

    def check_for_updates(self):
        """复用原有的更新检查逻辑。"""
        checker = AppSettingsDialog(
            self,
            self.parent_gui.app_version,
            self.export_path_input.text(),
            self.parent_gui.config_manager
        )
        checker.check_for_updates()

    def save_and_close(self):
        """保存并关闭"""
        import re
        cell_text = self.recognize_cell_input.text().strip().upper()
        match = re.fullmatch(r'([A-Z]+)(\d+)', cell_text)
        if not match:
            QMessageBox.warning(self, "错误", "单元格格式不正确，请使用如 J2 的格式")
            self.options_tabs.setCurrentIndex(0)
            self.recognize_cell_input.setFocus()
            return

        column_number = 0
        for char in match.group(1):
            column_number = column_number * 26 + ord(char) - ord('A') + 1
        recognize_sheet_name = (
            self.recognize_sheet_combo.currentText()
            or self.recognize_config.get('sheet_name', '勿改动！机型')
        )
        box_sheet_name = (
            self.box_recognize_sheet_combo.currentText()
            or self.box_recognize_config.get('sheet_name', '箱唛')
        )
        self.parent_gui.config_manager.set('recognize_config', {
            'sheet_name': recognize_sheet_name,
            'row': int(match.group(2)),
            'column': column_number
        })
        self.parent_gui.config_manager.set('box_recognize_config', {
            'sheet_name': box_sheet_name
        })

        self.parent_gui.preview_type_combo.setCurrentText(
            self.generation_type_combo.currentText()
        )
        self.parent_gui.export_year_input.setText(
            self.generation_year_input.text().strip()
        )
        self.parent_gui.sync_current_date = (
            self.sync_current_date_checkbox.isChecked()
        )
        generation_date = (
            beijing_date_mmdd()
            if self.parent_gui.sync_current_date
            else self.generation_date_input.text().strip()
        )
        self.parent_gui.export_date_input.setText(generation_date)
        self.parent_gui.config_manager.set(
            'sync_current_date', self.parent_gui.sync_current_date
        )
        self.parent_gui.output_label_checkbox.setChecked(
            self.generation_label_checkbox.isChecked()
        )
        self.parent_gui.output_box_checkbox.setChecked(
            self.generation_box_checkbox.isChecked()
        )
        self.parent_gui.output_order_checkbox.setChecked(
            self.generation_order_checkbox.isChecked()
        )
        new_export_path = self.export_path_input.text().strip()
        if new_export_path and new_export_path != self.parent_gui.export_path:
            self.parent_gui.export_path = new_export_path
            self.parent_gui.config_manager.set('export_path', new_export_path)
        self.parent_gui.config_manager.save_config()
        self.accept()
    
    def get_mapping(self):
        """获取映射关系"""
        return self.mapping


class OrderFormDeliveryDialog(QDialog):
    """预定表预计到货日期设置对话框"""
    
    def __init__(self, cities, parent=None):
        super().__init__(parent)
        self.cities = cities
        self.delivery_days = {}
        self.setWindowTitle("设置预计到货日期")
        self.resize(440, 400)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.center_on_screen()
        self.init_ui()
    
    def center_on_screen(self):
        """将窗口居中显示在父窗口上"""
        if self.parent():
            parent_geometry = self.parent().geometry()
            x = parent_geometry.x() + (parent_geometry.width() - self.width()) // 2
            y = parent_geometry.y() + (parent_geometry.height() - self.height()) // 2
            self.move(x, y)
        else:
            screen = self.screen()
            screen_geometry = screen.geometry()
            x = (screen_geometry.width() - self.width()) // 2
            y = (screen_geometry.height() - self.height()) // 2
            self.move(x, y)
    
    def init_ui(self):
        """初始化 UI"""
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(8)
        
        # 说明文字
        info_label = QLabel("请为每个城市设置预计到货日期（当前时间+N天）:")
        main_layout.addWidget(info_label)
        
        # 城市输入区域
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_widget = QWidget()
        scroll_layout = QVBoxLayout()
        
        self.city_spinboxes = {}
        
        for city in self.cities:
            city_layout = QHBoxLayout()
            city_layout.setSpacing(10)
            
            city_label = QLabel(city)
            city_label.setMinimumWidth(80)
            city_layout.addWidget(city_label)
            
            spinbox = QSpinBox()
            spinbox.setMinimum(0)
            spinbox.setMaximum(30)
            spinbox.setValue(3)  # 默认3天
            spinbox.setSuffix(" 天")
            self.city_spinboxes[city] = spinbox
            city_layout.addWidget(spinbox)
            
            city_layout.addStretch()
            scroll_layout.addLayout(city_layout)
        
        scroll_widget.setLayout(scroll_layout)
        scroll.setWidget(scroll_widget)
        main_layout.addWidget(scroll)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        ok_btn = QPushButton("确定")
        ok_btn.clicked.connect(self.save_delivery_days)
        button_layout.addWidget(ok_btn)
        
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        main_layout.addLayout(button_layout)
        
        self.setLayout(main_layout)
        self.resize(self.width(), min(400, self.sizeHint().height()))
        self.center_on_screen()
        self.setFixedSize(self.size())
    
    def save_delivery_days(self):
        """保存预计到货日期"""
        for city, spinbox in self.city_spinboxes.items():
            self.delivery_days[city] = spinbox.value()
        self.accept()
    
    def get_delivery_days(self):
        """获取预计到货日期"""
        return self.delivery_days


class AppSettingsDialog(QDialog):
    """全局设置对话框"""
    
    def __init__(self, parent=None, app_version=APP_VERSION, export_path="", config_manager=None):
        super().__init__(parent)
        self.app_version = app_version
        self.export_path = export_path.replace('/', '\\')  # 统一转换为反斜杠
        self.config_manager = config_manager
        self.release_date = "未知"  # 发布日期，默认为未知
        self.setWindowTitle("全局设置")
        self.resize(420, 280)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.center_on_screen()
        self.init_ui()
    
    def center_on_screen(self):
        """将窗口居中显示在父窗口上"""
        if self.parent():
            parent_geometry = self.parent().geometry()
            x = parent_geometry.x() + (parent_geometry.width() - self.width()) // 2
            y = parent_geometry.y() + (parent_geometry.height() - self.height()) // 2
            self.move(x, y)
        else:
            screen = self.screen()
            screen_geometry = screen.geometry()
            x = (screen_geometry.width() - self.width()) // 2
            y = (screen_geometry.height() - self.height()) // 2
            self.move(x, y)
    
    def init_ui(self):
        """初始化 UI"""
        main_layout = QVBoxLayout()
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(16, 16, 16, 16)
        
        # 版本信息
        version_group = QFrame()
        version_group.setObjectName("sectionCard")
        version_card_layout = QVBoxLayout(version_group)
        version_card_layout.setContentsMargins(16, 16, 16, 16)
        version_card_layout.setSpacing(12)
        version_title = QLabel("版本信息")
        version_title.setObjectName("sectionTitle")
        version_card_layout.addWidget(version_title, 0, Qt.AlignLeft)

        version_layout = QVBoxLayout()
        version_layout.setContentsMargins(0, 0, 0, 0)
        version_layout.setSpacing(8)
        
        version_info_layout = QHBoxLayout()
        version_info_layout.addStretch()
        version_label = QLabel(f"当前版本: {self.app_version}")
        version_info_layout.addWidget(version_label)
        version_info_layout.addStretch()
        
        version_layout.addLayout(version_info_layout)
        
        check_update_btn = QPushButton("检测更新")
        check_update_btn.clicked.connect(self.check_for_updates)
        version_layout.addWidget(check_update_btn)
        
        version_card_layout.addLayout(version_layout)
        main_layout.addWidget(version_group)
        
        # 导出路径设置
        path_group = QFrame()
        path_group.setObjectName("sectionCard")
        path_card_layout = QVBoxLayout(path_group)
        path_card_layout.setContentsMargins(16, 16, 16, 16)
        path_card_layout.setSpacing(12)
        path_title = QLabel("导出路径")
        path_title.setObjectName("sectionTitle")
        path_card_layout.addWidget(path_title, 0, Qt.AlignLeft)

        path_layout = QHBoxLayout()
        path_layout.setContentsMargins(0, 0, 0, 0)
        path_layout.setSpacing(8)
        
        self.path_input = QLineEdit()
        self.path_input.setText(self.export_path)
        self.path_input.setReadOnly(True)
        path_layout.addWidget(self.path_input)
        
        browse_btn = QPushButton("浏览")
        browse_btn.clicked.connect(self.browse_export_path)
        path_layout.addWidget(browse_btn)
        
        path_card_layout.addLayout(path_layout)
        main_layout.addWidget(path_group)
        
        self.setLayout(main_layout)
        self.resize(self.width(), self.sizeHint().height())
        self.center_on_screen()
        self.setFixedSize(self.size())
    
    def browse_export_path(self):
        """浏览导出路径"""
        folder_path = QFileDialog.getExistingDirectory(
            self, "选择导出路径", self.export_path
        )
        
        if folder_path:
            self.export_path = folder_path.replace('\\', '/')
            self.path_input.setText(self.export_path)
    
    def check_for_updates(self):
        """检测更新（从GitHub）"""
        try:
            import urllib.request
            import json
            import ssl
            from datetime import datetime
            
            # GitHub API URL
            github_api_url = GITHUB_LATEST_RELEASE_API
            
            print("[DEBUG] ========== 开始检测更新（设置窗口） ==========")
            print(f"[DEBUG] 当前版本: {self.app_version}")
            print(f"[DEBUG] API URL: {github_api_url}")
            
            try:
                print("[DEBUG] 正在创建 SSL 上下文...")
                ssl_context = ssl.create_default_context()
                ssl_context.check_hostname = False
                ssl_context.verify_mode = ssl.CERT_NONE
                print("[DEBUG] SSL 上下文创建成功")
                
                print("[DEBUG] 正在创建请求...")
                request = urllib.request.Request(github_api_url)
                request.add_header('User-Agent', USER_AGENT)
                print("[DEBUG] 请求创建成功")
                
                print("[DEBUG] 正在连接到 GitHub API...")
                with urllib.request.urlopen(request, context=ssl_context, timeout=10) as response:
                    print(f"[DEBUG] 连接成功！状态码: {response.status}")
                    print("[DEBUG] 正在读取响应数据...")
                    response_data = response.read().decode()
                    print(f"[DEBUG] 响应数据长度: {len(response_data)} 字节")
                    
                    data = json.loads(response_data)
                    latest_version = data.get('tag_name', 'unknown').lstrip('v')
                    print(f"[DEBUG] 最新版本: {latest_version}")
                    
                    # 获取发布日期
                    published_at = data.get('published_at', '')
                    if published_at:
                        # 解析日期格式 (YYYY-MM-DDTHH:MM:SSZ)
                        try:
                            release_date = datetime.fromisoformat(published_at.replace('Z', '+00:00'))
                            self.release_date = release_date.strftime('%Y-%m-%d')
                        except:
                            self.release_date = published_at[:10]
                    
                    if _version_key(latest_version) > _version_key(self.app_version):
                        print(f"[INFO] 发现新版本: {latest_version}")
                        release_url = data.get('html_url', '') or GITHUB_RELEASES_URL
                        direct_download_url = _pick_download_url_from_assets(
                            data.get('assets', []), data.get('tag_name', '')
                        )
                        show_new_version_dialog(
                            self, self.app_version, latest_version, release_url,
                            direct_download_url, self.config_manager
                        )
                    else:
                        print(f"[INFO] 已是最新版本")
                        QMessageBox.information(self, "检测完成", "已是最新版本")
                        
            except urllib.error.URLError as e:
                print(f"[ERROR] URLError 异常!")
                print(f"[ERROR] 错误信息: {e}")
                print(f"[ERROR] 错误原因: {e.reason if hasattr(e, 'reason') else '未知'}")
                import traceback
                traceback.print_exc()
                QMessageBox.warning(self, "检测失败", f"无法连接到 GitHub: {str(e)}")
                
            except urllib.error.HTTPError as e:
                print(f"[ERROR] HTTPError 异常!")
                print(f"[ERROR] HTTP 状态码: {e.code}")
                print(f"[ERROR] 错误信息: {e.reason}")
                QMessageBox.warning(self, "检测失败", f"HTTP 错误 {e.code}: {e.reason}")
                
            except json.JSONDecodeError as e:
                print(f"[ERROR] JSON 解析异常!")
                print(f"[ERROR] 错误信息: {e}")
                QMessageBox.warning(self, "检测失败", "响应数据格式错误")
                
            except Exception as e:
                print(f"[ERROR] 未知异常!")
                print(f"[ERROR] 异常类型: {type(e).__name__}")
                print(f"[ERROR] 错误信息: {str(e)}")
                import traceback
                traceback.print_exc()
                QMessageBox.warning(self, "检测失败", f"检测更新失败: {str(e)}")
                
            print("[DEBUG] ========== 检测更新完成 ==========")
        
        except Exception as e:
            print(f"[ERROR] 外层异常: {str(e)}")
            import traceback
            traceback.print_exc()
            QMessageBox.warning(self, "检测失败", f"检测更新失败: {str(e)}")
    
    def get_export_path(self):
        """获取导出路径"""
        return self.export_path


if __name__ == "__main__":
    main()
