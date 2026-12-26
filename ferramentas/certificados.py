# Roda antes do app no executável de Linux: cada distribuição guarda os certificados num lugar.
import os
import sys

if sys.platform != "win32":
    import certifi

    os.environ.setdefault("SSL_CERT_FILE", certifi.where())
