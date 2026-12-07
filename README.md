# Eventos com ingresso
Esse sistema de eventos possui o objetivo de auxiliar no gerenciamento de eventos e de venda de ingressos. A aplicação permite cadastrar eventos, organizar setores, registrar compradores, realizar vendas e cancelamentos de ingressos, acompanhar informações sobre a bilheteria e a ocupação dos setores.
## Integrantes
- Alison Felipe Garcia
- Dayvison Alexandre Soares da Silva
- Enzo Guilherme Caetano Pontes
- José Antonio Silva de Araujo

Disciplina: Programação Orientada a Objetos — TSI/IFRN

Tema escolhido: Eventos com ingresso
## Requisitos
- Python 3.10 ou superior
- Git
- Sistema operacional em que foi testado: Windows 11
## Instalação
1. Clone o repositório:
- git clone https://github.com/josearaujo-ifrn/projeto-poo-tsi2026.2
- cd projeto-poo-tsi2026.2/
2. Crie e ative o ambiente virtual:
Windows: python -m venv .venv e depois .venv\Scripts\activate
Linux/macOS: python3 -m venv .venv e depois source .venv/bin/activate
3. Instale as dependências:
pip install -r requirements.txt
## Execução
python main.py
## Funcionalidades
| ID | Funcionalidade | Situação (completa / parcial) |
| --- | --- | --- |
| F1 | Gestão de eventos | Completa |
| F2 | Gestão de setores | Completa |
| F3 | Gestão de compradores | Completa |
| F4 | Venda de ingressos | Completa |
| F5 | Cancelamento de compras | Completa |
| F6 | Bilheteria | Completa |
## Estrutura do projeto
```text
projeto-poo-tsi2026.2/
├── main.py                       # Inicialização da aplicação PySide6
├── requirements.txt              # Dependência com versão fixada
├── README.md                     # Guia de instalação, execução e visão geral
├── .gitignore                    # Arquivos locais que não precisam ir ao Git
├── modelo/
│   ├── __init__.py
│   ├── bilheteria.py
│   ├── compradores.py
│   ├── compras.py
│   ├── eventos.py
│   ├── excecoes.py
│   ├── ingressos.py
│   └── setores.py
├── interface/                     # Janelas e interação com o usuário
│   ├── __init__.py
│   └── janela_principal.py
├── dados/                         # Persistência SQLite, separada do modelo e da interface
│   ├── __init__.py
│   └── banco_dados.py
└── docs/                          # Documentação do projeto e imagens da interface
    ├── casos_de_uso.md
    ├── diagrama_de_classes.md
    └── img/
        └── diagrama_de_classes.png
        └── tela_principal.png
        └── tela_relatorio01.png
        └── tela_relatorio02.png
        └── tela_venda_ingressos.png
```
## Documentação
- Casos de uso: docs/casos_de_uso.md
- Diagrama de classes: docs/diagrama_de_classes.md
## Capturas de tela
![Tela principal](docs/img/tela_principal.png)
![Tela de Venda de Ingressos](docs/img/tela_venda_ingressos.png)
## Decisões de modelagem
Classe abstrata e subclasses escolhidas; composições e agregações adotadas e por quê.
## Referências e uso de ferramentas
Indique código de terceiros e o uso de ferramentas de IA, se houver.
## Limitações conhecidas
- Pagamentos reais, como por cartões de crédito/débito ou PIX não foram implementados.
