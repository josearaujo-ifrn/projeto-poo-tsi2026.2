# Relatório de auditoria — Tema 3: Eventos com ingresso

**Base da revisão:** arquivo `projeto-v7-pendente.zip` e enunciado “Projeto Final — Programação Orientada a Objetos com Python e PySide6”.  
**Data da revisão:** 06/12/2026.

## Resultado geral

O projeto contém a estrutura principal do sistema, as seis funcionalidades do Tema 3, persistência SQLite e a hierarquia abstrata de ingressos. A revisão acrescentou documentação, testes e ajustes no uso do modelo pelo relatório de bilheteria. Os testes automatizados do modelo e do banco passaram nesta revisão.

## Conferência dos requisitos de modelagem

| Requisito | Resultado nesta versão | Evidência no código |
| --- | --- | --- |
| R1 — No mínimo 6 classes de domínio | Atendido | `Bilheteria`, `Evento`, `Setor`, `Comprador`, `Compra`, `Ingresso` e subclasses concretas, além dos objetos de resumo. |
| R2 — Classe abstrata e polimorfismo | Atendido | `modelo/ingressos.py`: `Ingresso` é abstrata; `IngressoInteira`, `IngressoMeia` e `IngressoVIP` implementam `calcular_preco`. As subclasses chamam `super().__init__`. |
| R3 — Composição e associação/agregação | Atendido | `Evento` compõe `Setor`; `Compra` compõe `Ingresso`; compra associa comprador e evento; `Bilheteria` agrega eventos e compradores. |
| R4 — Encapsulamento | Implementado | Atributos protegidos, propriedades e validações nos setters/construtores do modelo. |
| R5 — Hierarquia de exceções | Implementado | `IngressoError` é a exceção-base e há exceções derivadas para regras de negócio e validações. A interface trata falhas com mensagens. |
| R6 — Métodos especiais e dataclasses | Implementado | `__str__` nas entidades exibidas; `__eq__` onde há igualdade por valor; `ResumoSetor` e `ResumoBilheteria` usam `@dataclass(frozen=True)`. |
| R7 — Type hints | Implementado no modelo revisado | Parâmetros, atributos e retornos são tipados nos módulos de domínio. |
| R8 — Modelo independente | Atendido | `modelo/` não importa PySide6. `main.py` cria o modelo e passa a instância para `JanelaPrincipal`. |

## Conferência das funcionalidades F1 a F6

| ID | Funcionalidade | Resultado no código revisado |
| --- | --- | --- |
| F1 | Gestão de eventos | Cadastro, edição e exclusão com bloqueio de exclusão quando há compras registradas. O cadastro de eventos múltiplos foi coberto por teste de modelo e de SQLite. |
| F2 | Gestão de setores | Cadastro, edição e exclusão; valida capacidade, preço, duplicidade e preservação de setores com ingressos. |
| F3 | Gestão de compradores | Cadastro, edição e exclusão; valida nome, CPF e e-mail e impede duplicidade de CPF. |
| F4 | Venda de ingressos | Compra com tipos diferentes, limite de seis, preço polimórfico e código individual por ingresso. |
| F5 | Cancelamento | Restringe cancelamento a pelo menos 24 horas antes do evento e devolve capacidade aos setores. |
| F6 | Bilheteria | Relatório de quantidades por tipo, receita total e ocupação por setor; a tela usa `Bilheteria.calcular_receita()`. |

A implementação das funcionalidades foi verificada por leitura de código e testes automatizados do modelo/banco. A validação visual completa da janela ainda precisa ser feita em uma máquina com PySide6 instalado.

## Correções e materiais preparados nesta revisão

- README preenchido com instalação, execução, funcionalidades, estrutura, banco SQLite, decisões de modelagem, documentação, referências e limitações conhecidas.
- Casos de uso com ator, objetivo, pré-condições, fluxo principal e fluxos alternativos para F1 a F6.
- Diagrama de classes em Markdown/Mermaid e imagem em `docs/img/diagrama_de_classes.png`.
- Roteiro de apresentação de 15 a 18 minutos e duas situações de erro para demonstrar.
- Testes automatizados para regras do modelo e persistência SQLite.
- `Bilheteria.calcular_receita(evento)` retorna um resumo estruturado com `dataclass`; a interface usa esse resultado em vez de manter um cálculo de relatório paralelo.
- Construtores das três subclasses concretas de `Ingresso` chamam explicitamente `super().__init__`.
- `.gitignore` exclui ambientes virtuais, cache Python e arquivos locais do SQLite.

## Testes executados

Comando:

```bash
python -m unittest discover -s tests -v
```

Resultado: **10 testes passaram** (9 testes de modelo e 1 teste de persistência SQLite).

Também foi executado:

```bash
python -m compileall -q main.py modelo dados interface tests
```

Resultado: compilação sintática concluída sem erros.

## Pendências antes da entrega final

1. Instalar as dependências e executar `python main.py` em um clone limpo do repositório. Nesta revisão, PySide6 não estava instalado no ambiente de auditoria; portanto, a abertura visual da janela não foi certificada aqui.
2. Fazer capturas reais da aplicação em execução e adicioná-las em `docs/img/`. O README não finge que capturas ainda não feitas existem.
3. Conferir os nomes e a composição oficial da equipe no GitHub Classroom. O PDF informa equipes de três integrantes; o README de trabalho recebido lista quatro nomes. A equipe deve confirmar com o professor qual composição está registrada e ajustar o README se necessário.
4. Ensaiar a apresentação e garantir que todos os integrantes saibam explicar qualquer parte do código. O enunciado prevê demonstração funcional e pelo menos duas situações de erro.
5. Garantir commits individuais e descritivos dos integrantes, em vez de concentrar todo o histórico em um único autor.

## Observação sobre eventos múltiplos

No ZIP revisado, `JanelaPrincipal._salvar_evento()` distingue cadastro e edição pelo identificador `_evento_id`. Quando nenhum evento está selecionado, insere um novo registro; quando há um evento selecionado, atualiza esse registro. Depois de salvar, `_limpar_evento()` limpa a seleção e prepara o formulário para um novo cadastro. Os testes confirmam mais de um evento no modelo e no SQLite. Ainda assim, a equipe deve reproduzir o fluxo na interface antes da demonstração.
