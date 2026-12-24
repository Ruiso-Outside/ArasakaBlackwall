"""
Movimento dos apps Qt da Central.

    from . import fx
    fx.install(win, name="Backup", icon=ASSETS / "arasaka-relic.svg")

O que entra na janela:
  - as peças do kit que sabem se mexer (o relevo de pontos do destaque) ganham vida;
  - ao abrir, o ícone e o nome aparecem por um instante e a janela surge (clique ou tecla pula);
  - um rodapé fino com a hora, o que o app quiser contar e o botão Movimento.

Só visual: não mexe em nada do app. A escolha do Movimento fica salva (QSettings "Arasaka/fx"); ARASAKA_FX=0 desliga
tudo. Com a janela escondida, minimizada ou sem foco, nada é redesenhado, para não gastar processador.
"""
from __future__ import annotations

import os
from pathlib import Path

from PySide6.QtCore import QElapsedTimer, QEvent, QObject, QPointF, QRectF, QSettings, Qt, QTime, QTimer
from PySide6.QtGui import QIcon, QPainter, QPen
from PySide6.QtWidgets import QVBoxLayout, QWidget

from .kit import ACCENT_HI, BG0, FG, LINE, MUTED, SOFT, Living, font


def _settings() -> QSettings:
    return QSettings("Arasaka", "fx")


def enabled() -> bool:
    if os.environ.get("ARASAKA_FX", "1") == "0":
        return False
    return _settings().value("on", True, bool)


# ---------------------------------------------------------------- relógio
class Ticker(QObject):
    """Um relógio só para todas as peças vivas da janela."""

    def __init__(self, win: QWidget):
        super().__init__(win)
        self.win = win
        self._clock = QElapsedTimer()
        self._t = QTimer(self, interval=66, timeout=self._tick)
        self.set_on(True)

    def set_on(self, on: bool):
        if on:
            self._clock.start()
            self._t.start()
        else:
            self._t.stop()

    def _tick(self):
        dt = min(.2, self._clock.restart() / 1000)
        if self.win.isVisible() and not self.win.isMinimized() and self.win.isActiveWindow():
            for w in self.win.findChildren(Living):
                if w.isVisible():
                    w.step(dt)


# ---------------------------------------------------------------- abertura
class Opening(QWidget):
    """Abertura: o ícone e o nome sobre o fundo escuro, que some e mostra a janela (cerca de 0,8 s)."""

    IN, HOLD, OUT = .2, .3, .3

    def __init__(self, win: QWidget, name: str, icon: Path | None):
        super().__init__(win)
        self.name = name
        self.logo = QIcon(str(icon)).pixmap(72, 72) if icon and Path(icon).exists() else None
        self.leaving = 0.0
        self.setGeometry(win.rect())
        win.installEventFilter(self)
        self.raise_()
        self.show()
        self.setFocus()
        self._clock = QElapsedTimer()
        self._clock.start()
        self._t = QTimer(self, interval=16, timeout=self._step)
        self._t.start()

    def eventFilter(self, obj, ev):
        if obj is self.parent() and ev.type() == QEvent.Resize:
            self.setGeometry(self.parent().rect())
        return False

    def _step(self):
        t = self._clock.elapsed() / 1000
        if not self.leaving and t > self.IN + self.HOLD:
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
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        if self.leaving:
            p.setOpacity(max(0, 1 - (t - self.leaving) / self.OUT))
        p.fillRect(self.rect(), BG0)
        p.setOpacity(p.opacity() * min(1, t / self.IN))
        cx, cy = self.width() / 2, self.height() / 2
        if self.logo:
            p.drawPixmap(QPointF(cx - 36, cy - 66), self.logo)
        p.setFont(font("brand", 30))
        p.setPen(FG)
        p.drawText(QRectF(0, cy + 18, self.width(), 44), Qt.AlignCenter, self.name)


# ---------------------------------------------------------------- rodapé
class Footer(QWidget):
    """Rodapé: a hora, o que o app contar em extra() e o botão Movimento."""

    H = 28

    def __init__(self, ctl: "_FX", extra=None):
        super().__init__()
        self.ctl, self.extra = ctl, extra
        self.setFixedHeight(self.H)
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
        p.setPen(QPen(LINE, 1))
        p.drawLine(QPointF(0, .5), QPointF(w, .5))
        p.setFont(font("ui", 12))
        fm = p.fontMetrics()
        box = QRectF(0, 1, w, h - 1)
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
        self.toggle_rect = QRectF(w - tw - 46, 1, tw + 46, h - 1)
        p.setPen(SOFT if self.ctl.on else MUTED)
        p.drawText(self.toggle_rect.adjusted(24, 0, 0, 0), Qt.AlignVCenter | Qt.AlignLeft, text)
        cx, cy = self.toggle_rect.left() + 12, box.center().y()
        p.setPen(QPen(ACCENT_HI if self.ctl.on else MUTED, 1.2))
        p.setBrush(ACCENT_HI if self.ctl.on else Qt.NoBrush)
        p.drawEllipse(QPointF(cx, cy), 4, 4)


# ---------------------------------------------------------------- instalação
class _FX(QObject):
    def __init__(self, win, name, icon, extra, boot):
        super().__init__(win)
        self.win = win
        self.on = enabled()
        # rodapé: embaixo do conteúdo (não usa o statusBar do app, que mostra mensagens)
        old = win.centralWidget()
        self.strip = None
        if old is not None:
            box = QWidget()
            lay = QVBoxLayout(box)
            lay.setContentsMargins(0, 0, 0, 0)
            lay.setSpacing(0)
            win.takeCentralWidget()
            lay.addWidget(old, 1)
            self.strip = Footer(self, extra)
            lay.addWidget(self.strip)
            win.setCentralWidget(box)
        self.ticker = Ticker(win)
        self.apply()
        if boot and self.on and os.environ.get("ARASAKA_FX_BOOT", "1") != "0":
            Opening(win, name, icon)

    def set_on(self, on: bool):
        self.on = on
        _settings().setValue("on", on)
        self.apply()

    def apply(self):
        self.ticker.set_on(self.on)
        if self.strip:
            self.strip.update()


def install(win, *, name: str, icon: Path | str | None = None, extra=None, boot: bool = True):
    """Liga o movimento, a abertura e o rodapé numa QMainWindow já montada. extra: função que devolve [(rótulo, valor)] para o rodapé."""
    if os.environ.get("ARASAKA_FX", "1") == "0":
        return None
    fx = _FX(win, name, Path(icon) if icon else None, extra, boot)
    win._fx = fx
    return fx
