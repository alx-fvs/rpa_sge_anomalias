### `README.md` — `rpa_sge_anomalias`

```markdown
# RPA de Extração Automatizada de Relatórios de Anomalias (Python + Selenium)

Automação em Python com Selenium WebDriver (Chrome em modo *headless*) criada como primeira etapa de um pipeline de ETL para autenticar em um portal web corporativo legado, aplicar filtros de consulta, exportar dados brutos em Excel (`.xlsx`) e padronizar o arquivo para ingestão automática em banco de dados.

## O que o projeto resolve
Elimina a extração manual recorrente de relatórios de eventos e anomalias operacionais, garantindo a entrega padronizada do arquivo de entrada para a rotina de transformação e carga (ETL).

## Fluxo de Execução
1. Carrega credenciais e URLs de forma segura via variáveis de ambiente (`python-dotenv`).
2. Inicia o Chrome em modo *headless* com diretório de downloads configurado.
3. Realiza autenticação, navega até o módulo de análise, seleciona os filtros necessários e aciona a exportação dos dados brutos (`.xlsx`).
4. Substitui o arquivo anterior e renomeia o novo relatório para o nome fixo esperado pela etapa seguinte do pipeline.

## Stack Tecnológica
- Python 3
- Selenium WebDriver (Chrome Headless) + `webdriver-manager`
- `python-dotenv`

## Configuração
> **Nota de confidencialidade:** URLs corporativos, credenciais e identificadores internos foram removidos desta versão de portfólio.

1. Instale as dependências (`selenium`, `webdriver-manager`, `python-dotenv`).
2. Configure `APP_URL`, `EXPORT_URL`, `APP_USER` e `APP_PASSWORD` em um arquivo `.env`.
3. Execute o script conforme o agendamento desejado.
