# Como testar cada item

Regra de todos os testes: uma leitura só, de um item só, que não muda nada. Nunca envia, nunca grava, nunca abre o conteúdo de uma conversa, de um e-mail ou de um evento. O resultado é um dos 4 estados: ligado · não ligado · precisa entrar de novo · fora do ar.

Gmail não entra na instalação.

Os nomes das ferramentas mudam de conector para conector. Use a que fizer a leitura descrita. Se o conector não tiver nenhuma ferramenta de leitura, o fato de as ferramentas aparecerem na conversa já conta como ligado.

| Item | Como testar | Ligado quando |
|---|---|---|
| Claude no Chrome | ver se as ferramentas do Claude no Chrome estão na conversa e pedir a lista de abas (ex.: `tabs_context_mcp`). Não navegar | devolve as abas ou "nenhuma aba", sem erro de "navegador não conectado" |
| Plano pago | não dá para ler. Chrome ligado = pago. Sem Chrome, perguntar uma vez | Chrome ligado, ou o corretor diz Pro, Max, Team ou Enterprise |
| Conector da Rede | `listar_skills` | devolve a lista de skills do cérebro. Quem não é membro nem consegue entrar (a tela de login recusa o e-mail) |
| Google Drive | buscar pasta com nome "Central Xeque-Mate" (ex.: `search_files`) | a busca responde, achando ou não |
| Planilhas e Docs do Google | vêm juntos com o Drive. Testados no passo da pasta: gravar a primeira linha na planilha | a linha entrou |
| Nexus | listar ou buscar 1 contato ou 1 imóvel. Olhar também o nome da ligação: tem que ser exatamente `Nexus` | responde, mesmo vazio, com o nome certo. Sem hífen ("Rede Xeque Mate", "Xeque Mate CRM") também vale. Vale o mesmo para `Rede Xeque-Mate`, `Xeque-Mate CRM` e `Google Drive`: a Central acha pelo nome |
| Xeque-Mate CRM | `whatsapp_status` (estado da conexão, cota do dia, última mensagem recebida). Nunca envia | responde com WhatsApp conectado e versão 1.11 ou mais (abaixo de 1.11 = falta: atualizar o app). Na versão 1.9, o `whatsapp_status` traz a linha "Placar: ligado desde DD/MM", que diz desde quando o placar conta. Número desconectado = "precisa entrar de novo". "Nenhum computador está ligado a este e-mail" = pedir para abrir o app (1.11 ou mais) e entrar com o mesmo e-mail. "Xeque-Mate CRM está offline" = app fechado no computador: pedir para abrir o app e conferir de novo; NÃO conta como falha da instalação. Alerta de recebimento parado = avisar e pedir para reabrir o app. "Sincronizando histórico do celular: N%" = ligado; avisar que a sincronização roda sozinha e precisa terminar antes da leitura do jeito de escrever (deixar o app aberto) |
| Google Agenda | listar as agendas (ex.: `list_calendars`) | responde |
| My eXp (opcional) | `whoami` | responde com o nome dele |
| Canva (opcional) | listar os kits de marca (ex.: `list-brand-kits`) | responde sem erro, mesmo com a lista vazia |
| Meta Ads (opcional) | listar contas de anúncio (ex.: `ads_get_ad_accounts`) | responde com pelo menos 1 conta |

**Transcrição de áudio:** testar 1 áudio (`transcribe_audios`). Se não funcionar, avisar em uma linha e pedir na entrevista 2 áudios recentes. Não trava a instalação.

## Linha de cada item na conferência final
Na instalação guiada, o passo completo vem de `passos/`. Estas linhas são só para a lista da conferência final e para o modo ajuda.
Uma linha. Copie e ajuste só o estado.

**Plano pago, não tem**
`❌ Plano do Claude: o cérebro precisa do Pro ou acima. Assine em Configurações > Cobrança e volte aqui.`

**Claude no Chrome, não ligado**
`❌ Claude no Chrome: instale a extensão Claude na Chrome Web Store, entre com a mesma conta do Claude e deixe o Chrome aberto.`

**Claude no Chrome, instalado mas não conectado nesta conversa**
`⚠️ Claude no Chrome: a extensão não respondeu. Abra o Chrome, clique no ícone do Claude e confira se está com a mesma conta.`

**Conector da Rede, não ligado**
`❌ Conector da Rede: em Plugins (na barra do lado), clique em Central Xeque-Mate e em Vincular ao lado de Rede Xeque-Mate. Entre com o e-mail do My eXp.`

**Conector da Rede, e-mail não aceito**
`⚠️ Conector da Rede: o e-mail não foi aceito. Use o e-mail do seu My eXp. Se for esse mesmo, fale com a Rede pelo WhatsApp.`

**Conector da Rede, precisa entrar de novo**
`⚠️ Conector da Rede: o login venceu. Em Plugins (na barra do lado), clique no Conector da Rede e entre de novo.`

**Nexus**
`❌ Nexus: em Plugins (na barra do lado), adicione o Nexus e entre com a sua conta do crmnexus.ai.`

**Google Drive**
`❌ Google Drive: em Plugins (na barra do lado), ligue o Google Drive com a conta Google onde quer guardar tudo.`

**Planilhas do Google (a linha não entrou)**
`⚠️ Planilhas do Google: criei a pasta, mas não consegui escrever na planilha. em Plugins (na barra do lado), confira se o Google Drive deu acesso a Planilhas e Docs.`

**Xeque-Mate CRM**
`❌ Xeque-Mate CRM: em Plugins (na barra do lado), adicione o Xeque-Mate CRM e conecte o seu número de WhatsApp lendo o QR code no celular.`

**Xeque-Mate CRM, número desconectado**
`⚠️ Xeque-Mate CRM: o conector está ligado, mas o seu WhatsApp saiu. Leia o QR code de novo pelo celular.`

**Meu placar, contando (app na versão 1.9)**
`✅ Meu placar: contando desde [DD/MM]. Ele fica no Xeque-Mate CRM, em Configurações, Meu placar.`

**Xeque-Mate CRM, versão antiga**
`❌ Xeque-Mate CRM: sua versão é antiga. No painel do app, clique em Atualizar agora. Sem o botão, baixe a nova (https://drive.google.com/drive/folders/1GyHGWh3pO0r7BtvvgUFC1mMBFljay7AW?usp=sharing), instale por cima e abra.`

**Claude no Chrome, não conferido aqui**
`➖ Claude no Chrome: não deu para testar nesta conversa. Testo na primeira vez que precisar.`

**Google Agenda**
`❌ Google Agenda: em Plugins (na barra do lado), ligue o Google Agenda com a mesma conta Google do Drive.`

**Meta Ads (opcional, recomendado)**
`➖ Meta Ads: não ligado. Sem ele não tem gestor de tráfego nem campanha. Vale ligar antes do primeiro imóvel captado.`

**Canva (opcional)**
`➖ Canva: não ligado. Você recebe os materiais prontos para a gráfica. Para editar os materiais e decorar foto de cômodo vazio, ligue o Canva.`

**Qualquer item fora do ar**
`⚠️ [Item]: o conector não respondeu agora. Tente de novo em alguns minutos. Se continuar, avise a Rede.`

**Qualquer item que precisa entrar de novo**
`⚠️ [Item]: o acesso venceu. Em Plugins (na barra do lado), clique em [Item] e entre de novo.`

## Erros que o corretor costuma colar
- "Este conector precisa de autenticação" ou parecido: precisa entrar de novo.
- "Não foi possível conectar", erro 5xx: fora do ar.
- Corretor colou um código de 6 números: não usar. Responder "Esse código vai na tela do conector, não aqui." e seguir.
