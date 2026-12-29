# Stops when a Linux program asks for a newer C or C++ library than the Steam Deck rule allows (glibc 2.35, GLIBCXX 3.4.30). usage (WSL): check_glibc.sh PROGRAM...
for f in "$@"; do
  c=$(objdump -T "$f" | grep -oE 'GLIBC_[0-9.]+' | sort -Vu | tail -1); x=$(objdump -T "$f" | grep -oE 'GLIBCXX_[0-9.]+' | sort -Vu | tail -1)
  [ -n "$c" ] || { echo "$f: no version found, is it a Linux program?"; exit 1; }
  for p in "$c GLIBC_2.35" "${x:-GLIBCXX_3.4} GLIBCXX_3.4.30"; do set -- $p; [ "$(printf '%s\n%s\n' $1 $2 | sort -V | tail -1)" = $2 ] || { echo "TOO NEW: $f asks for $1, the limit is $2:"; objdump -T "$f" | grep -F "($1)" | awk '{print "  "$NF}' | sort -u; exit 1; }; done
  echo "$(basename "$f"): asks for $c and ${x:-no C++ library}, within the limit"
done
