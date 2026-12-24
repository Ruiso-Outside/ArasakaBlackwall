"""
Kit de interface compartilhado dos apps da Central: cores, fontes, estilo Qt e as peças de tela.

O mesmo visual da Central: quase preto azulado, linhas finas, um azul só e hierarquia feita pela tipografia. O nome de
cada app sai de NAMES, pela pasta do pacote; por isso o arquivo é igual em todos.
"""
from __future__ import annotations

import math
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QFontDatabase, QPainter, QPen, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (QApplication, QDialog, QDialogButtonBox, QFrame, QHBoxLayout, QLabel, QPushButton,
                               QScrollArea, QVBoxLayout, QWidget)

PACKAGE = Path(__file__).resolve().parent
ASSETS = PACKAGE / "assets"

# pasta do pacote: nome do app. O sync.sh só atualiza os apps que estão aqui.
NAMES = {
    "arasaka_daemon": "Código",
    "arasaka_bridge": "Apps do Windows",
    "arasaka_blackwall": "Máquinas virtuais",
    "arasaka_relic": "Backup",
    "arasaka_cyberdeck": "Lançador",
    "arasaka_ripperdoc": "Manutenção",
    "arasaka_shard": "Senhas",
    "arasaka_uplink": "Transferência",
    "arasaka_gigs": "Tarefas",
    "arasaka_techie": "Montagem de PC",
}
NAME = NAMES.get(PACKAGE.name, "Central")


def mix(a: QColor, b: QColor, k: float) -> QColor:
    """a com k (0 a 1) de b."""
    return QColor(*(round(x + (y - x) * k) for x, y in zip(a.getRgb()[:3], b.getRgb()[:3])))


def fade(c: QColor, alpha: float) -> QColor:
    """A mesma cor com transparência (0 a 1)."""
    c = QColor(c)
    c.setAlphaF(alpha)
    return c


BG0 = QColor("#07070f")      # moldura: barra lateral, campos e rodapé
BG1 = QColor("#0c0c1a")      # fundo da janela
BG2 = QColor("#121223")      # cartões
BG3 = QColor("#19192d")      # botões e linhas destacadas
LINE = QColor("#24243b")
FG = QColor("#f1f1f6")
SOFT = QColor("#a9aabd")
MUTED = QColor("#818298")
INK = QColor("#ffffff")      # texto sobre o azul
OK = QColor("#45c48a")
WARN = QColor("#e6b455")
ERR = QColor("#ff7a7a")
INFO = QColor("#a3a6ff")
ACCENT = QColor("#2a2fff")     # preenchimentos
ACCENT_HI = QColor("#a3a6ff")  # texto, ícones e linhas: o azul cheio fica escuro demais para ler

FONTS = {"ui": "Sans Serif", "mono": "Monospace", "brand": "Sans Serif", "code": "Monospace"}


# ================================================================ fontes e estilo
def load_fonts():
    for f in sorted((ASSETS / "fonts").glob("*.ttf")):
        QFontDatabase.addApplicationFont(str(f))
    fams = set(QFontDatabase.families())

    def pick(key, names):
        FONTS[key] = next((n for n in names if n in fams), FONTS[key])
    pick("ui", ["Mona Sans", "Cantarell", "Segoe UI", "DejaVu Sans"])
    pick("brand", ["Oswald", "Mona Sans", "Segoe UI", "DejaVu Sans"])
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
* {{ font-family: "{ui}"; font-size: 14px; color: #f1f1f6; outline: none; }}
QMainWindow, QWidget#root, QDialog, QMessageBox {{ background: #0c0c1a; }}
QWidget#page {{ background: transparent; }}
QScrollArea, QScrollArea > QWidget > QWidget {{ background: transparent; border: none; }}

QFrame#sidebar {{ background: #07070f; border: none; }}
QPushButton#nav {{
  text-align: left; padding: 10px 16px; margin: 1px 12px; border: none; border-radius: 5px;
  color: #a9aabd; font-weight: 500; background: transparent;
}}
QPushButton#nav:hover {{ color: #f1f1f6; background: #121223; }}
QPushButton#nav:checked {{ color: #f1f1f6; background: #19192d; }}
QPushButton#nav:focus {{ color: {hi}; }}

QPushButton, QToolButton {{
  background: #19192d; border: 1px solid #24243b; border-radius: 5px; padding: 7px 16px; font-weight: 500;
}}
QPushButton:hover, QToolButton:hover {{ border-color: #3a3b58; background: #24243b; }}
QPushButton:focus, QToolButton:focus {{ border-color: {hi}; }}
QPushButton:pressed, QToolButton:pressed {{ background: #121223; }}
QPushButton:disabled {{ color: #5f6076; border-color: #19192d; background: #121223; }}
QPushButton[kind="primary"] {{ background: {ac}; border: 1px solid {ac}; color: #ffffff; font-weight: 700; }}
QPushButton[kind="primary"]:hover {{ background: #4a4eff; border-color: #4a4eff; }}
QPushButton[kind="primary"]:focus {{ border-color: {hi}; }}
QPushButton[kind="primary"]:disabled {{ background: #19192d; border-color: #19192d; color: #818298; }}
QPushButton[kind="danger"] {{ background: {rgba(ERR, .12)}; border-color: {rgba(ERR, .45)}; color: {err}; }}
QPushButton[kind="danger"]:hover {{ background: #a92a2a; border-color: #a92a2a; color: #ffffff; }}
QPushButton[kind="ghost"] {{ background: transparent; border-color: transparent; color: #a9aabd; padding: 4px 10px; }}
QPushButton[kind="ghost"]:hover {{ color: #f1f1f6; background: #19192d; }}
QToolButton::menu-indicator {{ image: none; width: 0; }}

QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDateEdit, QTimeEdit, QTextEdit {{
  background: #07070f; border: 1px solid #24243b; border-radius: 5px; padding: 7px 11px;
  selection-background-color: {ac}; selection-color: #ffffff;
}}
QLineEdit:focus, QComboBox:focus, QComboBox:on, QSpinBox:focus, QDoubleSpinBox:focus, QTextEdit:focus {{ border-color: {ac}; }}
QSpinBox::up-button, QSpinBox::down-button, QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {{ width: 20px; border: none;
  background: transparent; }}
QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {{ image: url("{assets}/seta-cima.svg"); width: 10px; height: 10px; }}
QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {{ image: url("{assets}/seta-baixo.svg"); width: 10px; height: 10px; }}
QComboBox::drop-down {{ border: none; width: 26px; }}
QComboBox::down-arrow {{ image: url("{assets}/seta-baixo.svg"); width: 12px; height: 12px; margin-right: 10px; }}
QComboBox QAbstractItemView {{ background: #121223; border: 1px solid #24243b; selection-background-color: {rgba(ACCENT, .28)};
  selection-color: #f1f1f6; }}

QListWidget {{ background: #07070f; border: 1px solid #19192d; border-radius: 8px; padding: 4px; }}
QListWidget::item {{ padding: 9px 10px; border-radius: 5px; }}
QListWidget::item:hover {{ background: #121223; }}
QListWidget::item:selected {{ background: {rgba(ACCENT, .2)}; color: #f1f1f6; }}
QListWidget#grid::item {{ padding: 12px 4px; margin: 4px; background: #121223; }}
QListWidget#grid::item:hover {{ background: #19192d; }}
QListWidget#grid::item:selected {{ background: {rgba(ACCENT, .24)}; }}

QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: #24243b; min-height: 30px; border-radius: 3px; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: #24243b; min-width: 30px; border-radius: 3px; }}
QScrollBar::handle:hover {{ background: #4a4b66; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: none; }}

QCheckBox, QRadioButton {{ spacing: 10px; background: transparent; }}
QCheckBox::indicator, QRadioButton::indicator {{ width: 15px; height: 15px; border: 1px solid #4a4b66; border-radius: 4px; background: #07070f; }}
QRadioButton::indicator {{ border-radius: 8px; }}
QCheckBox::indicator:hover, QCheckBox:focus::indicator, QRadioButton::indicator:hover {{ border-color: {hi}; }}
QCheckBox::indicator:checked {{ border-color: {ac}; background: {ac}; image: url("{assets}/marca.svg"); }}
QRadioButton::indicator:checked {{ border: 5px solid {ac}; width: 7px; height: 7px; background: #ffffff; }}

QProgressBar {{ background: #07070f; border: none; border-radius: 5px; text-align: center; }}
QProgressBar::chunk {{ background: {ac}; border-radius: 5px; }}

QMenu {{ background: #121223; border: 1px solid #24243b; border-radius: 5px; padding: 6px; }}
QMenu::item {{ padding: 7px 22px; border-radius: 4px; }}
QMenu::item:selected {{ background: {rgba(ACCENT, .24)}; }}
QMenu::item:disabled {{ color: #5f6076; }}
QMenu::separator {{ height: 1px; background: #24243b; margin: 5px 8px; }}
QToolTip {{ background: #07070f; border: 1px solid #24243b; color: #f1f1f6; padding: 6px; }}

QLabel {{ background: transparent; }}
QLabel#muted {{ color: #a9aabd; }}
QLabel#dim {{ color: #818298; }}
QLabel#accent {{ color: {hi}; font-weight: 700; }}
QLabel#error {{ color: {err}; font-weight: 700; }}
QLabel#section {{ color: #f1f1f6; font-size: 15px; font-weight: 700; }}

QPlainTextEdit {{ background: #07070f; border: 1px solid #19192d; border-radius: 5px; }}
QPlainTextEdit#console {{
  font-family: "{mono}"; font-size: 13px; background: #07070f; border: none; border-radius: 0; color: #a9aabd;
  selection-background-color: {ac}; selection-color: #ffffff;
}}
QFrame#consoleBar {{ background: #07070f; border-top: 1px solid #19192d; border-bottom: 1px solid #19192d; }}
QSplitter::handle {{ background: #19192d; }}
QDialogButtonBox QPushButton {{ min-width: 110px; }}
"""


def qss(css: str) -> str:
    """Estilo extra de um app: @accent, @accent-hi e @accent-soft viram o azul da Central (use @accent-hi em texto)."""
    return css.replace("@accent-soft", rgba(ACCENT, .2)).replace("@accent-hi", ACCENT_HI.name()).replace("@accent", ACCENT.name())


def toast_style() -> str:
    """Aviso que aparece por cima da janela e some sozinho."""
    return ("background: #19192d; border: 1px solid #3a3b58; border-radius: 6px; padding: 10px 18px;"
            " color: #f1f1f6;")


def font(role: str, px: int, bold: bool = False) -> QFont:
    f = QFont(FONTS[role])
    f.setPixelSize(px)
    if role == "brand" and not bold:
        f.setWeight(QFont.Light)
    else:
        f.setBold(bold)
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
    """O ícone do app: assets/arasaka-<app>.svg (ou a da Central)."""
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
def relief(p: QPainter, r: QRectF, phase: float, amp: float = 1.0, step: int = 9):
    """Relevo de pontos, o mesmo da tela inicial da Central: ondas lentas, mais claras na crista."""
    p.save()
    p.setPen(Qt.NoPen)
    rows = max(1, int(r.height() / step))
    for j in range(rows):
        depth = j / rows
        for i in range(int(r.width() / step) + 1):
            u = i * .23
            z = math.sin(u + phase * .5 + j * .31) * .6 + math.sin(u * .37 - phase * .3 + j * .53) * .4
            k = (z + 1) / 2
            p.setBrush(fade(mix(ACCENT, INFO, k * k), (.10 + .75 * k * k) * (.25 + .75 * depth) * min(1, i / 14)))
            d = .7 + .9 * k
            p.drawEllipse(QPointF(r.left() + i * step, r.top() + j * step - z * amp * 7), d, d)
    p.restore()


class Living(QWidget):
    """Peça que se mexe devagar. fx.py chama step() enquanto a janela está à vista e o Movimento está ligado."""

    phase = 0.0

    def step(self, dt: float):
        self.phase += dt
        self.update()


# ================================================================ peças de tela
class Panel(QFrame):
    """Cartão: superfície lisa com uma linha fina em volta."""

    def __init__(self, radius=8, border=LINE, fill=BG2, parent=None):
        super().__init__(parent)
        self.radius, self.border, self.fill = radius, border, fill

    def set_border(self, c: QColor):
        self.border = c
        self.update()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setBrush(self.fill)
        p.setPen(QPen(self.border, 1))
        p.drawRoundedRect(QRectF(self.rect()).adjusted(.5, .5, -.5, -.5), self.radius, self.radius)


class Header(QWidget):
    """Título da página e uma frase embaixo."""

    def __init__(self, title: str, subtitle: str = "", note: str = ""):
        super().__init__()
        self.title, self.subtitle, self.note = title, subtitle, note
        self.setMinimumHeight(80)
        self.setAccessibleName(title)
        self.setAccessibleDescription(subtitle)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w = self.width()
        note_w = 0
        if self.note:
            p.setFont(font("ui", 13))
            p.setPen(MUTED)
            note_w = p.fontMetrics().horizontalAdvance(self.note) + 20
            p.drawText(QRectF(0, 14, w, 24), Qt.AlignRight | Qt.AlignVCenter, self.note)
        p.setFont(font("brand", 32))
        p.setPen(FG)
        p.drawText(QRectF(0, 0, w - note_w, 46), Qt.AlignLeft | Qt.AlignVCenter,
                   p.fontMetrics().elidedText(self.title, Qt.ElideRight, int(w - note_w)))
        p.setFont(font("ui", 14))
        p.setPen(SOFT)
        p.drawText(QRectF(0, 48, w, 22), Qt.AlignLeft | Qt.AlignVCenter,
                   p.fontMetrics().elidedText(self.subtitle, Qt.ElideRight, w))


class Indicator(QWidget):
    """Ponto de estado: parado quando está tudo certo, piscando devagar quando falta algo."""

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
        p.setPen(Qt.NoPen)
        p.setBrush(c if self.bright else mix(c, BG2, .5))
        p.drawEllipse(QPointF(8, 8), 4, 4)


class StatusCard(Panel):
    def __init__(self, check, on_fix):
        super().__init__()
        self.setMinimumHeight(104)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(18, 14, 18, 14)
        top = QHBoxLayout()
        self.ind = Indicator(check.ok)
        top.addWidget(self.ind)
        top.addWidget(label(check.title, bold=True))
        top.addStretch()
        top.addWidget(label("Pronto" if check.ok else ("Opcional" if check.optional else "Falta instalar"),
                            "muted" if check.ok or check.optional else "error", size=13))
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
    """Faixa de destaque: o título e o estado à esquerda, o relevo de pontos à direita."""

    def __init__(self, title: str, kicker: str):
        super().__init__()
        self.title, self.kicker = title, kicker
        self.status = ""
        self.ok = True
        self.setMinimumHeight(170)

    def set_status(self, text: str, ok: bool):
        self.status, self.ok = text, ok
        self.setAccessibleName(f"{self.title}: {text}")
        self.update()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        p.setBrush(BG0)
        p.setPen(QPen(LINE, 1))
        p.drawRoundedRect(QRectF(.5, .5, w - 1, h - 1), 8, 8)
        x0 = max(330, w * .45)
        if w - x0 > 80:
            p.save()
            p.setClipRect(QRectF(1, 1, w - 2, h - 2))
            relief(p, QRectF(x0, 26, w - x0, h - 34), self.phase)
            p.restore()
        p.setFont(font("ui", 14))
        p.setPen(SOFT)
        p.drawText(QRectF(26, h / 2 - 62, w - 46, 22), Qt.AlignLeft | Qt.AlignVCenter, self.kicker)
        p.setFont(font("brand", 40))
        p.setPen(FG)
        p.drawText(QRectF(26, h / 2 - 40, w - 46, 56), Qt.AlignLeft | Qt.AlignVCenter, self.title)
        p.setPen(Qt.NoPen)
        p.setBrush(OK if self.ok else ERR)
        p.drawEllipse(QPointF(30, h / 2 + 37), 4, 4)
        p.setFont(font("ui", 14))
        p.setPen(FG)
        p.drawText(QRectF(43, h / 2 + 25, w - 60, 24), Qt.AlignLeft | Qt.AlignVCenter, self.status)


class SidebarBrand(QWidget):
    """O ícone e o nome do app no alto da barra lateral."""

    def __init__(self, name: str = NAME):
        super().__init__()
        self.name = name
        self.setFixedHeight(68)
        self.setAccessibleName(name)
        self.logo = logo_pixmap(28)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        p.drawPixmap(QPointF(20, 20), self.logo)
        p.setFont(font("ui", 15, bold=True))
        p.setPen(FG)
        w = self.width() - 68
        p.drawText(QRectF(58, 20, w, 28), Qt.AlignLeft | Qt.AlignVCenter, p.fontMetrics().elidedText(self.name, Qt.ElideRight, w))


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
