import base64, io, re, zipfile

data, layers = open("challenge.zip", "rb").read(), 0
while True:
    z = zipfile.ZipFile(io.BytesIO(data))
    expr = z.read("question.txt").decode()
    if " " not in expr:
        expr = base64.b64decode(expr).decode()
    assert re.fullmatch(r"[0-9a-fxb+\-* ]+", expr), "unexpected input"
    target = next(n for n in z.namelist() if n != "question.txt")
    data = z.read(target, pwd=str(eval(expr)).encode())
    layers += 1
    if target == "flag.txt":
        print(f"Solved {layers} layers: {data.decode()}")
        break
