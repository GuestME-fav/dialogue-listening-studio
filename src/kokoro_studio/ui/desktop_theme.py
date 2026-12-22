"""Original pixel icons and a classic desktop color scheme."""

from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap

PIXELS = {
    'Studio': (
        '          ',
        '       xx ',
        '       xx ',
        '     xxx  ',
        '    xxx   ',
        '   xxx    ',
        '  xxx     ',
        ' xxx      ',
        ' xx       ',
        '          ',
    ),
    'Projects': (
        '          ',
        ' xxx      ',
        ' x xx     ',
        ' xxxxxxxx ',
        ' x      x ',
        ' x      x ',
        ' x      x ',
        ' xxxxxxxx ',
        '          ',
        '          ',
    ),
    'Voices': (
        '          ',
        '    x     ',
        '  xxx  x  ',
        'xxxxx   x ',
        'xxxxx x x ',
        'xxxxx x x ',
        'xxxxx   x ',
        '  xxx  x  ',
        '    x     ',
        '          ',
    ),
    'New project': (
        '          ',
        '    xx    ',
        '    xx    ',
        '    xx    ',
        ' xxxxxxxx ',
        ' xxxxxxxx ',
        '    xx    ',
        '    xx    ',
        '    xx    ',
        '          ',
    ),
    'Settings': (
        '          ',
        '   x  x   ',
        ' xxxxxxxx ',
        '   x  x   ',
        '   x  x   ',
        ' xxxxxxxx ',
        '   x  x   ',
        '   x  x   ',
        ' xxxxxxxx ',
        '          ',
    ),
    'Help': (
        '          ',
        '   xxxx   ',
        '  xx  xx  ',
        '      xx  ',
        '    xxx   ',
        '    xx    ',
        '          ',
        '    xx    ',
        '    xx    ',
        '          ',
    ),
}

STYLE = """
QWidget#main { background: #ece9da; color: #172b4f; }
QWidget { font-size: 13px; }
QFrame#masthead {
  background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #3e8fde,
                              stop:0.43 #236ccc,stop:1 #164ca3);
  border: 1px solid #17498f; border-radius: 5px;
}
QLabel#brand { font-size: 22px; font-weight: 700; color: white; }
QLabel#subtitle { color: #f1f7ff; font-weight: 500; }
QFrame#sidebar {
  background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #d9ebff,stop:1 #bbd1f1);
  border: 1px solid #8da9d5; border-radius: 5px;
}
QFrame#characters { background: #f0f5fc; border: 1px solid #8da9d5; border-radius: 5px; }
QFrame#preview { background: #f7f5e9; border: 1px solid #b8b2a0; border-radius: 5px; }
QLabel[heading="1"] { font-size: 18px; color: #123f7f; font-weight: 700; }
QLabel#status { background: #f7f5e9; border: 1px solid #b8b2a0; padding: 4px 8px; }
QPushButton {
  border: 1px solid #8e9cb2; border-radius: 4px; padding: 5px 12px;
  background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #ffffff,stop:1 #e5e8ec);
  color: #163254;
}
QPushButton:hover { border-color: #417dcb; background: #f7fbff; }
QPushButton:pressed, QPushButton:checked { background: #c4dbfb; border-color: #5a85c0; }
QPushButton:focus, QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus,
QCheckBox::indicator:focus, QSpinBox:focus, QDoubleSpinBox:focus { border: 2px solid #3477c8; }
QPushButton:disabled { color: #777e88; background: #e7e6dc; border-color: #b7b9bb; }
QPushButton#generate { font-weight: 700; color: #174623; border-color: #57905d; background: #dff0d7; }
QPushButton#generate:disabled { color: #777e88; background: #e7e6dc; border-color: #b7b9bb; }
QPushButton[nav="1"] { text-align: left; min-height: 28px; padding-left: 10px; }
QLineEdit, QPlainTextEdit, QTreeWidget, QTextBrowser { background: #fff; border: 1px solid #8da3be; }
QHeaderView::section { background: #dce8f7; color: #1b3b62; border: 1px solid #aebcd0; padding: 4px; }
QProgressBar { background: #f9f8f1; border: 1px solid #a4aaa0; border-radius: 3px; text-align: center; }
QProgressBar::chunk { background: #5f9747; }
"""


def pixel_icon(name: str) -> QIcon:
    bitmap = PIXELS[name]
    pixmap = QPixmap(20, 20)
    pixmap.fill(QColor(0, 0, 0, 0))
    painter = QPainter(pixmap)
    for y, row in enumerate(bitmap):
        for x, pixel in enumerate(row):
            if pixel == 'x':
                painter.fillRect(x * 2, y * 2, 2, 2, QColor('#205897'))
    painter.end()
    return QIcon(pixmap)
