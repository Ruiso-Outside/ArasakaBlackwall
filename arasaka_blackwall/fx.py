"""
Movimento e luz dos apps Qt: a mesma calma do lago da Central.

    from . import fx
    fx.install(win, name="Âmbar", icon=ASSETS / "arasaka-relic.svg")

O que entra na janela:
  - as peças do kit que sabem se mexer (lanterna da barra lateral, linha de água dos títulos) ganham vida;
  - ao abrir, a lanterna do app acende sobre o lago e a janela aparece (clique ou tecla pula);
  - uma faixa de água no rodapé, com vaga-lumes, a hora, o que o app quiser contar e o botão Movimento.

Só visual: não mexe em nada do app. A escolha do Movimento fica salva (QSettings "Arasaka/fx"); ARASAKA_FX=0 desliga
tudo. Com a janela escondida, minimizada ou sem foco, nada é redesenhado, para não gastar processador.
"""
from __future__ import annotations

import math
import os
import random
from pathlib import Path

from PySide6.QtCore import QElapsedTimer, QEvent, QObject, QPointF, QRectF, QSettings, Qt, QTime, QTimer
from PySide6.QtGui import QIcon, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import QVBoxLayout, QWidget

from .kit import ACCENT, BG0, BG1, FG, LINE, MUTED, SOFT, Living, fade, font, glow, mix, ripple


def _settings() -> QSettings:
    return QSettings("Arasaka", "fx")


def enabled() -> bool:
    if os.environ.get("ARASAKA_FX", "1") == "0":
        return False
    return _settings().value("on", True, bool)


# ---------------------------------------------------------------- brisa
class Breeze(QObject):
    """Um relógio só para todas as peças vivas da janela."""

    def __init__(self, win: QWidget):
        super().__init__(win)
        self.win = win
        self._clock = QElapsedTimer()
        self._t = QTimer(self, interval=66, timeout=self._blow)
        self.set_on(True)

    def set_on(self, on: bool):
        if on:
            self._clock.start()
            self._t.start()
        else:
            self._t.stop()

    def _blow(self):
        dt = min(.2, self._clock.restart() / 1000)
        if self.win.isVisible() and not self.win.isMinimized() and self.win.isActiveWindow():
            for w in self.win.findChildren(Living):
                if w.isVisible():
                    w.step(dt)


# ---------------------------------------------------------------- abertura
class Dawn(QWidget):
    """Abertura: a noite no lago, a lanterna acende, o nome aparece e a janela surge por baixo (cerca de 1,6 s)."""

    LIT, HOLD, OUT = .7, .5, .4

    def __init__(self, win: QWidget, name: str, icon: Path | None):
        super().__init__(win)
        self.name = name
        self.logo = QIcon(str(icon)).pixmap(180, 180) if icon and Path(icon).exists() else None
        self.leaving = 0.0
        self.stars = [(random.random(), random.random() * .5, random.uniform(.6, 1.5)) for _ in range(46)]
        self.setGeometry(win.rect())
        win.installEventFilter(self)
        self.raise_()
        self.show()
        self.setFocus()
        self._clock = QElapsedTimer()
        self._clock.start()
        self._t = QTimer(self, interval=33, timeout=self._step)
        self._t.start()

    def eventFilter(self, obj, ev):
        if obj is self.parent() and ev.type() == QEvent.Resize:
            self.setGeometry(self.parent().rect())
        return False

    def _step(self):
        t = self._clock.elapsed() / 1000
        if not self.leaving and t > self.LIT + self.HOLD:
            self.leaving = t
        if self.leaving and t - self.leaving >= self.OUT:
            self._t.stop()
            self.parent().removeEventFilter(self)
            self.deleteLater()
            return
        self.update()

    def finish(self):
        self.leaving = self.leaving or max(.001, self._clock.elapsed() / 1000)

    def mousePressEvent(self, _e):
        self.finish()

    def keyPressEvent(self, _e):
        self.finish()

    def paintEvent(self, _e):
        t = self._clock.elapsed() / 1000
        lit = min(1, t / self.LIT)
        lit = lit * lit * (3 - 2 * lit)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        if self.leaving:
            p.setOpacity(max(0, 1 - (t - self.leaving) / self.OUT))
        w, h = self.width(), self.height()
        shore = h * .66
        sky = QLinearGradient(0, 0, 0, shore)
        sky.setColorAt(0, mix(BG0, BG0.darker(170), .8))
        sky.setColorAt(1, mix(BG1, ACCENT, .16 * lit))
        p.fillRect(QRectF(0, 0, w, shore), sky)
        water = QLinearGradient(0, shore, 0, h)
        water.setColorAt(0, BG0)
        water.setColorAt(1, BG0.darker(150))
        p.fillRect(QRectF(0, shore, w, h - shore), water)
        p.setPen(Qt.NoPen)
        p.setBrush(fade(FG, .5))
        for x, y, r in self.stars:
            p.drawEllipse(QPointF(x * w, y * h), r, r)
        cx, cy = w / 2, shore - 96 - 6 * lit
        glow(p, cx, cy, 330, ACCENT, .55 * lit)
        for i in range(8):
            half = (64 - i * 6) + 6 * math.sin(t * 3 + i)
            p.setPen(QPen(fade(ACCENT, (.55 - i * .06) * lit), 3, Qt.SolidLine, Qt.RoundCap))
            p.drawLine(QPointF(cx - half, shore + 16 + i * 13), QPointF(cx + half, shore + 16 + i * 13))
        if self.logo:
            base = p.opacity()
            p.setOpacity(base * (.3 + .7 * lit))
            p.drawPixmap(QPointF(cx - 90, cy - 90), self.logo)
            p.setOpacity(base)
        p.setFont(font("brand", 44, italic=True))
        p.setPen(fade(FG, lit))
        p.drawText(QRectF(0, max(16, cy - 178), w, 60), Qt.AlignCenter, self.name)


# ---------------------------------------------------------------- faixa de água
class WaterLine(Living):
    """Rodapé: a hora, o que o app contar em extra() e o botão Movimento, com vaga-lumes sobre a água."""

    H = 30

    def __init__(self, ctl: "_FX", extra=None):
        super().__init__()
        self.ctl, self.extra = ctl, extra
        self.setFixedHeight(self.H)
        self.flies = [(random.random(), random.uniform(.25, .7), random.uniform(.4, 1)) for _ in range(7)]
        self.toggle_rect = QRectF()
        self.setMouseTracking(True)
        self._clock = QTimer(self, interval=1000, timeout=self.update)
        self._clock.start()

    def mousePressEvent(self, e):
        if self.toggle_rect.contains(e.position()):
            self.ctl.set_on(not self.ctl.on)

    def mouseMoveEvent(self, e):
        self.setCursor(Qt.PointingHandCursor if self.toggle_rect.contains(e.position()) else Qt.ArrowCursor)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        p.fillRect(self.rect(), BG0)
        ripple(p, 0, w, 4, LINE, 1, self.phase * .9, 1.6, 90)
        ripple(p, 0, w * .7, 7, ACCENT, .35, 2 - self.phase * .7, 1.8, 130)
        p.setFont(font("ui", 14))
        fm = p.fontMetrics()
        box = QRectF(0, 5, w, h - 5)
        x = 18.0

        def item(name, value):
            nonlocal x
            if name:
                p.setPen(MUTED)
                p.drawText(box.adjusted(x, 0, 0, 0), Qt.AlignVCenter | Qt.AlignLeft, name)
                x += fm.horizontalAdvance(name) + 6
            p.setPen(SOFT)
            p.drawText(box.adjusted(x, 0, 0, 0), Qt.AlignVCenter | Qt.AlignLeft, value)
            x += fm.horizontalAdvance(value) + 22

        item("", QTime.currentTime().toString("HH:mm"))
        if self.extra:
            try:
                for k, v in self.extra():
                    item(k, v)
            except Exception:  # noqa: BLE001  (o rodapé nunca derruba o app)
                pass
        text = "Movimento"
        tw = fm.horizontalAdvance(text)
        self.toggle_rect = QRectF(w - tw - 46, 4, tw + 46, h - 4)
        p.setPen(SOFT if self.ctl.on else MUTED)
        p.drawText(self.toggle_rect.adjusted(24, 1, 0, 0), Qt.AlignVCenter | Qt.AlignLeft, text)
        cx, cy = self.toggle_rect.left() + 12, box.center().y()
        if self.ctl.on:
            glow(p, cx, cy, 11, ACCENT, .7)
        p.setPen(QPen(ACCENT if self.ctl.on else MUTED, 1.2))
        p.setBrush(ACCENT if self.ctl.on else Qt.NoBrush)
        p.drawEllipse(QPointF(cx, cy), 4, 4)
        room = self.toggle_rect.left() - x - 30
        if self.ctl.on and room > 60:
            for i, (fx_, fy, s) in enumerate(self.flies):
                px = x + ((fx_ + self.phase * .006 * s) % 1) * room
                py = 6 + fy * (h - 10) + 2.5 * math.sin(self.phase * s + i)
                shine = .5 + .5 * math.sin(self.phase * 1.1 * s + i * 1.7)
                glow(p, px, py, 7, ACCENT, .55 * shine)
                p.setPen(Qt.NoPen)
                p.setBrush(fade(FG, .75 * shine))
                p.drawEllipse(QPointF(px, py), 1.2, 1.2)


# ---------------------------------------------------------------- instalação
class _FX(QObject):
    def __init__(self, win, name, icon, extra, boot):
        super().__init__(win)
        self.win = win
        self.on = enabled()
        # faixa de água: embaixo do conteúdo (não usa o statusBar do app, que mostra mensagens)
        old = win.centralWidget()
        self.strip = None
        if old is not None:
            box = QWidget()
            lay = QVBoxLayout(box)
            lay.setContentsMargins(0, 0, 0, 0)
            lay.setSpacing(0)
            win.takeCentralWidget()
            lay.addWidget(old, 1)
            self.strip = WaterLine(self, extra)
            lay.addWidget(self.strip)
            win.setCentralWidget(box)
        self.breeze = Breeze(win)
        self.apply()
        if boot and self.on and os.environ.get("ARASAKA_FX_BOOT", "1") != "0":
            Dawn(win, name, icon)

    def set_on(self, on: bool):
        self.on = on
        _settings().setValue("on", on)
        self.apply()

    def apply(self):
        self.breeze.set_on(self.on)
        if self.strip:
            self.strip.update()


def install(win, *, name: str, icon: Path | str | None = None, extra=None, boot: bool = True):
    """Dá vida a uma QMainWindow já montada. extra: função que devolve [(rótulo, valor)] para o rodapé."""
    if os.environ.get("ARASAKA_FX", "1") == "0":
        return None
    fx = _FX(win, name, Path(icon) if icon else None, extra, boot)
    win._fx = fx
    return fx
