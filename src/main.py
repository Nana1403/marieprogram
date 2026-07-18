from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from ai_helper import ask_marie
from assembler import AssemblyError, assemble
from simulator import MarieSimulator, SimulatorError


SAMPLE_CODE = """LOAD X
ADD Y
STORE Z
OUTPUT
HALT

X, DEC 5
Y, DEC 10
Z, DEC 0
"""


class MarieVisualTutor(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("MARIE Visual Tutor")
        self.geometry("1100x720")
        self.minsize(900, 620)

        self.simulator: MarieSimulator | None = None
        self.highlighted_register = ""
        self.highlighted_memory_address: int | None = None

        self._build_layout()
        self.editor.insert("1.0", SAMPLE_CODE)

    def _build_layout(self) -> None:
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        editor_frame = ttk.Frame(self, padding=12)
        editor_frame.grid(row=0, column=0, sticky="nsew")
        editor_frame.rowconfigure(1, weight=1)
        editor_frame.columnconfigure(0, weight=1)

        ttk.Label(editor_frame, text="MARIE Code Editor", font=("Arial", 16, "bold")).grid(
            row=0, column=0, sticky="w"
        )
        self.editor = tk.Text(editor_frame, wrap="none", height=20, font=("Menlo", 13))
        self.editor.grid(row=1, column=0, sticky="nsew", pady=8)

        button_row = ttk.Frame(editor_frame)
        button_row.grid(row=2, column=0, sticky="ew")
        ttk.Button(button_row, text="Assemble", command=self.assemble_program).pack(side="left")
        ttk.Button(button_row, text="Next Step", command=self.next_step).pack(side="left", padx=8)
        ttk.Button(button_row, text="Reset", command=self.reset_program).pack(side="left")
        ttk.Button(button_row, text="Ask MARIE", command=self.ask_ai).pack(side="right")

        ttk.Label(editor_frame, text="Messages").grid(row=3, column=0, sticky="w", pady=(12, 0))
        self.message_box = tk.Text(editor_frame, height=8, wrap="word", state="disabled")
        self.message_box.grid(row=4, column=0, sticky="ew")

        visual_frame = ttk.Frame(self, padding=12)
        visual_frame.grid(row=0, column=1, sticky="nsew")
        visual_frame.rowconfigure(5, weight=1)
        visual_frame.columnconfigure(0, weight=1)

        ttk.Label(visual_frame, text="Visual Computer Diagram", font=("Arial", 16, "bold")).grid(
            row=0, column=0, sticky="w"
        )

        registers = ttk.Frame(visual_frame)
        registers.grid(row=1, column=0, sticky="ew", pady=8)
        registers.columnconfigure((0, 1, 2), weight=1)
        self.pc_var = tk.StringVar(value="PC: 0")
        self.ir_var = tk.StringVar(value="IR: ")
        self.ac_var = tk.StringVar(value="AC: 0")
        self.register_labels = {
            "pc": self._register_box(registers, "Program Counter", self.pc_var, 0),
            "ir": self._register_box(registers, "Instruction Register", self.ir_var, 1),
            "ac": self._register_box(registers, "Accumulator", self.ac_var, 2),
        }

        ttk.Label(visual_frame, text="Current Instruction").grid(row=2, column=0, sticky="w")
        self.current_instruction_var = tk.StringVar(value="Assemble the program to begin.")
        ttk.Label(
            visual_frame,
            textvariable=self.current_instruction_var,
            relief="solid",
            padding=8,
            anchor="w",
        ).grid(row=3, column=0, sticky="ew", pady=(2, 10))

        memory_output = ttk.PanedWindow(visual_frame, orient="vertical")
        memory_output.grid(row=5, column=0, sticky="nsew")

        memory_frame = ttk.Frame(memory_output)
        memory_frame.rowconfigure(0, weight=1)
        memory_frame.columnconfigure(0, weight=1)
        self.memory_table = ttk.Treeview(
            memory_frame,
            columns=("address", "label", "value", "source"),
            show="headings",
            height=12,
        )
        for column, title, width in (
            ("address", "Address", 80),
            ("label", "Label", 90),
            ("value", "Value", 90),
            ("source", "Source", 260),
        ):
            self.memory_table.heading(column, text=title)
            self.memory_table.column(column, width=width, anchor="w")
        self.memory_table.grid(row=0, column=0, sticky="nsew")
        self.memory_table.tag_configure("changed", background="#fff3a3")
        memory_output.add(memory_frame, weight=4)

        output_frame = ttk.Frame(memory_output, padding=(0, 8, 0, 0))
        output_frame.columnconfigure(0, weight=1)
        ttk.Label(output_frame, text="Output").grid(row=0, column=0, sticky="w")
        self.output_var = tk.StringVar(value="")
        ttk.Label(output_frame, textvariable=self.output_var, relief="solid", padding=8).grid(
            row=1, column=0, sticky="ew"
        )
        memory_output.add(output_frame, weight=1)

    def _register_box(self, parent: ttk.Frame, title: str, variable: tk.StringVar, column: int) -> tk.Label:
        frame = tk.Frame(parent, borderwidth=2, relief="groove", padx=8, pady=8, background="#f6f7f9")
        frame.grid(row=0, column=column, sticky="ew", padx=4)
        tk.Label(frame, text=title, font=("Arial", 11, "bold"), background="#f6f7f9").pack(anchor="w")
        value_label = tk.Label(frame, textvariable=variable, font=("Menlo", 14), background="#f6f7f9")
        value_label.pack(anchor="w", pady=(6, 0))
        return frame

    def assemble_program(self) -> None:
        try:
            program = assemble(self._code())
            self.simulator = MarieSimulator(program, input_provider=self._get_input_value)
            self.highlighted_register = ""
            self.highlighted_memory_address = None
            self._update_visuals()
            self._set_message("Program assembled successfully. Click Next Step to begin.")
        except AssemblyError as exc:
            self.simulator = None
            self._set_message(str(exc))
            messagebox.showerror("Assembly Error", str(exc))

    def next_step(self) -> None:
        if self.simulator is None:
            self.assemble_program()
            if self.simulator is None:
                return
        old_pc = self.simulator.state.pc
        old_ac = self.simulator.state.ac
        try:
            state = self.simulator.step()
            self.highlighted_register = "ir"
            if state.ac != old_ac:
                self.highlighted_register = "ac"
            elif state.pc != old_pc:
                self.highlighted_register = "pc"
            self.highlighted_memory_address = state.last_memory_change
            self._update_visuals()
            self._set_message(state.message)
        except (AssemblyError, SimulatorError, ValueError) as exc:
            self._set_message(str(exc))
            messagebox.showerror("Run Error", str(exc))

    def reset_program(self) -> None:
        if self.simulator is None:
            self.assemble_program()
            return
        self.simulator.reset()
        self.highlighted_register = ""
        self.highlighted_memory_address = None
        self._update_visuals()
        self._set_message("Program reset.")

    def ask_ai(self) -> None:
        question = simpledialog.askstring("Ask MARIE", "What would you like MARIE to explain?")
        if question is None:
            return
        answer = ask_marie(question, self._code(), self._state_summary())
        self._set_message(answer)

    def _update_visuals(self) -> None:
        if self.simulator is None:
            return
        state = self.simulator.state
        self.pc_var.set(f"PC: {state.pc}")
        self.ir_var.set(f"IR: {state.ir}")
        self.ac_var.set(f"AC: {state.ac}")
        self.current_instruction_var.set(state.current_instruction or "Ready to run.")
        self.output_var.set(", ".join(str(value) for value in state.output))

        for name, frame in self.register_labels.items():
            background = "#fff3a3" if name == self.highlighted_register else "#f6f7f9"
            frame.configure(background=background)
            for child in frame.winfo_children():
                child.configure(background=background)

        self.memory_table.delete(*self.memory_table.get_children())
        for address in sorted(self.simulator.memory):
            cell = self.simulator.memory[address]
            tags = ("changed",) if address == self.highlighted_memory_address else ()
            self.memory_table.insert(
                "",
                "end",
                values=(cell.address, cell.label or "", cell.value, cell.source),
                tags=tags,
            )

    def _get_input_value(self) -> int:
        value = simpledialog.askinteger("INPUT", "Enter a number for INPUT:")
        if value is None:
            raise ValueError("INPUT cancelled.")
        return value

    def _code(self) -> str:
        return self.editor.get("1.0", "end").strip()

    def _state_summary(self) -> str:
        if self.simulator is None:
            return "No program is assembled yet."
        state = self.simulator.state
        return (
            f"PC={state.pc}, AC={state.ac}, IR={state.ir}, "
            f"halted={state.halted}, output={state.output}"
        )

    def _set_message(self, message: str) -> None:
        self.message_box.configure(state="normal")
        self.message_box.delete("1.0", "end")
        self.message_box.insert("1.0", message)
        self.message_box.configure(state="disabled")


if __name__ == "__main__":
    app = MarieVisualTutor()
    app.mainloop()
