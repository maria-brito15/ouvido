"""Gera recursos/ouvido.png e ouvido.ico."""
from pathlib import Path

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QGuiApplication, QImage, QLinearGradient, QPainter

app = QGuiApplication([])
imagem = QImage(256, 256, QImage.Format_ARGB32)
imagem.fill(Qt.transparent)
p = QPainter(imagem)
p.setRenderHint(QPainter.Antialiasing)
p.setPen(Qt.NoPen)
cor = QLinearGradient(0, 0, 256, 256)
cor.setColorAt(0, QColor("#ff9ecb"))
cor.setColorAt(1, QColor("#d6337c"))
p.setBrush(cor)
p.drawEllipse(QRectF(8, 8, 240, 240))
p.setBrush(QColor("white"))
for i, altura in enumerate((60, 130, 90, 150, 70)):
    p.drawRoundedRect(QRectF(52 + i * 34, 128 - altura / 2, 18, altura), 9, 9)
p.end()
pasta = Path(__file__).resolve().parent.parent / "recursos"
imagem.save(str(pasta / "ouvido.png"))
imagem.save(str(pasta / "ouvido.ico"))
