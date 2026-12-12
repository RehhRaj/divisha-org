#!/usr/bin/env bash

set -Eeuo pipefail
umask 077

if [ "$#" -ne 0 ]; then
    echo "TLS certificate helper does not accept arguments" >&2
    exit 1
fi

tls_dir=$(mktemp -d /tmp/divisha-tls.XXXXXX)

cleanup_on_failure() {
    local result=$?

    if [ "$result" -ne 0 ]; then
        rm -rf -- "$tls_dir"
    fi
}

trap cleanup_on_failure EXIT

chmod 700 "$tls_dir"

openssl req \
    -x509 \
    -newkey rsa:2048 \
    -nodes \
    -sha256 \
    -days 2 \
    -keyout "$tls_dir/ca.key" \
    -out "$tls_dir/ca.crt" \
    -subj "/CN=Divisha Runtime Test CA" \
    -addext "basicConstraints=critical,CA:TRUE,pathlen:0" \
    -addext "keyUsage=critical,keyCertSign,cRLSign" \
    >&2

openssl req \
    -new \
    -newkey rsa:2048 \
    -nodes \
    -sha256 \
    -keyout "$tls_dir/server.key" \
    -out "$tls_dir/server.csr" \
    -subj "/CN=localhost" \
    >&2

cat > "$tls_dir/server.ext" <<'EOF'
basicConstraints=critical,CA:FALSE
keyUsage=critical,digitalSignature,keyEncipherment
extendedKeyUsage=serverAuth
subjectAltName=DNS:localhost,IP:127.0.0.1
subjectKeyIdentifier=hash
authorityKeyIdentifier=keyid,issuer
EOF

openssl x509 \
    -req \
    -in "$tls_dir/server.csr" \
    -CA "$tls_dir/ca.crt" \
    -CAkey "$tls_dir/ca.key" \
    -CAcreateserial \
    -out "$tls_dir/server.crt" \
    -days 2 \
    -sha256 \
    -extfile "$tls_dir/server.ext" \
    >&2

chmod 600 "$tls_dir/server.key"

openssl verify \
    -CAfile "$tls_dir/ca.crt" \
    -purpose sslserver \
    -verify_ip 127.0.0.1 \
    "$tls_dir/server.crt" \
    >&2

openssl verify \
    -CAfile "$tls_dir/ca.crt" \
    -purpose sslserver \
    -verify_hostname localhost \
    "$tls_dir/server.crt" \
    >&2

rm -- \
    "$tls_dir/ca.key" \
    "$tls_dir/ca.srl" \
    "$tls_dir/server.csr" \
    "$tls_dir/server.ext"

printf '%s\n' "$tls_dir"
