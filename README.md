# Monitor da Reforma Tributária

Agente gratuito que verifica, a cada hora, páginas oficiais da Reforma Tributária do Consumo e lista no painel cada documento novo. Para os resumos, use o botão **Copiar lista** do painel e cole no chat do Claude.

O catálogo de fontes e regras fica no documento "Fontes oficiais — Monitor da Reforma Tributária". As fontes que o agente realmente lê ficam em `configuracao.py`.

## Arquivos

| Arquivo | Para que serve |
| --- | --- |
| `configuracao.py` | Lista de fontes, palavras da Reforma e setores filtrados |
| `verificador.py` | Visita as fontes e grava os documentos novos |
| `.github/workflows/monitor.yml` | Faz o verificador rodar a cada hora |
| `index.html` | O painel |
| `dados.json` | Resultado das verificações (criado pelo agente) |
| `estado.json` | Memória do que o agente já viu (criado pelo agente) |

## Colocar no ar (uma vez só)

1. **Criar o repositório.** No GitHub, clique em **New** (ou acesse github.com/new). Nome: `monitor-reforma-tributaria`. Marque **Public**. Não marque nenhuma outra opção. Clique em **Create repository**.
2. **Enviar os arquivos.** Na página do repositório, clique em **uploading an existing file**. Arraste os cinco arquivos: `configuracao.py`, `verificador.py`, `requirements.txt`, `README.md` e `index.html`. Clique em **Commit changes**.
3. **Criar o agendamento.** A pasta `.github` costuma ficar oculta no computador, então crie esse arquivo pelo site: **Add file → Create new file**. No nome, digite exatamente `.github/workflows/monitor.yml`. Cole o conteúdo do arquivo `monitor.yml` e clique em **Commit changes**.
4. **Liberar a gravação.** **Settings → Actions → General → Workflow permissions**: marque **Read and write permissions** e salve.
5. **Rodar pela primeira vez.** Aba **Actions → Verificar fontes oficiais → Run workflow**. Espere terminar (ícone verde). Rode uma segunda vez: a primeira só registra o que já existe; os avisos começam na segunda.
6. **Ligar o painel.** **Settings → Pages**. Em *Source*, escolha **Deploy from a branch**, depois `main` e `/ (root)`, e clique em **Save**. Em alguns minutos, o painel fica em `https://SEU-USUARIO.github.io/monitor-reforma-tributaria/`.

Depois disso, o agente roda sozinho a cada hora. O GitHub às vezes atrasa execuções agendadas em alguns minutos; isso é normal.

## Incluir ou ligar uma fonte

Em `configuracao.py`, as fontes marcadas como **A CONFIRMAR** estão desligadas porque falta o endereço. Para ligar: abra o arquivo no GitHub, clique no lápis, preencha `"url"` com o endereço da página de índice, troque `"ativo": False` por `"ativo": True` e clique em **Commit changes**.

## Se algo der errado

- **Fonte com ponto vermelho no painel:** a mensagem ao lado diz o erro. `403` = o site bloqueou o acesso automático; `404` = endereço mudou.
- **Execução falhou na aba Actions:** abra a execução e veja o passo em vermelho. Se for "Salvar resultados", confira o passo 4.
- **Agendamento parou:** em **Actions**, se aparecer um aviso de fluxo desativado, clique em **Enable workflow**.
