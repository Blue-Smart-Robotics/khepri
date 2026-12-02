"""Écrit ecrans.json à côté des .wasm copiés dans le site : versions des deux écrans et dernière version
   du dépôt qui a modifié leur code (dossiers des écrans et components/, pas cet outil).
   python version.py <ecrans.json> <version rond> <version énergie>"""
import json
import subprocess
import sys

out, v_rond, v_energie = sys.argv[1:4]


def git(*a):
    try:
        return subprocess.run(['git', *a], capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return ''


CODE = ['../../ecran_rond_1.75', '../../ecran_energie_1.64', '../../components']
commit = git('log', '-1', '--format=%h', '--', *CODE)
if commit and git('status', '--porcelain', '--', *CODE):
    commit += '+'   # compilé avec des modifications non enregistrées
info = {'commit': commit, 'date': git('log', '-1', '--format=%cI', '--', *CODE),
        'rond': {'version': v_rond, 'fichier': 'ecran_rond.wasm'},
        'energie': {'version': v_energie, 'fichier': 'ecran_energie.wasm'}}
with open(out, 'w', encoding='utf-8') as f:
    json.dump(info, f, ensure_ascii=False, indent=1)
print(out, info)
