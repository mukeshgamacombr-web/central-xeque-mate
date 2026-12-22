# O passo a passo de cada item

Cada passo tem: o porquê (1 frase curta), as ações numeradas (no máximo 5) e a versão curta, para quando só precisa entrar de novo. Sempre termine com "Quando terminar, me responda ok."

Use só os links desta página. Nunca invente outro link.

Página das ligações do Claude: https://claude.ai/customize/connectors
(Pelo menu: clique no seu nome, embaixo à esquerda > Configurações > Conectores.)

## Passo 0 · fora da skill (WhatsApp de boas-vindas da Rede)
Não é a skill que manda isso: ela ainda não existe na conta. É o WhatsApp que a Rede manda com o endereço do repositório da Central.

```
Oi, [nome]! Sua Central Xeque-Mate está pronta para instalar.
Antes, 5 passos rápidos:
1. Assine o Claude Pro em claude.ai, em Configurações > Cobrança.
2. No Claude, clique em Projetos > Novo projeto. Dê o nome Central Xeque-Mate.
3. No Claude, clique no seu nome > Configurações > Capacidades e ligue "Execução de código e criação de arquivos".
4. Na barra do lado, clique em Plugins (em telas antigas, Personalizar) > Adicionar > Adicionar marketplace > Adicionar de um repositório. Cole: https://github.com/mukeshgamacombr-web/central-xeque-mate. Na aba Descobrir, adicione o central-xeque-mate. Se aparecer sincronização automática, ligue.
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

## Ligar nesta conversa (vale para toda ligação)
Quando o corretor diz ok, mas a ligação ainda não aparece nesta conversa:
```
Falta só ligar nesta conversa.
1. Clique no + embaixo, à esquerda da caixa de mensagem.
2. Clique em Conectores.
3. Ligue a chave do [item].
Quando terminar, me responda ok.
```
Se ainda assim não aparecer:
```
Abra uma conversa nova neste Projeto. Digite continuar instalação.
Eu sigo de onde paramos.
```

## 1. Conector da Rede
Porquê: é dele que vêm as skills e os modelos da Rede, sempre atualizados.
1. Abra https://claude.ai/customize/connectors.
2. Clique em + Adicionar e depois em Adicionar conector personalizado.
3. Nome: Rede Xeque-Mate. Endereço: https://conector-rede.zapcrm.workers.dev/mcp
4. Clique em Continuar, depois em Adicionar e em Conectar.
5. Digite o e-mail que você usa no My eXp. O código chega no seu e-mail. Você digita o código lá, não aqui.

Versão curta (login venceu): Em Conectores, clique em Rede Xeque-Mate > Conectar. Entre de novo com o e-mail do My eXp.
O e-mail não foi aceito: Use o e-mail que está no seu My eXp. Se for esse mesmo, fale com a Rede pelo WhatsApp.

## 2. Claude no Chrome
Porquê: com ele eu abro o Nexus, os portais e o Facebook por você.
1. No Chrome, abra https://claude.com/chrome e clique em Adicionar ao Chrome.
2. Clique na pecinha de quebra-cabeça, no alto à direita. Fixe o Claude.
3. Clique no ícone do Claude. Entre com a mesma conta deste Claude.
4. Deixe o Chrome aberto e volte aqui.

Versão curta (instalado, mas não respondeu): Abra o Chrome. Clique no ícone do Claude. Confira se é a mesma conta deste Claude. Deixe o Chrome aberto.

## 3. Google Drive
Porquê: é onde vão ficar a pasta do cérebro e tudo que eu fizer para você.
1. Abra https://claude.ai/customize/connectors.
2. Procure Google Drive e clique em Conectar.
3. Entre com a conta Google onde quer guardar tudo.
4. Aceite o que o Google pedir.

Versão curta: Em Conectores, clique em Google Drive > Conectar. Entre de novo com a mesma conta Google.

## 4. Google Agenda
Porquê: é ali que entram as visitas e as reuniões.
1. Na mesma página, procure Google Agenda (ou Google Calendar).
2. Clique em Conectar.
3. Use a mesma conta Google do Drive.

Versão curta: Em Conectores, clique em Google Agenda > Conectar. Entre de novo.

## 5. Nexus
Porquê: é lá que moram seus clientes e seus imóveis.
1. Abra https://claude.ai/customize/connectors.
2. Clique em + Adicionar e depois em Adicionar conector personalizado.
3. Nome: Nexus. Endereço: https://prodgtrxoxbsczmqstmz.supabase.co/functions/v1/nexus-mcp
4. Clique em Continuar, depois em Adicionar e em Conectar.
5. Entre com a sua conta do Nexus.

Se o endereço não funcionar (plano B, pelo Chrome do corretor, que já está ligado):
1. A skill abre https://www.crmnexus.ai numa aba nova do Chrome.
2. Se pedir login, a skill para e diz: "Entre na sua conta do Nexus nesta aba. Depois me responda ok." Nunca digita a senha.
3. A skill clica no nome do corretor, no alto à direita, e vai em Definições > Assistentes de IA.
4. Copia o endereço do conector que aparece ali e mostra ao corretor: "Use este endereço no item 3." Repete os itens 1 a 5 com ele.

Versão curta: Em Conectores, clique em Nexus > Conectar. Entre de novo com a conta do Nexus.

## 6. Xeque-Mate CRM
Porquê: é por ele que eu leio seu WhatsApp e deixo mensagem pronta para você mandar.
O Xeque-Mate CRM é um app que fica no seu computador. Ele cria um endereço só seu. Precisa ser a versão 1.9 ou mais nova.
1. Baixe o app: https://drive.google.com/drive/folders/1GyHGWh3pO0r7BtvvgUFC1mMBFljay7AW?usp=sharing
   Escolha o arquivo da versão 1.9 do seu computador: **Windows** (Windows-x64), **Mac com chip Apple** (Mac-AppleSilicon) ou **Mac com Intel** (Mac-Intel). Instale e abra.
2. Leia o QR code com o celular (WhatsApp > Aparelhos conectados > Conectar aparelho).
3. No app, copie o endereço do conector.
4. Em https://claude.ai/customize/connectors, clique em + Adicionar > Adicionar conector personalizado.
5. Nome: Xeque-Mate CRM. Cole o endereço. Clique em Continuar, depois em Adicionar e em Conectar.

Qual Mac é o dele (se ele não souber): menu da maçã > Sobre este Mac. "Chip Apple M1, M2..." é Mac novo. "Processador Intel" é Mac Intel.
A pasta tem uma subpasta com versões antigas: não usar. O link não abriu: "A equipe da Rede te manda o app pelo WhatsApp."
App fechado (a ligação responde que o Xeque-Mate CRM está offline): não é erro de instalação. "O Xeque-Mate CRM está fechado no seu computador. Abra o app e me responda ok." O computador precisa ficar ligado com o app aberto para eu ler o WhatsApp.
App antigo (versão abaixo de 1.9): "Seu Xeque-Mate CRM está numa versão antiga. Baixe a 1.9 na mesma pasta, instale por cima e abra." Conta como falta até atualizar. Não ofereça deixar para depois.
Versão curta (o WhatsApp saiu): A ligação está certa, mas o seu WhatsApp desconectou. No app do Xeque-Mate CRM, leia o QR code de novo pelo celular.
Sincronizando o histórico (aparece uma porcentagem): "O Xeque-Mate CRM está puxando suas conversas antigas. Deixe o app aberto até chegar a 100%. A leitura do seu jeito de escrever precisa disso."
Recebimento parado: "O Xeque-Mate CRM parou de receber mensagens. Feche e abra o app. Se continuar, leia o QR code de novo."

## Aviso não aparece (só se ele perguntar)
Os avisos do Xeque-Mate CRM chegam no computador e já vêm ligados.
1. Mac: Ajustes do Sistema > Notificações > Xeque-Mate CRM. Ligue Permitir notificações.
2. Windows: Configurações > Sistema > Notificações. Ligue o Xeque-Mate CRM.
3. Confira se o modo Foco (ou Não perturbe) está desligado.
4. No app, aba Avisos, mande um aviso de teste.
Quer no celular também? Na mesma aba Avisos dá para ligar. É por sua conta, não é passo da instalação.

## 7. Meta Ads (opcional, recomendado)
Porquê: sem ele eu não monto as suas campanhas de anúncio.
Vale ligar antes do primeiro imóvel captado. Se preferir depois, me responda pular.
1. Em https://claude.ai/customize/connectors, procure Meta Ads.
2. Clique em Conectar.
3. Entre com o Facebook que cuida da sua página e da sua conta de anúncio.
4. Marque a sua página e a sua conta de anúncio quando o Facebook perguntar.

Versão curta: Em Conectores, clique em Meta Ads > Conectar. Entre de novo com o mesmo Facebook.

## My eXp (complementar, só quando ele pedir a minha-rede)
Porquê: com ele eu vejo a sua linha na eXp, o seu CAP e quem merece parabéns.
Não é passo da instalação e não entra na contagem.
1. Em https://claude.ai/customize/connectors, clique em + Adicionar > Adicionar conector personalizado.
2. Nome: My eXp MCP. Endereço: https://expmcp.exprealty.com/functions/v1/mcp
3. Clique em Continuar. Deixe entrar agora (Sign in now) e registrar automaticamente (Register automatically). ID e segredo em branco.
4. Clique em Adicionar, depois em Conectar, e entre com a sua conta da eXp.

## Plano grátis (só se o corretor disser que é grátis)
Porquê: sem o plano pago o Chrome e as ligações não funcionam.
1. No Claude, clique no seu nome > Configurações > Cobrança.
2. Assine o Pro (ou acima) e volte aqui.
