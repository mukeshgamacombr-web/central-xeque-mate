/* Dados inventados, na mesma forma das respostas dos conectores. Só aparecem no modo de exemplo. */
window.EXEMPLO=()=>{
  const em=(d,h=12,m=0)=>{const x=new Date();x.setDate(x.getDate()+d);x.setHours(h,m,0,0);return x},p2=n=>String(n).padStart(2,'0'),dia=x=>`${x.getFullYear()}-${p2(x.getMonth()+1)}-${p2(x.getDate())}`,I=(...a)=>em(...a).toISOString();
  const fases=l=>l.map((n,i)=>({id:n,name:n,order:i,terminal_type:null})),funil=(id,name,l)=>({id,name,is_template:false,usable_for_deals:true,stages:fases(l)});
  const pipelines=[funil('cap','Captação',['Novo contato','Em conversa','Reunião marcada','Plano pronto','Reunião feita, pensando','Autorização enviada']),funil('ven','Imóveis à venda',['Preparando','No ar','Visitas','Proposta','Contrato','Escritura e chave']),funil('com','Compradores',['Novo','Em conversa','Qualificado','Buscando','Visita marcada','Visitou','Proposta','Contrato'])];
  const deals=[['marina','cap','Em conversa','Marina, apartamento no Juvevê',-6],['cabral','cap','Reunião marcada','Cabral, casa no Jardim Social',-2],['marcos','cap','Autorização enviada','Marcos, terreno em Santa Cândida',-3],['ahu','ven','No ar','Casa do Ahú',-46],['batel','ven','Preparando','Cobertura do Batel',-4],['sonia','ven','Visitas','Apartamento da Sônia, Água Verde',-9],['andre','com','Buscando','André, procura 3 quartos',-4],['renato','com','Novo','Renato, sobrado do Boa Vista',0],['paula','com','Visita marcada','Paula, apartamento no Jardim Europa',-1]].map(([id,p,s,title,d])=>({id,title,pipeline_id:p,stage_id:s,stage_entered_at:I(d),tags:[]}));
  let n=0;const tar=o=>({id:'t'+n++,description:'',tags:[],priority:'medium',status:'todo',completed_at:null,...o});
  const cart=(tipo,title,a,b,q,previa,zap,o)=>tar({title:'GM · '+title,tags:['gm','gm_t_'+tipo,o.est||'gm_aguardando'],description:`O que aconteceu: ${a}\nPor que importa: ${b}\nQuem faz: ${q}\nPrévia:\n${previa}\nFontes: ${o.f}\nWhatsApp: ${zap}\nChave: ex`,...o});
  const abertas=[
    cart('confirmar-visita','Confirmar a visita da Paula','A visita é amanhã às 10h.','Ela ainda não confirmou.','Assistente','Oi, Paula. Nossa visita ao apartamento do Jardim Europa é amanhã às 10h. Está confirmado para você?','5541900000002',{f:'Agenda e WhatsApp',deal_id:'paula',due_at:I(0,18),priority:'high'}),
    cart('relatorio','Fazer o relatório da Sônia, proprietária','O relatório da semana vence hoje.','Foram 3 visitas, e a Sônia ainda não sabe o que os visitantes acharam.','Redator','Um PDF para a Sônia, um PDF só para você e a mensagem do WhatsApp.','',{f:'Nexus e WhatsApp',deal_id:'sonia',due_at:I(0,18)}),
    cart('plano-pendente','Montar o plano de venda da casa do Cabral','A reunião é depois de amanhã às 15h.','O plano ainda não foi montado.','Consultor de vendas','O plano de venda em PDF, com o estudo de mercado dentro, e a folha de bolso.','',{f:'Agenda e Nexus',deal_id:'cabral',due_at:I(1,18)}),
    cart('autorizacao-pendente','Autorização do Marcos','Esperando a assinatura dele há 3 dias.','Sem ela, o imóvel não vai para o ar.','Contratos','Mensagem para o Marcos.','',{f:'Nexus',deal_id:'marcos',due_at:I(0,18),est:'gm_aprovado'}),
    tar({title:'Ligar para o porteiro do prédio do Batel e combinar a visita das fotos',deal_id:'batel',due_at:I(-1)}),
    tar({title:'Mandar 3 opções para o André',deal_id:'andre',due_at:I(2)})];
  const w=new Date(),seg=em(-((w.getDay()+6)%7)),dias=[72,64,51,64,58].map((pt,i)=>{const d=new Date(seg);d.setDate(d.getDate()+i);return{data:dia(d),tipo_dia:'util',iniciadas:24,declaradas:3,visitas_feitas:1,reais:4,vencidos_inicio:7,vencidos_fim:i%2?3:0,fila_viva:true,abertura:true,abertura_hora:'08:10',post:false,captados_exclusivos:i===1?1:0,meta:30,p_iniciadas:24,p_reais:24,p_retornos:10,pontos:pt,no_ritmo:pt>=60}}).filter(d=>d.data<=dia(w));
  if(!dias.some(d=>d.data===dia(w)))dias.push({...dias[0],data:dia(w),tipo_dia:'fim_de_semana'});
  const h=dias.at(-1);Object.assign(h,{pontos:68,no_ritmo:true,vencidos_fim:3});
  const antes=[];for(let i=1;i<30;i++){const d=new Date(seg);d.setDate(d.getDate()-i);if(d.getDay()%6)antes.unshift({...dias[0],data:dia(d),pontos:i===13?100:62,no_ritmo:true,post:i===13,vencidos_fim:i%3?0:2,captados_exclusivos:i===9?1:0})}
  const nums={versao_regua:3,hoje:dia(w),inicio_do_placar:antes[0].data,falta_hoje:{retornos_atrasados:3,iniciadas_para_a_meta:6,reais_para_a_meta:1,abertura:false,post:true},semana:{inicio:dia(seg),dias_uteis:5,precisa:4,dias_no_ritmo:dias.filter(d=>d.no_ritmo).length,no_ritmo:false},mes:{reais_por_dia_antes:4,reais_por_dia_agora:7},sequencia:3,peao:{casa:4,dias_no_ritmo:23,dama:false,proxima_casa_em:17}};
  const conv=(chat,nome,jornada,texto,q,dados)=>({dados,chat,primeiro_nome:nome,jornada,tags:[],ultima_mensagem:{texto,de:'cliente',quando:q},proximas_acoes:[]});
  return{
    status_membro:()=>({membro:true,primeiro_nome:'Carla'}),
    list_tasks:i=>({tasks:i.status==='todo'?abertas:[cart('confirmar-visita','André · confirmar a visita','','','Assistente','','',{f:'',est:'gm_feito',completed_at:I(-1)})],next_cursor:null}),
    list_pipelines:()=>({pipelines}),search_deals:()=>({deals,next_cursor:null}),
    search_listings:i=>({listings:i.status==='active'?Array.from({length:10},(_,k)=>({id:'l'+k,property_id:'p'+k,listing_type:'sale',is_exclusive:k<6})):[],next_cursor:null}),
    list_conversations:i=>({conversas:i.awaiting_my_reply?[conv('5541900000001','Renato','comprador','Bom dia! Vi o sobrado do Boa Vista no portal. Ainda está disponível? Aceita financiamento?',new Date().getHours()<7?I(-1,18,50):I(0,6,50),{imovel:'Sobrado no Boa Vista, 3 quartos, 2 vagas',disponivel:true,aceita_financiamento:true})]:[]}),
    whatsapp_status:()=>({conectado:true}),
    list_automations:()=>'',
    meus_numeros:i=>({...nums,dias:/\.\./.test(i.periodo)?[...antes,...dias]:dias}),
    placar_da_rede:()=>{const t=(k,l)=>({aberta:true,topo:l.map((x,i)=>({posicao:i+1,nome:x[0],...k(x)}))});return{tabelas:{ritmo:t(x=>({ritmo:x[1]}),[['Bruna',.92],['Tiago',.88],['Carla',.81],['Lívia',.79]]),evolucao:t(x=>({evolucao:x[1]}),[['Caio',.64],['Carla',.41],['Lívia',.38]]),resultado:t(x=>({xeque_mates:x[1],xeques:x[2]}),[['Lívia',2,3],['Carla',1,4],['Tiago',0,3]])},voce:{no_placar:true,ritmo:{entra:true,posicao:3,ritmo:.81},evolucao:{entra:true,posicao:2,evolucao:.41},resultado:{entra:true,posicao:2,xeque_mates:1,xeques:4}}}},
    search_files:i=>({files:[/Registro/.test(i.query)?{id:'reg',title:'Registro do Cérebro'}:{id:'regras',title:'Regras automáticas'}]}),
    get_values:i=>({values:i.spreadsheetId==='reg'?[['data','skill','o quê','link','negócio','arquivos'],
      [dia(em(-8)),'relatorio-ao-proprietario','Relatório da semana do apartamento da Sônia','','sonia','PDF da Sônia, PDF só para você, Mensagem'],[dia(em(-3)),'leitura-da-matricula','Leitura da matrícula da cobertura do Batel','','batel','Parecer de risco'],[dia(em(-2)),'plano-de-venda','Plano de venda do terreno do Marcos','','marcos','Plano em PDF, Folha de bolso'],[dia(em(-1)),'carrossel-do-imovel','Carrossel do apartamento da Sônia','','sonia','6 imagens, Legenda'],[dia(em(-1)),'estudo-de-mercado','Estudo de mercado da casa do Cabral','','cabral','Estudo em PDF, Roteiro de ligações'],[dia(em(0)),'gm',`ronda · ${new Date().getHours()<8?dia(em(-1))+'T17:30':dia(em(0))+'T07:30'} · 3 cartões · 1 executado`,'']]
      :[['id']]}),
    listar_skills:()=>'',
    list_events:()=>({events:[{status:'confirmed'},{status:'confirmed'},{status:'confirmed'}]})
  };
};
