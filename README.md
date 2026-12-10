# RadarGov 2.1 — Inteligência Pública

Aplicação independente. Consulta diretamente as APIs públicas PNCP e IBGE pelo servidor Node, sem chave ou pacotes npm. Nenhum dado de demonstração na aplicação. Se a conexão falhar, a interface exibe indisponibilidade (não substitui por registros inventados).

## Rodar no Windows, Mac ou Linux

1. Instale Node.js 22 LTS (mínimo 20): https://nodejs.org/
2. Extraia o ZIP. Abra PowerShell/terminal na pasta `RadarGov-2.1` que contém `package.json`.
3. Execute `npm run check:live` para verificar as três conexões oficiais (opcional, requer internet). O comando retorna código 1 se alguma fonte não responder ou retornar formato inesperado.
4. Execute `npm run dev`, mantenha o terminal aberto e acesse http://localhost:3000. Não é necessário `npm install`. Se a porta estiver ocupada, PowerShell: `$env:PORT=3001; npm run dev`. Linux/macOS: `PORT=3001 npm run dev`.
5. Na interface, clique **Fontes oficiais** para ver diagnósticos, HTTP, tempo de resposta, URL original e eventuais erros DNS ou HTTP.

Não abra o index.html diretamente. O servidor local é responsável pelas chamadas oficiais e evita restrições CORS no navegador. Internet e acesso DNS aos domínios oficiais continuam necessários. Não contornamos bloqueios de acesso das fontes.

## Fontes oficiais

- Documentação PNCP: https://pncp.gov.br/api/consulta/swagger-ui/index.html
- Propostas abertas: https://pncp.gov.br/api/consulta/v1/contratacoes/proposta (dataFinal, pagina, tamanhoPagina, UF e modalidade opcionais conforme documentação). A consulta inicial utiliza pregão eletrônico e limite de 30 dias.
- Contratos publicados: https://pncp.gov.br/api/consulta/v1/contratos (dataInicial, dataFinal, pagina, tamanhoPagina e UF opcional).
- IBGE: https://servicodados.ibge.gov.br/api/docs/malhas — endpoint https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR?intrarregiao=UF&qualidade=intermediaria&formato=application/vnd.geo%2Bjson . A geometria só é aceita quando contém as 27 UFs reconhecidas; cache em memória de 24 horas. Sem conexão, é exibido um contorno simplificado local (base countryinfo, https://github.com/porimol/countryinfo), sem limites estaduais, identificado na interface.
- Consultas ao PNCP retornam um link ao JSON original quando possível. Não são usados agregadores ou scraping. Fornecedor: apenas nome retornado; identificadores de fornecedores não são coletados no resultado normalizado.

## Funcionalidades

Mapa territorial SVG com cores por quantidade ou valor da seleção, ranking, zoom e filtro por UF. A cartografia oficial é carregada sob demanda; o contorno local é apenas contingência. O mapa não contém ruas, tiles, municípios ou geocodificação. Busca por texto, filtros, detalhes com link oficial, carteira local, notas, perfil empresarial, classificação saúde, exportação CSV, atualização a cada cinco minutos enquanto a página estiver aberta.

**Interpretação:** valores estimados de editais e valores globais de contratos não correspondem a despesas pagas. Os indicadores, rankings, mapa e busca textual representam somente a página PNCP carregada (até 50 registros), não o Brasil inteiro. O total retornado pela fonte corresponde aos filtros da API, não aos filtros textuais locais. A classificação setorial e o match usam palavras-chave e não são garantia de aderência. Carteira e preferências ficam no navegador, sem login ou sincronização. A exportação é restrita ao resultado local.

## Vercel

Importar o repositório no painel Vercel, framework Other, raiz do projeto, diretório de saída public, sem build; `vercel.json` incluído. Funções em `api/`. A Vercel Hobby destina-se a projetos pessoais não comerciais; para monetizar, use plano/hospedagem compatível. Sem deploy, monetização ou assinatura ativos.

## Verificação e limitações

- `npm test`: 10 testes unitários (parâmetros PNCP, normalização, falhas simuladas, validação geométrica, projeção). `node --check public/app.js` etc. valida sintaxe.
- `python test/browser.py`: teste opcional com Python, Playwright e Chromium em `/usr/bin/chromium`; renderiza a aplicação com respostas controladas, sem rede, e verifica estados de falha, zoom, filtros, detalhe, diagnóstico, mobile. Capturas vão para `$RADARGOV_TEST_OUTPUT` ou `/mnt/data`.
- `npm run check:live`: no ambiente de desenvolvimento, PNCP oportunidades, PNCP contratos e IBGE retornaram EAI_AGAIN (DNS indisponível); não foi possível validar os dados oficiais nem o mapa IBGE ao vivo. As capturas são do estado sem dados. Não há garantia de funcionamento em produção até o teste em rede com acesso às fontes. Nenhum dado oficial confirmado nesta entrega.
- Sem índice global de busca, banco histórico, alertas com a página fechada ou autenticação. Não há dependência paga obrigatória.

## Correção 2.1.1

Corrige `ReferenceError: centers is not defined`: o módulo `public/app.js` agora importa `centers` de `./map.js`. O teste de navegador mantém os módulos ES separados (usa URLs de dados somente para contornar a restrição de navegação do ambiente de teste). Os endpoints são simulados apenas no teste. A conexão real com PNCP/IBGE não foi validada neste ambiente. Inicie com `npm run dev` e abra http://localhost:3000; não abra o HTML diretamente.

## RadarGov 2.2.0 — piloto de inteligência indexada (local)

A versão 2.2 preserva a consulta online, que continua com uma página de 50 registros por consulta, e acrescenta um painel separado **Inteligência indexada**. Sem dados sincronizados, este painel ficará vazio, intencionalmente. Não contém registros fictícios. Node.js 20+; nenhuma dependência npm obrigatória. O servidor local fica restrito a 127.0.0.1.

### Primeiro uso

1. Na pasta extraída, execute `npm run check:live` para testar a conexão oficial.
2. Para uma primeira coleta nacional de oportunidades, sem filtro de modalidade, limitada a encerramentos nos próximos 30 dias: `npm run sync -- --kind=opportunities --days=30`.
3. Para iniciar o histórico de contratos por publicação, execute `npm run sync -- --kind=contracts --from=2026-01-01 --to=2026-12-07` (ajuste as datas conforme necessário; consultas grandes podem demorar e consumir espaço). O período é dividido em janelas de até 30 dias.
4. `npm run dev`. Abra http://localhost:3000/intelligence.html. A página consulta todo o acervo local filtrado, calcula agregados completos desse acervo, e pagina a tabela em 50 registros. Selecione **Contratos históricos**, **Software e sistemas de saúde** e **Próximos 365 dias** para o radar de vigência.

A coleta é sequencial, com pausas e tentativas adicionais. Cada janela só é publicada quando sua paginação termina; a falha preserva as janelas anteriormente gravadas. Arquivos JSON em `data/` (fora da pasta pública e ignorados no Git). O índice de oportunidades é substituído por um novo snapshot quando a coleta conclui; contratos são acumulados por ID oficial com atualizações do registro encontrado. Não há histórico de cada revisão, verificação de todos os termos aditivos, garantia de consistência transacional da fonte enquanto se pagina, nem cobertura nacional integral. O painel informa os intervalos, duplicidades, registros sem identificador oficial e última coleta. Se o processo for encerrado abruptamente, só remova `data/sync.lock` após confirmar que nenhum coletor está rodando.

### Sincronização recorrente

`npm run sync -- --kind=all --days=90` atualiza oportunidades com janela de 90 dias e contratos publicados nos últimos 14 dias (sobreposição para atrasos). Para automação, configure manualmente no Agendador de Tarefas do Windows, com a pasta do projeto como diretório inicial, `node` como programa e o caminho completo de `scripts/sync.mjs` seguido de `--kind=all --days=90` como argumento. O computador precisa estar ligado e com acesso à rede. Refaça janelas antigas periodicamente; atualizações retroativas podem não aparecer no intervalo incremental. Contratos antigos só entram se o período de publicação tiver sido sincronizado. Não confunda vigência informada com previsão de novo edital.

### Qualidade da classificação

Classifica pelo objeto; software de saúde tem categoria própria e tags Saúde/Tecnologia. Não usa o órgão como evidência setorial. Regras heurísticas ainda não validadas no conjunto real. Após sincronizar, `npm run review:sample` gera `data/amostra-classificacao.csv` com até 150 registros reais, estratificados por classe prevista. Oculte a coluna `categoria_prevista`, rotule `categoria_humana` independentemente com uma das seis categorias e salve como CSV UTF-8 com separador ponto e vírgula. `npm run review:evaluate` calcula acurácia, precisão e revocação para os rótulos válidos. É uma amostra estratificada, não uma estimativa de prevalência nacional. Não há acurácia real declarada.

### Limitações e produção

O índice JSON é um protótipo local; migre para PostgreSQL (ou outro banco persistente com índices) antes de uma operação nacional contínua e multiusuário. O endpoint `/api/indexed` só funciona no servidor local: a Vercel não persiste esses arquivos entre invocações e não oferece essa rota nesta versão. Não há contas, alertas, cobrança ou ingestão cloud. O painel online permanece preparado para hospedagem sem índice; plano Hobby da Vercel é não comercial. As regras de oportunidade ativa no índice exigem situação 1 (Divulgada no PNCP) e prazo informado não anterior ao dia atual; conferência do horário, requisitos legais e situação no edital original continua necessária. CNPJ de fornecedor informado é retido; CPF não é armazenado como identificador. Os valores somados são os valores informados nos registros, não despesas pagas. O ranking considera somente o acervo consultado e não representa participação de mercado.

Referências oficiais: https://pncp.gov.br/api/consulta/swagger-ui/index.html ; https://pncp.gov.br/manual/pt-br/latest/singlehtml/ ; https://pncp.gov.br/manual/pt-br/latest/tabelas_de_dominio/situacao_da_contratacao.html .
