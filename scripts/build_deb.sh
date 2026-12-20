#!/usr/bin/env bash
set -euo pipefail
umask 022

cd "$(dirname "$0")/.."
version=$(python3 -c 'import tomllib; print(tomllib.load(open("pyproject.toml", "rb"))["project"]["version"])')
wheel="igloo-${version}-py3-none-any.whl"
package="dist/igloo_${version}-1_all.deb"
metadata=packaging/deb/DEBIAN
stage=build/deb

# Use the build host's setuptools and wheel. postinst resolves Python dependencies.
mkdir -p dist
python3 -m pip wheel --no-deps --no-build-isolation --wheel-dir dist .

rm -rf "$stage"
install -d -m 0755 "$stage/DEBIAN"
sed "s/@VERSION@/$version/g" "$metadata/control.in" > "$stage/DEBIAN/control"
sed "s/@VERSION@/$version/g" "$metadata/postinst" > "$stage/DEBIAN/postinst"
chmod 0644 "$stage/DEBIAN/control"
chmod 0755 "$stage/DEBIAN/postinst"
install -m 0755 "$metadata/postrm" "$stage/DEBIAN/postrm"

install -Dm 0644 "dist/$wheel" "$stage/opt/igloo/$wheel"
install -Dm 0755 artifacts/igloo "$stage/usr/bin/igloo"
install -Dm 0644 artifacts/igloo.desktop "$stage/usr/share/applications/igloo.desktop"
install -Dm 0644 artifacts/igloo_icon.png "$stage/usr/share/icons/hicolor/512x512/apps/igloo_icon.png"

dpkg-deb --build --root-owner-group "$stage" "$package"
