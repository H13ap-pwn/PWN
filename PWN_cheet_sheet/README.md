# GDB/GEF

`pattern create <số byte>` : Tạo byte

`pattern search <địa chỉ>` : Tìm offset 

`search-pattern <chuỗi>` : Tìm chuỗi( ví dụ chuỗi /bin/sh)

`set $rip = ...` : Để nhảy tới lệnh ... bỏ qua các lệnh trước nó

# Gadget<Tìm đoạn gadget nhỏ>:

`ROPgadget --binary <tên file> | grep "<đoạn cần tìm>"`

`ROPgadget --binary <tên libc> | grep "<đoạn cần tìm>"` ( tìm ở libc )

# Ret2Shellcode cần leak:
* Cách để leak : Thông qua hàm read vì hàm read sẽ ko tự có \0 để kết thúc nên khi enter sẽ bị nối thêm ở đằng sau từ đó lợi dụng để -> địa chỉ muốn leak

* Thường Leak stack save rbp

* Để in ra stack_leak : `stack_leak = u64(p.recv(6))`

                         log.info("Stack_leak : " + hex(stack_leak))

* Overwrite được RIP ở hàm nào thì viết shellcode ở hàm đó

thay vì đếm shellcode chiếm bao nhiêu byte thì ta có thể dùng hàm ljust để hàm shellcode + với byte tự tạo thêm do hàm tạo ra để bằng tham số truyền vào tương đương tràn biến và đè Saved RIP

* Hàm read khi nhập dữ liệu ko tự động thêm byte NULL nên khi printf sẽ bị nối chuỗi kế

* Hạn chế có NULL byte 

- Dùng `nop` để tạo padding cho shellcode

- Nếu program tự reset các vị trí shellcode cụ thể có thể dùng lệnh `jmp ...` để bypass 
# Ret2libc :

- Nên thêm p64(ret) trước mỗi khi gọi hàm thuộc libc

`got`: Nơi chứa địa chỉ hàm của libc

`plt`: Thực thi hàm được chứa trong got

`exe.got['...']` : Dán địa chỉ hàm của libc

`exe.plt['...']` : Thực thi hàm của libc

* Thường libc leak cần phải chạy lại hàm main ở script

* libc base là libc có địa chỉ nhỏ nhất

* `libc.sym['...']` luôn là offset của libc_leak và libc_base

* `libc.address<libc base> = libc_leak - libc.sym['...']`

* `next(libc.search(b'/bin/sh'))` luôn là offset giữa chuỗi /bin/sh và libc base, cái này hoạt tự lấy libc base + offset để tìm ra chuỗi /bin/sh

- Lúc này libc base đang = 0 nên địa chỉ của puts( là = libc base + offset) chính là offset luôn

- Ta tìm được libc base rồi thì libc.sym['system'] sẽ là địa chỉ system do nó tự lấy libc base + offset luôn và chuỗi /bin/sh tương tự nhưng khác cú pháp 

# Stack pivot khai thác save RBP :

- Hàm `leave` chính là : `mov rsp, rbp`(dọn rác là các biến khởi tạo khi mới tạo frame) sau đó `pop rbp` để rsp + 8( mục đích là trỏ vào saved RIP để thực hiện return về ban đầu)
- Nghĩa là `overwrite rbp` sao cho `rbp + 8 = target` thì sau khi `leave & ret` nó sẽ nhảy về target 

# Stack pivot đổi biến :

- Khi trở về hàm cha saved RBP của hàm con sẽ trở lại thành RBP hàm cha
![](./images/stackpivot.png)
- Ví dụ cụ thể với bài này để chạy `system` nó yêu cầu các giá trị mảng `v4` phải thoả mãn, cụ thể với mã asm là nó sẽ check giá trị tại `rbp - x` -> Ta chỉ cần overwrite rbp -> `rbp - x` sẽ ko trỏ vào mảng `v4` nữa mà trỏ vào vùng mình đã setup sẵn các giá trị thoả mãn

# So sánh 32bit & 64bit

| 32                                                         | 64                                            |
|------------------------------------------------------------|-----------------------------------------------|
| ebx(arg1), ecx(arg2), edx(arg3)                            | rdi(arg1), rsi(arg2), rdx(arg3)               |
| Set arg1 `/bin/sh\0` cho execve phải push 0 -> //sh -> /bin| Set arg 1 `/bin/sh\0` cho execve push thẳng   |
| `int 0x80` = gọi syscall                                   | syscall                                       |
| Lấy arg từ stack                                           | Lấy arg từ thanh ghi                          |
| Layout : saved RIP                                         | Layout : saved RIP
           Hàm trả về xong khi chạy xong hàm mình đã overwrite          pop RDI + arg
           arg                                                          Hàm muốn chạy( với tham số được truyền ở trên)
                                                                        Hàm trả về khi chạy xong hàm muốn chạy

* Cách chuyển từ mã asm -> machine code(op code) để biết đường né NULL byte :

`from pwn import *`

`print(asm("mov eax, 0xb", arch='i386').hex())`

# Docker :

- Tạo sever local:

`sudo docker build . -t <image_name>`

`sudo docker run -d --rm -p <port>:<port> -it <container_name>`

- Hủy các container :

`sudo docker stop $(sudo docker ps -q)`

# Lỗi XMM : Thêm p64(ret) giúp căn chỉnh thành chia hết 16

# One_gadget : Ưu tiên dùng, nếu ko được thì dùng ret2libc ( đều cần leak libc base)

- one_gadget `"đường dẫn tuyệt đối tới libc"` : Để tìm các gadget và constraints(điều kiện để nhảy đến gadget) có thể xài

- `one_gadget = libc base + offset ( là số đầu tiên hiện ra tại mỗi gadget khi dùng tool` 

- Để kiểm tra constraints thỏa mãn chưa : `Set breakpoints` tại one_gadget( là libc base + offset) rồi `info registers` check các thanh ghi và `vmmap` check các vùng có thể viết mà constraints yêu cầu

# `info symbol <address>` Để check xem địa chỉ leak ra là của hàm nào

# FORMAT STRING :

- %p in ra số tại thanh ghi đó luôn (cần truyền vào địa chỉ) <trái>

- %c in ra 1byte số tại thanh ghi đó luôn (cần truyền vào biến thường) <trái>

- %s in ra giá trị mà số tại thanh ghi trỏ tới đến khi gặp NULL Byte (cần truyền vào địa chỉ) <phải>

- %n đếm số byte đã được in ra trước đó rồi ghi vào giá trị mà số tại thanh ghi đang trỏ tới <phải>

- 64 bit khi không truyền đầu vào thì 5% đầu là 5 thanh ghi lần lượt là : rsi rdx rcx r8 r9, % thứ 6 là dữ liệu trên stack

- %p%p%p%p... = %<n>$p in ra % THỨ n

- `for i in range(a, b)` : Vòng lặp chạy từ a đến b - 1

- `f'...{i}...'` : Ví dụ i = 9 thì nhúng giá trị `9` vào thay vì nhúng `i` như bình thường

- `p.close()` : Đóng kết nối đến process

- %<n>$n ghi vào số byte đã được in ra trước đó vào 4byte tại % THỨ n

- %<n>$hn ghi vào số byte đã được in ra trước đó vào 2byte tại % THỨ n

- %<n>$hhn ghi vào số byte đã được in ra trước đó vào 1byte tại % THỨ n

- %<n>c = bình thường là in ra 1byte nhưng thêm 1 số n phía trước thì in ra n byte <padding>

- Với 32bit % argument đầu tiên sẽ tính từ stack luôn

- Với 32bit vị trí `arg` muốn ghi bằng `%n` sẽ phải trừ đi 1
## -> combo %c và %n kết hợp dạng rút gọn %<n>c%<m>$n : c sẽ tạo padding n byte và %n sẽ in ra n byte theo dạng hex tại % THỨ m

- `[:n]` : Số dương bỏ n byte từ trái sang, số âm bỏ n byte từ phải sang

- `p.recvuntil(b'...', drop=True)`: Nhận đến byte ... và bỏ đi byte ...

- Chạy script thêm NOASLR để nó tĩnh hết để dễ dàng debug

- Hàm printf dừng khi gặp NULL byte vì vậy khi muốn gửi 1 địa chỉ lên stack để dùng formatstring thì payload sẽ gửi cuối bởi địa chị có dạng 0x00... có NULL byte ở cuối theo little endian, trước đó nên là formatstring để in ra chuỗi hoặc địa chỉ này sau

# ATTACK GOT : overwrite GOT được khi NO RELRO hoặc PARTIAL RELRO 

- `<address> & 0xff` : Giữ lại 1 byte cuối

- `<address> >> 8` : Dịch phải 8 bit

- Overwrite GOT thằng sau format string

# Các cách dùng padding "%c" trong fmtstr :

- `%<N>c` : In ra N byte padding
- `%<K>$c` : Truy cập tham số thứ K và in ra 1 byte padding của tham số K
- `%*<K>$c` : Truy cập tham số thú K và in ra số byte padding bằng tham số K

# Khai thác .Fini_array :

- Mảng .fini_array(con trỏ hàm) được gọi tự động và lấy giá trị bên trong mảng là .fini_array[0] để nhảy tới đó sau khi chương trình main kết thúc, để dọn dẹp tài nguyên

- Sẽ có 1 address đặc biệt trên stack( ở gần chỗ set biến môi trường, đặc điểm nhận dạng là địa chỉ giống libc nhưng ko phải libc, stack, binary mà sẽ nằm ở path file ld) sẽ trỏ tới địa chỉ exe_base (Như trong ảnh là dưới SHELL = bin/bash)

<img width="2125" height="1004" alt="image" src="https://github.com/user-attachments/assets/ec0c9eea-8067-40cf-9275-6b734fc20a9a" />

- `Info files` để tìm .fini_array :

 <img width="1138" height="93" alt="image" src="https://github.com/user-attachments/assets/9567428c-3cad-42ae-ad40-933bd557ff67" />

- Địa chỉ tại .fini_array = exe_base(Lấy ở chỗ address đặc biệt kia trỏ tới) + offset -> Overwrite địa chỉ mà address đặc biệt kia trỏ tới ko còn là exe_base mà thành địa chỉ khác + offset để điều hướng lấy get_shell

- mấy bài `bof` chủ yếu là cơ chế nhảy thẳng nên cần địa chỉ code, nhưng mấy bài `fmtstr` như attack GOT, .fini_array thì cần địa chỉ chứa code, đọc nó rồi mới nhảy tới code ( cần con trỏ )

- Cấu trúc `dictionary` của python :

  package = {

    key : value,

    key : value,

    key : value
  }

- Muốn truy cập value thì `package[key]`

- `sorted` : sắp xếp của python 

- các con trỏ stack có sẵn trên stack, ta có thể ghi thêm dữ liệu lên đó để có thể sử dụng và tạo thành một chuỗi format string `ghi đè` lên nhau và để chuẩn xác phải kết hợp `fullform` ghi trước rồi mới tới `shortform`

 <img width="1557" height="128" alt="image" src="https://github.com/user-attachments/assets/c7d9b116-e666-42af-b783-d66c2e2f93a9" />

# Interger Overflow :

### Số có dấu :
- bit 1 ở đầu được bật là số âm

- bit 0 ở đầu là số dương

- number < `0x7f` : là số dương

- number > `0x80` : là số âm

# SROP :

- syscall number rax = 0xf

- flat : nối nhiều payload lại và chuyển thành byte

- `frame = SigreturnFrame()` : Tạo struct với các thanh ghi dùng để setup

- `frame.<thanhghi> = ...` : setup thanh ghi

![](./images/srop.png)


# Out of bound :

- Nhập vào số âm nằm ngoài mảng có thể truy cập dữ liệu ở trước nó

# Seccomp : Giới hạn 1 số syscall

- Trong gdb nhập call (int)mprotect(exe_base, offset, 7) 7 là quyền rwx trước khi thực thi seccomp

- `seccomp-tools dump ./<file>` : Để kiểm tra seccomp

# Hook : 

- __free_hook, __malloc_hook

# Race condition :

- Xảy ra 2 tiến trình cùng truy cập vào 1 biến dùng chung, ví dụ hàm 1 gọi hàm chứa biến x và biến x vẫn đang trong tiến trình, thì có hàm 2 cũng gọi biến x --> getshell

# Khi gặp file stripped để map hàm từ ida vào gdb : 

- di setpath /mnt/d/đường/dẫn/tới/chall_mới

- decompiler-integration connect

# BASE64 ENCODE :

- biến 8bit thông thường thành 6bit rồi so nó bảng mã base64 để chuyển thành kí tự đó, nếu tổng số bit mà ko chia hết cho 6 thì bit dư tự biến thành dấu `=`

# Khi shellcode ko chạy được -> thêm ở đầu `sub rsp, 0x200` hoặc bao nhiêu đấy, % 16 == 0 càng tốt hoặc dùng trick lỏ `shellcode = asm(shellcraft.sh())`(dùng cho mấy shellcode đơn giản)

# Rand() : Có thể predict bằng cách : 

- `import ctypes, time`

- `libc = ctypes.CDLL("libc.so.6")`: Load file libc hệ thống để dùng hàm random của C (khác random của python)

- `seed = int(time.time())`: seed "hạt giống" như kiểu 1 thứ để `srand()` dựa vào để random mà `time` kia trả về số giây từ 1970 đến nay, thường dùng làm seed

- `libc.srand(seed)` : Khởi tạo seed

- `libc.rand()` : Khi đó giống với chương trình nếu cùng seed (time(nullptr))

# Bypass filter Command Injection : 

- `$(...)` : Lấy output của lệnh trong ngaoawjc làm input | ví dụ : `echo $(whoami) = echo ubuntu`

- `${IFS}` : Thay thế cho khoảng trắng mà ko bị tính là khoảng trắng, bị chắn | ví dụ : scanf gặp khoảng trắng là dừng nhưng muốn nó nhận tất thì ta có thể : `cat{IFS}flag`

# Leak libc từ Dockerfile :

- build & run docker -> `sudo docker ps -a`( Lấy id ) -> `sudo docker cp -L <id>:/usr/lib/x86_64-linux-gnu/libc.so.6 .`

# Gặp các bài chặn một số byte của shellcode : 

- Vào `python3` -> `context.arch = 'amd64'` -> `print(asm("code shellcode").hex())` để chuyển thành byte thô rồi so với các byte bị chặn -> biết lệnh nào bị chặn -> fix lệnh đó

# Bypass khi opcode 0x0f05 `syscall` bị chặn :

![](./images/bypassopcodesyscall1.png)

![](./images/bypassopcodesyscall2.png)


- Gán địa chỉ `sys_call + 1byte` là `0x04` vào rbx sau đó cộng 1 đơn vị thành `0x05` -> bypass thành công

- Bắt buộc phải có `[rip + label]` để có thể tìm thấy `label`

# Reverse shell :

![](./images/reverseshell.png)


# environ : Thuộc libc trỏ tới stack

# Thread_create & master canary :

- `pthread_create`: Tạo ra luồng mới đi kèm với vùng nhớ TLS riêng biệt.

- TLS lưu trữ thông tin quản lý luồng, chứa `Master Canary` ( canary giống nhau trong mọi thread ), thường nằm gần `buf` nào đó và khi overflow -> leak canary

# HEAP :

- `vis` : Xem các chunk

- `heap chunks` : Các chunk được khởi tạo

- `heap chunk <address>` : thông tin của chunk đó

- `heap bin` : Xem các bin (là chỗ để lưu trữ các chunk sau khi bị `free`)

- Cấu trúc 1 chunk :
  + 0x10 byte đầu : `meta data`(8byte đầu là `size chunk prev`, 8byte sau là `size chunk hiện tại`)
  + Sau đó là : `content`
 
- Bin (Vùng chứa chunk sau khi `free`) :
  + Tcache bin : chứa tối đa 7chunk cùng size, size max: 0x410
  + Fastbin : Chứa chunk size từ 0x20 -> 0x80
  + Unsorted bin : Cấu trúc DSLK đôi, trỏ forward, backward ( Chỉ 1 có chunk thì 2 con trỏ đều trỏ về `main arena`, còn ko thì backward của chunk đầu là `main arena` và forward chunk cuối là `main arena`)
  + Large/Small bin : Chia ra từ unsorted bin ( Khi 1 chunk vào `unsorted bin` sau đó `malloc()` với size > `unsorted bin` thì sẽ cho chunk đó vào `large` nếu >= 1024 và `smallbin` nếu ngược lại 

- `Main arena` : Đây là vùng để quản lý bộ nhớ heap, nó chứa các địa chỉ tới các danh sách ngăn xếp. Khi các chunk free vào Unsorted, Small, và Large bins thì nó sẽ trỏ tới địa chỉ của `Main Arena`

- 1 chunk bị gộp với top chunk khi :
  + Bị `free()`
  + Nằm sát top chunk

# Use-after-free : 

- Sau khi `free` mà ko cho con trỏ ấy về `NULL` thì khi `malloc()` một vùng mới có size giống thế sẽ tái sử dụng vùng nhớ đã bị `free` để exploit, và khi `printf` hay tương tác gì với vùng cũ thì cũng sẽ in ra dữ liệu của vùng malloc mới

# Double-free :

- `Free` 2 lần 1 chunk khiến `forward pointer` của nó tự trỏ nó (lưu ý trước khi free lần 2 cần đổi key) sau đó overwrite `forward pointer` thành target address

- Sau `free()` chunk chứa : `forward pointer`(Trỏ đến chunk sau) & `key`(Check `double free`) & phần content sót lại thay vì chỉ content như trước

# Tcache Poisioning :

- Thay đổi các `forward pointer` của các chunk sau `free` ở tcache

# Cách từ *ptr search lại ptr : 

- `search -p <*ptr>` 

- Từ libc 2.32 cơ chế `Safe _ Linking` làm chunk luôn ko trỏ NULL vì đã mã hóa `forward pointer`
  + Forward pointer = (heap address >> 12) ^ address chunk trước
  + Vậy ta muốn overwrite `Forward pointer` bị encode thì `payload = (address forward pointer chuẩn bị overwrite >> 12) ^ target address`
  
- 1 cách nữa là `telescope <address> <number cho lớn dần để nó quét>` : Có tác dụng là hiển thị mọi deference quanh address hiện tại 

# House of Force (libc < 2.29) (kéo dài top chunk đến target address):

- Nhờ off-by-one hoặc overflow thay đổi `size` của top chunk

- Tính `evil_size`(size cần malloc để kéo top chunk đến target_address) = `target_address` - `top_chunk address hiện tại` - 0x20

- `Malloc(evil_size)` -> căn sao cho `top chunk` đến trước `target_address` tầm 0x10 (để tránh user data đè luôn làm hỏng `target_address`) và rồi khi `malloc()` lần nữa thì nó sẽ lấy bộ nhớ từ `top chunk` mà trong vùng đó `top chunk` chứa cả `target_address` rồi ghi vào, có thể ghi đè lên `target address` 

# House of Spirit :
- Tạo fake chunk tại vùng nhớ có thể kiểm soát(Stack, BSS, ...)
- Tận dụng bug nào đó để con trỏ trỏ đến fake chunk
- Khi `free` bị lừa đây là heap hợp lệ 
- Lưu ý : Fake chunk tại vùng nhớ ko thuộc heap vẫn phải setup các chunk xung quanh như thường

# House of Orange ( Đưa chunk vào bin khi ko có hàm `free()`) :
- Khi `malloc()` với size lớn hơn `size top chunk` thì `top chunk` sẽ vào `bin` theo `size - 0x20`
- Yêu cầu :
  + Đuôi size phải = 1 ( `flag bit` của top chunk phải = 1 )
  + `Address top chunk` + `size`(ko tính flag bit) = address có đuôi ít nhất 3 số 0 (0x....000)
- Nếu chỉ đưa 1 chunk vào `tcache bin` và overwrite `fd pointer` sau đó malloc 2 lần sẽ ko được vì cách đưa vào bin này chỉ tính index = 1, vì vậy cần đưa ít nhất `2 chunk` vào cùng 1 `size bin`  

# Fastbin :

- Muốn `double free` 1 chunk A chỉ cần free A -> B -> A nghĩa là free thêm 1 chunk khác kẹp giữa

- Khi malloc vùng của `fastbin`, `fastbin` có cơ chế sẽ kiểm tra `chunk size` của vùng mình cấp phát -> nên nếu `fake chunk` nằm trong `fast bin` cần chọn `fake chunk` có `address + 0x8`(là chunk size) là trong khoảng `size list` của `fast bin` ( cụ thể khi dùng `malloc_hook` sẽ lấy vùng ở vùng có địa chỉ nhỏ hơn nó sao cho thỏa mãn rồi lấp padding đến đúng `malloc_hook`)

- `Fastbin -> Unsorted bin`:
  + Lấp đầy `tcache`
  + Overwrite size top chunk < size chuẩn bị `malloc`
  + Khi đang có chunk free ở `fastbin`, gọi `malloc()` với size ko thuộc `tcache`, `fastbin` -> check `unsorted` -> trước khi check `unsorted` sẽ dọn `fastbin` (cho các chunk thuộc `fastbin` vào `unsorted`) rồi cấp phát, nếu sau khi cấp phát size chỉ còn 0x10 (< 0x20) nó sẽ bố thí luôn cả 0x10 (chunk được cấp phát có luôn `main_arena` thông qua việc từng qua `unsorted bin`)

# Malloc_hook, free_hook trick :

- realloc_hook nằm ngay sát trước malloc_hook

- malloc_hook -> execve onegadget
  + `tip` để căn chỉnh stack thỏa mãn `constrant onegadget` là overwrite `malloc_hook` -> `realloc + offset` và `realloc_hook`-> execve (bởi vì trong `realloc` có nhiều push giúp căn chỉnh stack)

  + Cách xác định offset chọn bừa 1 offset rồi đặt bp tại `one_gadget` -> check constrant tại đó rồi tự căn chỉnh theo số lượng push mà realloc có

- free_hook ->system(/bin/sh)

# Poision null byte  :

- Overwrite 1 byte -> chỉnh `PREV_INUSE` -> Thay đổi size của chunk đã free

- Sau khi thay đổi PREV_INUSE thì số byte cuối ấy sẽ bị tách ra làm chunk riêng vì vậy ta cần tính toán sửa `Prev_size` của `Phantom_chunk` ấy thành size chuẩn sau khi bị tách trước khi free chunk bị chỉnh `PREV_INUSE` để thuận tiện cho việc bypass check free

- Sau đó từ chunk bị free và thay đổi `PREV_INUSE` ta malloc() 2 chunk nhỏ hơn trong đó -> thành 3 chunk A, B, C

- Chọn chunk B làm `victim` -> sau đó ta cần free chunk A(chunk A phải vào `unsortedbin` để phục vụ consolidation back) và chunk thật đằng sau chunk `A, B, C, phantom chunk` để nó gộp ngược do cơ chế check `prev_size`

- Ta được chunk siêu lớn bao trùm lên 5 chunk -> malloc lại đúng size chunk lớn ta sẽ được một con trỏ quản lý và overwrite lại chunk B(victim) cho đúng như ban đầu cũng như set up các chunk sau chunk B(victim) để bypass các check

- Từ đó ta được overlap đó là con trỏ quản lý chunk lớn(cũng chứa B) và chunk B(victim)

# Consolidation <Gộp chunk > : 

- `Backward Consolidation`: 
  + Heap Layout: Chunk A (Anchor) | Chunk B (Victim) | Chunk C (Trigger) | Chunk D (Guard)

  + Yêu cầu Size: C thuộc Unsorted Bin để tận dụng hàm `int_free`( dùng để gộp chunk)

  + Trạng thái Giải phóng: Tạo fake chunk trong chunk A kèm theo FD & BK để bypass unlink

  + Thao tác Overlap: Lợi dụng lỗ hổng (Off-By-Null hoặc Heap Overflow) tại Chunk B để tràn dữ liệu sang phần header của Chunk C. Sửa `prev_size` của C thành `fake chunk + size(B)` và gỡ bit `PREV_INUSE` của C về 0

  + Kích hoạt: `Free (C)`



- `Forward Consolidation`:
  + Heap Layout: Chunk A (Trigger) | Chunk B (Victim) | Chunk C (Anchor) | Chunk D (Guard)

  + Yêu cầu Size: Chunk A và C thuộc Unsorted Bin

  + Trạng thái Giải phóng: Gọi lệnh `Free(C)`

  + Thao tác Overlap: Lợi dụng lỗ hổng từ một chunk nằm ngay trước A, ghi đè header của A. Đổi giá trị `size(A)` thành `size(A) + size(B)`, và `PREV_SIZE (C)` = `size(A)` + `size(B)`

  + Kích hoạt: `Free(A)`



- `2 chiều consolidation`:
  + Heap Layout: Chunk A (Anchor Lùi) | Chunk B (Victim) | Chunk C (Trigger) | Chunk D (Anchor Tiến) | Chunk E (Guard)

  + Yêu cầu Size: Chunk C bắt buộc thuộc Unsorted Bin để tận dụng hàm `int_free`( dùng để gộp chunk)

  + Trạng thái Giải phóng: Gọi lệnh `Fake chunk trong (A)` và `Free(D)`

  + Thao tác Overlap: Dùng lỗi tại Chunk B ghi đè header Chunk C: gỡ bit `PREV_INUSE` về 0 và sửa `prev_size = size(A) + size(B)`

  + Kích hoạt : `Free(C)`

- Cơ chế `unlink` : Gỡ chunk đang `free` ra khỏi liên kết, nó sẽ kiểm tra FD, BK (Mẹo bypass : cho FD, BK trỏ về chính header address)

# IO_FILE :

- Cấu trúc FILE gồm : Struct `IO_FILE` ( 0xd8 byte) và struct `vtable`

- `p * _IO_list_all` : Để xem cấu trúc `IO_FILE` & `vtable`

- `p _IO_file_jumps` : Để xem cấu trúc `vtable`

- Các hàm file sẽ thực hiện theo tờ hướng dẫn `vtable` để thực hiện theo

- hàm `fwrite` sẽ gọi `vtable` + 0x38(__xsputn) để đọc địa chỉ trong đó rồi thực thi

# Encode base64 toàn bộ nội dung của file:
```
with open(exe.path, 'rb') as f:
    patch_b64 = base64.b64encode(f.read())
p.sendline(patch_b64)
```
