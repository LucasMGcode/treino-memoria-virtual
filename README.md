# Treino de Memória Virtual - INF450 Prova 2

Ambiente local de treino para exercícios de memória virtual da Prova 2 de INF450.

## Conteúdo

- `notebooks/treino_memoria_virtual_p2.ipynb`: notebook principal de estudo.
- `src/memoria_virtual.py`: funções reutilizáveis para as contas.
- `assets/`: SVGs didáticos criados durante a resolução guiada.
- `docs/log_memoria_virtual_svgs.md`: log relacionando exercícios, conceitos e SVGs.

## Convenção adotada

Enquanto a dúvida enviada ao professor não for respondida, o Exercício 5 segue a convenção do Colab: a L1 é dimensionada para cobrir o espaço virtual possível, não apenas as L2 efetivamente usadas.

## Validação local

```bash
python3 -m compileall src
python3 -m json.tool notebooks/treino_memoria_virtual_p2.ipynb >/dev/null
```
