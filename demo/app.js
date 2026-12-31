
const caixas = new Map();
const form = document.querySelector('#formulario');
const saida = document.querySelector('#resultado');
form.addEventListener('submit', (evento) => {
  evento.preventDefault();
  const dono = document.querySelector('#dono').value.trim();
  const texto = document.querySelector('#texto').value.trim();
  if (!dono || !texto) return;
  const caixa = caixas.get(dono) || [];
  caixa.push(texto);
  caixas.set(dono, caixa);
  saida.textContent = '';
  const titulo = document.createElement('h2');
  titulo.textContent = `Caixa de ${dono}: ${caixa.length} registro(s)`;
  const lista = document.createElement('ul');
  for (const item of caixa) {
    const li = document.createElement('li');
    li.textContent = item;
    lista.append(li);
  }
  const nota = document.createElement('p');
  nota.textContent = 'Troque o dono e busque: a outra caixa não aparece. É o mesmo desenho do servidor MCP, provado em teste.';
  saida.append(titulo, lista, nota);
});
