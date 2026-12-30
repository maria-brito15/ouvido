const raiz = document.documentElement;
const botaoModo = document.querySelector("#modo");

function guardar(chave, valor) {
  try { localStorage.setItem(chave, valor); } catch { /* navegação privada: só não lembra */ }
}
function atualizar() {
  for (const b of document.querySelectorAll("button[data-tema]")) {
    b.setAttribute("aria-pressed", b.dataset.tema === raiz.dataset.tema);
  }
  botaoModo.textContent = raiz.dataset.modo === "escuro" ? "Modo claro" : "Modo escuro";
}
for (const b of document.querySelectorAll("button[data-tema]")) {
  b.addEventListener("click", () => {
    raiz.dataset.tema = b.dataset.tema;
    guardar("tema", b.dataset.tema);
    atualizar();
  });
}
botaoModo.addEventListener("click", () => {
  raiz.dataset.modo = raiz.dataset.modo === "escuro" ? "claro" : "escuro";
  guardar("modo", raiz.dataset.modo);
  atualizar();
});
atualizar();

// destaca o download do sistema de quem está visitando
const agente = navigator.userAgent;
const so = /mac os/i.test(agente) ? "mac" : /linux/i.test(agente) && !/android/i.test(agente) ? "linux" : "windows";
document.querySelector(`[data-so="${so}"]`).classList.add("principal");

// todo download mostra junto a opção de doar; o clique segue normal e o arquivo baixa
for (const link of document.querySelectorAll('a[href*="/releases/latest/download/"]')) {
  link.addEventListener("click", () => {
    const janela = document.querySelector("#doar");
    if (!janela.open) janela.showModal();
  });
}

// as capturas de tela vêm sempre novas
for (const img of document.querySelectorAll(".moldura img")) {
  img.src += "?t=" + Date.now();
}
