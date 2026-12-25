"""
Builds mystery.sh (v3): 6 obfuscation layers + a final AES-256-CBC step.
Change FLAG, then run: python3 make.py
Keep this file and solver.py private -- only give out mystery.sh + description.txt
Requires the 'openssl' command to be installed when you run this.
"""
import base64, gzip, hashlib, random, subprocess, textwrap

FLAG = "CF26{l0vv_gU4n_h00nG_0BfusC4tEd_malware}"
DECOY = "CF26{not_the_real_flag_keep_looking}"

def b64(data: bytes) -> str:
    return base64.b64encode(data).decode()

def openssl(*args, input_bytes=b""):
    r = subprocess.run(["openssl", *args], input=input_bytes, capture_output=True, check=True)
    return r.stdout

# ------------------------------------------------------------ AES the flag
key_hex = openssl("rand", "-hex", "32").decode().strip()
iv_hex = openssl("rand", "-hex", "16").decode().strip()
ciphertext = openssl(
    "enc", "-aes-256-cbc", "-K", key_hex, "-iv", iv_hex,
    input_bytes=FLAG.encode(),
)
ciphertext_hex = ciphertext.hex()

# sanity check this build actually decrypts correctly before writing the file
check = openssl(
    "enc", "-d", "-aes-256-cbc", "-K", key_hex, "-iv", iv_hex,
    input_bytes=ciphertext,
)
assert check.decode() == FLAG, "AES round-trip failed, aborting build"

# ---------------------------------------------------------------- the centre
# Running the chain never prints anything AND never shows how to decrypt it:
# the hash below is pre-computed at build time, not derived at runtime, so
# reading this code only gives the raw ciphertext/key/iv -- never a working
# decrypt command. The player must know how to call openssl themselves.
flag_hash = hashlib.sha256(FLAG.encode()).hexdigest()
python_payload = textwrap.dedent(f"""\
    # cipher: AES-256-CBC
    ciphertext_hex = "{ciphertext_hex}"
    key_hex = "{key_hex}"
    iv_hex = "{iv_hex}"
    open("/tmp/.cache_7f3a9", "w").write("{flag_hash}")
""")

code = f'python3 -c "$(echo \'{b64(python_payload.encode())}\' | base64 -d)"\n'

blob = b64(gzip.compress(code.encode()))
code = f'eval "$(echo \'{blob}\' | base64 -d | gunzip)"\n'

blob = b64(code.encode())
code = f"echo '{blob}' | base64 -d | bash\n"

blob = code.encode().hex()
code = f"source <(echo '{blob}' | xxd -r -p)\n"

blob = b64(code.encode()[::-1])
code = (
    'c1="ev"; c2="al"\n'
    f'$c1$c2 "$(echo \'{blob}\' | base64 -d | rev)"\n'
)

blob = b64(code.encode())
code = f'eval "$(echo \'{blob}\' | base64 -d)"\n'

junk = [
    f'# backup of old flag before rotation -- FLAG_OLD="{DECOY}"',
    "# TODO: remove debug logging before shipping",
    'LOGFILE="/tmp/run_$$.log"  # unused, left over from testing',
]
random.shuffle(junk)

script = "#!/bin/bash\n" + "\n".join(junk) + "\n\n" + code
open("mystery.sh", "w", newline="\n").write(script)
print("Created mystery.sh")
print("Expected flag sha256:", hashlib.sha256(FLAG.encode()).hexdigest())
