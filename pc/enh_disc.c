/* Vagrant Story Enhanced: finds the player's disc at the program's start (user's rule of 30 December 2026: a disc is accepted as it is or inside a zip, found by checksum).
 *
 * disks/SLUS-01040.bin (or ROOD_DISC) is used as before, without a look inside. When it is not there, the files of disks/ and of the program's own folder are looked at:
 *   - a file of the disc's size under any name: used where it lies, once its checksum is right (kept in pc/user/disc.txt, so that later starts do not read it again);
 *   - a zip that holds the disc: a zip names the checksum of what is in it, so the right one is known at once. It is unpacked to disks/SLUS-01040.bin, once;
 *   - the disc in numbered parts (NAME.001, NAME.002, ...), loose or each in a zip: joined to disks/SLUS-01040.bin.
 * Written to a .part file first and renamed when its checksum is right, so a stopped or full unpacking leaves nothing behind that looks like a disc. Nothing of the player's is changed or deleted.
 *
 * tests/disc_test.py builds this file alone (ENH_DISC_TEST) and tries all of it. */
#if !defined(_WIN32) && !defined(_FILE_OFFSET_BITS)
#define _FILE_OFFSET_BITS 64
#endif
#include <ctype.h>
#include <dirent.h>
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#ifdef _WIN32
#include <direct.h>
#define SEEK64 _fseeki64
#define TELL64 _ftelli64
#else
#include <sys/statvfs.h>
#define SEEK64 fseeko
#define TELL64 ftello
#endif

#ifndef ENH_DISC_TEST
#define DISC_BYTES 750643152ull
#define DISC_CRC 0xEB695A2Eu
#else /* the test's small stand-in for a disc */
static unsigned long long DISC_BYTES;
static uint32_t DISC_CRC;
#endif
#define DISC_FILE "disks/SLUS-01040.bin"
#define NOTE_FILE "pc/user/disc.txt"

/* What the player sees while it works (enh_disc_window.inc, in boot_window.c): `part` 0 to 1; returns 0 when he closed the window. */
extern int pc_enh_disc_progress(const char* what, double part) __attribute__((weak));
extern int pc_enh_disc_message(const char* text) __attribute__((weak)); /* the start screen: 0 exit, 1 look again, 2 play */
extern void pc_enh_disc_close(void) __attribute__((weak));
#ifdef ENH_DISC_TEST
static int pc_setenv(const char* name, const char* value) { return printf("%s=%s\n", name, value), 0; }
#else
#include "platform.h" /* pc_setenv */
#endif

enum { MAX_SOURCES = 256, NAME = 512 };
typedef struct {
    char path[NAME]; /* the file on the drive */
    char name[NAME]; /* the disc's or the part's own name, in lower case */
    unsigned long long at, packed, bytes; /* where its data begins in the file (a zip: its local header), packed and unpacked size */
    uint32_t crc;
    int zip, method, part; /* part: its number, 0 none */
} source;
static source* sources;
static int source_count;
static char odd[NAME * 2]; /* a file that is a disc's, but not this one: named in the message */

/* ---- checksum: CRC-32, eight bytes at a time ---- */
static uint32_t crc_table[8][256];
static uint32_t crc_more(uint32_t c, const unsigned char* p, size_t n)
{
    if (!crc_table[0][1]) {
        for (uint32_t i = 0; i < 256; i++) {
            uint32_t v = i;
            for (int k = 0; k < 8; k++)
                v = v & 1 ? 0xEDB88320u ^ (v >> 1) : v >> 1;
            crc_table[0][i] = v;
        }
        for (int t = 1; t < 8; t++)
            for (int i = 0; i < 256; i++)
                crc_table[t][i] = crc_table[t - 1][i] >> 8 ^ crc_table[0][crc_table[t - 1][i] & 255];
    }
    c = ~c;
    for (; n >= 8; n -= 8, p += 8) {
        uint32_t a, b;
        memcpy(&a, p, 4), memcpy(&b, p + 4, 4);
        a ^= c;
        c = crc_table[7][a & 255] ^ crc_table[6][a >> 8 & 255] ^ crc_table[5][a >> 16 & 255] ^ crc_table[4][a >> 24]
            ^ crc_table[3][b & 255] ^ crc_table[2][b >> 8 & 255] ^ crc_table[1][b >> 16 & 255] ^ crc_table[0][b >> 24];
    }
    while (n--)
        c = crc_table[0][(c ^ *p++) & 255] ^ c >> 8;
    return ~c;
}

/* ---- looking ---- */
static unsigned u16(const unsigned char* p) { return p[0] | p[1] << 8; }
static uint32_t u32(const unsigned char* p) { return p[0] | p[1] << 8 | p[2] << 16 | (uint32_t)p[3] << 24; }
static unsigned long long u64(const unsigned char* p) { return u32(p) | (unsigned long long)u32(p + 4) << 32; }
static int ends_with(const char* s, const char* end)
{
    size_t n = strlen(s), m = strlen(end);
    return n >= m && !strcmp(s + n - m, end);
}
/* The number of a part's name ("slus-01040.bin.001": 1), 0 for any other. */
static int part_number(const char* name)
{
    size_t n = strlen(name);
    if (n < 5 || name[n - 4] != '.' || !isdigit((unsigned char)name[n - 3]) || !isdigit((unsigned char)name[n - 2]) || !isdigit((unsigned char)name[n - 1]))
        return 0;
    return atoi(name + n - 3);
}
static void add_source(const char* path, const char* name, int zip, int method, unsigned long long at, unsigned long long packed, unsigned long long bytes, uint32_t crc)
{
    const char* base = name;
    for (const char* p = name; *p; p++)
        if (*p == '/' || *p == '\\')
            base = p + 1;
    if (source_count >= MAX_SOURCES || !*base || strlen(path) >= NAME || strlen(base) >= NAME)
        return;
    source s = { .at = at, .packed = packed, .bytes = bytes, .crc = crc, .zip = zip, .method = method };
    strcpy(s.path, path);
    for (size_t i = 0; base[i]; i++)
        s.name[i] = (char)tolower((unsigned char)base[i]);
    s.part = part_number(s.name);
    if (bytes != DISC_BYTES && !s.part) { /* neither: kept in mind when it looks like another disc */
        if (bytes > DISC_BYTES / 4 && (ends_with(s.name, ".bin") || ends_with(s.name, ".iso") || ends_with(s.name, ".img") || ends_with(s.name, ".chd")) && !*odd)
            snprintf(odd, sizeof odd, "%.500s (%llu bytes)", zip ? path : s.name, bytes);
        return;
    }
    if (zip && method != 0 && method != 8) {
        if (!*odd)
            snprintf(odd, sizeof odd, "%.500s (packed in a way this program does not know; pack it as an ordinary zip)", path);
        return;
    }
    sources[source_count++] = s;
}
/* The files of a zip, from the directory at its end. */
static void look_in_zip(const char* path)
{
    FILE* f = fopen(path, "rb");
    if (!f)
        return;
    unsigned char* tail = NULL;
    unsigned char* dir = NULL;
    if (SEEK64(f, 0, SEEK_END))
        goto done;
    long long size = TELL64(f);
    size_t n = size < 65557 + 20 ? (size_t)(size < 0 ? 0 : size) : 65557 + 20;
    if (n < 22 || !(tail = malloc(n)) || SEEK64(f, size - (long long)n, SEEK_SET) || fread(tail, 1, n, f) != n)
        goto done;
    long long e = (long long)n - 22;
    while (e >= 0 && u32(tail + e) != 0x06054b50u)
        --e;
    if (e < 0)
        goto done;
    unsigned long long entries = u16(tail + e + 10), bytes = u32(tail + e + 12), at = u32(tail + e + 16);
    if (e >= 20 && u32(tail + e - 20) == 0x07064b50u) { /* the large form's own end */
        unsigned char big[56];
        if (!SEEK64(f, (long long)u64(tail + e - 20 + 8), SEEK_SET) && fread(big, 1, 56, f) == 56 && u32(big) == 0x06064b50u)
            entries = u64(big + 32), bytes = u64(big + 40), at = u64(big + 48);
    }
    if (bytes > 1u << 26 || at + bytes > (unsigned long long)size || !(dir = malloc((size_t)bytes + 1)) || SEEK64(f, (long long)at, SEEK_SET) || fread(dir, 1, (size_t)bytes, f) != bytes)
        goto done;
    for (size_t p = 0; entries-- && p + 46 <= bytes && u32(dir + p) == 0x02014b50u;) {
        const unsigned char* q = dir + p;
        size_t names = u16(q + 28), extra = u16(q + 30), note = u16(q + 32);
        if (p + 46 + names + extra + note > bytes)
            break;
        unsigned long long packed = u32(q + 20), whole = u32(q + 24), where = u32(q + 42);
        for (size_t x = 46 + names; x + 4 <= 46 + names + extra;) { /* sizes too large for the ordinary fields */
            size_t len = u16(q + x + 2), k = x + 4, stop = k + len;
            if (stop > 46 + names + extra)
                break;
            if (u16(q + x) == 1) {
                if (whole == 0xffffffffu && k + 8 <= stop)
                    whole = u64(q + k), k += 8;
                if (packed == 0xffffffffu && k + 8 <= stop)
                    packed = u64(q + k), k += 8;
                if (where == 0xffffffffu && k + 8 <= stop)
                    where = u64(q + k);
            }
            x = stop;
        }
        char name[NAME];
        if (names < sizeof name && !(u16(q + 8) & 1)) { /* (1: it has a password) */
            memcpy(name, q + 46, names), name[names] = 0;
            add_source(path, name, 1, u16(q + 10), where, packed, whole, u32(q + 16));
        }
        p += 46 + names + extra + note;
    }
done:
    free(tail), free(dir), fclose(f);
}
static void look_in_folder(const char* folder)
{
    DIR* d = opendir(folder);
    if (!d)
        return;
    for (struct dirent* e; (e = readdir(d));) {
        char path[NAME], low[NAME];
        struct stat st;
        if (e->d_name[0] == '.' || (size_t)snprintf(path, sizeof path, "%s/%s", folder, e->d_name) >= sizeof path || stat(path, &st) || !S_ISREG(st.st_mode))
            continue;
        size_t i = 0;
        for (; e->d_name[i]; i++)
            low[i] = (char)tolower((unsigned char)e->d_name[i]);
        low[i] = 0;
        if (ends_with(low, ".part"))
            continue;
        if (ends_with(low, ".zip"))
            look_in_zip(path);
        else {
            FILE* f = fopen(path, "rb"); /* (the size by the file itself: stat's is 32 bits on Windows) */
            if (f && !SEEK64(f, 0, SEEK_END))
                add_source(path, e->d_name, 0, 0, 0, (unsigned long long)TELL64(f), (unsigned long long)TELL64(f), 0);
            if (f)
                fclose(f);
        }
    }
    closedir(d);
}

/* ---- reading, joining, unpacking ---- */
enum { CHUNK = 1 << 20 };
typedef struct {
    FILE* out; /* NULL: only read through */
    unsigned long long bytes;
    uint32_t crc;
    const char* what;
    const char* fault;
} sink;
static int put(sink* s, const unsigned char* p, size_t n)
{
    if (s->out && fwrite(p, 1, n, s->out) != n)
        return s->fault = "the drive is full or cannot be written to", 0;
    s->crc = crc_more(s->crc, p, n);
    if (s->bytes / (8u << 20) != (s->bytes + n) / (8u << 20) && pc_enh_disc_progress && !pc_enh_disc_progress(s->what, (double)(s->bytes + n) / (double)DISC_BYTES))
        return s->fault = "stopped", 0;
    s->bytes += n;
    return 1;
}
/* ---- a zip's packing (deflate, RFC 1951), read and written piece by piece ---- */
enum { KEPT = 32768, OUT_ROOM = KEPT * 4, FAST_BITS = 10 };
typedef struct {
    unsigned short fast[1 << FAST_BITS]; /* the next bits -> symbol << 4 | length, 0: longer than FAST_BITS, or no such code */
    unsigned short count[16], symbol[288];
} codes;
typedef struct {
    FILE* in;
    unsigned long long left; /* bytes of it not read yet */
    unsigned char* buf;
    size_t have, used;
    uint64_t bits;
    int held, over; /* over: bits asked for after the end */
    unsigned char* out;
    size_t at, sent; /* where the next byte goes, how far it has been handed on */
    unsigned long long total;
    sink* to;
    codes lit, dist;
} inflater;
static void fill(inflater* z)
{
    while (z->held <= 56) {
        if (z->used == z->have) {
            z->have = z->left < CHUNK ? (size_t)z->left : CHUNK, z->used = 0;
            if (z->have && fread(z->buf, 1, z->have, z->in) != z->have)
                z->have = 0, z->left = 0;
            z->left -= z->have;
            if (!z->have) { /* past the end: zeros, counted */
                z->over += 8, z->held += 8;
                continue;
            }
        }
        z->bits |= (uint64_t)z->buf[z->used++] << z->held;
        z->held += 8;
    }
}
static unsigned take(inflater* z, int n)
{
    if (z->held < n)
        fill(z);
    unsigned v = (unsigned)(z->bits & ((1ull << n) - 1));
    z->bits >>= n, z->held -= n;
    return v;
}
static int make_codes(codes* c, const unsigned char* length, int n)
{
    int first[16], next[16], code = 0, room = 1;
    memset(c, 0, sizeof *c);
    for (int i = 0; i < n; i++)
        c->count[length[i]]++;
    c->count[0] = 0;
    for (int l = 1; l < 16; l++) {
        room = room * 2 - c->count[l];
        if (room < 0)
            return 0; /* more codes than there can be */
    }
    first[0] = next[0] = 0;
    for (int l = 1, sum = 0; l < 16; l++) {
        code = (code + c->count[l - 1]) << 1;
        first[l] = code, next[l] = sum, sum += c->count[l];
    }
    for (int i = 0; i < n; i++) {
        int l = length[i];
        if (!l)
            continue;
        c->symbol[next[l]++] = (unsigned short)i;
        int v = first[l]++, turned = 0;
        if (l > FAST_BITS)
            continue;
        for (int k = 0; k < l; k++)
            turned |= (v >> k & 1) << (l - 1 - k);
        for (int k = turned; k < 1 << FAST_BITS; k += 1 << l)
            c->fast[k] = (unsigned short)(i << 4 | l);
    }
    return 1;
}
static int symbol_of(inflater* z, const codes* c)
{
    if (z->held < 15)
        fill(z);
    unsigned e = c->fast[z->bits & ((1 << FAST_BITS) - 1)];
    if (e) {
        z->bits >>= e & 15, z->held -= e & 15;
        return (int)(e >> 4);
    }
    int code = 0, first = 0, index = 0;
    for (int l = 1; l < 16; l++) {
        code |= (int)(z->bits >> (l - 1) & 1);
        int n = c->count[l];
        if (code - n < first) {
            z->bits >>= l, z->held -= l;
            return c->symbol[index + (code - first)];
        }
        index += n, first += n, first <<= 1, code <<= 1;
    }
    return -1;
}
/* Hands on what is made and keeps the last 32 KB before it. */
static int hand_on(inflater* z)
{
    if (z->at > z->sent && !put(z->to, z->out + z->sent, z->at - z->sent))
        return 0;
    if (z->at > KEPT) {
        memmove(z->out, z->out + z->at - KEPT, KEPT);
        z->at = KEPT;
    }
    z->sent = z->at;
    return 1;
}
static int unpack(inflater* z)
{
    static const unsigned short len_base[29] = { 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258 };
    static const unsigned char len_more[29] = { 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0 };
    static const unsigned short far_base[30] = { 1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577 };
    static const unsigned char far_more[30] = { 0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13 };
    static const unsigned char order[19] = { 16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15 };
    for (int last = 0; !last;) {
        last = (int)take(z, 1);
        unsigned kind = take(z, 2);
        if (z->over > z->held)
            return 0;
        if (!kind) { /* as it is */
            take(z, z->held & 7);
            unsigned n = take(z, 16), check = take(z, 16);
            if ((n ^ check) != 0xffffu)
                return 0;
            while (n--) {
                if (z->at == OUT_ROOM && !hand_on(z))
                    return 0;
                z->out[z->at++] = (unsigned char)take(z, 8), z->total++;
                if (z->over > z->held)
                    return 0;
            }
            continue;
        }
        unsigned char length[320] = { 0 };
        int lits = 288, dists = 30;
        if (kind == 1) {
            for (int i = 0; i < 288; i++)
                length[i] = i < 144 ? 8 : i < 256 ? 9 : i < 280 ? 7 : 8;
            memset(length + 288, 5, 30);
        } else if (kind == 2) {
            unsigned char small[19] = { 0 };
            lits = (int)take(z, 5) + 257, dists = (int)take(z, 5) + 1;
            int n = (int)take(z, 4) + 4;
            for (int i = 0; i < n; i++)
                small[order[i]] = (unsigned char)take(z, 3);
            if (lits > 286 || dists > 30 || !make_codes(&z->lit, small, 19))
                return 0;
            for (int i = 0; i < lits + dists;) {
                int s = symbol_of(z, &z->lit);
                if (s < 0 || z->over > z->held)
                    return 0;
                if (s < 16) {
                    length[i++] = (unsigned char)s;
                    continue;
                }
                int again = s == 16 ? 3 + (int)take(z, 2) : s == 17 ? 3 + (int)take(z, 3) : 11 + (int)take(z, 7);
                if ((s == 16 && !i) || i + again > lits + dists)
                    return 0;
                for (int v = s == 16 ? length[i - 1] : 0; again--;)
                    length[i++] = (unsigned char)v;
            }
        } else
            return 0;
        if (!make_codes(&z->lit, length, lits) || !make_codes(&z->dist, length + lits, dists))
            return 0;
        for (;;) {
            if (z->at + 258 > OUT_ROOM && !hand_on(z))
                return 0;
            int s = symbol_of(z, &z->lit);
            if (s < 0 || z->over > z->held)
                return 0;
            if (s < 256) {
                z->out[z->at++] = (unsigned char)s, z->total++;
                continue;
            }
            if (s == 256)
                break;
            if ((s -= 257) >= 29)
                return 0;
            unsigned n = len_base[s] + take(z, len_more[s]);
            int d = symbol_of(z, &z->dist);
            if (d < 0 || d >= 30)
                return 0;
            size_t back = far_base[d] + take(z, far_more[d]);
            if (back > z->total || back > z->at)
                return 0;
            unsigned char *w = z->out + z->at, *r = w - back;
            z->at += n, z->total += n;
            if (back >= n)
                memcpy(w, r, n);
            else
                while (n--)
                    *w++ = *r++;
        }
    }
    return hand_on(z);
}

/* The bytes of one source into `s`. */
static int pour(const source* q, sink* s)
{
    inflater* z = calloc(1, sizeof *z);
    unsigned char* in = malloc(CHUNK);
    unsigned char* out = malloc(OUT_ROOM);
    FILE* f = fopen(q->path, "rb");
    unsigned long long left = q->packed, at = q->at, begin = s->bytes;
    int ok = 0;
    s->fault = "a file cannot be read";
    if (!f || !in || !out || !z)
        goto done;
    if (q->zip) {
        unsigned char h[30];
        if (SEEK64(f, (long long)at, SEEK_SET) || fread(h, 1, 30, f) != 30 || u32(h) != 0x04034b50u)
            goto done;
        at += 30 + u16(h + 26) + u16(h + 28);
    }
    if (SEEK64(f, (long long)at, SEEK_SET))
        goto done;
    if (!q->zip || !q->method) {
        while (left) {
            size_t n = left < CHUNK ? (size_t)left : CHUNK;
            if (fread(in, 1, n, f) != n || !put(s, in, n))
                goto done;
            left -= n;
        }
        s->fault = NULL;
    } else {
        z->in = f, z->left = left, z->buf = in, z->out = out, z->to = s;
        s->fault = NULL;
        if (!unpack(z) && !s->fault)
            s->fault = "a zip is damaged";
    }
    if (!s->fault && s->bytes - begin != q->bytes)
        s->fault = "a zip is damaged";
    ok = !s->fault;
done:
    if (f)
        fclose(f);
    free(in), free(out), free(z);
    return ok;
}
static unsigned long long free_bytes(void)
{
#ifdef _WIN32
    ULARGE_INTEGER n;
    return GetDiskFreeSpaceExA("disks", &n, NULL, NULL) ? n.QuadPart : ~0ull;
#else
    struct statvfs v;
    return statvfs("disks", &v) ? ~0ull : (unsigned long long)v.f_bavail * v.f_frsize;
#endif
}
/* The sources put together make disks/SLUS-01040.bin. */
static const char* make_disc(source* const* q, int count, const char* what)
{
    if (free_bytes() < DISC_BYTES + (16u << 20))
        return "there is not enough room on this drive: the unpacked disc needs 751 MB";
    sink s = { .out = fopen(DISC_FILE ".part", "wb"), .what = what };
    if (!s.out)
        return "the folder disks cannot be written to";
    if (pc_enh_disc_progress)
        pc_enh_disc_progress(what, 0);
    int ok = 1;
    for (int i = 0; i < count && ok; i++)
        ok = pour(q[i], &s);
    if (fclose(s.out) && ok)
        ok = 0, s.fault = "the drive is full or cannot be written to";
    if (ok && (s.bytes != DISC_BYTES || s.crc != DISC_CRC))
        ok = 0, s.fault = "it is not this game's disc, or it is damaged (its checksum is another one)";
    if (ok && rename(DISC_FILE ".part", DISC_FILE))
        ok = 0, s.fault = "the unpacked disc could not be given its name";
    if (!ok)
        remove(DISC_FILE ".part");
    return ok ? NULL : s.fault;
}
static int by_part(const void* a, const void* b)
{
    const source *x = *(source* const*)a, *y = *(source* const*)b;
    int n = strncmp(x->name, y->name, strlen(x->name) - 3);
    return strlen(x->name) != strlen(y->name) ? (strlen(x->name) < strlen(y->name) ? -1 : 1) : n ? n : x->part - y->part;
}
static int readable(const char* path)
{
    FILE* f = fopen(path, "rb");
    if (f)
        fclose(f);
    return f != NULL;
}

/* The files that could be the disc, as one number: another one when a file came, went or grew. */
unsigned long long pc_enh_disc_stamp(void)
{
    static const char* const folders[2] = { "disks", "." };
    unsigned long long sum = 0;
    for (int i = 0; i < 2; i++) {
        DIR* d = opendir(folders[i]);
        for (struct dirent* e; d && (e = readdir(d));) {
            char path[NAME], low[NAME];
            struct stat st;
            size_t n = strlen(e->d_name);
            if (n < 5 || (size_t)snprintf(path, sizeof path, "%s/%s", folders[i], e->d_name) >= sizeof path || stat(path, &st) || !S_ISREG(st.st_mode))
                continue;
            for (size_t k = 0; k <= n; k++)
                low[k] = (char)tolower((unsigned char)e->d_name[k]);
            if (!ends_with(low, ".zip") && !ends_with(low, ".bin") && !ends_with(low, ".img") && !ends_with(low, ".iso") && !part_number(low))
                continue; /* (the log grows all the time) */
            sum += ((unsigned long long)st.st_size * 31 + (unsigned long long)st.st_mtime) * 1099511628211ull + crc_more(0, (const unsigned char*)path, strlen(path));
        }
        if (d)
            closedir(d);
    }
    return sum;
}

char pc_enh_disc_chosen[1024]; /* the file the player chose on the start screen (enh_disc_window.inc) */
/* The folder of `path` too: a chosen file lies there, with its other parts; or the disc found last time (a loose disc stays where it is). */
static void look_beside(const char* path)
{
    char folder[1024];
    size_t n = strlen(path);
    while (n && path[n - 1] != '/' && path[n - 1] != '\\')
        n--;
    if (n < 2 || n >= sizeof folder)
        return;
    if (path[n - 2] == ':')
        n++; /* (C:\) */
    memcpy(folder, path, n - 1), folder[n - 1] = 0;
    if (strcmp(folder, "disks") && strcmp(folder, "."))
        look_in_folder(folder);
}
/* One look. 1: there is a disc to read. 0: none, `text` says why; -1: the player stopped it. */
static int look(char* text, size_t room)
{
    const char* named = getenv("ROOD_DISC");
    const char* assets = getenv("ROOD_ASSETS");
    if ((named && *named) || readable(DISC_FILE) || (assets && !strcmp(assets, "files")))
        return 1;
#ifdef _WIN32
    _mkdir("disks"), _mkdir("pc"), _mkdir("pc/user"); /* (pc/user: at the very first start it is not there yet) */
#else
    mkdir("disks", 0755), mkdir("pc", 0755), mkdir("pc/user", 0755);
#endif
    remove(DISC_FILE ".part"); /* (an unpacking that was cut off) */
    *odd = 0;
    if (!(sources = calloc(MAX_SOURCES, sizeof *sources)))
        return 0;
    look_in_folder("disks");
    look_in_folder(".");
    if (*pc_enh_disc_chosen)
        look_beside(pc_enh_disc_chosen);
    else {
        char last[NAME * 2] = "";
        FILE* f = fopen(NOTE_FILE, "r");
        if (f && !fgets(last, sizeof last, f))
            last[0] = 0;
        if (f)
            fclose(f);
        last[strcspn(last, "|\r\n")] = 0;
        look_beside(last);
    }
    const char* fault = NULL;
    char tried[NAME] = "";
    int done = 0;
    /* as it is, under another name */
    for (int i = 0; i < source_count && !done; i++) {
        source* q = &sources[i];
        if (q->zip || q->bytes != DISC_BYTES)
            continue;
        char note[NAME * 2], was[NAME * 2] = "";
        struct stat st;
        snprintf(note, sizeof note, "%s|%lld", q->path, stat(q->path, &st) ? 0ll : (long long)st.st_mtime);
        FILE* f = fopen(NOTE_FILE, "r");
        if (f) {
            if (!fgets(was, sizeof was, f))
                was[0] = 0;
            was[strcspn(was, "\r\n")] = 0;
            fclose(f);
        }
        if (strcmp(note, was)) {
            sink s = { .what = "Checking the disc" };
            if (!pour(q, &s) || s.crc != DISC_CRC) {
                snprintf(tried, sizeof tried, "%.500s", q->path);
                fault = s.fault ? s.fault : "it is not this game's disc, or it is damaged (its checksum is another one)";
                continue;
            }
            if ((f = fopen(NOTE_FILE, "w")))
                fprintf(f, "%s\n", note), fclose(f);
        }
        fprintf(stderr, "[disc] found: %s\n", q->path);
        pc_setenv("ROOD_DISC", q->path), done = 1;
    }
    /* inside a zip: the one whose directory names the disc's checksum */
    for (int i = 0; i < source_count && !done; i++) {
        source* q = &sources[i];
        if (!q->zip || q->bytes != DISC_BYTES)
            continue;
        snprintf(tried, sizeof tried, "%.500s", q->path);
        if (q->crc != DISC_CRC) {
            fault = "it is not this game's disc, or it is damaged (its checksum is another one)";
            continue;
        }
        fprintf(stderr, "[disc] unpacking %s\n", q->path);
        fault = make_disc(&q, 1, "Unpacking the disc (only this once)");
        done = !fault;
    }
    /* in numbered parts */
    if (!done) {
        source* parts[MAX_SOURCES];
        int n = 0;
        for (int i = 0; i < source_count; i++)
            if (sources[i].part)
                parts[n++] = &sources[i];
        qsort(parts, (size_t)n, sizeof *parts, by_part);
        for (int a = 0; a < n && !done; a++) {
            unsigned long long sum = 0;
            int count = 0;
            source* set[MAX_SOURCES];
            if (parts[a]->part != 1)
                continue;
            for (int b = a; b < n && sum < DISC_BYTES; b++) { /* (the same part twice, loose and in its zip: the first one) */
                if (strlen(parts[b]->name) != strlen(parts[a]->name) || strncmp(parts[b]->name, parts[a]->name, strlen(parts[a]->name) - 3))
                    break;
                if (parts[b]->part == count + 1)
                    set[count++] = parts[b], sum += parts[b]->bytes;
            }
            if (count && set[0] != parts[a])
                continue;
            snprintf(tried, sizeof tried, "%.500s", parts[a]->name);
            if (sum != DISC_BYTES) {
                fault = "parts of the disc are missing: copy all of them into the folder disks";
                continue;
            }
            fprintf(stderr, "[disc] joining %d parts, the first in %s\n", count, set[0]->path);
            fault = make_disc(set, count, "Putting the disc together (only this once)");
            done = !fault;
        }
    }
    free(sources), sources = NULL, source_count = 0;
    if (done)
        return 1;
    if (fault && !strcmp(fault, "stopped"))
        return -1;
    if (fault)
        snprintf(text, room, "The game's disc could not be used.\n\n%s:\n%s.", tried, fault);
    else
        snprintf(text, room,
            "Your own disc is needed: Vagrant Story (USA), SLUS-01040.\n\nChoose it here, as one .bin file or inside a zip, or copy it into the folder disks beside this program.%s%s",
            *odd ? "\n\nThis file is another one: " : "", odd);
    fprintf(stderr, "[disc] %s\n", text);
    return 0;
}
/* The box "Skip this screen next time": a file of its own, read before the settings are. 1 or 0: sets it; -1: only asks. Without a disc the screen comes all the same. */
int pc_enh_start_skip(int set)
{
    static const char path[] = "pc/user/start.txt";
    FILE* f;
    int skip = 0;
    if (set >= 0 && (f = fopen(path, "w")))
        fprintf(f, "skip %d\n", set != 0), fclose(f);
    if ((f = fopen(path, "r"))) {
        if (fscanf(f, "skip %d", &skip) != 1)
            skip = 0;
        fclose(f);
    }
    return skip != 0;
}
/* Before anything reads the disc. 1: there is one to read, and the player wants to play. 0: none. -1: the player left. */
int pc_enh_disc_ready(void)
{
    char text[NAME * 4];
    int found, answer = 1;
    const char* tests = getenv("ROOD_RPC"); /* (a program that is played by a script goes on by itself) */
    do {
        found = look(text, sizeof text);
        if (found < 0 || !pc_enh_disc_message || (found && ((tests && *tests) || pc_enh_start_skip(-1))))
            break;
        answer = pc_enh_disc_message(found ? NULL : text);
        if (!answer)
            found = -1;
    } while (answer == 1);
    if (pc_enh_disc_close)
        pc_enh_disc_close();
    return found;
}

#ifdef ENH_DISC_TEST
int pc_enh_disc_progress(const char* what, double part)
{
    const char* stop = getenv("STOP_AT");
    (void)what;
    return !stop || part < atof(stop);
}
int main(int argc, char** argv) /* BYTES CRC(hex), in the folder to look at */
{
    if (argc != 3)
        return 2;
    DISC_BYTES = strtoull(argv[1], NULL, 10), DISC_CRC = (uint32_t)strtoul(argv[2], NULL, 16);
    if (getenv("CHOSEN"))
        snprintf(pc_enh_disc_chosen, sizeof pc_enh_disc_chosen, "%s", getenv("CHOSEN"));
    int ok = pc_enh_disc_ready() == 1;
    printf("%s\n", ok ? "READY" : "NONE");
    return !ok;
}
#endif
