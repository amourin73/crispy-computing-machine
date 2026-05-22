.data
newline: .asciiz "\n"
.text
.globl main
main:
li $t0, 5
add $t2, $t0, $t1
move $a0, $t2
li $v0, 1
syscall
la $a0, newline
li $v0, 4
syscall
li $v0, 10
syscall