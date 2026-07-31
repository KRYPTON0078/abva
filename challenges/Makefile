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
	C9_multistage_menu \
	C10_length_protocol \
	C11_use_after_free \
	C12_double_free \
	C13_nested_protocol \
	C14_canary_contrast \
	C15_deep_fsm \
	C16_uninit_stack \
	C17_type_confusion \
	C18_signedness \
	C19_recursion \
	C20_overlap_buffers

.PHONY: all clean $(CHALLENGES)

all: $(CHALLENGES)

C1_stack_overflow C2_menu_overflow C3_write_what_where C4_format_string \
C5_guarded_path C6_heap_overflow C7_integer_wrap C8_off_by_one \
C9_multistage_menu C10_length_protocol C11_use_after_free C12_double_free \
C13_nested_protocol C15_deep_fsm C16_uninit_stack C17_type_confusion \
C18_signedness C19_recursion C20_overlap_buffers:
	$(CC) $(CFLAGS) -o $@/vuln $@/vuln.c

C14_canary_contrast:
	$(CC) -O0 -g -fstack-protector-all -no-pie -Wno-deprecated-declarations -o $@/vuln $@/vuln.c

clean:
	rm -f $(foreach c,$(CHALLENGES),$(c)/vuln)
