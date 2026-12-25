"""Private QA solver: peels all 6 layers, then also auto-decrypts the AES
centre (for your own verification only -- players get no such shortcut,
since this script never runs inside mystery.sh itself)."""
import base64, gzip, re, subprocess

text = open("mystery.sh").read()
layer = 0
while True:
    if m := re.search(r"^eval \"\$\(echo '([^']+)' \| base64 -d\)\"\s*$", text, re.M):
        layer += 1; text = base64.b64decode(m.group(1)).decode(); continue
    if m := re.search(r'c1="ev"; c2="al"\n\$c1\$c2 "\$\(echo \'([^\']+)\' \| base64 -d \| rev\)"', text):
        layer += 1; text = base64.b64decode(m.group(1))[::-1].decode(); continue
    if m := re.search(r"source <\(echo '([0-9a-f]+)' \| xxd -r -p\)", text):
        layer += 1; text = bytes.fromhex(m.group(1)).decode(); continue
    if m := re.search(r"^echo '([^']+)' \| base64 -d \| bash\s*$", text, re.M):
        layer += 1; text = base64.b64decode(m.group(1)).decode(); continue
    if m := re.search(r"eval \"\$\(echo '([^']+)' \| base64 -d \| gunzip\)\"", text):
        layer += 1; text = gzip.decompress(base64.b64decode(m.group(1))).decode(); continue
    if m := re.search(r'python3 -c "\$\(echo \'([^\']+)\' \| base64 -d\)"', text):
        layer += 1; text = base64.b64decode(m.group(1)).decode(); continue
    break

print(f"Peeled {layer} layers. Centre payload:\n{text}")

ct = re.search(r'ciphertext_hex = "([0-9a-f]+)"', text).group(1)
key = re.search(r'key_hex = "([0-9a-f]+)"', text).group(1)
iv = re.search(r'iv_hex = "([0-9a-f]+)"', text).group(1)
flag = subprocess.run(
    ["openssl", "enc", "-d", "-aes-256-cbc", "-K", key, "-iv", iv],
    input=bytes.fromhex(ct), capture_output=True, check=True,
).stdout.decode()
print(f"\n[QA only] AES-decrypted flag: {flag}")
