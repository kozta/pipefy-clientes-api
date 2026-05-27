# instalação do poetry (caso não tenha instalado)
curl -sSL https://install.python-poetry.org | python3 
export PATH="$HOME/.local/bin:$PATH"
poetry --version

# instala as dependencias do poetry (dentro do diretório do raiz do projeto)
poetry install


# executa o projeto
PYTHONPATH=src poetry run uvicorn pipefy_clientes_api.main:app --reload

# executar os testes
# entre no diretório raiz do projeto onde se encontra o arquivo README.md e execute
poetry run pytest

# exemplo
# insere os dados na tabela de cliente
curl -X POST "http://127.0.0.1:8000/clientes" \
-H "Content-Type: application/json" \
-d '{
  "cliente_nome": "paula Silva",
  "cliente_email": "paula.silva@example.com",
  "tipo_solicitacao": "Atualização cadastral",
  "valor_patrimonio": 150000
}'

# exemplo 2
# realiza update no status do cliente
curl -X POST "http://127.0.0.1:8000/webhooks/pipefy/card-updated" \
-H "Content-Type: application/json" \
-d '{
  "event_id": "evt_175",
  "card_id": "307172378",
  "cliente_email": "paula.silva@example.com",
  "timestamp": "2026-05-18T12:00:00Z"
}'

# visão de produção
A solução poderia expor a API REST utilizando o Amazon API Gateway, responsável por receber os endpoints POST /clientes e POST /webhooks/pipefy/card-updated.

Para persistência dos dados, poderia ser utilizado o Amazon RDS PostgreSQL, contendo as tabelas clientes, responsável pelo registro dos clientes, e pipefy_events, responsável pelo controle de idempotência por meio de uma chave única baseada no event_id.

Como camada de processamento, poderiam ser utilizadas funções AWS Lambda, eliminando a necessidade de manter servidores ativos continuamente, reduzindo custos operacionais e facilitando a escalabilidade automática da aplicação.

Para cenários de baixa latência e alta volumetria de eventos, o DynamoDB poderia ser utilizado para validação rápida do event_id, permitindo que a Lambda verificasse de forma eficiente se o webhook já havia sido processado antes de iniciar o fluxo de negócio.

Em cenários que demandassem maior resiliência e desacoplamento, os eventos recebidos poderiam ser publicados em uma fila Amazon SQS. Dessa forma, a API responderia rapidamente às requisições enquanto o processamento ocorreria de forma assíncrona, permitindo retry automático, tratamento de falhas e maior tolerância a picos de processamento.