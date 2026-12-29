/* Lets the Linux program, built on a new Linux, start on older ones (Steam Deck; glibc 2.35 and later).
 * A new glibc gives these functions a newer version number, and an older system then refuses the whole program. Defined here, in the
 * program itself, they serve everything linked into it (SDL, glslang, Lua, our own code) and call the old versions, which every glibc has.
 * The list of functions that need it comes from Quintet Recomp's and U.N. Squadron's notes and from this program's own check
 * (tools/pc/check_glibc.sh, which also stops the packing). No system headers here: they rename the very functions defined below. */
#if defined(__linux__) && defined(__x86_64__)
typedef __SIZE_TYPE__ size;
typedef __WCHAR_TYPE__ wide;
struct _IO_FILE;

#define OLD(result, name, arguments, symbol) \
    extern result name arguments;            \
    __asm__(".symver " #name "," symbol)

OLD(double, old_fmod, (double, double), "fmod@GLIBC_2.2.5");
OLD(float, old_fmodf, (float, float), "fmodf@GLIBC_2.2.5");
OLD(long, old_strtol, (const char*, char**, int), "strtol@GLIBC_2.2.5");
OLD(unsigned long, old_strtoul, (const char*, char**, int), "strtoul@GLIBC_2.2.5");
OLD(long long, old_strtoll, (const char*, char**, int), "strtoll@GLIBC_2.2.5");
OLD(unsigned long long, old_strtoull, (const char*, char**, int), "strtoull@GLIBC_2.2.5");
OLD(long, old_wcstol, (const wide*, wide**, int), "wcstol@GLIBC_2.2.5");
OLD(int, old_vsscanf, (const char*, const char*, __builtin_va_list), "__isoc99_vsscanf@GLIBC_2.7");
OLD(int, old_vfscanf, (struct _IO_FILE*, const char*, __builtin_va_list), "__isoc99_vfscanf@GLIBC_2.7");

#pragma GCC diagnostic ignored "-Wmissing-prototypes"
#pragma GCC diagnostic ignored "-Wbuiltin-declaration-mismatch"

double fmod(double a, double b) { return old_fmod(a, b); }
float fmodf(float a, float b) { return old_fmodf(a, b); }
long __isoc23_strtol(const char* s, char** end, int base) { return old_strtol(s, end, base); }
unsigned long __isoc23_strtoul(const char* s, char** end, int base) { return old_strtoul(s, end, base); }
long long __isoc23_strtoll(const char* s, char** end, int base) { return old_strtoll(s, end, base); }
unsigned long long __isoc23_strtoull(const char* s, char** end, int base) { return old_strtoull(s, end, base); }
long __isoc23_wcstol(const wide* s, wide** end, int base) { return old_wcstol(s, end, base); }
int __isoc23_vsscanf(const char* s, const char* format, __builtin_va_list list) { return old_vsscanf(s, format, list); }

int __isoc23_sscanf(const char* s, const char* format, ...) {
    __builtin_va_list list;
    __builtin_va_start(list, format);
    int found = old_vsscanf(s, format, list);
    __builtin_va_end(list);
    return found;
}

int __isoc23_fscanf(struct _IO_FILE* file, const char* format, ...) {
    __builtin_va_list list;
    __builtin_va_start(list, format);
    int found = old_vfscanf(file, format, list);
    __builtin_va_end(list);
    return found;
}

/* new in glibc 2.38: copy or append, always ended, at most `room` characters with the end; the length that was wanted comes back */
#define COPY(name, append, type)                                      \
    size name(type* to, const type* from, size room) {                \
        size have = 0, length = 0;                                    \
        while (append && have < room && to[have]) have++;             \
        for (; from[length]; length++)                                \
            if (have + length + 1 < room) to[have + length] = from[length]; \
        if (have < room) to[have + length < room ? have + length : room - 1] = 0; \
        return have + length;                                         \
    }
COPY(strlcpy, 0, char)
COPY(strlcat, 1, char)
COPY(wcslcpy, 0, wide)
COPY(wcslcat, 1, wide)
#else
typedef int not_needed_here;
#endif
