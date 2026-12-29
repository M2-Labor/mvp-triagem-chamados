/* Cliente mínimo do MVP: envia chamado e lista o resultado via API. */

async function carregarChamados() {
  const resposta = await fetch("/api/chamados");
  const dados = await resposta.json();
  const lista = document.getElementById("lista");
  if (!lista) return;
  lista.innerHTML = "";
  for (const c of dados.chamados) {
    const item = document.createElement("li");
    item.textContent = `#${c.id} [${c.area}/${c.prioridade}] ${c.texto}`;
    lista.appendChild(item);
  }
}

if (typeof document !== "undefined") {
  const form = document.getElementById("form");
  const msg = document.getElementById("msg");
  if (form && msg) {
    form.addEventListener("submit", async (evento) => {
      evento.preventDefault();
      const texto = document.getElementById("texto").value;
      const resposta = await fetch("/api/chamados", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ texto }),
      });
      if (!resposta.ok) {
        msg.textContent = "Falha ao enviar";
        return;
      }
      msg.textContent = "Chamado criado";
      form.reset();
      await carregarChamados();
    });
    carregarChamados();
  }
}
