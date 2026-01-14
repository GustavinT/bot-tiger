🐯 Bot Tiger – Automação de Turnos

Bot desenvolvido em Python para automação de processos relacionados a turnos, utilizando Selenium e lógica automatizada para execução de tarefas repetitivas.

📌 Funcionalidades

Automação de ações via navegador

Controle e processamento de dados de turnos

Integração com Selenium WebDriver

Estrutura modular para fácil manutenção

Execução automatizada de fluxos definidos

🛠️ Tecnologias Utilizadas

Python 3

Selenium

WebDriver

JSON

Automação Web

📂 Estrutura do Projeto
bot_turnos/
├── automation.py          # Lógica principal de automação
├── bot.py                 # Inicialização e controle do bot
├── bot_turnos.py          # Execução principal do sistema
├── selenium_turnos.py     # Configurações e ações Selenium
├── ia.py                  # Lógica auxiliar / IA (se aplicável)
├── teste.py               # Arquivo de testes
├── turnos_data.json       # Dados utilizados pelo bot
├── requirements.txt       # Dependências do projeto
├── .gitignore             # Arquivos ignorados pelo Git
└── README.md              # Documentação do projeto

⚙️ Pré-requisitos

Python 3.9+

Google Chrome ou navegador compatível

WebDriver compatível com a versão do navegador

📦 Instalação

Clone o repositório:

git clone https://github.com/GustavinT/bot-tiger.git


Acesse a pasta:

cd bot_turnos


Instale as dependências:

pip install -r requirements.txt

▶️ Como Executar

Execute o arquivo principal:

python bot_turnos.py


Certifique-se de que o WebDriver está corretamente configurado no sistema.

🔐 Segurança

Os seguintes arquivos não são versionados por conterem dados sensíveis:

.env

credentials.json

venv/

Esses arquivos devem ser configurados localmente.

📈 Melhorias Futuras

Logs estruturados

Tratamento avançado de erros

Interface gráfica ou painel web

Deploy automatizado

Testes automatizados

👤 Autor

Gustavo Tavares
GitHub: @GustavinT

📄 Licença

Este projeto é de uso pessoal/educacional.
Licença pode ser definida futuramente.
