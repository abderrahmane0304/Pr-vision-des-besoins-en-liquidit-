import nbformat
from nbclient import NotebookClient

with open("notebook_prevision_liquidite.ipynb", "r", encoding="utf-8") as f:
    nb = nbformat.read(f, as_version=4)

client = NotebookClient(nb, timeout=600, kernel_name='python3')
print("Exécution du notebook en cours...")
client.execute()

with open("notebook_prevision_liquidite.ipynb", "w", encoding="utf-8") as f:
    nbformat.write(nb, f)

print("Notebook exécuté et sauvegardé avec succès.")
