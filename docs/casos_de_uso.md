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
