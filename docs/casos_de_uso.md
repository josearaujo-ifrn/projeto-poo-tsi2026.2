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
**Objetivo:** registrar uma compra com um ou mais ingressos de tipos diferentes para um único evento.

**Pré-condições:** existe um evento futuro com setores cadastrados e existe um comprador cadastrado.

**Fluxo principal:**

1. O atendente abre “Venda de ingressos” e seleciona o evento e o comprador.
2. Seleciona um setor e o tipo de ingresso (inteira, meia-entrada ou VIP).
3. Adiciona o ingresso ao carrinho. O sistema calcula o preço pelo método polimórfico `calcular_preco`.
4. Repete os passos 2 e 3 para os demais ingressos, respeitando o limite de seis por compra.
5. O sistema mostra a quantidade e o total do carrinho.
6. O atendente seleciona “Finalizar compra”.
7. O modelo valida os ingressos e o banco grava a compra e os códigos únicos.
8. A interface apresenta o identificador da compra, o valor total e os códigos dos ingressos.

**Fluxos alternativos e de exceção:**

- A1. Carrinho vazio, ausência de evento/comprador ou carrinho de outro evento: a finalização é bloqueada.
- A2. Sétimo ingresso: o sistema rejeita a inclusão por exceder o limite de seis.
- A3. Setor lotado: a venda é rejeitada e a disponibilidade não é alterada.
- A4. Limite de meia-entrada atingido: o modelo rejeita o ingresso de meia-entrada.
- A5. Evento já ocorrido: a venda é bloqueada.
- A6. Setor não pertence ao evento selecionado: a compra é rejeitada.
- A7. Falha ao gravar a compra: a transação SQLite é revertida e o modelo é recarregado para não manter alterações inconsistentes.

## F5: Cancelar compra

**Ator principal:** Atendente/Operador.  
**Objetivo:** cancelar uma compra elegível e devolver os ingressos à disponibilidade dos setores.

**Pré-condições:** existe uma compra ativa registrada e o evento começa em pelo menos 24 horas.

**Fluxo principal:**

1. O atendente abre “Compras e cancelamentos”.
2. Seleciona uma compra ativa.
3. Solicita o cancelamento e confirma a operação.
4. O modelo verifica a antecedência mínima de 24 horas.
5. Os ingressos são removidos da ocupação dos setores e a compra é marcada como cancelada no SQLite.
6. A interface atualiza o histórico e a disponibilidade.

**Fluxos alternativos e de exceção:**

- A1. Nenhuma compra selecionada: o sistema solicita uma seleção.
- A2. Compra já cancelada: nova tentativa é rejeitada.
- A3. Faltam menos de 24 horas para o evento ou o evento já começou: o cancelamento é impedido.
- A4. O atendente desiste na confirmação: nenhuma alteração é realizada.

## F6: Consultar bilheteria

**Ator principal:** Atendente/Operador.  
**Objetivo:** visualizar a quantidade vendida por tipo de ingresso, a receita total e a ocupação de cada setor de um evento.

**Pré-condições:** existe pelo menos um evento cadastrado.

**Fluxo principal:**

1. O atendente abre “Bilheteria e relatórios”.
2. Seleciona o evento desejado.
3. A bilheteria calcula o resumo com base nos ingressos ativos de cada setor.
4. A interface apresenta os totais de inteira, meia-entrada e VIP, a quantidade total, a receita e a ocupação/disponibilidade de cada setor.

**Fluxos alternativos e de exceção:**

- A1. Não existem eventos cadastrados: a tela informa que é necessário cadastrar um evento.
- A2. Evento sem vendas: o relatório apresenta quantidades e receita iguais a zero, e setores com ocupação de 0%.
- A3. Compras canceladas: seus ingressos não são contabilizados nas vendas ativas nem na receita atual.

## Regras do domínio contempladas

- Inteira: 100% do preço-base; meia-entrada: 50%; VIP: 150%.
- Até 6 ingressos por compra.
- Meia-entrada limitada a `int(capacidade × 0,40)` ingressos por setor.
- Não é permitida venda acima da capacidade nem para evento que já aconteceu.
- Cancelamento permitido somente quando faltam pelo menos 24 horas para o início do evento.
- O identificador de cada ingresso é gerado individualmente com UUID.
