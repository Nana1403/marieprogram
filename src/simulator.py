from __future__ import annotations

from copy import deepcopy
from typing import Callable

from assembler import AssembledProgram
from models import Instruction, MemoryCell, Opcode, ProgramState


InputProvider = Callable[[], int]


class SimulatorError(RuntimeError):
    pass


class MarieSimulator:
    def __init__(self, program: AssembledProgram, input_provider: InputProvider | None = None):
        self.program = program
        self.input_provider = input_provider or (lambda: 0)
        self.instructions_by_address: dict[int, Instruction] = {
            instruction.address: instruction for instruction in program.instructions
        }
        self.memory: dict[int, MemoryCell] = deepcopy(program.memory)
        self.state = ProgramState()

    def reset(self) -> ProgramState:
        self.memory = deepcopy(self.program.memory)
        self.state = ProgramState()
        return self.state

    def step(self) -> ProgramState:
        if self.state.halted:
            self.state.message = "Program is already halted."
            return self.state

        instruction = self.instructions_by_address.get(self.state.pc)
        if instruction is None:
            raise SimulatorError(f"No executable instruction at address {self.state.pc}.")

        self.state.ir = _format_instruction(instruction)
        self.state.current_instruction = instruction.source
        self.state.last_memory_change = None
        self.state.message = _beginner_message(instruction)

        next_pc = self.state.pc + 1
        operand_address = self._operand_address(instruction)

        if instruction.opcode == Opcode.LOAD:
            self.state.ac = self.memory[operand_address].value
        elif instruction.opcode == Opcode.STORE:
            self.memory[operand_address].value = self.state.ac
            self.state.last_memory_change = operand_address
        elif instruction.opcode == Opcode.ADD:
            self.state.ac += self.memory[operand_address].value
        elif instruction.opcode == Opcode.SUBT:
            self.state.ac -= self.memory[operand_address].value
        elif instruction.opcode == Opcode.INPUT:
            self.state.ac = int(self.input_provider())
        elif instruction.opcode == Opcode.OUTPUT:
            self.state.output.append(self.state.ac)
        elif instruction.opcode == Opcode.HALT:
            self.state.halted = True
            next_pc = self.state.pc
            self.state.message = "HALT stops the program."

        self.state.pc = next_pc
        return self.state

    def _operand_address(self, instruction: Instruction) -> int:
        if instruction.operand is None:
            return -1
        return self.program.labels[instruction.operand]


def _format_instruction(instruction: Instruction) -> str:
    if instruction.operand:
        return f"{instruction.opcode.value} {instruction.operand}"
    return instruction.opcode.value


def _beginner_message(instruction: Instruction) -> str:
    operand = instruction.operand or ""
    messages = {
        Opcode.LOAD: f"LOAD copies the value from {operand} into the Accumulator.",
        Opcode.STORE: f"STORE copies the Accumulator into memory label {operand}.",
        Opcode.ADD: f"ADD increases the Accumulator by the value stored in {operand}.",
        Opcode.SUBT: f"SUBT decreases the Accumulator by the value stored in {operand}.",
        Opcode.INPUT: "INPUT puts a number from the user into the Accumulator.",
        Opcode.OUTPUT: "OUTPUT sends the Accumulator value to the output area.",
    }
    return messages.get(instruction.opcode, "")
