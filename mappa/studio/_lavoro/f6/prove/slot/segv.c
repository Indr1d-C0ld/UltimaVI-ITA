#define _GNU_SOURCE
#include <execinfo.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <link.h>
static int base_cb(struct dl_phdr_info *info, size_t size, void *data) {
	if (info->dlpi_name == NULL || info->dlpi_name[0] == 0) { *(unsigned long *)data = info->dlpi_addr; return 1; }
	return 0;
}
static void handler(int sig) {
	void *buf[64]; int n = backtrace(buf, 64); unsigned long base = 0;
	dl_iterate_phdr(base_cb, &base);
	char line[64];
	snprintf(line, sizeof line, "SEGV base=%lx\n", base); write(2, line, strlen(line));
	for (int i = 0; i < n; i++) { snprintf(line, sizeof line, "BT %lx\n", (unsigned long)buf[i] - base); write(2, line, strlen(line)); }
	backtrace_symbols_fd(buf, n, 2);
	_exit(139);
}
__attribute__((constructor)) static void init(void) { signal(SIGSEGV, handler); }
