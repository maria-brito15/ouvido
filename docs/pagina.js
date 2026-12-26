// destaca o download do sistema de quem está visitando
const so = /linux/i.test(navigator.userAgent) && !/android/i.test(navigator.userAgent) ? "linux" : "windows";
for (const botao of document.querySelectorAll("[data-so]")) {
  botao.classList.toggle("principal", botao.dataset.so === so);
}
// a captura de tela vem sempre nova
const captura = document.querySelector('img[src="tela.png"]');
captura.src = "tela.png?t=" + Date.now();
