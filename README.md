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
O sistema foi desenvolvido utilizando conceitos da Programação Orientada a Objetos, organizando as responsabilidades das classes, reutilizando comportamentos e representando os relacionamentos existentes entre seus elementos.

A classe abstrata Ingresso foi definida como base para os diferentes tipos de ingressos disponíveis no sistema. Para isso, se utiliza a classe ABC, do módulo abc, e o método abstrato calcular_preco(preco_base: float), que estabelece um comportamento obrigatório para suas subclasses. A partir dessa classe abstrata, foram implementadas três subclasses: IngressoInteira, IngressoMeia e IngressoVIP. Cada uma apresenta sua própria implementação do método calcular_preco(), permitindo que o cálculo do valor do ingresso varie de acordo com seu tipo. Com essas 4 classes, foram aplicadas os conceitos de abstração, herança e poliformismo, evitando a duplicação de estruturas e permitindo que diferentes tipos de ingressos sejam tratados por meio de uma interface comum.

Para os relacionamentos entre as classes, foi definido a utilização de agregação e associação, de acordo com as responsabilidades de cada classe.
- Setor: possui agregação de ingressos, mantendo uma lista de objetos Ingresso. A classe também possui associações por meio dos métodos adicionar_ingresso() e remover_ingresso(), que são responsáveis por administrar os ingressos pertencentes ao setor.

- Evento: possui agregação de setores, mantendo uma lista de objetos Setor. A classe também possui associações por meio dos métodos adicionar_setor() e remover_setor(), que permitem administrar os setores associados ao evento.

- Compra: possui agregação de ingressos que pertencem a compra, mantendo uma lista de objetos Ingresso. A classe também estabelece associações com as classes Comprador e Evento, identificando o responsável pela compra e o evento relacionado.

- Bilheteria: agrega coleções de objetos Evento, Comprador e Compra, centralizando o gerenciamento dessas entidades. A classe também estabelece associações por meio dos métodos adicionar_evento(), remover_evento(), adicionar_comprador(), fazer_compra() e cancelar_compra().

Em cada atributo de classe foi utilizado @property, que permite encapsular atributos. Para atributos que são listas, nos properties eles foram transformados em tuplas, que são imutáveis, assim as listas não podem ser modificadas fora das classes, somente seus métodos podem alterá-las. 

Encapsulamento foi utilizado para controlar o acesso aos atributos dos objetos e preservar a integridade dos dados durante a execução do sistema.

Os atributos internos das classes são protegidos contra acesso e modificação direta, enquanto as operações e propriedades disponibilizadas pelas classes permitem consultar ou modificar informações de maneira controlada.

Para o tratamento de erros específicos das regras de negócio, foi desenvolvida uma hierarquia de exceções personalizadas. A classe IngressoError, que herda de Exception, funciona como classe-base para as demais exceções do sistema. A partir dela, são derivadas 25 exceções específicas para diversas situações. Essa estrutura permite identificar e tratar diferentes situações de erro de maneira organizada, facilitando a manutenção do código e possibilitando que a interface gráfica apresente mensagens adequadas ao usuário sem encerrar a aplicação.
## Referências e uso de ferramentas
- Documentação oficial do Python/Docs Python:
  https://docs.python.org/3/

- PythonGUIS - Tutorial PySide6:
  https://www.pythonguis.com/pyside6-tutorial/#menu

- Ferramentas de IA:
  ChatGPT foi utilizado como apoio ao desenvolvimento e esclarecimento de dúvidas.
## Limitações conhecidas
- Pagamentos reais, como por cartões de crédito/débito ou PIX não foram implementados.
