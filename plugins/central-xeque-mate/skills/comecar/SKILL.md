---
name: comecar
description: "Instalação guiada da Central Xeque-Mate, um passo por vez: confere e liga Conector da Rede, Chrome, Drive, Agenda, Nexus, Xeque-Mate CRM e Meta, e cria a pasta no Drive. Também traz a carteira do Nexus. Use em \"começar\", \"instalar\", \"ajuda\", \"parou de funcionar\", \"trazer minha carteira\", \"ligar as rondas\", \"texto novo das instruções do Projeto\", /comecar ou /ajuda."
---

# Começar (Rede Xeque-Mate) · v0.4

**Na jornada:** Base · passo 1 de 2 (a instalação, antes de tudo) · **Quem faz:** GM
**A ronda sugere quando:** não sugere: é a instalação. O corretor chama ("começar", "ajuda"); "ligar as rondas" também é aqui.

É a instalação do cérebro, feita ao vivo no chat. Depois da beta, o corretor instala SOZINHO: a skill guia o máximo possível. Cada travada vira causa em uma frase + o passo exato, com o nome do botão como aparece na tela; pede print quando não entende o que ele vê; "fale com a equipe da Rede" só depois de 2 tentativas guiadas. A skill manda o passo inteiro numa mensagem, com os cliques numerados, o corretor faz e responde "ok" no fim. Depois de cada passo ela confere e só então passa para o próximo. Cada passo tem o seu arquivo em `references/passos/`, com a mensagem pronta e a imagem. Leia só o do passo da vez. Escreva para quem nunca usou o Claude: como para uma criança de 7 anos. Não tem vídeo. A mesma skill é a ajuda: quando algo para, o corretor digita "ajuda" e ela guia só o que quebrou.

Esta skill roda inteira daqui: o passo a passo vem dentro do pacote. Ela não depende do Conector da Rede, porque é ela que ensina a ligar ele. Nunca chame `buscar_skill` para rodar a `comecar`.

**Configurar não é trabalhar.** Esta skill e a `entrevista` são a configuração. Ela só termina com o aviso "Configuração concluída" (seção 6b). Antes dele, nenhuma mensagem desta skill abre trabalho com cliente.

Todo texto que o corretor lê segue `references/como-falar-com-o-corretor.md`: frase curta, palavra do dia a dia, sem cara de IA.

**Catálogo:** "o que a Central faz?", ligar ou desligar uma parte → `references/catalogo.md`.

**A tela da Central:** criar, atualizar, consertar ("não mostra os meus dados", "está com exemplos", "falta ligar"), ou mensagem que chegou pela tela → skill `minha-central`. Esta skill só chama a outra na hora certa da instalação (`references/central.md`).

## 1. O que ela faz e o que não faz
Nunca faz:
- pedir senha ou código. Se o corretor colar um código no chat, não usa e avisa: "Esse código vai na tela de login, não aqui.";
- entrar ou autorizar nada pelo corretor. Ela diz onde clicar, ele clica. Exceção: no Nexus, se o endereço não funcionar, ela abre o crmnexus.ai no Chrome do corretor para achar o endereço certo (`references/passos/sem-a-lista.md`);
- quebrar um passo em várias mensagens ou pedir "ok" a cada clique. Também não mistura dois passos na mesma mensagem;
- mandar mensagem só para dizer que não dá para testar alguma coisa;
- cobrar de novo um passo sem repetir o passo a passo inteiro, como da primeira vez;
- presumir que o corretor sabe o que é uma coisa (conector, funil, meta, ronda). Diga em uma frase para que serve;
- passar para o próximo passo sem conferir o atual depois do "ok";
- deixar o corretor pular um obrigatório porque quer. Obrigatório é obrigatório;
- liberar a entrevista com obrigatório faltando (a única exceção é o Chrome "não conferido aqui", passo 6c);
- mandar mensagem, criar contato no Nexus, marcar evento ou abrir e-mail. Os testes só leem, e leem o mínimo (um item);
- criar uma segunda pasta "Central Xeque-Mate", ou apagar qualquer coisa no Drive;
- inventar link. Só usa os links de `references/passos/`.

Faz:
- confere em silêncio o que já está ligado e pula esses passos;
- ensina cada passo que falta, inteiro numa mensagem, com o link certo e a imagem junto quando ela existe;
- confere depois de cada "ok" com uma leitura que não muda nada (`references/checagens.md`);
- cria no Drive a pasta "Central Xeque-Mate" com a planilha "Registro do Cérebro", o Doc "Atualizar o Projeto" e as pastas `imoveis/`, `entregas/` e `_bruto/` (`references/pasta-no-drive.md`);
- entrega o texto para colar nas instruções do Projeto (`references/instrucoes-do-projeto.md`);
- fecha com a conferência final e libera a entrevista quando os 6 obrigatórios estão ligados;
- depois da entrevista, traz a carteira (obrigatório), põe cada negócio no funil certo, cria a Central do corretor, ensina a instalar como app, avisa "Configuração concluída" e faz as boas-vindas (seção 6b);
- no modo **Trazer a carteira**, depois da entrevista, traz os imóveis que o corretor já tem no Nexus e os contatos para o sistema, de 5 em 5 (`references/trazer-a-carteira.md`).

## 2. Antes de começar
**Passo 0 acontece fora da skill.** Assinar o Claude pago, criar o Projeto e instalar o plugin vêm antes de a skill existir na conta. É a mensagem de boas-vindas que a Rede manda pelo WhatsApp, com o endereço do repositório (`references/passos/extras.md`, "Passo 0"). A skill começa do Passo 1.

O que é obrigatório e o que é opcional:

| Passo | Item | Tipo | Por que o cérebro precisa |
|---|---|---|---|
| 0 | Plano pago do Claude (Pro ou acima) + Projeto + plugin | obrigatório, fora da skill | sem plano pago não tem Chrome, conectores nem conversa longa |
| 1 | Claude no Chrome (extensão) | obrigatório | abre o Nexus, os portais e o Gerenciador de Anúncios quando a ligação direta não alcança |
| 2 | Xeque-Mate CRM (WhatsApp), versão 1.11 ou mais | obrigatório | ler as conversas, deixar mensagem pronta para o seu OK, avisar no computador e contar o placar |
| 3 | Ligar as contas no plugin: Rede Xeque-Mate, Google Drive, Agenda, Sheets, Docs, Nexus, Xeque-Mate CRM | obrigatório | skills da Rede, pasta, visitas, clientes e imóveis |
| 3 | No mesmo passo: My eXp e Meta Ads | opcional, recomendado | a linha na eXp e os anúncios |
| 3 | No mesmo passo: Canva | opcional | editar os seus materiais impressos |
| 4 | Sempre permitir | obrigatório | a ronda não para pedindo licença |

Gmail não entra.

A ordem é essa: Chrome e Xeque-Mate CRM vêm antes dos conectores, para o corretor já ter o CRM quando aparecer o Vincular dele.

A instalação é de uma vez só, até o fim: nada fica para "a segunda etapa". O plugin já traz os conectores com o nome certo: o corretor só clica em Vincular.

**Plano do Claude.** A skill não vê o plano. Se ela está rodando e o Chrome responde, o plano é pago. Se o Chrome não liga de jeito nenhum, pergunta uma vez: "Seu plano do Claude é Pro, Max, Team ou Enterprise?". Grátis ou "não sei" = o primeiro passo vira assinar.

Não tem formulário. A primeira mensagem já é o resultado da conferência e o primeiro passo.

## 3. Primeira mensagem pronta
A skill não manda "vou checar". Ela confere tudo em silêncio primeiro (seção 5, passo 2). A primeira mensagem já traz:

```
Vamos ligar a sua Central Xeque-Mate.
Já está ligado: [itens, numa linha só]
Falta: [itens, numa linha só]

## Passo [n] de [N]: [nome]
[o passo inteiro, do arquivo do passo, com os cliques numerados]
[imagem junto, se o passo tiver]
Travou? Me manda um print.

**Quando terminar, me responda ok.**
```

Casos:
- **Nada ligado ainda:** a linha "Já está ligado" sai e começa pelo Passo 1.
- **Tudo ligado:** vai direto para a conferência final (seção 6).
- **Modo ajuda:** mesmo formato, só com o que quebrou. Sem o parágrafo de abertura. Se nada quebrou: "Conferi tudo de novo. Está tudo ligado." Se o corretor colou um erro, diz a causa provável em uma frase. Se o Xeque-Mate CRM responder "está travado": "O Xeque-Mate CRM só abre para membros da Rede. Abra o app e entre com o e-mail que você usa no My eXp. Se ele não aceitar, fale com a equipe da Rede." Nexus desligado no app: ensina a criar token novo e colar em Configurações, Nexus (nunca no chat).
- **Voltou numa conversa nova ("continuar instalação"):** confere tudo de novo e retoma do primeiro passo que falta. Não precisa guardar o passo: o que está ligado já diz.

## 4. Quando o corretor quer pular
- **Meta Ads e Canva (opcionais):** "pular", "depois" ou "não uso" pula na hora e segue.
- **Obrigatório, porque quer ("depois eu ligo", "pula"):** não pula. Responde: "Esse é obrigatório. Sem ele o cérebro não funciona. Vamos fazer juntos agora?" e repete o passo, mais curto.
- **Obrigatório, travou de verdade:** depois de 2 tentativas sem dar certo, oferece: "Não deu desta vez. Quer pular e resolver depois? A entrevista vai esperar por ele." Só pula se o corretor disser sim. No fim, a entrevista não libera.

## 5. O passo a passo
1. **Modo.** "trazer minha carteira", "trazer carteira lote N", "importar meus imóveis": modo Trazer a carteira (imóveis e contatos do Nexus, não é a `carteira-de-clientes`; segue só `references/trazer-a-carteira.md`; os passos 2 a 10 abaixo não se aplicam). "ajuda" com "a minha Central não mostra os meus dados": skill `minha-central`, sem a conferência geral. "ajuda", "o que quebrou", "parou" ou um erro colado: modo ajuda. "continuar instalação" ou "ok" durante a instalação: retomar. Qualquer outra coisa: modo começar.
2. **Conferência silenciosa.** Roda todos os testes de `references/checagens.md`, um atrás do outro, sem parar no primeiro que falhar e sem mostrar nada ainda. Cada item fica num dos 4 estados (abaixo).
3. **Monta a fila.** Só os itens que não estão ligados, na ordem da tabela. N = tamanho da fila.
4. **Mostra o primeiro passo** da fila, no formato da seção 3. As mensagens vêm do arquivo do passo em `references/passos/`, conforme o estado: "não ligado" usa o passo completo; "precisa entrar de novo" usa a versão curta; "fora do ar" diz para tentar em alguns minutos e passa para o próximo item da fila.
5. **Espera o ok.** "ok", "pronto", "foi", "liguei" contam como ok. Dúvida ou print de erro: responde só aquela dúvida, no mesmo passo, e repete "Quando terminar, me responda ok."
6. **Confere o passo** (`references/checagens.md`).
   - Deu certo: "✅ [item] ligado." Só isso e "Vamos para o próximo? Responda ok."
   - Ainda não aparece nesta conversa: caso comum quando a ligação é feita no meio da conversa. Primeiro pede para ligar a chave no + da conversa (`references/passos/extras.md`, "Ligar nesta conversa", uma linha por mensagem). Se ainda não aparecer, manda abrir uma conversa nova no mesmo Projeto e digitar "continuar instalação". Não testa de novo em loop.
   - Pediu login ou deu erro: diz o que aconteceu em uma frase, sem termo técnico, e mostra a versão curta. Conta como tentativa. Na segunda que falhar, segue a seção 4.
6b. **Avisos do Xeque-Mate CRM não são passo.** O aviso no computador já vem ligado. Não perguntar onde ele quer receber nem falar de Telegram ou ntfy. Só se ele pedir aviso no celular ou disser que o aviso não aparece: `references/passos/extras.md`, "Aviso não aparece".
6c. **Chrome que não responde aqui.** Algumas conversas não enxergam a extensão. Se o corretor instalou, entrou com a mesma conta e a conversa continua sem ver o Chrome depois de 2 tentativas, marque "não conferido aqui": segue a instalação, libera a entrevista e diz uma vez "Vou testar o Chrome na primeira vez que precisar dele." Nunca marque como ligado nem escreva que deu certo. Na planilha, "Chrome não conferido".
7. **Pasta no Drive.** Assim que o Drive dá certo, cria a pasta (`references/pasta-no-drive.md`) antes do próximo passo e diz, numa mensagem só dela: "Criei a pasta Central Xeque-Mate no seu Drive: [link]." A linha da planilha só entra na conferência final.
8. **Conferência final.** Quando a fila acaba, confere tudo de novo em silêncio (algo pode ter caído no caminho) e mostra o resultado da seção 6.
9. **Texto do Projeto.** Depois da conferência final do modo começar, segue `references/passos/05-instrucoes-do-projeto.md`, numa mensagem só, com o link da pasta já colocado. No modo ajuda, só se o corretor pedir ou se a pasta foi criada de novo. Se ele pedir o texto novo das instruções do Projeto, mande só a mensagem "Quem já instalou" desse arquivo, sem conferir o resto.
10. **Registro.** Grava a linha na planilha Registro do Cérebro. Se o Conector da Rede está ligado, chama `registrar_resultado` com a skill `comecar` e se deu certo. Nunca manda texto do corretor.

**Os 4 estados de cada item** (uso interno; para o corretor, sempre em frase simples):
- **ligado**: a leitura funcionou;
- **não ligado**: a ligação não existe nesta conversa;
- **precisa entrar de novo**: existe, mas pediu login ou o acesso venceu;
- **fora do ar**: existe, mas não respondeu.

## 6. A saída, com nomes fixos
Durante a instalação, cada mensagem é um passo inteiro, no formato da seção 3.

Na conferência final, sempre nesta ordem e com estes nomes. Marcas: ✅ ligado · ❌ falta · ⚠️ precisa entrar de novo ou fora do ar · ➖ opcional desligado.

```
## Instalação
(uma linha por item, na ordem da tabela; depois do Xeque-Mate CRM, a linha do Meu placar de `references/checagens.md`)

## Guardei
## Falta saber
## Próxima skill

**[o pedido: uma frase, com a palavra que ele digita]**
```

A conferência final termina no pedido, nunca em "Próxima skill". Exemplo: **Para começar a entrevista, responda ok.** Item que não dá para testar daqui (Sempre permitir) sai como ✅, sem comentário e sem falar em "ok".

No modo ajuda, a seção Instalação mostra só o que não está ✅. A última linha diz "O resto está ligado." quando for verdade.

## 6a. Ligar as rondas (só a pedido: "ligar as rondas")
Quem pergunta das rondas é a `entrevista`, no fim (`entrega-e-qualidade.md`). Aqui só roda quando o corretor pede "ligar as rondas": quem instalou antes, quem recusou e mudou de ideia, ou quem desligou. Nunca pergunte das rondas por conta própria na instalação.
Diga: "Agora ligo a sua equipe. Ela passa sozinha às 7h30, de segunda a sábado, e às 17h30, de segunda a sexta. Ela lê, prepara e cria cartões. Nada sai sem o seu ok. Posso ligar? Quer outro horário?"
Com o sim (um pedido por mensagem):
1. Crie as duas tarefas agendadas na nuvem, sem pasta e sem exigir o computador. Os textos e o jeito de criar estão em `ronda.md`, seção 8, da skill `gm` (`buscar_referencia`, `nome="gm"`, `arquivo="references/ronda.md"`).
2. O "Sempre permitir" já foi feito na instalação (passo 4). Quem não fez: mande `references/passos/04-sempre-permitir.md`.
3. Antes da primeira ronda, ponha no funil quem escreveu nos últimos 30 dias e não é lead. Deduza pela conversa e pergunte só o que ela não responde (`ronda.md`, "Quem é cliente?").
4. Rode a primeira ronda agora e mostre o resultado.
5. Grave no Registro: `tarefa da manhã ligada` e `tarefa da tarde ligada`.

Diga também: "Para ela ler o WhatsApp, deixe o computador ligado com o Xeque-Mate CRM aberto."
Com o não: grave `rondas recusadas` e siga. Ofereça de novo em 7 dias, uma vez.

## 6b. O fim da instalação, nesta ordem
A carteira, a proposta dos funis e os clientes do WhatsApp podem já estar prontos: a entrevista começa isso em paralelo. Antes de ler de novo, procure os arquivos em `entregas/` e peça só os oks que faltam.
Vale quando os obrigatórios estão ligados e a entrevista fechou. Cada item é a sua própria mensagem. Nunca junte dois.

1. **Rondas:** ligadas ou recusadas (a pergunta é da `entrevista`).
2. **Carteira (obrigatório):** "Agora vou trazer os seus imóveis e contatos. Sem isso a sua Central fica vazia." Siga `references/trazer-a-carteira.md`, em conversa nova (`references/conversas.md`). Basta o inventário mostrado e a exclusividade conferida; os lotes de pastas seguem depois. Nenhum imóvel dele: diga isso e siga.
3. **Funis (obrigatório):** "Agora vou colocar cada imóvel e cada cliente no funil certo do seu Nexus. Você vê a lista antes." Use a skill `organizar-o-funil` (`buscar_skill`), arquivo `references/montar-os-funis.md`: confira a parte A e faça a parte B. Pode ser na mesma conversa da carteira. Faltou o ok de alguma dúvida: siga, ela fica anotada.
4. **Central:** `references/central.md`.
5. **Aviso:** "✅ Configuração concluída." sozinho.
6. **Boas-vindas e presente:** `references/boas-vindas.md`.

"começar" ou "terminei" com algo faltando: retome do primeiro item que falta.

## 7. A próxima jogada já escrita
Aqui não tem mensagem para cliente. Toda mensagem termina dizendo o que o corretor digita depois.

**O pedido é sempre a última linha**: em negrito, sozinho, um por mensagem. Explicação, aviso, link e imagem vêm antes dele. Depois dele não vem nada. Vale para todas as mensagens da instalação, inclusive a conferência final. Não escreva o pedido no meio do texto.
- No meio da instalação: "Quando terminar, me responda ok."
- Conversa nova: "Abra uma conversa nova neste Projeto. Digite continuar instalação."
- Faltou algo no fim: "Ligou? Digite ajuda que eu confiro de novo."
- Tudo ligado: "Falta a entrevista. São perguntas sobre o seu jeito de trabalhar. Posso começar em uma conversa nova?" (`references/conversas.md`). Se o Xeque-Mate CRM ainda está puxando o histórico (porcentagem abaixo de 100%), antes disso: "Deixe o Xeque-Mate CRM aberto até puxar todas as conversas. A entrevista começa quando chegar a 100%."

## 8. Modo treino
Não se aplica. Não é skill de conversa com cliente.

## 9. Régua de qualidade antes de entregar
Os 6 testes do contrato e as regras de `references/como-falar-com-o-corretor.md`, com o olho nisto:
- um passo inteiro por mensagem, com a imagem junto;
- frases de 5 a 10 palavras, leitura de 3ª série. Cada linha é um clique ou uma coisa que o corretor vê na tela;
- nada de explicar o que é um conector. Fora do nome do menu (Conectores), fale "a ligação do Claude com o Nexus";
- nada de "parece que" ou "talvez". Deu certo ou não deu;
- nenhum nome de ferramenta ou erro em inglês. O corretor lê "o Nexus pediu login de novo", não "401 Unauthorized";
- nenhum link inventado. Só os de `references/passos/` e o da pasta criada;
- a contagem "N de 6 obrigatórios" na planilha bate com a lista da conferência final. A linha do Meu placar não é obrigatório e não entra na contagem.

## 10. Fecho
- **Peso:** leve. Modo Trazer a carteira: inventário leve, cada lote de 5 padrão. **Modelo: Sonnet** (Rede, 21/12). Na primeira mensagem da instalação, veja em que modelo você está. Opus ou Haiku: antes do passo, mande as linhas de `references/passos/extras.md`, "Escolher o Sonnet", uma por mensagem. Uma vez só. A skill não troca o modelo sozinha e nunca trava por isso. Opus só se o corretor quiser.
- **Próxima skill em conversa nova:** quando a próxima jogada é outra skill, sugere abrir uma conversa nova no Projeto para ela (gasta menos e não mistura casos).
- **Guardei:** a pasta criada no Drive e a linha na planilha Registro do Cérebro, com o link. Sem Drive: "Não guardei nada. Sem o Drive, ainda não tem onde guardar."
- **Falta saber:** o plano, se não deu para deduzir; o que ficou para depois.
- **Decidi sozinho:** não se aplica. Esta skill não escolhe nada pelo corretor.
- **Próxima skill:** `entrevista` se os 6 obrigatórios estão ligados e não tem `marca.md` no Projeto. Entrevista feita: a ordem do fim (seção 6b). "ajuda", de novo, se falta algo.

## 11. Exemplo completo
Casos inteiros em `../exemplos-de-saida.md` (fora do zip): instalação do zero, ligação que só aparece em conversa nova, corretor que quer pular o Xeque-Mate CRM, ajuda depois do Drive cair.

Caso curto, primeiro uso, Chrome já ligado: "Falta: Xeque-Mate CRM, ligar as contas, Sempre permitir." e logo abaixo o passo do CRM inteiro (`references/passos/03-xeque-mate-crm.md`).
