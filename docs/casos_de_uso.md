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
