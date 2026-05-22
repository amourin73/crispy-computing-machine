class MIPSGenerator:
    def __init__(self, tac_code):
        self.tac = tac_code
        self.asm = []
        self.regs = {}   # variable -> register
        self.free_regs = ['$t0','$t1','$t2','$t3','$t4','$t5','$t6','$t7']
        self.label_map = {}

    def alloc_reg(self, var):
        if var not in self.regs:
            if self.free_regs:
                reg = self.free_regs.pop(0)
                self.regs[var] = reg
            else:
                raise Exception("Out of registers")
        return self.regs[var]

    def free_reg(self, var):
        if var in self.regs:
            reg = self.regs[var]
            self.free_regs.append(reg)
            del self.regs[var]

    def gen(self):
        self.asm.append(".data")
        self.asm.append("newline: .asciiz \"\\n\"")
        self.asm.append(".text")
        self.asm.append(".globl main")
        for instr in self.tac.code:
            self.gen_instr(instr)

    def gen_instr(self, instr):
        parts = instr.split()
        if parts[0] == 'func':
            func_name = parts[1].rstrip(':')
            self.asm.append(f"{func_name}:")
        elif parts[0] == 'print':
            var = parts[1]
            r = self.alloc_reg(var)
            self.asm.append(f"move $a0, {r}")
            self.asm.append("li $v0, 1")
            self.asm.append("syscall")
            self.asm.append("la $a0, newline")
            self.asm.append("li $v0, 4")
            self.asm.append("syscall")
        elif parts[1] == '=' and len(parts) == 5:
            dest = parts[0]
            left = parts[2]
            op = parts[3]
            right = parts[4]
            rl = self.alloc_reg(left)
            rr = self.alloc_reg(right)
            rd = self.alloc_reg(dest)
            if op == '+':
                self.asm.append(f"add {rd}, {rl}, {rr}")
            elif op == '-':
                self.asm.append(f"sub {rd}, {rl}, {rr}")
            elif op == '*':
                self.asm.append(f"mul {rd}, {rl}, {rr}")
            elif op == '/':
                self.asm.append(f"div {rl}, {rr}")
                self.asm.append(f"mflo {rd}")
            # ... other ops can be added
        elif parts[1] == '=' and len(parts) == 3:
            dest = parts[0]
            src = parts[2]
            # src can be number or variable
            if src.isdigit() or (src.startswith('-') and src[1:].isdigit()):
                rd = self.alloc_reg(dest)
                self.asm.append(f"li {rd}, {src}")
            else:
                rs = self.alloc_reg(src)
                rd = self.alloc_reg(dest)
                self.asm.append(f"move {rd}, {rs}")
        elif parts[0] == 'if':
            # if cond == 0 goto label
            cond_var = parts[1]
            label = parts[4]
            r = self.alloc_reg(cond_var)
            self.asm.append(f"beq {r}, $zero, {label}")
        elif parts[0] == 'goto':
            label = parts[1]
            self.asm.append(f"j {label}")
        elif parts[0].endswith(':'):
            label = parts[0]
            self.asm.append(f"{label}")
        elif parts[0] == 'return':
            # end program
            self.asm.append("li $v0, 10")
            self.asm.append("syscall")