# Extras da instalação

## Passo 0 · fora da skill (WhatsApp de boas-vindas da Rede)
Não é a skill que manda isso: ela ainda não existe na conta. É o WhatsApp que a Rede manda com o endereço do repositório da Central.

```
Oi, [nome]! Sua Central Xeque-Mate está pronta para instalar.
Antes, 5 passos rápidos:
1. Assine o Claude Pro em claude.ai, em Configurações > Cobrança.
2. No Claude, clique em Projetos > Novo projeto. Dê o nome Central Xeque-Mate.
3. Abra https://claude.ai/settings/capabilities (Configurações > Recursos) e confira se "Criar e editar arquivos" está ligado. Já vem ligado.
4. Adicione o marketplace: na barra do lado, clique em Plugins (em telas antigas, Personalizar) > Adicionar > Adicionar marketplace > Adicionar de um repositório. Cole: https://github.com/mukeshgamacombr-web/central-xeque-mate. Se a janela mostrar sincronização automática, deixe ligada. Confirme.
   Depois adicione a Central: em Descobrir, vai aparecer a Central xeque mate. Clique no + ao lado dela.
   Já subiu o arquivo .zip antes? Remova esse plugin antes, para não ficar em dobro.
5. Embaixo da caixa de mensagem, escolha o modelo Sonnet.
Pronto? Abra uma conversa dentro do Projeto e digite: começar.
Daí em diante eu te guio no próprio Claude.
```

## Escolher o Sonnet
```
Antes de começar: troque o modelo para o Sonnet.
Ele faz o mesmo trabalho e gasta bem menos do seu plano.
1. Embaixo da caixa de mensagem, clique no nome do modelo.
2. Escolha o Sonnet.
Para toda conversa nova já abrir no Sonnet:
3. Dentro do Projeto, clique na engrenagem, lá em cima.
4. Em General (Geral), ache Threads e escolha o Sonnet.
Não achou a engrenagem? Então escolha o Sonnet no começo de cada conversa.
```
Imagem no item 1: `img/modelo.jpg`. Imagem no item 4: `img/modelo-threads.jpg`

## Ligar nesta conversa (vale para toda ligação)
Quando o corretor diz ok, mas a ligação ainda não aparece nesta conversa:
```
Falta só ligar nesta conversa.
1. Clique no + embaixo, à esquerda da caixa de mensagem.
2. Clique em Plugins. Em telas antigas, Conectores.
3. Ligue a chave do [item].
Quando terminar, me responda ok.
```
Imagem no item 2: `img/ligar-plugins.jpg`
Se ainda assim não aparecer:
```
Abra uma conversa nova neste Projeto. Digite continuar instalação.
Eu sigo de onde paramos.
```

## Aviso não aparece (só se ele perguntar)
Os avisos do Xeque-Mate CRM chegam no computador e já vêm ligados.
1. Mac: Ajustes do Sistema > Notificações > Xeque-Mate CRM. Ligue Permitir notificações.
2. Windows: Configurações > Sistema > Notificações. Ligue o Xeque-Mate CRM.
3. Confira se o modo Foco (ou Não perturbe) está desligado.
4. No app, aba Avisos, mande um aviso de teste.
Quer no celular também? Na mesma aba Avisos dá para ligar. É por sua conta, não é passo da instalação.

## My eXp (complementar, só quando ele pedir a minha-rede)
Porquê: com ele eu vejo a sua linha na eXp, o seu CAP e quem merece parabéns.
Não é passo da instalação e não entra na contagem.
1. Em https://claude.ai/customize/connectors, clique em Adicionar > Adicionar conector personalizado. Imagem: `img/conector-adicionar.jpg`
2. Em URL do servidor, cole: https://expmcp.exprealty.com/functions/v1/mcp
3. Clique em Continuar.
4. Nome: My eXp MCP. Deixe entrar agora (Sign in now) e registrar automaticamente (Register automatically). ID e segredo em branco.
5. Clique em Adicionar, depois em Vincular (ou Conectar), e entre com a sua conta da eXp.

## Plano grátis (só se o corretor disser que é grátis)
Porquê: sem o plano pago o Chrome e as ligações não funcionam.
1. No Claude, clique no seu nome > Configurações > Cobrança.
2. Assine o Pro (ou acima) e volte aqui.

