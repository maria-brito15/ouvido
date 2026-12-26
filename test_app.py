import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QEvent, Qt
from PySide6.QtWidgets import QApplication, QLabel

import app
import ouvido

QT = QApplication.instance() or QApplication([])


def achado(titulo):
    return {"status": "encontrado", "faixa": {"titulo": titulo, "artista": "A", "album": None,
                                              "capa": None, "link": None}}


class Janela(unittest.TestCase):
    def setUp(self):
        self.janela = app.Janela()
        self.janela.bandeja = mock.Mock()

    def textos(self):
        return [r.text() for r in self.janela.findChildren(QLabel)]

    def test_mostra_o_resultado_como_texto_puro(self):
        self.janela.receber(achado("<b>X</b>"), False)
        rotulo = next(r for r in self.janela.findChildren(QLabel) if r.text() == "<b>X</b>")
        self.assertEqual(rotulo.textFormat(), Qt.PlainText)

    def test_anterior_e_proxima_navegam_na_playlist(self):
        for titulo in ("X", "Y"):
            self.janela.receber(achado(titulo), False)
        self.janela.anterior.click()
        self.assertEqual(self.janela.musica.text(), "X")
        self.janela.proxima.click()
        self.assertEqual(self.janela.musica.text(), "Y")

    def test_alterna_e_lembra_o_tema(self):
        with tempfile.TemporaryDirectory() as pasta, \
             mock.patch.object(app, "arquivo_config", return_value=Path(pasta) / ".env"):
            self.janela.usar_tema("escuro")
            self.janela.trocar_tema()
            self.assertEqual(app.tema_inicial(), "claro")
            self.assertIn(app.TEMAS["claro"]["fundo"], QT.styleSheet())

    def test_botao_de_ia_explica_que_e_opcional(self):
        dialogo = app.DialogoIA()
        textos = " ".join(r.text() for r in dialogo.findChildren(QLabel))
        self.assertIn("não precisa", textos)

    def test_sair_pelo_sistema_encerra(self):
        self.janela.eventFilter(QT, QEvent(QEvent.Quit))
        self.assertTrue(self.janela.saindo)

    def test_modo_jogo_notifica_so_quando_muda(self):
        for titulo in ("X", "X", "Y"):
            self.janela.receber(achado(titulo), True)
        self.assertEqual(self.janela.bandeja.showMessage.call_count, 2)

    def test_fechar_esconde_em_vez_de_sair(self):
        self.janela.show()
        self.janela.close()
        self.assertFalse(self.janela.isVisible())
        self.janela.bandeja.showMessage.assert_called_once()

    def test_modo_jogo_nao_usa_ia(self):
        with mock.patch.object(ouvido, "identificar", return_value=achado("X")) as identificar:
            self.janela.trabalhar(True)
        identificar.assert_called_once_with(usar_ia=False)

    def test_erro_vira_mensagem(self):
        with mock.patch.object(ouvido, "identificar", side_effect=RuntimeError("sem parec")):
            self.janela.trabalhar(False)
        self.assertEqual(self.janela.status.text(), "sem parec")

    def test_chave_salva_na_pasta_do_usuario(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "sub" / ".env"
            app.salvar_chave("abc", caminho)
            self.assertEqual(caminho.read_text(), "GEMINI_API_KEY=abc\n")


if __name__ == "__main__":
    unittest.main()
