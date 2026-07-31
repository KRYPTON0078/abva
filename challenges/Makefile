# Educational CTF-style challenge binaries for ABVA.
# Build inside the Docker sandbox (Linux ELF x86-64).

CC ?= gcc
CFLAGS ?= -O0 -g -fno-stack-protector -no-pie -Wno-format-security -Wno-deprecated-declarations
CHALLENGES := \
	C1_stack_overflow \
	C2_menu_overflow \
	C3_write_what_where \
	C4_format_string \
	C5_guarded_path \
	C6_heap_overflow \
	C7_integer_wrap \
	C8_off_by_one \
