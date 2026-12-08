# Eventos com ingresso

## Visão geral do modelo
A classe Ingresso é abstrata e herda ABC, do módulo abc. Ela possui 3 subclasses: IngressoInteira, IngressoMeia e IngressoVIP.
A classe Setor possui uma lista de ingressos vendidos e seus métodos administram os ingressos.
A classe Evento possui uma lista de setores e seus métodos administram os setores.
A classe Comprador representa os dados dos compradores e não possui relacionamentos.
A classe Compra possui uma lista de ingressos e seu método comprar_ingresso() adiciona ingressos comprados a lista.
A classe Bilheteria possui listas de eventos, compradores e compras, seus métodos administram seus elementos e operações.

## Diagrama de classes
![Diagrama de Classes](img/diagrama_de_classes.png)
