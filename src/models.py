from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class Opcode(str, Enum):
    LOAD = "LOAD"
    STORE = "STORE"
    ADD = "ADD"
    SUBT = "SUBT"
    INPUT = "INPUT"
    OUTPUT = "OUTPUT"
    HALT = "HALT"
    DEC = "DEC"
    HEX = "HEX"


class Instruction(BaseModel):
    address: int = Field(ge=0)
    opcode: Opcode
    operand: Optional[str] = None
    value: Optional[int] = None
    source: str

    @field_validator("operand")
    @classmethod
    def normalize_operand(cls, value: Optional[str]) -> Optional[str]:
        return value.upper() if value else value


class MemoryCell(BaseModel):
    address: int = Field(ge=0)
    label: Optional[str] = None
    value: int = 0
    source: str = ""


class ProgramState(BaseModel):
    pc: int = 0
    ac: int = 0
    ir: str = ""
    halted: bool = False
    output: list[int] = Field(default_factory=list)
    current_instruction: str = ""
    last_memory_change: Optional[int] = None
    message: str = ""