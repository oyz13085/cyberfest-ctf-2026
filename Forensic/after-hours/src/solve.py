#!/usr/bin/env python3
"""Solver for After Hours (FOR-03). Usage: python3 solve.py ../dist/after_hours.zip"""
import base64, collections, re, sys, zipfile

z = zipfile.ZipFile(sys.argv[1] if len(sys.argv) > 1 else "../dist/after_hours.zip")
access = z.read("after_hours/access.log").decode().splitlines()
auth = z.read("after_hours/auth.log").decode().splitlines()

# 1. Errors per IP between 02:00 and 03:00 on the night
night = [l for l in access if ":02:" in l.split("[", 1)[1][:15]]
errs = collections.Counter(l.split()[0] for l in night if int(l.split()[8]) >= 400)
print("Most 4xx in 02:00-03:00:", errs.most_common(3))
ip = errs.most_common(1)[0][0]

# 2. What did that IP successfully fetch?
for l in access:
    if l.startswith(ip + " ") and l.split()[8] == "200":
        print("  200:", l.split('"')[1])

# 3. Pivot to auth.log
for l in auth:
    if ip in l and "Accepted" in l:
        print("SSH login:", l)
        login_time = l[7:15]

# 4. Commands run in that session (02:xx, after the login)
cmds = [l for l in auth if "COMMAND=" in l and l[7:9] == "02" and l[7:15] >= login_time]
for l in cmds:
    print("  ", l.split("COMMAND=", 1)[1])

# 5. Decode the useradd comment
for l in cmds:
    m = re.search(r"useradd -c (\S+)", l)
    if m:
        print("Decoded comment:", base64.b64decode(m.group(1)).decode())
