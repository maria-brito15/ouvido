#!/usr/bin/env python3
"""Ouvido: aplicativo de desktop que identifica a música que está saindo do PC."""

import asyncio
import getpass
import json
import logging
import os
import sys
import threading
import time
from pathlib import Path

from PySide6.QtCore import QEvent, QPointF, QRectF, QSettings, QStandardPaths, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import (QAction, QColor, QDesktopServices, QIcon, QLinearGradient, QPainter,
                           QPainterPath, QPen, QPixmap)
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import (QAbstractButton, QApplication, QDialog, QDialogButtonBox, QHBoxLayout, QLabel,
                               QLineEdit, QListWidget, QMenu, QProgressBar, QPushButton,
                               QSystemTrayIcon, QVBoxLayout, QWidget)

import ouvido

PAUSA_MODO_JOGO = 8000  # ms entre uma escuta e outra

TEMAS = {
    "claro": dict(fundo="#fff0f6", painel="#ffffff", borda="#f8c8dc", texto="#4a1d33", suave="#8f5873",
                  realce="#b8246b", forte="#d6337c", apagado="#e9b6cd", botao="#ffdcea",
                  marcado="#f9a8c9", icone="#7a2049", selecao="#ffd3e6"),
    "escuro": dict(fundo="#1f111a", painel="#2b1824", borda="#4d2a40", texto="#ffeaf4", suave="#c99ab2",
                   realce="#ff9ecb", forte="#e0548f", apagado="#6e4459", botao="#3a2031",
                   marcado="#8a3560", icone="#ffd9ea", selecao="#55283f"),
}
TEMA = dict(TEMAS["escuro"])  # cores em uso; os widgets desenhados à mão leem daqui

ESTILO = """
QWidget {{ background: {fundo}; color: {texto}; font-size: 14px; }}
QLabel {{ background: transparent; }}
QLabel#marca {{ color: {realce}; font-size: 12px; font-weight: 800; letter-spacing: 3px; }}
QLabel#suave {{ color: {suave}; font-size: 12px; }}
QLabel#musica {{ font-size: 21px; font-weight: 800; }}
QLabel#artista {{ color: {realce}; font-weight: 600; }}
QPushButton {{ background: {botao}; border: 1px solid {borda}; border-radius: 8px; padding: 6px 12px; }}
QPushButton:hover, QPushButton:focus {{ border-color: {forte}; }}
QLineEdit {{ background: {painel}; border: 1px solid {borda}; border-radius: 6px; padding: 5px; }}
QProgressBar {{ background: {borda}; border: 0; border-radius: 2px; max-height: 4px; }}
QProgressBar::chunk {{ background: {forte}; border-radius: 2px; }}
QListWidget {{ background: {painel}; border: 1px solid {borda}; border-radius: 12px; padding: 4px; }}
QListWidget::item {{ padding: 8px 10px; border-radius: 8px; }}
QListWidget::item:selected {{ background: {selecao}; color: {texto}; }}
QMenu {{ background: {painel}; border: 1px solid {borda}; }}
QMenu::item:selected {{ background: {selecao}; }}
"""


def aplicar_tema(nome):
    TEMA.clear()
    TEMA.update(TEMAS[nome])
    app = QApplication.instance()
    app.setStyleSheet(ESTILO.format(**TEMA))
    for widget in app.allWidgets():
        widget.update()


def preferencias():
    return QSettings(str(arquivo_config().with_name("preferencias.ini")), QSettings.IniFormat)


def tema_inicial():
    salvo = preferencias().value("tema")
    if salvo in TEMAS:
        return salvo
    return "claro" if QApplication.styleHints().colorScheme() == Qt.ColorScheme.Light else "escuro"


class Disco(QWidget):
    """Vinil com a capa no rótulo; gira enquanto o app escuta."""

    def __init__(self):
        super().__init__()
        self.setFixedSize(240, 240)
        self.capa = QPixmap()
        self.angulo = 0.0
        self.relogio = QTimer(self, interval=33)
        self.relogio.timeout.connect(self.girar)

    def girar(self):
        self.angulo = (self.angulo + 4) % 360
        self.update()

    def definir_capa(self, dados):
        imagem = QPixmap()
        if dados:
            imagem.loadFromData(dados)
        self.capa = imagem
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
        p.translate(120, 120)
        p.rotate(self.angulo)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#1c0f17"))
        p.drawEllipse(QPointF(0, 0), 118, 118)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor("#3d2331"), 1))
        for raio in range(66, 114, 6):
            p.drawEllipse(QPointF(0, 0), raio, raio)
        p.setPen(QPen(QColor(255, 255, 255, 45), 3, Qt.SolidLine, Qt.RoundCap))
        for inicio in (30, 210):  # reflexos, para o giro aparecer
            p.drawArc(QRectF(-100, -100, 200, 200), inicio * 16, 35 * 16)
        rotulo_disco = QPainterPath()
        rotulo_disco.addEllipse(QPointF(0, 0), 58, 58)
        p.setClipPath(rotulo_disco)
        if self.capa.isNull():
            cor = QLinearGradient(-58, -58, 58, 58)
            cor.setColorAt(0, QColor("#ffc2dd"))
            cor.setColorAt(1, QColor("#e0548f"))
            p.fillRect(QRectF(-58, -58, 116, 116), cor)
        else:
            p.drawPixmap(QRectF(-58, -58, 116, 116), self.capa, QRectF(self.capa.rect()))
        p.setClipping(False)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(TEMA["fundo"]))
        p.drawEllipse(QPointF(0, 0), 6, 6)


class Controle(QAbstractButton):
    """Botão redondo do player, com o ícone desenhado (não depende de fonte)."""

    def __init__(self, icone, nome, tamanho=44, destaque=False, marcavel=False):
        super().__init__()
        self.icone, self.destaque = icone, destaque
        self.setFixedSize(tamanho, tamanho)
        self.setCheckable(marcavel)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setAccessibleName(nome)
        self.setToolTip(nome)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        lado = self.width()
        if self.destaque:
            fundo = QColor(TEMA["forte" if self.isEnabled() else "apagado"])
        else:
            fundo = QColor(TEMA["marcado" if self.isChecked() else "botao"])
        ativo = self.hasFocus() or self.underMouse()
        p.setBrush(fundo)
        p.setPen(QPen(QColor(TEMA["texto"]), 2) if ativo else Qt.NoPen)
        p.drawEllipse(QRectF(1, 1, lado - 2, lado - 2))
        p.translate(lado / 2, lado / 2)
        p.scale(lado / 44, lado / 44)
        if self.destaque:
            cor = QColor("#ffffff")
        else:
            cor = QColor(TEMA["icone" if self.isEnabled() else "apagado"])
        p.setPen(Qt.NoPen)
        p.setBrush(cor)
        if self.icone == "ouvir":
            for i, altura in enumerate((8, 18, 13, 20, 9)):
                p.drawRoundedRect(QRectF(-11 + i * 5, -altura / 2, 3, altura), 1.5, 1.5)
        elif self.icone in ("anterior", "proxima"):
            if self.icone == "anterior":
                p.scale(-1, 1)
            p.drawPolygon([QPointF(-7, -8), QPointF(5, 0), QPointF(-7, 8)])
            p.drawRect(QRectF(5, -8, 3, 16))
        else:
            p.setBrush(Qt.NoBrush)
            p.setPen(QPen(cor, 2.2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            if self.icone == "jogo":  # setas em círculo, como o "repetir" dos players
                p.drawArc(QRectF(-9, -9, 18, 18), 30 * 16, 140 * 16)
                p.drawArc(QRectF(-9, -9, 18, 18), 210 * 16, 140 * 16)
                p.drawPolyline([QPointF(9, -10), QPointF(8, -4), QPointF(2, -5)])
                p.drawPolyline([QPointF(-9, 10), QPointF(-8, 4), QPointF(-2, 5)])
            else:  # link externo
                p.drawPolyline([QPointF(-2, -7), QPointF(-8, -7), QPointF(-8, 8),
                                QPointF(7, 8), QPointF(7, 2)])
                p.drawLine(QPointF(-1, 1), QPointF(8, -8))
                p.drawPolyline([QPointF(2, -8), QPointF(8, -8), QPointF(8, -2)])


def rotulo(texto, nome=None):
    """QLabel só com texto puro: nomes vindos da internet nunca viram HTML."""
    r = QLabel()
    r.setTextFormat(Qt.PlainText)
    r.setText(str(texto or ""))
    r.setWordWrap(True)
    r.setAlignment(Qt.AlignCenter)
    if nome:
        r.setObjectName(nome)
    return r


def botao_link(texto, url):
    b = QPushButton(texto.replace("&", "&&"))
    b.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(url)))
    return b


def desenhar_icone():
    return QIcon(str(ouvido.PASTA / "recursos" / "ouvido.png"))


def arquivo_config():
    pasta = Path(QStandardPaths.writableLocation(QStandardPaths.GenericConfigLocation)) / "ouvido"
    return pasta / ".env"


def salvar_chave(chave, caminho):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(f"GEMINI_API_KEY={chave}\n", encoding="utf-8")
    caminho.chmod(0o600)


EXPLICACAO_IA = (
    "Você não precisa disso para usar o Ouvido: quem identifica as músicas é o Shazam.\n\n"
    "Se quiser, a IA (Gemini, do Google) dá um palpite quando o Shazam não reconhece. "
    "Para isso, cole aqui a sua própria chave. Ela fica salva só neste computador.\n\n"
    "Com a IA ligada, o trecho de áudio é enviado ao Google. Deixe vazio para desligar."
)


class DialogoIA(QDialog):
    def __init__(self, pai=None):
        super().__init__(pai)
        self.setWindowTitle("IA (opcional)")
        self.setFixedWidth(340)
        coluna = QVBoxLayout(self)
        coluna.setSpacing(10)
        coluna.addWidget(rotulo(EXPLICACAO_IA))
        coluna.addWidget(botao_link("Criar chave no Google AI Studio",
                                    "https://aistudio.google.com/apikey"))
        self.campo = QLineEdit(os.environ.get("GEMINI_API_KEY", ""))
        self.campo.setEchoMode(QLineEdit.Password)
        self.campo.setPlaceholderText("Cole a chave aqui")
        self.campo.setAccessibleName("Chave da IA")
        coluna.addWidget(self.campo)
        botoes = QDialogButtonBox()
        botoes.addButton("Salvar", QDialogButtonBox.AcceptRole)
        botoes.addButton("Cancelar", QDialogButtonBox.RejectRole)
        botoes.accepted.connect(self.accept)
        botoes.rejected.connect(self.reject)
        coluna.addWidget(botoes)


class Janela(QWidget):
    pronto = Signal(dict, bool)  # resultado, veio do modo jogo

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Ouvido")
        self.setWindowIcon(desenhar_icone())
        self.setFixedWidth(380)
        self.resize(380, 720)
        self.ocupado = False
        self.saindo = False
        self.ultima = None
        self.faixas = []  # playlist da sessão
        self.link = None
        self.inicio = 0.0

        coluna = QVBoxLayout(self)
        coluna.setContentsMargins(22, 14, 22, 16)
        coluna.setSpacing(8)

        topo = QHBoxLayout()
        topo.addWidget(rotulo("OUVIDO", "marca"), alignment=Qt.AlignLeft)
        topo.addStretch()
        self.botao_tema = QPushButton()
        self.botao_tema.clicked.connect(self.trocar_tema)
        topo.addWidget(self.botao_tema)
        configurar = QPushButton("IA (opcional)")
        configurar.clicked.connect(self.pedir_chave)
        topo.addWidget(configurar)
        coluna.addLayout(topo)

        self.disco = Disco()
        coluna.addWidget(self.disco, alignment=Qt.AlignHCenter)
        self.musica = rotulo("Nada identificado ainda", "musica")
        self.artista = rotulo("Toque algo no PC e aperte ouvir", "artista")
        self.album = rotulo("", "suave")
        for r in (self.musica, self.artista, self.album):
            coluna.addWidget(r)

        self.progresso = QProgressBar(textVisible=False, maximum=ouvido.ETAPAS[-1] * 10)
        coluna.addWidget(self.progresso)
        linha = QHBoxLayout()
        self.tempo = rotulo("0:00", "suave")
        linha.addWidget(self.tempo, alignment=Qt.AlignLeft)
        linha.addStretch()
        linha.addWidget(rotulo(f"0:{ouvido.ETAPAS[-1]:02d}", "suave"), alignment=Qt.AlignRight)
        coluna.addLayout(linha)

        controles = QHBoxLayout()
        self.jogo = Controle("jogo", "Modo jogo: avisar quando a música mudar", marcavel=True)
        self.anterior = Controle("anterior", "Faixa anterior da playlist")
        self.botao = Controle("ouvir", "Ouvir", tamanho=68, destaque=True)
        self.proxima = Controle("proxima", "Próxima faixa da playlist")
        self.abrir_link = Controle("link", "Abrir no Shazam")
        for c in (self.jogo, self.anterior, self.botao, self.proxima, self.abrir_link):
            controles.addWidget(c, alignment=Qt.AlignCenter)
        coluna.addLayout(controles)
        self.botao.clicked.connect(lambda: self.ouvir())
        self.jogo.toggled.connect(self.alternar_jogo)
        self.anterior.clicked.connect(lambda: self.pular(-1))
        self.proxima.clicked.connect(lambda: self.pular(1))
        self.abrir_link.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(self.link)))

        self.status = rotulo("", "suave")
        coluna.addWidget(self.status)

        # palpite da IA e links de letras
        self.extras = QVBoxLayout()
        coluna.addLayout(self.extras)

        self.playlist = QListWidget()
        self.playlist.setAccessibleName("Playlist da sessão")
        self.playlist.setMinimumHeight(90)
        self.playlist.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.playlist.setTextElideMode(Qt.ElideRight)
        self.playlist.currentRowChanged.connect(self.tocar_da_lista)
        coluna.addWidget(self.playlist, 1)
        self.estado_ia = rotulo("", "suave")
        coluna.addWidget(self.estado_ia)

        self.relogio_tempo = QTimer(self, interval=100)
        self.relogio_tempo.timeout.connect(self.andar)
        self.relogio_jogo = QTimer(self, singleShot=True, interval=PAUSA_MODO_JOGO)
        self.relogio_jogo.timeout.connect(lambda: self.ouvir(modo_jogo=True))
        self.pronto.connect(self.receber)
        self.bandeja = self.criar_bandeja()
        self.atualizar_navegacao()
        self.atualizar_estado_ia()
        self.tema = tema_inicial()
        self.usar_tema(self.tema)

    def usar_tema(self, nome):
        self.tema = nome
        aplicar_tema(nome)
        self.botao_tema.setText("Modo claro" if nome == "escuro" else "Modo escuro")

    def trocar_tema(self):
        self.usar_tema("claro" if self.tema == "escuro" else "escuro")
        preferencias().setValue("tema", self.tema)

    def escutando(self, sim):
        self.botao.setEnabled(not sim)
        if sim:
            self.inicio = time.monotonic()
            self.relogio_tempo.start()
            self.disco.relogio.start()
        else:
            self.relogio_tempo.stop()
            self.disco.relogio.stop()
            self.progresso.setValue(0)
            self.tempo.setText("0:00")

    def andar(self):
        passado = time.monotonic() - self.inicio
        self.progresso.setValue(min(int(passado * 10), self.progresso.maximum()))
        self.tempo.setText(f"{int(passado) // 60}:{int(passado) % 60:02d}")

    def tocar_da_lista(self, linha):
        if not 0 <= linha < len(self.faixas):
            return
        faixa, imagem = self.faixas[linha]
        self.musica.setText(faixa["titulo"] or "")
        self.artista.setText(faixa["artista"] or "")
        self.album.setText(faixa.get("album") or "")
        self.link = faixa.get("link")
        self.disco.definir_capa(imagem)
        self.limpar_extras()
        self.atualizar_navegacao()

    def pular(self, passo):
        self.playlist.setCurrentRow(self.playlist.currentRow() + passo)

    def atualizar_navegacao(self):
        linha = self.playlist.currentRow()
        self.anterior.setEnabled(linha > 0)
        self.proxima.setEnabled(0 <= linha < len(self.faixas) - 1)
        self.abrir_link.setEnabled(bool(self.link))

    def limpar_extras(self):
        while self.extras.count():
            self.extras.takeAt(0).widget().deleteLater()

    def criar_bandeja(self):
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return None
        bandeja = QSystemTrayIcon(desenhar_icone(), self)
        menu = QMenu(self)
        menu.addAction("Abrir o Ouvido", self.mostrar)
        menu.addAction("Ouvir agora", lambda: self.ouvir())
        acao_jogo = QAction("Modo jogo", menu, checkable=True)
        acao_jogo.toggled.connect(self.jogo.setChecked)
        self.jogo.toggled.connect(acao_jogo.setChecked)
        menu.addAction(acao_jogo)
        menu.addSeparator()
        menu.addAction("Sair", self.sair)
        bandeja.setContextMenu(menu)
        bandeja.setToolTip("Ouvido")
        bandeja.activated.connect(
            lambda motivo: self.mostrar() if motivo == QSystemTrayIcon.Trigger else None)
        bandeja.messageClicked.connect(self.mostrar)
        bandeja.show()
        return bandeja

    def mostrar(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def sair(self):
        self.saindo = True
        QApplication.quit()

    def eventFilter(self, alvo, evento):
        if evento.type() == QEvent.Quit:
            self.saindo = True
        elif evento.type() == QEvent.ApplicationActivate and sys.platform == "darwin":
            if not self.isVisible() and not self.saindo:  # clique no ícone do Dock
                self.mostrar()
        return False

    def closeEvent(self, evento):
        if self.saindo:
            return evento.accept()
        evento.ignore()  # fechar a janela deixa o app em segundo plano
        if self.bandeja:
            self.hide()
            self.bandeja.showMessage("Ouvido continua aberto",
                                     "Ele está na bandeja. Para sair, use o menu do ícone.")
        else:
            self.showMinimized()

    def atualizar_estado_ia(self):
        self.estado_ia.setText(
            "IA ligada: se o Shazam falhar, o áudio vai ao Google"
            if os.environ.get("GEMINI_API_KEY") else "IA desligada (só Shazam)")

    def pedir_chave(self):
        dialogo = DialogoIA(self)
        if dialogo.exec() == QDialog.Accepted:
            chave = dialogo.campo.text().strip()
            salvar_chave(chave, arquivo_config())
            os.environ["GEMINI_API_KEY"] = chave
            self.atualizar_estado_ia()

    def alternar_jogo(self, ligado):
        if ligado:
            self.ultima = None
            self.ouvir(modo_jogo=True)
        else:
            self.relogio_jogo.stop()
            if not self.ocupado:
                self.status.setText("Modo jogo desligado.")

    def ouvir(self, modo_jogo=False):
        if self.ocupado:
            return
        self.ocupado = True
        self.escutando(True)
        self.status.setText("Modo jogo: escutando…" if modo_jogo
                            else "Escutando o som do PC (pode levar mais de um minuto)…")
        threading.Thread(target=self.trabalhar, args=(modo_jogo,), daemon=True).start()

    def trabalhar(self, modo_jogo):
        try:
            resultado = ouvido.identificar(usar_ia=not modo_jogo)
            capa = (resultado.get("faixa") or {}).get("capa")
            if capa:
                try:
                    resultado["imagem"] = ouvido.baixar(capa, prazo=10)
                except Exception as erro:
                    logging.warning("capa: %s", erro)
        except Exception as erro:
            logging.warning("falha: %r", erro)
            resultado = {"status": "erro", "mensagem": str(erro)}
        self.pronto.emit(resultado, modo_jogo)

    def receber(self, resultado, modo_jogo):
        self.ocupado = False
        self.escutando(False)
        if modo_jogo:
            self.receber_no_jogo(resultado)
        else:
            self.exibir(resultado)
        if self.jogo.isChecked():
            self.botao.setEnabled(False)
            self.relogio_jogo.start()

    def receber_no_jogo(self, resultado):
        faixa = resultado.get("faixa")
        if not faixa:
            self.status.setText(resultado.get("mensagem", "Ainda não reconheci."))
            return
        chave = (faixa["titulo"], faixa["artista"])
        if chave != self.ultima:
            self.ultima = chave
            self.exibir(resultado)
            if self.bandeja:
                self.bandeja.showMessage(faixa["titulo"] or "", faixa["artista"] or "",
                                         desenhar_icone())
        self.status.setText("Modo jogo ligado.")

    def exibir(self, r):
        self.limpar_extras()
        if r["status"] == "encontrado":
            faixa = r["faixa"]
            self.faixas.append((faixa, r.get("imagem")))
            self.playlist.addItem(f"{faixa['titulo']}  ·  {faixa['artista']}")
            self.playlist.setCurrentRow(len(self.faixas) - 1)
            self.status.setText("Encontrei!")
        elif r["status"] == "palpite":
            ia = r["ia"]
            self.musica.setText(str(ia.get("titulo") or "Música não identificada"))
            self.artista.setText(str(ia.get("artista") or ""))
            self.album.setText(str(ia.get("descricao") or ""))
            self.link = None
            self.disco.definir_capa(None)
            self.playlist.clearSelection()
            self.atualizar_navegacao()
            for m in r["candidatos"]:
                self.extras.addWidget(botao_link(f"{m['titulo']} · {m['artista']}", m["link"]))
            aviso = f"Palpite da IA (confiança {ia.get('confianca') or 'desconhecida'}), pode estar errado."
            self.status.setText(f"{aviso} {r.get('aviso') or ''}".strip())
        else:
            self.status.setText(r.get("mensagem", ""))


def preparar_ambiente():
    # app sem console no Windows não tem saída padrão
    for nome in ("stdout", "stderr"):
        if getattr(sys, nome) is None:
            setattr(sys, nome, open(os.devnull, "w", encoding="utf-8"))
        else:
            getattr(sys, nome).reconfigure(encoding="utf-8", errors="replace")
    if ouvido.CONGELADO and sys.platform != "win32":
        # o PyInstaller muda LD_LIBRARY_PATH; devolve o original para o parec e o navegador
        original = os.environ.pop("LD_LIBRARY_PATH_ORIG", None)
        os.environ.pop("LD_LIBRARY_PATH", None)
        if original:
            os.environ["LD_LIBRARY_PATH"] = original
    logging.basicConfig(format="%(message)s")
    for ruidoso in ("asyncio", "aiohttp_retry"):
        logging.getLogger(ruidoso).setLevel(logging.CRITICAL)


def carregar_chaves():
    ouvido.carregar_env(arquivo_config())
    ouvido.carregar_env()
    ouvido.carregar_env(Path.home() / "ouvido.env")


def main():
    preparar_ambiente()
    if "--terminal" in sys.argv:
        carregar_chaves()
        print(json.dumps(ouvido.identificar(), ensure_ascii=False, indent=2))
        return 0

    app = QApplication(sys.argv)
    app.setApplicationName("Ouvido")
    app.setDesktopFileName("ouvido")
    app.setStyle("Fusion")
    app.setQuitOnLastWindowClosed(False)
    carregar_chaves()

    if "--autoteste" in sys.argv:  # confere o executável depois de montado
        Janela()
        if desenhar_icone().pixmap(32, 32).isNull():
            return 1
        amostra = ouvido.para_wav(os.urandom(ouvido.JANELA * ouvido.TAXA * 2))
        asyncio.run(ouvido.shazam(amostra))
        print("autoteste ok")
        return 0

    # uma cópia só: abrir de novo apenas mostra a janela que está em segundo plano
    nome = f"ouvido-{getpass.getuser()}"
    aviso = QLocalSocket()
    aviso.connectToServer(nome)
    if aviso.waitForConnected(500):
        aviso.write(b"mostrar")
        aviso.waitForBytesWritten(500)
        return 0
    QLocalServer.removeServer(nome)
    canal = QLocalServer()
    canal.setSocketOptions(QLocalServer.UserAccessOption)
    canal.listen(nome)

    janela = Janela()
    app.installEventFilter(janela)
    canal.newConnection.connect(lambda: (canal.nextPendingConnection(), janela.mostrar()))
    if "--segundo-plano" not in sys.argv or not janela.bandeja:
        janela.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
