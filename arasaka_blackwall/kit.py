"""
Kit de interface compartilhado dos apps da Central: cores, fontes, estilo Qt e as peças de tela.

O mesmo lago de lanternas da Central: água escura no fundo, papel claro no texto e uma cor só para cada app, que é a
cor da lanterna dele. A cor e o nome saem de LANTERNS, pela pasta do pacote; por isso o arquivo é igual em todos.
"""
from __future__ import annotations

import math
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QFontDatabase, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap, QRadialGradient
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (QApplication, QDialog, QDialogButtonBox, QFrame, QHBoxLayout, QLabel, QPushButton,
                               QScrollArea, QVBoxLayout, QWidget)

PACKAGE = Path(__file__).resolve().parent
ASSETS = PACKAGE / "assets"

# pasta do pacote: (nome do app, cor da lanterna). As cores são as mesmas de web/lanterns.js, na Central.
LANTERNS = {
    "arasaka_daemon": ("Grimório", "#d9b8ff"),
    "arasaka_bridge": ("Ponte", "#f08fa8"),
    "arasaka_blackwall": ("Miragem", "#a8c6ff"),
    "arasaka_relic": ("Âmbar", "#ffb347"),
    "arasaka_cyberdeck": ("Estalo", "#ffe07a"),
    "arasaka_ripperdoc": ("Oficina", "#e6b08a"),
    "arasaka_shard": ("Segredo", "#c9b6ff"),
    "arasaka_uplink": ("Correio", "#8fe0e8"),
    "arasaka_gigs": ("Afazeres", "#c5dd84"),
    "arasaka_techie": ("Bancada", "#8fd9b0"),
}
NAME, _accent = LANTERNS.get(PACKAGE.name, ("Central", "#ffb454"))


def mix(a: QColor, b: QColor, k: float) -> QColor:
    """a com k (0 a 1) de b."""
    return QColor(*(round(x + (y - x) * k) for x, y in zip(a.getRgb()[:3], b.getRgb()[:3])))


def fade(c: QColor, alpha: float) -> QColor:
    """A mesma cor com transparência (0 a 1)."""
    c = QColor(c)
    c.setAlphaF(alpha)
    return c


BG0 = QColor("#0c2630")      # água funda: barra lateral e fundo
BG1 = QColor("#102f3a")      # fundo da janela
BG2 = QColor("#163a46")      # cartões
BG3 = QColor("#1d4753")      # campos e botões
LINE = QColor("#295864")
FG = QColor("#fbf1df")       # papel
SOFT = QColor("#c0d3ce")
MUTED = QColor("#96b1b1")
INK = QColor("#1c1a12")      # texto sobre a cor da lanterna
OK = QColor("#7edca8")
WARN = QColor("#f4e06a")
ERR = QColor("#ff8f7a")
INFO = QColor("#86d0f2")
ACCENT = QColor(_accent)
ACCENT_HI = mix(ACCENT, QColor("#ffffff"), 0.35)

FONTS = {"ui": "Sans Serif", "mono": "Monospace", "brand": "Serif", "code": "Monospace"}


# ================================================================ fontes e estilo
def load_fonts():
    for f in sorted((ASSETS / "fonts").glob("*.ttf")):
        QFontDatabase.addApplicationFont(str(f))
    fams = set(QFontDatabase.families())

    def pick(key, names):
        FONTS[key] = next((n for n in names if n in fams), FONTS[key])
    pick("ui", ["Alegreya Sans", "Cantarell", "Segoe UI", "DejaVu Sans"])
    pick("brand", ["Alegreya", "Alegreya Medium", "Georgia", "DejaVu Serif"])
    code = ["JetBrains Mono", "Fira Code", "Cascadia Code", "Cascadia Mono", "Source Code Pro", "Ubuntu Mono",
            "Consolas", "DejaVu Sans Mono", "Liberation Mono", "Monospace"]
    pick("mono", code)
    pick("code", code)


def rgba(c: QColor, alpha: float) -> str:
    return f"rgba({c.red()},{c.green()},{c.blue()},{alpha:.2f})"


def stylesheet() -> str:
    ui, mono = FONTS["ui"], FONTS["mono"]
    assets = ASSETS.as_posix()
    ac, hi, err = ACCENT.name(), ACCENT_HI.name(), ERR.name()
    return f"""
* {{ font-family: "{ui}"; font-size: 16px; color: #fbf1df; outline: none; }}
QMainWindow, QWidget#root, QDialog, QMessageBox {{ background: #102f3a; }}
QWidget#page {{ background: transparent; }}
QScrollArea, QScrollArea > QWidget > QWidget {{ background: transparent; border: none; }}

QFrame#sidebar {{ background: #0c2630; border: none; }}
QPushButton#nav {{
  text-align: left; padding: 10px 16px; margin: 1px 12px; border: none; border-radius: 12px;
  color: #c0d3ce; font-weight: 500; background: transparent;
}}
QPushButton#nav:hover {{ color: #fbf1df; background: #163a46; }}
QPushButton#nav:checked {{ color: {hi}; background: {rgba(ACCENT, .16)}; }}
QPushButton#nav:focus {{ color: {hi}; }}

QPushButton, QToolButton {{
  background: #1d4753; border: 1px solid #295864; border-radius: 12px; padding: 7px 16px; font-weight: 500;
}}
QPushButton:hover, QToolButton:hover {{ border-color: {ac}; background: #295864; }}
QPushButton:focus, QToolButton:focus {{ border-color: {hi}; }}
QPushButton:pressed, QToolButton:pressed {{ background: #163a46; }}
QPushButton:disabled {{ color: #6d8b8d; border-color: #1d4753; background: #163a46; }}
QPushButton[kind="primary"] {{ background: {ac}; border: 1px solid {ac}; color: #1c1a12; font-weight: 700; }}
QPushButton[kind="primary"]:hover, QPushButton[kind="primary"]:focus {{ background: {hi}; border-color: {hi}; }}
QPushButton[kind="primary"]:disabled {{ background: #1d4753; border-color: #1d4753; color: #96b1b1; }}
QPushButton[kind="danger"] {{ background: {rgba(ERR, .12)}; border-color: {rgba(ERR, .45)}; color: {err}; }}
QPushButton[kind="danger"]:hover {{ background: {err}; border-color: {err}; color: #1c1a12; }}
QPushButton[kind="ghost"] {{ background: transparent; border-color: transparent; color: #c0d3ce; padding: 4px 10px; }}
QPushButton[kind="ghost"]:hover {{ color: #fbf1df; background: #1d4753; }}
QToolButton::menu-indicator {{ image: none; width: 0; }}

QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDateEdit, QTimeEdit, QTextEdit {{
  background: #0c2630; border: 1px solid #295864; border-radius: 10px; padding: 7px 11px;
  selection-background-color: {ac}; selection-color: #1c1a12;
}}
QLineEdit:focus, QComboBox:focus, QComboBox:on, QSpinBox:focus, QDoubleSpinBox:focus, QTextEdit:focus {{ border-color: {ac}; }}
QSpinBox::up-button, QSpinBox::down-button, QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {{ width: 20px; border: none;
  background: transparent; }}
QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {{ image: url("{assets}/seta-cima.svg"); width: 10px; height: 10px; }}
QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {{ image: url("{assets}/seta-baixo.svg"); width: 10px; height: 10px; }}
QComboBox::drop-down {{ border: none; width: 26px; }}
QComboBox::down-arrow {{ image: url("{assets}/seta-baixo.svg"); width: 12px; height: 12px; margin-right: 10px; }}
QComboBox QAbstractItemView {{ background: #163a46; border: 1px solid #295864; selection-background-color: {rgba(ACCENT, .28)};
  selection-color: #fbf1df; }}

QListWidget {{ background: #0c2630; border: 1px solid #1d4753; border-radius: 14px; padding: 4px; }}
QListWidget::item {{ padding: 9px 10px; border-radius: 10px; }}
QListWidget::item:hover {{ background: #163a46; }}
QListWidget::item:selected {{ background: {rgba(ACCENT, .2)}; color: #fbf1df; }}
QListWidget#grid::item {{ padding: 12px 4px; margin: 4px; background: #163a46; }}
QListWidget#grid::item:hover {{ background: #1d4753; }}
QListWidget#grid::item:selected {{ background: {rgba(ACCENT, .24)}; }}

QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: #295864; min-height: 30px; border-radius: 3px; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: #295864; min-width: 30px; border-radius: 3px; }}
QScrollBar::handle:hover {{ background: {ac}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: none; }}

QCheckBox, QRadioButton {{ spacing: 10px; background: transparent; }}
QCheckBox::indicator {{ width: 16px; height: 16px; border: 1px solid #5d8890; border-radius: 9px; background: #0c2630; }}
QCheckBox::indicator:hover, QCheckBox:focus::indicator {{ border-color: {hi}; }}
QCheckBox::indicator:checked {{ border-color: {hi}; background: qradialgradient(cx:.5, cy:.5, radius:.5, fx:.5, fy:.5,
  stop:0 #fff6e2, stop:.45 {ac}, stop:.6 {ac}, stop:.75 #0c2630, stop:1 #0c2630); }}

QProgressBar {{ background: #0c2630; border: none; border-radius: 5px; text-align: center; }}
QProgressBar::chunk {{ background: {ac}; border-radius: 5px; }}

QMenu {{ background: #163a46; border: 1px solid #295864; border-radius: 12px; padding: 6px; }}
QMenu::item {{ padding: 7px 22px; border-radius: 8px; }}
QMenu::item:selected {{ background: {rgba(ACCENT, .24)}; }}
QMenu::item:disabled {{ color: #6d8b8d; }}
QMenu::separator {{ height: 1px; background: #295864; margin: 5px 8px; }}
QToolTip {{ background: #0c2630; border: 1px solid #295864; color: #fbf1df; padding: 6px; }}

QLabel {{ background: transparent; }}
QLabel#muted {{ color: #c0d3ce; }}
QLabel#dim {{ color: #96b1b1; }}
QLabel#accent {{ color: {ac}; font-weight: 700; }}
QLabel#error {{ color: {err}; font-weight: 700; }}
QLabel#section {{ color: {ac}; font-family: "{FONTS['brand']}"; font-size: 21px; }}

QPlainTextEdit {{ background: #0c2630; border: 1px solid #1d4753; border-radius: 12px; }}
QPlainTextEdit#console {{
  font-family: "{mono}"; font-size: 13px; background: #0a2029; border: none; border-radius: 0; color: #c0d3ce;
  selection-background-color: {ac}; selection-color: #1c1a12;
}}
QFrame#consoleBar {{ background: #0c2630; border-top: 1px solid #1d4753; border-bottom: 1px solid #1d4753; }}
QSplitter::handle {{ background: #1d4753; }}
QDialogButtonBox QPushButton {{ min-width: 110px; }}
"""


def qss(css: str) -> str:
    """Estilo extra de um app: @accent, @accent-hi e @accent-soft viram a cor da lanterna dele."""
    return css.replace("@accent-soft", rgba(ACCENT, .2)).replace("@accent-hi", ACCENT_HI.name()).replace("@accent", ACCENT.name())


def toast_style() -> str:
    """Aviso que aparece por cima da janela e some sozinho."""
    return (f"background: #1d4753; border: 1px solid {ACCENT.name()}; border-radius: 14px; padding: 10px 18px;"
            " color: #fbf1df;")


def font(role: str, px: int, bold: bool = False, italic: bool = False) -> QFont:
    f = QFont(FONTS[role])
    f.setPixelSize(px)
    f.setBold(bold)
    f.setItalic(italic)
    return f


def sized(w: QWidget, size: int | None = None, bold: bool = False, family: str | None = None):
    """Muda o tamanho, o peso ou a família da fonte de um widget (e devolve o widget)."""
    f = w.font()
    rules = []
    if family:
        f.setFamily(family)
        rules.append(f'font-family: "{family}";')
    if size:
        f.setPixelSize(size)
        rules.append(f"font-size: {size}px;")
    if bold:
        f.setBold(True)
        rules.append("font-weight: 700;")
    w.setFont(f)
    if rules:   # o estilo do app define a fonte de todos os widgets e ganharia do setFont
        w.setStyleSheet(w.styleSheet() + " ".join(rules))
    return w


def label(text: str, obj: str | None = None, size: int | None = None, bold=False, wrap=False):
    lb = QLabel(text)
    if obj:
        lb.setObjectName(obj)
    sized(lb, size, bold)
    lb.setWordWrap(wrap)
    return lb


def button(text: str, kind: str | None = None, slot=None, tip: str | None = None) -> QPushButton:
    b = QPushButton(text)
    if kind:
        b.setProperty("kind", kind)
    b.setCursor(Qt.PointingHandCursor)
    if slot:
        b.clicked.connect(lambda _checked=False, s=slot: s())
    if tip:
        b.setToolTip(tip)
    return b


def logo_path() -> Path:
    """A lanterna do app: assets/arasaka-<app>.svg (ou a da Central)."""
    p = ASSETS / f"{PACKAGE.name.replace('_', '-')}.svg"
    return p if p.exists() else ASSETS / "central.svg"


def logo_pixmap(size: int, path: Path | None = None) -> QPixmap:
    r = QSvgRenderer(str(path or logo_path()))
    dpr = QApplication.instance().devicePixelRatio() if QApplication.instance() else 1
    pm = QPixmap(int(size * dpr), int(size * dpr))
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    r.render(p)
    p.end()
    pm.setDevicePixelRatio(dpr)
    return pm


# ================================================================ desenho
def glow(p: QPainter, x: float, y: float, r: float, c: QColor, alpha: float):
    """Halo redondo de luz."""
    g = QRadialGradient(QPointF(x, y), r)
    g.setColorAt(0, fade(c, alpha))
    g.setColorAt(.45, fade(c, alpha * .35))
    g.setColorAt(1, fade(c, 0))
    p.fillRect(QRectF(x - r, y - r, 2 * r, 2 * r), g)


def ripple(p: QPainter, x0: float, x1: float, y: float, c: QColor, alpha: float, phase: float = 0, amp: float = 2.2, wave: float = 46):
    """Linha de água: uma onda baixa que some para a direita."""
    path = QPainterPath(QPointF(x0, y + amp * math.sin(phase)))
    x = x0
    while x < x1:
        x = min(x1, x + 5)
        path.lineTo(x, y + amp * math.sin((x - x0) / wave * math.tau + phase))
    g = QLinearGradient(x0, 0, x1, 0)
    g.setColorAt(0, fade(c, alpha))
    g.setColorAt(.35, fade(c, alpha * .5))
    g.setColorAt(1, fade(c, 0))
    p.setPen(QPen(g, 1.6, Qt.SolidLine, Qt.RoundCap))
    p.setBrush(Qt.NoBrush)
    p.drawPath(path)


class Living(QWidget):
    """Peça que se mexe devagar. fx.py chama step() enquanto a janela está à vista e o Movimento está ligado."""

    phase = 0.0

    def step(self, dt: float):
        self.phase += dt
        self.update()


# ================================================================ peças de tela
class Panel(QFrame):
    """Cartão arredondado, com um fio de luz da cor do app em cima."""

    def __init__(self, radius=18, border=LINE, fill=BG2, accent=True, parent=None):
        super().__init__(parent)
        self.radius, self.border, self.fill, self.accent = radius, border, fill, accent

    def set_border(self, c: QColor):
        self.border = c
        self.update()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(.5, .5, -.5, -.5)
        p.setBrush(self.fill)
        p.setPen(QPen(self.border, 1))
        p.drawRoundedRect(r, self.radius, self.radius)
        if self.accent:
            g = QLinearGradient(self.radius, 0, self.radius + 150, 0)
            g.setColorAt(0, fade(ACCENT, 0))
            g.setColorAt(.3, fade(ACCENT, .7))
            g.setColorAt(1, fade(ACCENT, 0))
            p.setPen(QPen(g, 1.4))
            p.drawLine(QPointF(self.radius, .7), QPointF(min(r.right() - self.radius, self.radius + 150), .7))


class Header(Living):
    """Título da página, uma frase embaixo e a linha de água."""

    def __init__(self, title: str, subtitle: str = "", note: str = ""):
        super().__init__()
        self.title, self.subtitle, self.note = title, subtitle, note
        self.setMinimumHeight(92)
        self.setAccessibleName(title)
        self.setAccessibleDescription(subtitle)

    def step(self, dt):
        self.phase += dt
        self.update(0, self.height() - 14, self.width(), 14)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w = self.width()
        note_w = 0
        if self.note:
            p.setFont(font("ui", 14))
            p.setPen(MUTED)
            note_w = p.fontMetrics().horizontalAdvance(self.note) + 20
            p.drawText(QRectF(0, 14, w, 24), Qt.AlignRight | Qt.AlignVCenter, self.note)
        p.setFont(font("brand", 36))
        p.setPen(FG)
        p.drawText(QRectF(0, 2, w - note_w, 48), Qt.AlignLeft | Qt.AlignVCenter,
                   p.fontMetrics().elidedText(self.title, Qt.ElideRight, int(w - note_w)))
        p.setFont(font("ui", 16))
        p.setPen(SOFT)
        p.drawText(QRectF(1, 50, w, 24), Qt.AlignLeft | Qt.AlignVCenter,
                   p.fontMetrics().elidedText(self.subtitle, Qt.ElideRight, w))
        ripple(p, 0, min(w, 520), self.height() - 7, ACCENT, .85, self.phase * 1.3)


class Indicator(QWidget):
    """Luzinha de estado: acesa quando está tudo certo, piscando devagar quando falta algo."""

    def __init__(self, ok=True):
        super().__init__()
        self.ok = ok
        self.bright = True
        self.setFixedSize(16, 16)
        self.timer = QTimer(self, interval=900, timeout=self._tick)
        self.set_ok(ok)

    def set_ok(self, ok):
        self.ok = ok
        self.bright = True
        self.timer.stop() if ok else self.timer.start()
        self.update()

    def _tick(self):
        self.bright = not self.bright
        self.update()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        c = OK if self.ok else ERR
        glow(p, 8, 8, 8, c, .6 if self.bright else .2)
        p.setPen(Qt.NoPen)
        p.setBrush(c if self.bright else mix(c, BG2, .5))
        p.drawEllipse(QPointF(8, 8), 4, 4)


class StatusCard(Panel):
    def __init__(self, check, on_fix):
        super().__init__(radius=16)
        self.setMinimumHeight(104)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(18, 14, 18, 14)
        top = QHBoxLayout()
        self.ind = Indicator(check.ok)
        top.addWidget(self.ind)
        top.addWidget(label(check.title, bold=True))
        top.addStretch()
        top.addWidget(label("Pronto" if check.ok else ("Opcional" if check.optional else "Falta instalar"),
                            "muted" if check.ok or check.optional else "error", size=14))
        lay.addLayout(top)
        lay.addWidget(label(check.detail, "muted", wrap=True))
        if not check.ok and check.action:
            row = QHBoxLayout()
            row.addStretch()
            row.addWidget(button("Instalar" if check.key != "i386" else "Ativar", "primary", lambda: on_fix(check.action)))
            lay.addLayout(row)
        else:
            lay.addStretch()
        self.set_border(LINE if check.ok or check.optional else mix(ERR, BG2, .6))


class HeroBanner(Living):
    """Faixa de destaque: a lanterna do app acesa sobre a água, com o título e o estado ao lado."""

    def __init__(self, title: str, kicker: str):
        super().__init__()
        self.title, self.kicker = title, kicker
        self.status = ""
        self.ok = True
        self.logo = logo_pixmap(132)
        self.setMinimumHeight(210)

    def set_status(self, text: str, ok: bool):
        self.status, self.ok = text, ok
        self.setAccessibleName(f"{self.title}: {text}")
        self.update()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        w, h = self.width(), self.height()
        clip = QPainterPath()
        clip.addRoundedRect(QRectF(0, 0, w, h), 24, 24)
        p.setClipPath(clip)
        sky = QLinearGradient(0, 0, 0, h)
        sky.setColorAt(0, mix(BG1, ACCENT, .10))
        sky.setColorAt(.72, mix(BG2, ACCENT, .20))
        sky.setColorAt(.722, BG0)
        sky.setColorAt(1, BG1)
        p.fillRect(self.rect(), sky)
        lx, ly = 118, h * .46 + 3 * math.sin(self.phase * .9)
        glow(p, lx, ly, 190, ACCENT, .42 + .05 * math.sin(self.phase * 1.7))
        for i in range(5):   # reflexo na água
            y = h * .77 + i * 9
            half = 46 - i * 6 + 5 * math.sin(self.phase * 1.4 + i)
            p.setPen(QPen(fade(ACCENT, .5 - i * .08), 2.4, Qt.SolidLine, Qt.RoundCap))
            p.drawLine(QPointF(lx - half, y), QPointF(lx + half, y))
        p.drawPixmap(QPointF(lx - 66, ly - 66), self.logo)
        x0 = 222
        p.setFont(font("ui", 16))
        p.setPen(SOFT)
        p.drawText(QRectF(x0, h / 2 - 74, w - x0 - 20, 24), Qt.AlignLeft | Qt.AlignVCenter, self.kicker)
        p.setFont(font("brand", 46))
        p.setPen(FG)
        p.drawText(QRectF(x0, h / 2 - 50, w - x0 - 20, 60), Qt.AlignLeft | Qt.AlignVCenter, self.title)
        c = OK if self.ok else ERR
        glow(p, x0 + 7, h / 2 + 33, 14, c, .6)
        p.setPen(Qt.NoPen)
        p.setBrush(c)
        p.drawEllipse(QPointF(x0 + 7, h / 2 + 33), 4.5, 4.5)
        p.setFont(font("ui", 16))
        p.setPen(FG)
        p.drawText(QRectF(x0 + 22, h / 2 + 20, w - x0 - 40, 26), Qt.AlignLeft | Qt.AlignVCenter, self.status)


class SidebarBrand(Living):
    """A lanterna do app pendurada no alto da barra lateral, balançando de leve, com o nome embaixo."""

    def __init__(self, name: str = NAME):
        super().__init__()
        self.name = name
        self.setFixedHeight(172)
        self.setAccessibleName(name)
        self.logo = logo_pixmap(88)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        w = self.width()
        glow(p, w / 2, 72, 96, ACCENT, .30 + .04 * math.sin(self.phase * 1.6))
        p.save()
        p.translate(w / 2, 0)
        p.rotate(2.2 * math.sin(self.phase * .8))
        p.setPen(QPen(fade(SOFT, .55), 1.2))
        p.drawLine(QPointF(0, -10), QPointF(0, 38))
        p.drawPixmap(QPointF(-44, 28), self.logo)
        p.restore()
        p.setFont(font("brand", 27, italic=True))
        p.setPen(FG)
        p.drawText(QRectF(0, 124, w, 36), Qt.AlignCenter, self.name)


class BaseDialog(QDialog):
    def __init__(self, parent, title: str, subtitle: str = ""):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumWidth(520)
        self.lay = QVBoxLayout(self)
        self.lay.setContentsMargins(26, 18, 26, 20)
        self.lay.setSpacing(12)
        self.lay.addWidget(Header(title, subtitle))

    def add_buttons(self, ok_text="Confirmar"):
        box = QDialogButtonBox()
        ok = button(ok_text, "primary")
        cancel = button("Cancelar")
        box.addButton(cancel, QDialogButtonBox.RejectRole)
        box.addButton(ok, QDialogButtonBox.AcceptRole)
        box.accepted.connect(self.accept)
        box.rejected.connect(self.reject)
        self.lay.addSpacing(6)
        self.lay.addWidget(box)
        return ok


class Page(QWidget):
    def __init__(self, win, title: str, subtitle: str, note: str = ""):
        super().__init__()
        self.setObjectName("page")
        self.win = win
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        inner = QWidget()
        inner.setObjectName("page")
        self.lay = QVBoxLayout(inner)
        self.lay.setContentsMargins(36, 26, 36, 26)
        self.lay.setSpacing(16)
        self.lay.addWidget(Header(title, subtitle, note))
        scroll.setWidget(inner)
        outer.addWidget(scroll)

    def refresh(self):
        pass
