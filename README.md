# Clubix

## Demarrage local (Windows / PowerShell)

Depuis le dossier du projet:

```powershell
.\start_local.ps1
```

Ce script:
- cree `env` si absent,
- installe les dependances de `requirements.txt` si necessaire,
- lance les migrations,
- demarre le serveur Django.

## Commande alternative

Si tu veux lancer manuellement:

```powershell
env\Scripts\python.exe manage.py runserver
```

## Note

`python manage.py ...` fonctionne aussi maintenant grace a un fallback dans `manage.py` qui detecte automatiquement `env\Lib\site-packages`.
