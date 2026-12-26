import array
import io
import json
import os
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from unittest import mock

import ouvido


def pcm(valor, segundos=ouvido.ETAPAS[-1]):
    return array.array("h", [valor, -valor] * (segundos * ouvido.TAXA // 2)).tobytes()


class Captura:
    taxa = ouvido.TAXA

    def __init__(self, dados):
        self.fluxo = io.BytesIO(dados)

    def ler(self, tamanho):
        dados = self.fluxo.read(tamanho)
        if len(dados) < tamanho:
            raise RuntimeError("A captura de áudio parou.")
        return dados

    def fechar(self):
        pass


def rodar(dados, shazam):
    with mock.patch.object(ouvido, "abrir_captura", return_value=Captura(dados)), \
         mock.patch.object(ouvido, "shazam", shazam):
        return ouvido.identificar()


@mock.patch.dict(os.environ, {"GEMINI_API_KEY": ""})
class Identificar(unittest.TestCase):
    def test_silencio_nao_consulta_servicos(self):
        shazam = mock.AsyncMock()
        self.assertEqual(rodar(pcm(0), shazam)["status"], "silencio")
        shazam.assert_not_called()

    def test_encontrado_na_segunda_tentativa(self):
        shazam = mock.AsyncMock(side_effect=[None, {"titulo": "X"}])
        self.assertEqual(rodar(pcm(5000), shazam)["faixa"], {"titulo": "X"})
        self.assertEqual(shazam.await_count, 2)

    def test_sem_chave(self):
        r = rodar(pcm(5000), mock.AsyncMock(return_value=None))
        self.assertEqual(r["status"], "nao_encontrado")
        self.assertIn("desligada", r["mensagem"])

    def test_modo_jogo_nao_chama_a_ia(self):
        with mock.patch.object(ouvido, "plano_b") as ia, \
             mock.patch.object(ouvido, "abrir_captura", return_value=Captura(pcm(5000))), \
             mock.patch.object(ouvido, "shazam", mock.AsyncMock(return_value=None)):
            self.assertEqual(ouvido.identificar(usar_ia=False)["status"], "nao_encontrado")
        ia.assert_not_called()

    def test_rede_fora(self):
        r = rodar(pcm(5000), mock.AsyncMock(side_effect=OSError("sem rede")))
        self.assertEqual(r["status"], "erro")

    def test_captura_interrompida(self):
        with self.assertRaises(RuntimeError):
            rodar(b"", mock.AsyncMock())

    def test_usa_o_monitor_e_nao_o_microfone(self):
        self.assertIn("--device=@DEFAULT_MONITOR@", ouvido.CAPTURA)


class Windows(unittest.TestCase):
    def test_estereo_vira_mono(self):
        estereo = array.array("h", [100, 300, -100, -300]).tobytes()
        self.assertEqual(array.array("h", ouvido.para_mono(estereo, 2)).tolist(), [200, -200])

    def test_sem_audio_completa_com_silencio(self):
        captura = ouvido.CapturaWindows.__new__(ouvido.CapturaWindows)
        captura.taxa, captura.dados, captura.chegou = 100, bytearray(b"ab"), threading.Condition()
        self.assertEqual(captura.ler(6), b"ab\0\0\0\0")


class PlanoB(unittest.TestCase):
    @mock.patch.dict(os.environ, {"GEMINI_API_KEY": "k"})
    def test_ia_e_letras(self):
        ia = {"titulo": "Imagine", "artista": "John Lennon", "trecho_letra": "imagine all the people"}
        with mock.patch.object(ouvido, "perguntar_ia", return_value=ia), \
             mock.patch.object(ouvido, "buscar_letras", return_value=[{"titulo": "Imagine"}]):
            r = ouvido.plano_b(b"")
        self.assertEqual((r["status"], r["candidatos"][0]["titulo"]), ("palpite", "Imagine"))

    @mock.patch.dict(os.environ, {"GEMINI_API_KEY": "k"})
    def test_ia_responde_lista(self):
        with mock.patch.object(ouvido, "perguntar_ia", return_value=[{"descricao": "x"}]):
            self.assertEqual(ouvido.plano_b(b"")["status"], "palpite")

    @mock.patch.dict(os.environ, {"GEMINI_API_KEY": "k"})
    def test_ia_fora_do_ar(self):
        with mock.patch.object(ouvido, "perguntar_ia", side_effect=OSError("503")):
            self.assertEqual(ouvido.plano_b(b"")["status"], "erro")

    def test_ler_letras(self):
        texto = "LetrasSug(" + json.dumps({"response": {"docs": [
            {"t": "1", "dns": "a"},
            {"t": "2", "dns": "john-lennon", "url": "90", "txt": "Imagine", "art": "John Lennon"},
        ]}}) + ")\n"
        self.assertEqual([m["link"] for m in ouvido.ler_letras(texto)],
                         ["https://www.letras.mus.br/john-lennon/90/"])


class Servidor(unittest.TestCase):
    def test_recusa_outros_sites(self):
        servidor = ThreadingHTTPServer(("127.0.0.1", 0), ouvido.Pagina)
        threading.Thread(target=servidor.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{servidor.server_address[1]}"
        try:
            for cabecalhos, metodo in (({}, "POST"), ({"X-Ouvido": "1", "Host": "mal.example"}, "POST"),
                                       ({"Host": "mal.example"}, "GET")):
                pedido = urllib.request.Request(url + "/api/identificar", method=metodo, headers=cabecalhos)
                with self.assertRaises(urllib.error.HTTPError) as erro:
                    urllib.request.urlopen(pedido, timeout=5)
                self.assertEqual(erro.exception.code, 403)
            with urllib.request.urlopen(url + "/?t=123", timeout=5) as r:
                self.assertIn(b"Ouvido", r.read())
        finally:
            servidor.shutdown()
            servidor.server_close()


if __name__ == "__main__":
    unittest.main()
