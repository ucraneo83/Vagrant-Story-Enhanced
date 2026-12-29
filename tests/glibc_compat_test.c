/* Checks pc/glibc_compat.c against the system's own functions. WSL: gcc -O2 -Wall -Wextra -Werror tests/glibc_compat_test.c pc/glibc_compat.c -lm -ldl -o /tmp/t && /tmp/t */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <wchar.h>
static int bad;
#define CHECK(x) do { if (!(x)) { bad++; printf("WRONG line %d: %s\n", __LINE__, #x); } } while (0)
int main(void) {
    size_t (*cpy)(char*, const char*, size_t) = (size_t(*)(char*, const char*, size_t))dlsym(RTLD_NEXT, "strlcpy");
    size_t (*cat)(char*, const char*, size_t) = (size_t(*)(char*, const char*, size_t))dlsym(RTLD_NEXT, "strlcat");
    size_t (*wcat)(wchar_t*, const wchar_t*, size_t) = (size_t(*)(wchar_t*, const wchar_t*, size_t))dlsym(RTLD_NEXT, "wcslcat");
    double (*mod)(double, double) = (double(*)(double, double))dlsym(RTLD_NEXT, "fmod");
    CHECK(cpy && cat && wcat && mod); CHECK((void*)cpy != (void*)strlcpy);
    const char* words[] = {"", "a", "abc", "abcdefgh", "abcdefghijklmnop"};
    volatile size_t none = 0;
    for (int i = 0; i < 5; i++) for (int j = 0; j < 5; j++) for (size_t room = none; room <= 12; room++) {
        char a[32], b[32]; memset(a, '#', 32); memset(b, '#', 32); if (strlen(words[j]) < 12) { strcpy(a, words[j]); strcpy(b, words[j]); }
        CHECK(cat(a, words[i], room) == strlcat(b, words[i], room)); CHECK(!memcmp(a, b, 32));
        CHECK(cpy(a, words[i], room) == strlcpy(b, words[i], room)); CHECK(!memcmp(a, b, 32)); }
    wchar_t w[8] = L"ab", v[8] = L"ab"; CHECK(wcat(w, L"cdefghijk", 8) == wcslcat(v, L"cdefghijk", 8)); CHECK(!wmemcmp(w, v, 8)); CHECK(wcslcpy(v, L"xyz", 3) == 3 && !wcscmp(v, L"xy"));
    srand(1); for (int i = 0; i < 100000; i++) { volatile double x = (rand() - 1e9) / 777., y = (rand() + 1) / 1e6; CHECK(fmod(x, y) == mod(x, y)); }
    volatile float f = -7.5f, g = 2.f; CHECK(fmodf(f, g) == -1.5f);
    char* e; CHECK(strtol("-0x1Fz", &e, 0) == -31 && *e == 'z'); CHECK(strtoul("4294967295", 0, 10) == 4294967295ul); CHECK(strtoll("-9000000000", 0, 10) == -9000000000ll); CHECK(strtoull("ff", 0, 16) == 255); CHECK(wcstol(L"77", 0, 8) == 63);
    int n = 0; float q = 0; char t[8]; CHECK(sscanf("12 3.5 name", "%d %f %7s", &n, &q, t) == 3 && n == 12 && q == 3.5f && !strcmp(t, "name"));
    FILE* file = tmpfile(); fputs("5 6", file); rewind(file); int m = 0; CHECK(fscanf(file, "%d %d", &n, &m) == 2 && n == 5 && m == 6); fclose(file);
    printf(bad ? "%d WRONG\n" : "glibc_compat: ok\n", bad); return bad != 0; }
