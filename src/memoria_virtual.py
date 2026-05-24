from __future__ import annotations

from dataclasses import dataclass
from math import ceil, log2
import random
from typing import Dict

KB = 2**10
MB = 2**20
GB = 2**30


def bits(size: int) -> int:
    """Retorna log2(size), assumindo tamanho em potência de 2."""
    value = log2(size)
    if int(value) != value:
        raise ValueError(f"{size} não é potência de 2")
    return int(value)


def ceil_div(a: int, b: int) -> int:
    return (a + b - 1) // b


def pointer_size_bytes(frame_count: int) -> int:
    """Convenção do Colab do professor para tamanho do ponteiro."""
    frame_bits = ceil(log2(frame_count))
    if frame_bits < 9:
        return 1
    if frame_bits < 17:
        return 2
    return 4


@dataclass(frozen=True)
class BasicFields:
    virtual_bits: int
    physical_bits: int
    offset_bits: int
    virtual_page_bits: int
    frame_bits: int
    virtual_pages: int
    physical_frames: int
    pointer_size: int


def basic_fields(virtual_size: int, physical_size: int, page_size: int) -> BasicFields:
    offset = bits(page_size)
    physical_frames = physical_size // page_size
    return BasicFields(
        virtual_bits=bits(virtual_size),
        physical_bits=bits(physical_size),
        offset_bits=offset,
        virtual_page_bits=bits(virtual_size) - offset,
        frame_bits=bits(physical_size) - offset,
        virtual_pages=virtual_size // page_size,
        physical_frames=physical_frames,
        pointer_size=pointer_size_bytes(physical_frames),
    )


def one_level_table(virtual_size: int, physical_size: int, page_size: int) -> Dict[str, int]:
    f = basic_fields(virtual_size, physical_size, page_size)
    table_bytes = f.virtual_pages * f.pointer_size
    return {
        **f.__dict__,
        "table_bytes": table_bytes,
        "table_frames": ceil_div(table_bytes, page_size),
    }


def translate_one_level(
    virtual_size: int,
    physical_size: int,
    page_size: int,
    address: int,
    table_base: int = 0,
) -> Dict[str, int]:
    table = one_level_table(virtual_size, physical_size, page_size)
    virtual_page = address // page_size
    offset = address % page_size
    first_address = table_base + virtual_page * table["pointer_size"]
    allocated_frame = table["table_frames"]
    second_address = allocated_frame * page_size + offset
    return {
        **table,
        "address": address,
        "virtual_page": virtual_page,
        "offset": offset,
        "first_address": first_address,
        "allocated_frame": allocated_frame,
        "second_address": second_address,
    }


def two_level_full_virtual(virtual_size: int, physical_size: int, page_size: int) -> Dict[str, int]:
    f = basic_fields(virtual_size, physical_size, page_size)
    entries_per_l2 = page_size // f.pointer_size
    second_level_bits = bits(entries_per_l2)
    first_level_bits = f.virtual_page_bits - second_level_bits
    l2_tables = ceil_div(f.virtual_pages, entries_per_l2)
    l2_frames = l2_tables
    l1_bytes = l2_tables * f.pointer_size
    l1_frames = max(1, ceil_div(l1_bytes, page_size))
    return {
        **f.__dict__,
        "entries_per_l2": entries_per_l2,
        "second_level_bits": second_level_bits,
        "first_level_bits": first_level_bits,
        "l2_tables": l2_tables,
        "l2_frames": l2_frames,
        "l1_bytes": l1_bytes,
        "l1_frames": l1_frames,
        "total_table_frames": l1_frames + l2_frames,
    }


def two_level_for_data_pages(
    virtual_size: int,
    physical_size: int,
    page_size: int,
    data_pages: int,
) -> Dict[str, int]:
    f = basic_fields(virtual_size, physical_size, page_size)
    entries_per_l2 = page_size // f.pointer_size
    second_level_bits = bits(entries_per_l2)
    first_level_bits = f.virtual_page_bits - second_level_bits
    l2_tables = ceil_div(data_pages, entries_per_l2)
    l2_frames = l2_tables
    l1_bytes = l2_tables * f.pointer_size
    l1_frames = max(1, ceil_div(l1_bytes, page_size))
    return {
        **f.__dict__,
        "data_pages": data_pages,
        "entries_per_l2": entries_per_l2,
        "second_level_bits": second_level_bits,
        "first_level_bits": first_level_bits,
        "l2_tables": l2_tables,
        "l2_frames": l2_frames,
        "l1_bytes": l1_bytes,
        "l1_frames": l1_frames,
        "total_table_frames": l1_frames + l2_frames,
    }


def two_level_max_data_colab(virtual_size: int, physical_size: int, page_size: int) -> Dict[str, int]:
    """Replica a convenção do Exercício 5 do Colab.

    A L1 é dimensionada pelo espaço virtual possível. Isso difere do modelo
    sob demanda, no qual a L1 teria só entradas para as L2 efetivamente usadas.
    """
    f = basic_fields(virtual_size, physical_size, page_size)
    pointer_size = f.pointer_size
    entries_per_l2 = page_size // pointer_size
    package_size = 1 + entries_per_l2

    first = (virtual_size // page_size // page_size) * pointer_size * pointer_size
    first_fragment = max(first, page_size)
    free_page = (physical_size - first_fragment) // page_size
    complete = free_page // package_size
    remain = free_page % package_size - 1
    last = 1 if remain > 0 else 0
    frames_l1 = ceil_div(first_fragment, page_size)
    total = frames_l1 + complete + last
    pages = entries_per_l2 * complete + remain

    return {
        **f.__dict__,
        "entries_per_l2": entries_per_l2,
        "package_size": package_size,
        "first": first,
        "frames_L1": frames_l1,
        "free_page": free_page,
        "complete": complete,
        "remain": remain,
        "last": last,
        "total": total,
        "pages": pages,
    }


def two_level_one_data_page_colab_l1(
    virtual_size: int,
    physical_size: int,
    page_size: int,
) -> Dict[str, int]:
    """Variante do Colab: L1 completa e apenas uma tabela L2 alocada."""
    f = basic_fields(virtual_size, physical_size, page_size)
    entries_per_l2 = page_size // f.pointer_size
    second_level_bits = bits(entries_per_l2)
    first_level_bits = f.virtual_page_bits - second_level_bits
    possible_l2_tables = ceil_div(f.virtual_pages, entries_per_l2)
    l1_bytes = possible_l2_tables * f.pointer_size
    l1_frames = max(1, ceil_div(l1_bytes, page_size))
    return {
        **f.__dict__,
        "entries_per_l2": entries_per_l2,
        "second_level_bits": second_level_bits,
        "first_level_bits": first_level_bits,
        "possible_l2_tables": possible_l2_tables,
        "l2_frames": 1,
        "l1_bytes": l1_bytes,
        "l1_frames": l1_frames,
        "total_table_frames": l1_frames + 1,
    }


def two_level_for_data_pages_colab_l1(
    virtual_size: int,
    physical_size: int,
    page_size: int,
    data_pages: int,
) -> Dict[str, int]:
    """Variante mista: L1 completa pelo espaço virtual e L2 conforme dados usados."""
    f = basic_fields(virtual_size, physical_size, page_size)
    entries_per_l2 = page_size // f.pointer_size
    second_level_bits = bits(entries_per_l2)
    first_level_bits = f.virtual_page_bits - second_level_bits
    possible_l2_tables = ceil_div(f.virtual_pages, entries_per_l2)
    l1_bytes = possible_l2_tables * f.pointer_size
    l1_frames = max(1, ceil_div(l1_bytes, page_size))
    l2_tables = ceil_div(data_pages, entries_per_l2)
    return {
        **f.__dict__,
        "data_pages": data_pages,
        "entries_per_l2": entries_per_l2,
        "second_level_bits": second_level_bits,
        "first_level_bits": first_level_bits,
        "possible_l2_tables": possible_l2_tables,
        "l2_tables": l2_tables,
        "l2_frames": l2_tables,
        "l1_bytes": l1_bytes,
        "l1_frames": l1_frames,
        "total_table_frames": l1_frames + l2_tables,
    }


def format_size(value: int) -> str:
    units = [(GB, "GB"), (MB, "MB"), (KB, "KB")]
    for factor, suffix in units:
        if value >= factor and value % factor == 0:
            return f"{value // factor} {suffix}"
    return f"{value} bytes"


def format_hex(value: int) -> str:
    return f"0x{value:X}"


def _markdown_table(rows: list[tuple[str, object]]) -> str:
    body = "\n".join(f"| {name} | `{value}` |" for name, value in rows)
    return "| Campo | Valor |\n|---|---:|\n" + body


def _rng(seed: int | None) -> random.Random:
    return random.Random(seed)


def _pick_valid_basic(r: random.Random) -> tuple[int, int, int]:
    virtual_sizes = [256 * MB, 512 * MB, 1 * GB, 2 * GB, 4 * GB, 8 * GB, 16 * GB, 32 * GB, 128 * GB]
    physical_sizes = [4 * MB, 8 * MB, 16 * MB, 32 * MB, 64 * MB, 128 * MB, 512 * MB]
    page_sizes = [256, 512, 1 * KB, 2 * KB, 4 * KB, 8 * KB]
    cases: list[tuple[int, int, int]] = []
    for v in virtual_sizes:
        for ph in physical_sizes:
            for p in page_sizes:
                if p <= ph and p <= v:
                    try:
                        table = one_level_table(v, ph, p)
                    except ValueError:
                        continue
                    if table["table_frames"] < table["physical_frames"]:
                        cases.append((v, ph, p))
    return r.choice(cases)


def _question_payload(kind: str, statement: str, solution_rows: list[tuple[str, object]], formula: str = "") -> Dict[str, object]:
    solution = _markdown_table(solution_rows)
    if formula:
        solution = formula.rstrip() + "\n\n" + solution
    return {
        "tipo": kind,
        "enunciado_md": statement,
        "gabarito_md": solution,
        "campos": dict(solution_rows),
    }


def training_question_one_level_table(seed: int | None = None) -> Dict[str, object]:
    r = _rng(seed)
    virtual_size, physical_size, page_size = _pick_valid_basic(r)
    ans = one_level_table(virtual_size, physical_size, page_size)
    statement = f"""## Questão gerada - Tabela de páginas com 1 nível

Calcule o tamanho da tabela de páginas.

```text
Memória virtual: {format_size(virtual_size)}
Memória física: {format_size(physical_size)}
Tamanho da página: {format_size(page_size)}
Paginação: 1 nível
```

Preencha: bits virtuais, bits físicos, offset, bits da página virtual, bits da moldura, tamanho do ponteiro, tamanho da tabela em bytes e em molduras.
"""
    rows = [
        ("bits virtuais", ans["virtual_bits"]),
        ("bits físicos", ans["physical_bits"]),
        ("offset", ans["offset_bits"]),
        ("bits da página virtual", ans["virtual_page_bits"]),
        ("bits da moldura física", ans["frame_bits"]),
        ("páginas virtuais", ans["virtual_pages"]),
        ("molduras físicas", ans["physical_frames"]),
        ("tamanho do ponteiro", f'{ans["pointer_size"]} bytes'),
        ("tamanho da tabela", f'{ans["table_bytes"]} bytes'),
        ("tabela em molduras", ans["table_frames"]),
    ]
    formula = """```text
offset = log2(tamanho da página)
páginas virtuais = memória virtual / tamanho da página
tabela em bytes = páginas virtuais * tamanho do ponteiro
tabela em molduras = ceil(tabela em bytes / tamanho da página)
```"""
    return _question_payload("tabela_1_nivel", statement, rows, formula)


def training_question_one_level_translation(seed: int | None = None) -> Dict[str, object]:
    r = _rng(seed)
    virtual_size, physical_size, page_size = _pick_valid_basic(r)
    table = one_level_table(virtual_size, physical_size, page_size)
    max_page = min(table["virtual_pages"] - 1, 4095)
    virtual_page = r.randint(1, max_page)
    offset = r.randint(0, page_size - 1)
    address = virtual_page * page_size + offset
    ans = translate_one_level(virtual_size, physical_size, page_size, address)
    statement = f"""## Questão gerada - Tradução com tabela de 1 nível

Separe o endereço virtual em página e offset. Depois calcule o primeiro acesso físico à tabela e o segundo acesso físico ao dado.

```text
Memória virtual: {format_size(virtual_size)}
Memória física: {format_size(physical_size)}
Tamanho da página: {format_size(page_size)}
Endereço virtual: {format_hex(address)}
Base física da tabela: 0
Primeira moldura livre: logo após a tabela
```
"""
    rows = [
        ("página virtual", format_hex(ans["virtual_page"])),
        ("offset", format_hex(ans["offset"])),
        ("tamanho do ponteiro", f'{ans["pointer_size"]} bytes'),
        ("molduras ocupadas pela tabela", ans["table_frames"]),
        ("primeiro acesso físico", format_hex(ans["first_address"])),
        ("moldura física alocada", ans["allocated_frame"]),
        ("segundo acesso físico", format_hex(ans["second_address"])),
    ]
    formula = """```text
página virtual = endereço virtual // tamanho da página
offset = endereço virtual % tamanho da página
primeiro acesso = base da tabela + página virtual * tamanho do ponteiro
moldura alocada = primeira moldura livre
segundo acesso = moldura alocada * tamanho da página + offset
```"""
    return _question_payload("traducao_1_nivel", statement, rows, formula)


def training_question_two_level_full(seed: int | None = None) -> Dict[str, object]:
    r = _rng(seed)
    virtual_size, physical_size, page_size = _pick_valid_basic(r)
    ans = two_level_full_virtual(virtual_size, physical_size, page_size)
    statement = f"""## Questão gerada - Paginação em 2 níveis cobrindo o espaço virtual

Calcule o número mínimo de molduras ocupadas pelas tabelas de página em 2 níveis.

```text
Memória virtual: {format_size(virtual_size)}
Memória física: {format_size(physical_size)}
Tamanho da página: {format_size(page_size)}
Cada tabela L2 ocupa 1 moldura
```
"""
    rows = [
        ("bits virtuais", ans["virtual_bits"]),
        ("bits físicos", ans["physical_bits"]),
        ("offset", ans["offset_bits"]),
        ("bits da moldura física", ans["frame_bits"]),
        ("tamanho do ponteiro", f'{ans["pointer_size"]} bytes'),
        ("entradas por L2", ans["entries_per_l2"]),
        ("bits do segundo nível", ans["second_level_bits"]),
        ("bits do primeiro nível", ans["first_level_bits"]),
        ("molduras L2", ans["l2_frames"]),
        ("molduras L1", ans["l1_frames"]),
        ("total de molduras da tabela", ans["total_table_frames"]),
    ]
    formula = """```text
entradas por L2 = tamanho da página / tamanho do ponteiro
bits L2 = log2(entradas por L2)
bits L1 = bits da página virtual - bits L2
molduras L2 = ceil(páginas virtuais / entradas por L2)
molduras L1 = ceil((molduras L2 * ponteiro) / tamanho da página)
```"""
    return _question_payload("dois_niveis_total", statement, rows, formula)


def training_question_two_level_data_pages(seed: int | None = None) -> Dict[str, object]:
    r = _rng(seed)
    virtual_size, physical_size, page_size = _pick_valid_basic(r)
    base = basic_fields(virtual_size, physical_size, page_size)
    entries_per_l2 = page_size // base.pointer_size
    multiples = [1, 2, 3, 4, 6, 8]
    data_pages = min(base.virtual_pages, entries_per_l2 * r.choice(multiples))
    ans = two_level_for_data_pages(virtual_size, physical_size, page_size, data_pages)
    statement = f"""## Questão gerada - X páginas de dados em 2 níveis

Calcule o número mínimo de molduras ocupadas pelas tabelas para mapear apenas as páginas de dados informadas.

```text
Páginas de dados: {data_pages}
Memória virtual: {format_size(virtual_size)}
Memória física: {format_size(physical_size)}
Tamanho da página: {format_size(page_size)}
Cada tabela L2 ocupa 1 moldura
Modelo: L1 sob demanda
```
"""
    rows = [
        ("bits virtuais", ans["virtual_bits"]),
        ("bits físicos", ans["physical_bits"]),
        ("offset", ans["offset_bits"]),
        ("bits da moldura física", ans["frame_bits"]),
        ("tamanho do ponteiro", f'{ans["pointer_size"]} bytes'),
        ("entradas por L2", ans["entries_per_l2"]),
        ("bits do segundo nível", ans["second_level_bits"]),
        ("bits do primeiro nível", ans["first_level_bits"]),
        ("molduras L2", ans["l2_frames"]),
        ("molduras L1", ans["l1_frames"]),
        ("total de molduras da tabela", ans["total_table_frames"]),
    ]
    formula = """```text
molduras L2 = ceil(páginas de dados / entradas por L2)
bytes da L1 = molduras L2 * tamanho do ponteiro
molduras L1 = max(1, ceil(bytes da L1 / tamanho da página))
total = molduras L1 + molduras L2
```"""
    return _question_payload("dois_niveis_x_paginas", statement, rows, formula)


def training_question_max_data(seed: int | None = None) -> Dict[str, object]:
    r = _rng(seed)
    cases = [
        (8 * GB, 64 * MB, 1 * KB),
        (16 * GB, 128 * MB, 2 * KB),
        (32 * GB, 128 * MB, 2 * KB),
        (128 * GB, 512 * MB, 4 * KB),
    ]
    virtual_size, physical_size, page_size = r.choice(cases)
    ans = two_level_max_data_colab(virtual_size, physical_size, page_size)
    statement = f"""## Questão gerada - Máximo de dados com mínimo de ponteiros

Calcule quantas molduras de tabela são necessárias e quantas páginas de dados cabem, seguindo a convenção do Colab: L1 dimensionada pelo espaço virtual possível.

```text
Memória virtual: {format_size(virtual_size)}
Memória física: {format_size(physical_size)}
Tamanho da página: {format_size(page_size)}
Paginação: 2 níveis
Convenção: L1 completa pelo espaço virtual
```
"""
    rows = [
        ("molduras físicas totais", ans["physical_frames"]),
        ("tamanho do ponteiro", f'{ans["pointer_size"]} bytes'),
        ("entradas por L2", ans["entries_per_l2"]),
        ("pacote completo", f'{ans["package_size"]} molduras'),
        ("first", f'{ans["first"]} bytes'),
        ("frames_L1", ans["frames_L1"]),
        ("free_page", ans["free_page"]),
        ("complete", ans["complete"]),
        ("remain", ans["remain"]),
        ("last", ans["last"]),
        ("total", f'{ans["total"]} molduras de tabela'),
        ("pages", f'{ans["pages"]} páginas de dados'),
    ]
    formula = """```text
first = tamanho da L1 em bytes
frames_L1 = ceil(first / tamanho da página)
free_page = molduras físicas - frames_L1
pacote completo = 1 L2 + entradas_por_L2 dados
complete = free_page // pacote completo
remain = free_page % pacote completo - 1
last = 1 se remain > 0
total = frames_L1 + complete + last
pages = complete * entradas_por_L2 + remain
```"""
    return _question_payload("maximo_dados", statement, rows, formula)


TIPOS_QUESTAO_TREINO = {
    "Exercício 1 - tabela de 1 nível": training_question_one_level_table,
    "Exercício 2 - tradução com 1 nível": training_question_one_level_translation,
    "Exercício 3 - dois níveis cobrindo virtual": training_question_two_level_full,
    "Exercício 4 - X páginas de dados": training_question_two_level_data_pages,
    "Exercício 5 - máximo de dados": training_question_max_data,
}


def gerar_questao(tipo: str, seed: int | None = None) -> Dict[str, object]:
    if tipo not in TIPOS_QUESTAO_TREINO:
        valid = ", ".join(TIPOS_QUESTAO_TREINO)
        raise ValueError(f"Tipo inválido: {tipo}. Use um destes: {valid}")
    return TIPOS_QUESTAO_TREINO[tipo](seed)
