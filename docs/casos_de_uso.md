# Casos de uso — Tema 3: Eventos com ingresso

## Visão geral

O sistema é utilizado por um **Atendente/Operador**, responsável por manter os cadastros e executar as operações de venda. O comprador é um registro administrado pelo atendente; não existe uma área de acesso direto do comprador nesta versão do sistema.

```mermaid
flowchart LR
    A[Atendente / Operador]
    F1([F1 - Gerenciar eventos])
    F2([F2 - Gerenciar setores])
    F3([F3 - Gerenciar compradores])
    F4([F4 - Vender ingressos])
    F5([F5 - Cancelar compra])
    F6([F6 - Consultar bilheteria])
    A --- F1
    A --- F2
    A --- F3
    A --- F4
    A --- F5
    A --- F6
    F2 -. requer evento .-> F1
    F4 -. utiliza .-> F1
    F4 -. utiliza .-> F2
    F4 -. utiliza .-> F3
    F5 -. localiza .-> F4
    F6 -. consulta .-> F1
```

## F1: Gerenciar eventos

**Ator principal:** Atendente/Operador.  
**Objetivo:** cadastrar, consultar, editar e excluir os eventos administrados pela produtora.

**Pré-condições:** a aplicação está aberta e a aba “Eventos e setores” está disponível.

**Fluxo principal:**

1. O atendente abre a aba “Eventos e setores”.
2. Para cadastrar, informa nome, local, data e hora futuras e seleciona “Salvar evento”.
3. O sistema valida os dados no modelo e grava o evento no SQLite.
4. A lista de eventos é atualizada e o formulário é limpo para um novo cadastro.
5. Para editar, o atendente seleciona um evento da tabela, altera os dados e salva.
6. Para excluir, seleciona o evento e confirma a operação.

**Fluxos alternativos e de exceção:**

- A1. Nome ou local vazio: o sistema apresenta uma mensagem de validação e não grava o evento.
- A2. Data/hora passada ou inválida: o modelo rejeita a operação e a interface informa o motivo.
- A3. Evento com compras/ingressos registrados: a exclusão é bloqueada para preservar o histórico.
- A4. Para cadastrar outro evento depois de selecionar um registro, o atendente usa “Limpar / Novo”. A seleção de um evento indica que o formulário está em modo de edição.

## F2: Gerenciar setores

**Ator principal:** Atendente/Operador.  
**Objetivo:** cadastrar e manter os setores de um evento, definindo capacidade e preço-base.

**Pré-condições:** existe pelo menos um evento cadastrado e selecionado.

**Fluxo principal:**

1. O atendente seleciona o evento na tabela.
2. Informa o nome do setor, a capacidade e o preço-base.
3. Seleciona “Salvar setor”.
4. O sistema valida os dados e registra o setor vinculado ao evento.
5. O atendente pode selecionar um setor existente para editar ou excluir, mediante confirmação.

**Fluxos alternativos e de exceção:**

- A1. Nenhum evento selecionado: o sistema solicita que um evento seja cadastrado ou selecionado.
- A2. Nome vazio, capacidade não positiva ou preço-base não positivo: a operação é rejeitada.
- A3. Nome de setor repetido no mesmo evento: o SQLite impede a duplicidade e a interface apresenta uma mensagem.
- A4. Setor com ingressos registrados: a exclusão é impedida para preservar o histórico das vendas.
- A5. Capacidade inferior ao número de ingressos ativos ou ao limite de meia-entrada já vendido: a atualização é rejeitada.

## F3: Gerenciar compradores

**Ator principal:** Atendente/Operador.  
**Objetivo:** cadastrar, consultar, editar e excluir os compradores.

**Pré-condições:** a aplicação está aberta e a aba “Compradores” está disponível.

**Fluxo principal:**

1. O atendente informa nome, CPF e e-mail.
2. Seleciona “Salvar comprador”.
3. O modelo valida nome, CPF e e-mail; o banco grava o registro.
4. A tabela de compradores é atualizada.
5. Para editar, o atendente seleciona um registro, altera os campos e salva.
6. Para excluir, seleciona um comprador e confirma.

**Fluxos alternativos e de exceção:**

- A1. Nome com menos de três caracteres, CPF diferente de 11 dígitos ou e-mail inválido: o sistema apresenta uma mensagem e não grava.
- A2. CPF já cadastrado: a restrição de unicidade do banco impede a duplicidade.
- A3. Comprador com compras registradas: a exclusão é impedida para preservar o histórico.

## F4: Vender ingressos

**Ator principal:** Atendente/Operador. 
