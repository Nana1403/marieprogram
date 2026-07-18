from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from models import Instruction, MemoryCell, Opcode


class AssemblyError(ValueError):
    pass


@dataclass(frozen=True)
class AssembledProgram:
    instructions: list[Instruction]
    memory: dict[int, MemoryCell]
    labels: dict[str, int]


INSTRUCTION_OPS = {
    Opcode.LOAD,
    Opcode.STORE,
    Opcode.ADD,
    Opcode.SUBT,
    Opcode.INPUT,
    Opcode.OUTPUT,
    Opcode.HALT,
}

DATA_OPS = {Opcode.DEC, Opcode.HEX}
NO_OPERAND_OPS = {Opcode.INPUT, Opcode.OUTPUT, Opcode.HALT}


def assemble(source: str) -> AssembledProgram:
    parsed_lines = list(_parse_source(source))
    if not parsed_lines:
        raise AssemblyError("Program is empty.")

    labels: dict[str, int] = {}
    address = 0
    for label, opcode_text, operand, line_no, raw_line in parsed_lines:
        if label:
            normalized = label.upper()
            if normalized in labels:
                raise AssemblyError(f"Duplicate label: {label} on line {line_no}")
            labels[normalized] = address
        _parse_opcode(opcode_text, line_no)
        address += 1

    instructions: list[Instruction] = []
    memory: dict[int, MemoryCell] = {}

    for address, (label, opcode_text, operand, line_no, raw_line) in enumerate(parsed_lines):
        opcode = _parse_opcode(opcode_text, line_no)
        normalized_label = label.upper() if label else None

        if opcode in DATA_OPS:
            value = _parse_data_value(opcode, operand, line_no)
            memory[address] = MemoryCell(
                address=address,
                label=normalized_label,
                value=value,
                source=raw_line,
            )
            continue

        normalized_operand = operand.upper() if operand else None
        if opcode in NO_OPERAND_OPS and normalized_operand:
            raise AssemblyError(f"{opcode.value} does not use an operand on line {line_no}")
        if opcode not in NO_OPERAND_OPS and not normalized_operand:
            raise AssemblyError(f"Missing operand for {opcode.value} on line {line_no}")
        if normalized_operand and normalized_operand not in labels:
            raise AssemblyError(f"Missing variable: {normalized_operand} on line {line_no}")

        instructions.append(
            Instruction(
                address=address,
                opcode=opcode,
                operand=normalized_operand,
                source=raw_line,
            )
        )
        memory[address] = MemoryCell(
            address=address,
            label=normalized_label,
            value=0,
            source=raw_line,
        )

    if not any(instruction.opcode == Opcode.HALT for instruction in instructions):
        raise AssemblyError("HALT instruction not found.")

    return AssembledProgram(instructions=instructions, memory=memory, labels=labels)


def _parse_source(source: str) -> Iterable[tuple[str | None, str, str | None, int, str]]:
    for line_no, raw in enumerate(source.splitlines(), start=1):
        line = raw.split("/", 1)[0].strip()
        if not line:
            continue

        label = None
        if "," in line:
            label_text, line = line.split(",", 1)
            label = label_text.strip()
            line = line.strip()
            if not label:
                raise AssemblyError(f"Missing label before comma on line {line_no}")

        parts = line.split(None, 1)
        if not parts:
            raise AssemblyError(f"Missing instruction on line {line_no}")

        opcode_text = parts[0]
        operand = parts[1].strip() if len(parts) > 1 else None
        yield label, opcode_text, operand, line_no, raw.strip()


def _parse_opcode(opcode_text: str, line_no: int) -> Opcode:
    try:
        return Opcode(opcode_text.upper())
    except ValueError as exc:
        raise AssemblyError(f"Unknown instruction: {opcode_text} on line {line_no}") from exc


def _parse_data_value(opcode: Opcode, operand: str | None, line_no: int) -> int:
    if operand is None:
        raise AssemblyError(f"Missing value for {opcode.value} on line {line_no}")
    try:
        if opcode == Opcode.DEC:
            return int(operand, 10)
        return int(operand, 16)
    except ValueError as exc:
        raise AssemblyError(f"Invalid {opcode.value} value: {operand} on line {line_no}") from exc