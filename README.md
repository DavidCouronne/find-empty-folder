# Find Empty Folder

Un outil en ligne de commande simple pour trouver et supprimer les dossiers vides ou "presque vides".

## Fonctionnalités

- Recherche récursive des dossiers vides.
- Capacité à ignorer certains fichiers (par exemple, les fichiers système comme `.DS_Store` ou `Thumbs.db`) pour considérer un dossier comme "presque vide".
- Option pour supprimer les dossiers trouvés de manière interactive et sécurisée.
- Interface en ligne de commande moderne grâce à Typer et Rich.

## Installation

Cet outil est conçu pour être installé avec `uv`, un gestionnaire de paquets et un résolveur de dépendances Python extrêmement rapide.

### 1. Installer uv

Si vous n'avez pas `uv`, vous pouvez l'installer en suivant les instructions sur le site officiel :

- **Site officiel de uv :** [https://github.com/astral-sh/uv](https://github.com/astral-sh/uv)

La méthode d'installation recommandée est la suivante :

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Installer `find-empty-folder`

Une fois `uv` installé, vous pouvez installer `find-empty-folder` directement depuis ce dossier en utilisant `uv tool install`.

```bash
# Naviguez à la racine du projet
cd /home/david/Documents/find-empty-folder

# Installez l'outil
uv tool install .
```

`uv` créera un environnement virtuel dédié pour l'outil et l'ajoutera à votre `PATH`. Vous pourrez ensuite l'appeler de n'importe où.

## Utilisation

Voici quelques exemples d'utilisation courants.

### Trouver les dossiers vides

Pour rechercher les dossiers vides dans le répertoire courant, en utilisant la liste d'ignorés par défaut (`.DS_Store`, `Thumbs.db`, etc.) :

```bash
find-empty-folder
```

Pour spécifier un autre dossier :

```bash
find-empty-folder --input-dir /chemin/vers/votre/dossier
```

### Ignorer des fichiers spécifiques

Vous pouvez personnaliser les fichiers à ignorer avec l'option `--ignore`. Vous pouvez l'utiliser plusieurs fois.

```bash
# Ignorer les fichiers .log et les fichiers temporaires
find-empty-folder --ignore "*.log" --ignore "*.tmp"
```

### Supprimer les dossiers vides

Pour supprimer les dossiers vides ou presque vides trouvés, utilisez le drapeau `--delete`. Une confirmation vous sera demandée pour éviter toute suppression accidentelle.

```bash
find-empty-folder --delete
```

### Combiner les options

Vous pouvez bien sûr combiner toutes ces options.

```bash
# Supprimer les dossiers vides dans un répertoire spécifique, en ignorant les fichiers .bak
find-empty-folder --input-dir /media/archives --ignore "*.bak" --delete
```

## Développement

Si vous souhaitez contribuer ou modifier le projet :

1.  **Clonez le dépôt** (une fois sur GitHub) :
    ```bash
    git clone <url-du-depot>
    cd find-empty-folder
    ```

2.  **Créez l'environnement virtuel** avec `uv` :
    ```bash
    uv venv
    source .venv/bin/activate
    ```

3.  **Installez les dépendances** (y compris les dépendances de test) :
    ```bash
    uv pip install -e .[test]
    ```

4.  **Lancez les tests** pour vous assurer que tout fonctionne :
    ```bash
    uv run pytest
    ```
