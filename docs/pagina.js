// destaca o download do sistema de quem está visitando
const agente = navigator.userAgent;
const so = /mac os/i.test(agente) ? "mac" : /linux/i.test(agente) && !/android/i.test(agente) ? "linux" : "windows";
for (const botao of document.querySelectorAll("[data-so]")) {
  botao.classList.toggle("principal", botao.dataset.so === so);
}
// a captura de tela vem sempre nova
const captura = document.querySelector('img[src="tela.png"]');
captura.src = "tela.png?t=" + Date.now();
