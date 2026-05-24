from __future__ import annotations

from dataclasses import dataclass
from math import ceil, log2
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
