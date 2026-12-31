"""Rode uma vez: copia a lista de palavras do app antigo para palavras.py."""
import ast

with open("app_antigo.py", encoding="utf-8") as f:
    arvore = ast.parse(f.read())

lista = next(
    ast.literal_eval(n.value) for n in arvore.body
    if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "palavras"
)

# Fáceis demais, repetidas ou duvidosas
REMOVER = {"Beleza", "Branco", "Baú", "Axila", "Chafaris", "Cafariz",
           "Aljibe", "Fatuo", "Fátua", "Abjuvência", "Brocélia",
           "Combuca", "Basbaco", "Balofa"}
CORRIGIR = {
    "Salsifré": "Baile ou festa animada, com muita gente e barulho.",
    "Vessar": "Lavrar a terra com o arado, abrindo sulcos fundos.",
}

RENOMEAR = {"Abcesso": "Abscesso"}

novas = [(RENOMEAR.get(p, p), CORRIGIR.get(p, d), c) for p, d, c in lista if p not in REMOVER]

with open("palavras.py", "w", encoding="utf-8") as f:
    f.write("palavras = [\n")
    f.writelines(f"    {item!r},\n" for item in novas)
    f.write("]\n")

print(f"palavras.py criado com {len(novas)} palavras.")
