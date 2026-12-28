# PCSX-Redux, official build 4c467106 (dev-linux-x64 #1139), checksum from the official manifest
set -e
mkdir -p ~/vs/redux && cd ~/vs/redux
curl -s -m 280 -o r.zip https://distrib.app/storage/assets/656/ef0/b1b/b8d1e942a626fa79375e7d6cc5576fbba8c8a4a68c72c4e0741750f/PCSX-Redux-4c467106-linux-x86_64.zip
echo "5219ce89785a79d858dc12eac7e9c1d1ef0140df  r.zip" | sha1sum -c
echo "$(openssl dgst -sha3-256 r.zip | awk '{print $NF}') (sha3, expect b87a141e...3fe93433b)"
unzip -oq r.zip; ls -la; A=$(ls *.AppImage); chmod +x "$A"; ./"$A" --appimage-extract > /dev/null; ls squashfs-root squashfs-root/usr/bin
B=squashfs-root/usr/bin/pcsx-redux; ldd $B | grep "not found" || echo "all libraries found"
./squashfs-root/AppRun -version 2>&1 | head -5
