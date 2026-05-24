# Log de Exercícios e SVGs - Memória Virtual

Data de criação do log: `2026-05-24`

Este arquivo relaciona os exercícios guiados de memória virtual com os SVGs criados durante o estudo. A ideia é facilitar consulta posterior e servir como base para montar um Colab organizado.

## Fontes de estudo

- `../../notebooks/prova2/Exercicios_de_Memoria_Virtual.ipynb`
- `../../notebooks/prova2/Introdução_a_Memoria_Virtual_Inf450_2023.ipynb`
- `../../p2a24.md`

## Exercício 1 - Tamanho da tabela com 1 nível

Enunciado usado no estudo:

```text
Memória virtual: 1 GB
Memória física: 16 MB
Página: 4 KB
Paginação: 1 nível
```

Objetivo:

- calcular bits de endereço virtual e físico;
- calcular offset;
- calcular página virtual e moldura física;
- calcular tamanho da tabela de páginas em bytes;
- calcular tamanho da tabela de páginas em molduras.

Resultado principal:

```text
Endereço virtual: 30 bits
Endereço físico: 24 bits
Offset: 12 bits
Página virtual: 18 bits
Moldura física: 12 bits
Ponteiro: 2 bytes
Tabela: 512 KB
Tabela em molduras: 128 molduras
```

SVG relacionado:

- `../assets/memoria_virtual_molduras_1gb_16mb_4kb.svg`

Observação:

- Esse SVG também ajuda no Exercício 2, porque mostra a memória física, a tabela ocupando as primeiras molduras e a primeira moldura livre.

## Exercício 2 - Tradução de endereço com 1 nível

Enunciado usado no estudo:

```text
Memória virtual: 1 GB
Memória física: 16 MB
Página: 4 KB
Endereço virtual: 0x1E3FD
Tabela começa no endereço físico 0
Primeiro acesso aloca a primeira moldura livre
```

Objetivo:

- separar o endereço virtual em página e offset;
- calcular o primeiro acesso físico para consultar a tabela;
- identificar a primeira moldura livre;
- calcular o segundo acesso físico, isto é, o endereço físico final do dado.

Resultado principal:

```text
Página virtual: 0x1E
Offset: 0x3FD
Primeiro endereço físico: 0x3C
Moldura física alocada: 128 = 0x80
Segundo endereço físico: 0x803FD
```

SVG relacionado:

- `../assets/memoria_virtual_molduras_1gb_16mb_4kb.svg`

Conceito reforçado:

```text
A tabela ocupa molduras físicas.
Como ela ocupa as molduras 0 até 127, a primeira moldura livre é a 128.
```

## Exercício 3 - Paginação em 2 níveis para cobrir todo o espaço virtual

Enunciado usado no estudo:

```text
Memória virtual: 1 GB
Memória física: 16 MB
Página: 4 KB
Paginação: 2 níveis
Cada tabela de segundo nível ocupa 1 moldura
```

Objetivo:

- entender a divisão do endereço virtual em primeiro nível, segundo nível e offset;
- calcular quantas entradas cabem em uma página de tabela;
- calcular quantas tabelas de segundo nível são necessárias;
- calcular a moldura ocupada pelo primeiro nível;
- calcular o total mínimo de molduras da tabela.

Resultado principal:

```text
Endereço virtual: 30 bits
Endereço físico: 24 bits
Offset: 12 bits
Moldura física: 12 bits
Ponteiro: 2 bytes
Entradas por tabela L2: 2048 = 2^11
Bits do segundo nível: 11
Bits do primeiro nível: 7
Molduras L2: 128
Molduras L1: 1
Total mínimo: 129 molduras
```

SVG relacionado:

- `../assets/memoria_virtual_2_niveis_1gb_16mb_4kb.svg`

Conceito reforçado:

```text
Os níveis pertencem à tradução do endereço virtual.
As tabelas desses níveis são estruturas guardadas em molduras físicas.
```

## Exercício 4 - Paginação em 2 níveis para X páginas de dados

Enunciado usado no estudo:

```text
Páginas de dados na memória: 6144 páginas
Memória virtual: 128 GB
Memória física: 512 MB
Página: 4 KB
Paginação: 2 níveis
Cada tabela de segundo nível ocupa 1 moldura
```

Objetivo:

- diferenciar mapear todo o espaço virtual de mapear apenas X páginas de dados;
- entender o conceito de entrada da tabela;
- entender que página é lógica/virtual e moldura é física/real;
- calcular quantas tabelas L2 são necessárias;
- calcular quantas molduras L1 e L2 são ocupadas pelos ponteiros.

Resultado principal:

```text
Endereço virtual: 37 bits
Endereço físico: 29 bits
Offset: 12 bits
Moldura física: 17 bits
Ponteiro: 4 bytes
Entradas por tabela L2: 4096 / 4 = 1024 = 2^10
Bits do segundo nível: 10
Bits do primeiro nível: 15
Páginas de dados: 6144
Tabelas L2 necessárias: 6144 / 1024 = 6
Molduras L2: 6
Molduras L1: 1
Total mínimo: 7 molduras
```

SVGs relacionados:

- `../assets/memoria_virtual_2_niveis_x_paginas_128gb_512mb_4kb.svg`
- `../assets/memoria_virtual_ex4_conceitos_l1_l2_molduras.svg`
- `../assets/memoria_virtual_ex4_dois_retangulos.svg`

Versão recomendada para futuro Colab:

- `../assets/memoria_virtual_ex4_dois_retangulos.svg`

Motivo:

- é a versão mais didática;
- mostra memória virtual e memória física como dois mundos separados;
- explica página, entrada, tabela e moldura;
- mostra que a moldura é a unidade mínima de alocação;
- mostra a subutilização da moldura L1.

Conceitos reforçados:

```text
Página = unidade lógica/virtual.
Moldura = unidade física/real da RAM.
Página e moldura têm o mesmo tamanho.
Neste exercício, ambas têm 4 KB.
```

```text
Entrada = uma linha da tabela.
Entrada L1 aponta para uma tabela L2.
Entrada L2 aponta para uma moldura de dados.
```

```text
A moldura é a unidade mínima de alocação.
Mesmo que a tabela L1 use só 24 bytes, ela ocupa 1 moldura inteira de 4 KB.
```


## Exercício 5 - Máximo de dados com mínimo de ponteiros

Enunciado/base do Colab:

```text
Máximo de Dados com Mínimo de Ponteiros em um sistema de 2 níveis
```

Caso discutido no estudo:

```text
Memória virtual: 128 GB
Memória física: 512 MB
Página: 4 KB
Paginação: 2 níveis
```

Objetivo:

- entender o problema de maximização;
- calcular quantas páginas de dados cabem na memória física quando também é preciso reservar molduras para L1 e L2;
- entender a convenção do Colab para a L1;
- relacionar os nomes do código com os conceitos do exercício.

Resultado/conceitos principais:

```text
Memória física = 512 MB = 2^29 bytes
Página = 4 KB = 2^12 bytes
Molduras físicas totais = 2^29 / 2^12 = 2^17
Bits da moldura = 17
Ponteiro = 4 bytes, pela convenção do Colab
Entradas por L2 = 4 KB / 4 B = 1024 = 2^10
Pacote completo = 1 moldura L2 + 1024 molduras de dados = 1025 molduras
```

Convenção importante do Colab:

```text
A L1 é dimensionada para o espaço virtual possível, não apenas para as L2 efetivamente usadas no cenário.
```

Para o caso discutido:

```text
Memória virtual = 128 GB = 2^37
Página = 4 KB = 2^12
Páginas virtuais = 2^37 / 2^12 = 2^25
Cada L2 cobre 2^10 páginas
Entradas L1 possíveis = 2^25 / 2^10 = 2^15
Tamanho da L1 = 2^15 * 4 B = 2^17 B = 128 KB
Molduras L1 = 2^17 / 2^12 = 2^5 = 32 molduras
```

No código do Colab:

```python
first = v / p / p * pointer_size * pointer_size
free_page = math.floor((ph - fragment(first, p)) / p)
complete = free_page // (1 + p / pointer_size)
remain = free_page % (1 + p / pointer_size) - 1
frames_L1 = math.ceil(fragment(first, p) / p)
total = frames_L1 + complete + last
pages = p * complete / pointer_size + remain
```

Relação código/conceito:

| Código | Conceito |
|---|---|
| `first` | tamanho da L1 em bytes |
| `frames_L1` | molduras ocupadas pela L1 |
| `free_page` | molduras físicas livres depois de reservar L1 |
| `complete` | pacotes completos `[1 L2 + dados]` |
| `remain` | páginas de dados no pacote parcial |
| `last` | indica se existe uma L2 parcial final |
| `total` | molduras de tabela, L1 + L2 completas + L2 parcial |
| `pages` | páginas de dados que cabem |

Ponto de dúvida registrado:

```text
No modelo sob demanda, se apenas 128 tabelas L2 fossem usadas, a L1 precisaria de 128 entradas.
128 entradas * 4 B = 512 B, cabendo em 1 moldura de 4 KB.
Mas no modelo do Colab, a L1 é calculada para o espaço virtual inteiro e ocupa 32 molduras.
```

Pergunta pendente ao professor:

```text
Na prova, devemos seguir a convenção do Colab, reservando a L1 completa para o espaço virtual inteiro, ou pode ser usado o cálculo mínimo sob demanda?
```

Outra dúvida pendente:

```text
Na divisão por pacotes completos, o pacote tem 1025 molduras.
Se cair na prova, é aceitável aproximar por 1024 e indicar o arredondamento, ou é esperado fazer a conta exata com 1025?
```

SVG relacionado:

- `../assets/memoria_virtual_l1_l2_relacao.svg`

Versão recomendada para esclarecer a questão 5:

- `../assets/memoria_virtual_l1_l2_relacao.svg`

Motivo:

- mostra que cada entrada L1 aponta para uma tabela L2;
- mostra que cada tabela L2 ocupa 1 moldura;
- mostra que cada L2 tem 1024 entradas;
- mostra que cada entrada L2 aponta para uma moldura de dados;
- explica por que a L1 pode ocupar 32 molduras no modelo do Colab.

Conceitos reforçados:

```text
L1 não aponta diretamente para dados.
L1 aponta para tabelas L2.
L2 aponta para molduras de dados.
```

```text
Uma tabela L2 pode estar parcialmente usada e ainda assim ocupar 1 moldura inteira.
```

```text
A moldura é a unidade mínima de alocação.
```

## Observações para um Colab futuro

Sugestão de ordem para o Colab:

1. Introdução curta: página, moldura, tabela e entrada.
2. Exercício 1 com `memoria_virtual_molduras_1gb_16mb_4kb.svg`.
3. Exercício 2 usando o mesmo SVG, focando nos dois acessos.
4. Exercício 3 com `memoria_virtual_2_niveis_1gb_16mb_4kb.svg`.
5. Exercício 4 com `memoria_virtual_ex4_dois_retangulos.svg`.
6. Exercício 5 com `memoria_virtual_l1_l2_relacao.svg`.
7. Fechamento com checklist de método.

Checklist de método para memória virtual:

```text
1. Calcular bits do endereço virtual.
2. Calcular bits do endereço físico.
3. Calcular offset pelo tamanho da página.
4. Calcular bits da página virtual.
5. Calcular bits da moldura física.
6. Definir tamanho do ponteiro pela convenção do professor.
7. Calcular quantas entradas cabem em uma página de tabela.
8. Em 2 níveis, calcular quantas tabelas L2 são necessárias.
9. Calcular quantas molduras a L1 ocupa.
10. Verificar se a questão usa L1 sob demanda ou L1 completa pelo espaço virtual, como no Colab.
11. Somar molduras L1 + L2 quando a pergunta for espaço ocupado pela tabela.
```

## Pendências

- Criar exercícios equivalentes com os dados reais das questões 3, 4 e 5 da Prova 2 de 2024.
- Decidir se os SVGs serão incorporados diretamente em um novo Colab ou referenciados como arquivos externos.
- Criar uma versão final limpa dos SVGs com numeração visual padronizada.
