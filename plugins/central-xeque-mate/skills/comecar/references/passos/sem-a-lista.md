# Plano B: o plugin não mostra a lista de conectores
Nunca mande link que abre a janela de conectores (não funciona). O caminho é sempre a barra do lado esquerdo. Não achou Conectores ali dentro: peça um print e guie pelo que aparece.
Só use se o passo de ligar as contas não funcionar mesmo depois de atualizar o plugin. Aqui cada linha "Mensagem" do mesmo item vai junta, numa mensagem só, numerada.

## Conector da Rede (obrigatório)
Porquê: é dele que vêm as funções da Rede, sempre atualizadas.

- Mensagem: "Na barra do lado esquerdo, clique em Plugins. Depois clique em Conectores."
- Mensagem: "Clique em Adicionar. Depois em Adicionar conector personalizado." Imagem: `img/conector-adicionar.jpg`
- Mensagem: "No campo URL do servidor, cole: https://conector-rede.zapcrm.workers.dev/mcp" Imagem: `img/conector-url.jpg`
- Mensagem: "Clique em Continuar."
- Mensagem: "No campo Nome, escreva exatamente: Rede Xeque-Mate" Imagem: `img/conector-nome.jpg`
- Mensagem: "Clique em Adicionar."
- Mensagem: "Clique em Vincular. Em algumas telas o botão diz Conectar." Imagem: `img/conector-vincular.jpg`
- Mensagem: "Digite o e-mail que você usa no My eXp. Um código chega nesse e-mail. Digite o código lá, não aqui."

Login venceu: "Clique em Rede Xeque-Mate. Depois em Vincular. Entre com o e-mail do My eXp."
E-mail não aceito: "Use o e-mail que está no seu My eXp. Se for esse mesmo, fale com a Rede pelo WhatsApp."

## Google Drive (obrigatório)
Porquê: é onde fica a pasta com tudo que eu fizer para você.

- Mensagem: "Na barra do lado esquerdo, clique em Plugins. Depois clique em Conectores."
- Mensagem: "Na caixa Procurar, escreva Google Drive. Clique em Google Drive." Imagem: `img/drive-procurar.jpg`
- Mensagem: "Clique em Vincular. Em algumas telas o botão diz Conectar." Imagem: `img/conector-vincular.jpg`
- Mensagem: "Escolha a sua conta Google. É nela que vou guardar tudo." Imagem: `img/google-conta.jpg`
- Mensagem: "Se o Google mostrar o seu e-mail e um botão Continuar, clique em Continuar."
- Mensagem: "O Google pede permissão. Aparecem quadradinhos? Marque Selecionar tudo." Imagem: `img/google-permissao.jpg`
- Mensagem: "Clique em Continuar."

Login venceu: "Clique em Google Drive. Depois em Vincular. Use a mesma conta Google."

## Google Agenda (obrigatório)
Porquê: é ali que entram as visitas e as reuniões.

- Mensagem: "Na barra do lado esquerdo, clique em Plugins. Depois clique em Conectores."
- Mensagem: "Na caixa Procurar, escreva Google Calendar. Clique em Google Calendar."
- Mensagem: "Clique em Vincular. Em algumas telas o botão diz Conectar." Imagem: `img/conector-vincular.jpg`
- Mensagem: "Escolha a mesma conta Google do Drive."
- Mensagem: "Se o Google mostrar o seu e-mail e um botão Continuar, clique em Continuar."
- Mensagem: "O Google pede permissão. Aparecem quadradinhos? Marque Selecionar tudo." Imagem: `img/google-permissao.jpg`
- Mensagem: "Clique em Continuar."

Login venceu: "Clique em Google Agenda. Depois em Vincular."

## Nexus (obrigatório)
Porquê: é lá que moram seus clientes e seus imóveis.

- Mensagem: "Na barra do lado esquerdo, clique em Plugins. Depois clique em Conectores."
- Mensagem: "Clique em Adicionar. Depois em Adicionar conector personalizado." Imagem: `img/conector-adicionar.jpg`
- Mensagem: "No campo URL do servidor, cole: https://prodgtrxoxbsczmqstmz.supabase.co/functions/v1/nexus-mcp" Imagem: `img/conector-url.jpg`
- Mensagem: "Clique em Continuar."
- Mensagem: "No campo Nome, escreva exatamente: Nexus" Imagem: `img/conector-nome.jpg`
  (Só "Nexus". Com outro nome, a sua Central não acha.)
- Mensagem: "Clique em Adicionar."
- Mensagem: "Clique em Vincular. Em algumas telas o botão diz Conectar." Imagem: `img/conector-vincular.jpg`
- Mensagem: "Entre com a sua conta do Nexus."

Endereço não funcionou (plano B): abra https://www.crmnexus.ai no Chrome do corretor. Pediu login: "Entre na sua conta do Nexus nesta aba. Depois me responda ok." Nunca digite a senha. Depois: clique no nome dele > Definições > Assistentes de IA e mostre ao corretor o endereço. Se ele preferir fazer sozinho:
- Mensagem: "No Nexus, clique em Copiar link." Imagem: `img/nexus-3-copiar-link.jpg`

Login venceu: "Clique em Nexus. Depois em Vincular."
Nome errado (ex.: "Nexus CRM"): "Vamos arrumar o nome. Apague essa ligação e adicione de novo com o nome Nexus." Uma ação por mensagem.

## Xeque-Mate CRM (obrigatório)
Porquê: é por ele que eu leio o seu WhatsApp.

- Mensagem: "Abra o app do Xeque-Mate CRM no computador e deixe aberto."
- Mensagem: "Na barra do lado esquerdo, clique em Plugins. Depois clique em Conectores."
- Mensagem: "Clique em Adicionar. Depois em Adicionar conector personalizado." Imagem: `img/conector-adicionar.jpg`
- Mensagem: "No campo URL do servidor, cole: https://zapcrm-relay.zapcrm.workers.dev/mcp" Imagem: `img/conector-url.jpg`
- Mensagem: "Clique em Continuar."
- Mensagem: "No campo Nome, escreva exatamente: Xeque-Mate CRM" Imagem: `img/conector-nome.jpg`
- Mensagem: "Clique em Adicionar. Depois em Vincular." Imagem: `img/conector-vincular.jpg`
- Mensagem: "Digite o e-mail do My eXp, o mesmo do app. O código chega no e-mail. Digite na tela deles, nunca aqui."

## Meta Ads (opcional, recomendado)
Porquê: sem ele eu não monto seus anúncios.

- Mensagem: "Este é opcional. Ele serve para os seus anúncios. Quer ligar agora? Responda ok, ou pular."
- Mensagem: "Na barra do lado esquerdo, clique em Plugins. Depois clique em Conectores."
- Mensagem: "Clique em Adicionar. Depois em Adicionar conector personalizado." Imagem: `img/conector-adicionar.jpg`
- Mensagem: "No campo URL do servidor, cole: https://mcp.facebook.com/ads" Imagem: `img/conector-url.jpg`
- Mensagem: "Clique em Continuar."
- Mensagem: "No campo Nome, escreva exatamente: Meta Ads" Imagem: `img/conector-nome.jpg`
- Mensagem: "Clique em Adicionar."
- Mensagem: "Clique em Vincular. Em algumas telas o botão diz Conectar." Imagem: `img/conector-vincular.jpg`
- Mensagem: "Entre com o Facebook que cuida da sua página."
- Mensagem: "Marque a sua página e a sua conta de anúncio."

Login venceu: "Clique em Meta Ads. Depois em Vincular. Use o mesmo Facebook."

## Canva (opcional)
Porquê: para editar os materiais impressos.

- Mensagem: "Com o Canva ligado, você edita seus materiais impressos, como cartão e placa. É opcional: sem ele, você recebe tudo pronto para a gráfica. Quer ligar agora? Responda ok, ou pular."
- Mensagem: "Na barra do lado esquerdo, clique em Plugins. Depois clique em Conectores."
- Mensagem: "Clique em Adicionar. Depois em Adicionar conector personalizado." Imagem: `img/conector-adicionar.jpg`
- Mensagem: "No campo URL do servidor, cole: https://mcp.canva.com/mcp" Imagem: `img/conector-url.jpg`
- Mensagem: "Clique em Continuar."
- Mensagem: "No campo Nome, escreva exatamente: Canva" Imagem: `img/conector-nome.jpg`
- Mensagem: "Clique em Adicionar. Depois em Vincular." Imagem: `img/conector-vincular.jpg`
- Mensagem: "Entre com a sua conta do Canva."

Login venceu: "Clique em Canva. Depois em Vincular. Use a mesma conta."
