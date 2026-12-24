# Trazer a carteira · modo da `comecar` (v0.1, 20/12/2026)

Para o corretor que chega com imóveis já no Nexus e nenhuma pasta no Drive. No fim, cada imóvel da carteira tem pasta, anotações, fotos à mão (no Nexus), o que falta listado e UMA próxima ação com data. A Abertura do Dia passa a enxergar tudo.

Quando: logo depois da entrevista, é passo obrigatório da instalação; ou quando o corretor disser "trazer minha carteira", "importar meus imóveis", "meus imóveis não têm pasta". Peso: inventário leve; cada lote padrão (Sonnet).

## Nunca faz
- mandar mensagem a proprietário ou comprador;
- mudar preço, publicar, tirar ou pausar anúncio (endereço oculto no portal: avisa e oferece mostrar, só com o ok);
- criar pasta duplicada: busca em `imoveis/` pelo código antes;
- apagar, arquivar ou mover nada no Nexus ou no Drive;
- importar imóvel que o corretor não confirmou;
- ler documento pessoal do proprietário além de anotar que existe;
- inventar dado: o que o Nexus não tem fica `?` e vai para "Falta".

## 1. Inventário (1 conversa, leve)
1. Lê no Nexus: `search_properties` (do corretor, todas as páginas), `search_listings` (todas as situações) e `search_deals` nos funis Captação, Imóveis à venda e Compradores. A exclusividade está no anúncio: a caixa "Exclusivo" (`is_exclusive` em `search_listings`). Leia a de todos os anúncios. Não pergunte imóvel por imóvel.
2. Junta por imóvel e mostra UMA tabela, ordenada pelo que está à venda primeiro:

| # | Imóvel (apelido) | Código | No Nexus | Preço | Fotos | Proprietário | Endereço no portal | Exclusivo |
|---|---|---|---|---|---|---|---|---|

   - Apelido: tipo + bairro + cidade (nunca rua e número).
   - "No Nexus": à venda, rascunho, em negociação, vendido, retirado.
   - Proprietário: "ok" se tem contato ligado (`owner_contact_id`), senão "falta".
   - Endereço no portal: "aparece" se o anúncio está publicado com `hide_address=false`; "oculto"; "não publicado".
3. Pergunta UMA coisa: "Quais destes ainda estão com você? Responda com os números (ex.: 1, 2, 4 a 9). Os outros eu deixo de fora, sem apagar nada."
3b. Depois da resposta, a exclusividade em lote, numa pergunta só: "No Nexus, estes estão como exclusivos: [números]. Estes não: [números]. Algum está errado? Responda com o número, ou diga está certo." Com o ok: corrige a caixa (`update_listing`, `is_exclusive`) e, no negócio de Imóveis à venda que já existir, a etiqueta (`com_exclusividade` ou `sem_exclusividade`). Imóvel sem negócio nesse funil: não crie aqui. Entra no passo dos funis.
4. Vendido, retirado ou cancelado: só entra se o corretor marcar (vendido vai para Relacionamento, sem pasta nova).
5. Contatos, numa mensagem só dela: quantos são proprietários, compradores e parados (`search_contacts`, negócios). Compradores em andamento: lista à parte (primeiro nome e etapa), sem pasta. Eles seguem pela `atendimento-do-comprador`.
6. Grava a lista confirmada no Registro do Cérebro (`AAAA-MM-DD,comecar,carteira: N imóveis confirmados,<link>`) e divide em lotes de 5, na ordem: à venda com mais movimento, à venda parados, captações em andamento.
7. Fecho: "São N imóveis, [X] com exclusividade. Se a sua Central estiver aberta, clique em Atualizar." Na instalação, siga o fim da instalação (os funis e a Central). Fora dela, ofereça: "Quer que eu coloque todos no funil certo do Nexus?" (`organizar-o-funil`, `references/montar-os-funis.md`). As pastas vêm depois, de 5 em 5: "Quando quiser, escreva: trazer carteira lote 1."

**Carteira vazia** (nenhum imóvel dele no Nexus, ou só teste e rascunho antigo que ele não confirma): não insista. Diga "Não tem imóvel seu para trazer. O próximo passo é achar quem pode vender. Abra uma conversa nova e digite: base e esfera." A próxima skill é a `base-e-esfera`, não a `contato-com-proprietario`.

## 2. Um lote (5 imóveis por conversa)
Para cada imóvel, nesta ordem:
1. **Ler tudo dele:** `get_property` (dados, fotos, comodidades, proprietário, documentos) e `get_listing` do anúncio (texto, preço, condomínio nas taxas, situação nos portais).
2. **Pasta** (mesmo padrão da `pasta-do-imovel`): `Central Xeque-Mate/imoveis/<código Nexus> · <apelido>`, com `00 Envie aqui` · `01 Fotos/brutas` · `01 Fotos/escolhidas` · `02 Vídeos/brutos` · `03 Documentos` · `03 Documentos/pessoais` · `04 Certidões` · `05 Divulgação` · `06 Relatórios`. Já existe: usa e completa só o que falta.
3. **Anotações do imóvel** (Doc "Dossiê"), cada dado com a origem "← Nexus, AAAA-MM-DD":
   - os 6 dados: preço (anúncio), metragem (`usable_area_sqm` = construída ou privativa; em casa e chácara, `area_sqm` é o terreno; em terreno, as duas são iguais), quartos e suítes, vagas (`parking_spaces`), condomínio (taxas do anúncio), localização (bairro e cidade, nunca rua e número no texto);
   - tipo, ano, estado, terreno (se houver), comodidades;
   - `## Autorização`: data e exclusividade, se o Nexus tiver; senão `?`;
   - `## Anúncio`: código, situação nos portais, link do Nexus;
   - `## Origem`: "importado da carteira em AAAA-MM-DD" (e o sistema antigo, se o Nexus disser, ex. Vista);
   - `## Falta saber`: tudo que ficou `?`.
4. **Ficha do anúncio** em `05 Divulgação/`: título e texto do anúncio como estão no Nexus, sem reescrever. Texto com dado que contradiz o Nexus (ex. metragem diferente): marca para o corretor conferir.
5. **Fotos:** ficam no Nexus (seção 3).
6. **Lead do proprietário no Xeque-Mate CRM:** se o proprietário tem telefone no Nexus e o lead existe no app, `update_lead(drive_link, imovel_codigo, nexus_id, jornada=proprietario)`. Não existe: não cria e anota em "Falta". Nunca manda mensagem.
7. **O que falta** (até 4 linhas, do que mais atrapalha vender para o que menos):
   - autorização vencida ou vencendo em até 30 dias;
   - proprietário sem contato no Nexus;
   - sem matrícula na pasta;
   - estudo de mercado com mais de 45 dias ou nenhum;
   - algum dos 6 dados faltando;
   - menos de 20 fotos ou nenhum vídeo vertical;
   - endereço oculto no portal → "Quer que o endereço apareça? O mais usado é mostrar. (sim/não)". Sim: `update_listing(hide_address=false)`. Não: anota que foi pedido.
8. **UMA próxima ação com data** (a mais importante da lista acima, ou o relatório ao proprietário pelo ritmo: com movimento nas últimas 2 semanas = semanal; parado 2 semanas = quinzenal; parado 6+ semanas = mensal). Vira `create_task` no negócio do Nexus (título `<apelido> · <ação>`) e `update_lead(next_action, next_action_at)` no lead do proprietário. Antes de criar, `list_tasks` do negócio: tarefa aberta igual já existe = não cria outra. Tarefas vencidas antigas: lista ao corretor, não mexe.
9. **Registro:** uma linha por imóvel no Registro do Cérebro.

Fecho do lote:
```
Lote 2 pronto: 5 imóveis no sistema.
[apelido] · pasta ✅ · fotos [n] · falta: [1 linha]
...
Próximas ações criadas: [apelido, ação, data] (uma por imóvel)
Próximo: conversa nova, digite trazer carteira lote 3.
```

## 3. Fotos (ficam no Nexus)
Nada de copiar fotos em massa nem pedir autorização ao Google. As fotos da carteira ficam no Nexus. Nas anotações do imóvel, `## Fotos`: "no Nexus: <n> fotos · <link do imóvel no Nexus>". `01 Fotos` fica vazia. Quando uma skill precisa de foto (cadastro, carrossel, tour, estudo), puxa do Nexus na hora (`get_property` → `images`). Menos de 10 fotos no Nexus vai para "O que falta".

## 4. Exemplo (inventário)
```
Achei 7 imóveis seus no Nexus.

| # | Imóvel | Código | No Nexus | Preço | Fotos | Proprietário | Endereço no portal | Exclusivo |
|---|---|---|---|---|---|---|---|---|
| 1 | Apto Jardim Botânico, Ribeirão Preto | NX-A1B2C3D4 | à venda | R$ 890 mil | 18 | ok | aparece | sim |
| 2 | Casa Alto da Boa Vista, Ribeirão Preto | NX-E5F6G7H8 | rascunho | R$ 720 mil | 22 | falta | não publicado | não |
| 3 | Sobrado Bairro Exemplo, Ribeirão Preto | NX-J9K8L7M6 | vendido | R$ 640 mil | 12 | ok | oculto | não |

Compradores em andamento: Paula (visita marcada), Renato (proposta).

Quais destes ainda estão com você? Responda com os números (ex.: 1, 2, 4 a 7).
```
