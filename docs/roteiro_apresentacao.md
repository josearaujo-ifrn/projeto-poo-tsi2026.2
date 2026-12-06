# Roteiro de apresentação — Tema 3: Eventos com ingresso

O enunciado prevê uma apresentação entre **15 e 18 minutos**, com participação de todos os integrantes e demonstração de pelo menos duas situações de erro tratadas.

## Sugestão de divisão do tempo

| Parte | Tempo sugerido | O que apresentar |
| --- | ---: | --- |
| Problema e objetivo | 1 min 30 s | Contextualizar a produtora, eventos, setores, ingressos e controle de lotação. |
| Modelo orientado a objetos | 4 min 30 s | Diagrama, classe abstrata `Ingresso`, subclasses, polimorfismo, composição, agregação, encapsulamento e exceções. |
| Demonstração | 7 min 30 s | Cadastrar evento, setor e comprador; realizar uma compra com tipos diferentes; consultar relatório; cancelar uma compra elegível. |
| Decisões e conclusão | 2 min | Explicar SQLite, independência do modelo, testes e limitações conhecidas. |

A equipe pode ajustar a divisão, mantendo a duração total entre 15 e 18 minutos.

## Fluxo de demonstração recomendado

1. Abrir a aplicação com o banco de dados local criado automaticamente.
2. Na aba **Eventos e setores**, cadastrar um evento com data futura.
3. Selecionar esse evento e cadastrar um setor com capacidade conhecida e preço-base de R$ 100,00.
4. Na aba **Compradores**, cadastrar um comprador.
5. Na aba **Venda de ingressos**, selecionar evento e comprador e adicionar, por exemplo, uma inteira, uma meia-entrada e uma VIP.
6. Finalizar a compra e mostrar o total esperado de R$ 300,00 e os códigos individuais dos ingressos.
7. Abrir **Bilheteria e relatórios** e mostrar quantidades, receita e ocupação do setor.
8. Abrir **Compras e cancelamentos**, selecionar a compra e cancelar quando o evento estiver a mais de 24 horas de distância.
9. Voltar ao relatório e mostrar a atualização das vendas ativas e da ocupação.

## Duas situações de erro para preparar

**Situação 1 — limite de meia-entrada:** configure um setor de capacidade 10. O limite é `int(10 × 0,40) = 4`. Depois de registrar quatro ingressos de meia-entrada ativos, tente adicionar o quinto. A interface deve apresentar uma mensagem e não concluir a venda.

**Situação 2 — cancelamento fora do prazo:** use um evento que comece em menos de 24 horas, registre uma compra e tente cancelá-la. O modelo deve lançar `CancelamentoNaoPermitidoError` e a interface deve mostrar a mensagem sem encerrar o programa.

Como alternativa para a demonstração de validação, tente inserir o sétimo ingresso de uma compra: o máximo permitido é seis.

## Conceitos que cada integrante deve saber explicar

- **Abstração:** `Ingresso` define o contrato comum e não pode ser instanciada diretamente.
- **Herança:** `IngressoInteira`, `IngressoMeia` e `IngressoVIP` herdam de `Ingresso` e reutilizam seu construtor com `super()`.
- **Polimorfismo:** `Compra.calcular_total()` e o relatório chamam `calcular_preco()` pela interface comum; a subclasse concreta escolhe a fórmula.
- **Composição:** `Evento` compõe `Setor`; `Compra` compõe `Ingresso`.
- **Agregação:** `Bilheteria` mantém referências a `Evento` e `Comprador`.
- **Encapsulamento:** propriedades protegem os atributos e validam o estado.
- **Exceções:** as regras de negócio lançam exceções derivadas de `IngressoError`; a interface converte essas ocorrências em mensagens.
- **Persistência:** `BancoDados` cria o esquema SQLite automaticamente e mantém os dados entre execuções.
- **Independência:** o pacote `modelo/` funciona sem PySide6; a interface recebe o objeto `Bilheteria` no construtor.

## Perguntas de revisão para a equipe

1. Por que `Ingresso` é abstrata e por que não devemos instanciá-la diretamente?
2. Como o programa calcula o preço sem um bloco `if/elif` para cada tipo de ingresso?
3. Qual a diferença entre composição e agregação nos relacionamentos desenhados?
4. Onde é validado o limite de meia-entrada e onde a interface trata a exceção?
5. Como a compra é revertida quando uma operação de persistência falha?
6. Por que o arquivo SQLite não precisa estar versionado no GitHub?
