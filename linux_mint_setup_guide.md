# Guide de Réinstallation Linux Mint : Git et Visual Studio Code

Ce guide contient des commandes pour installer Git et Visual Studio Code sur Linux Mint, utiles en cas de réinstallation du système.

## Installation de Git

Git est un système de contrôle de version distribué essentiel pour le développement logiciel.

Pour installer Git, ouvrez un terminal et exécutez les commandes suivantes. La première met à jour la liste de vos paquets, et la seconde installe Git.

```bash
sudo apt update
sudo apt install git
```

## Installation de Visual Studio Code

Visual Studio Code est un éditeur de code léger mais puissant. La méthode recommandée est d'ajouter le dépôt officiel de Microsoft, ce qui permettra également de le maintenir à jour automatiquement.

1.  **Mettez à jour l'index des paquets et installez les dépendances nécessaires :**

    ```bash
    sudo apt update
    sudo apt install software-properties-common apt-transport-https wget
    ```

2.  **Importez la clé GPG de Microsoft pour vérifier l'intégrité des paquets :**

    ```bash
    wget -qO- https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor > packages.microsoft.gpg
    sudo install -o root -g root -m 644 packages.microsoft.gpg /etc/apt/trusted.gpg.d/
    rm packages.microsoft.gpg
    ```

3.  **Ajoutez le dépôt de Visual Studio Code :**

    ```bash
    sudo sh -c 'echo "deb [arch=amd64,arm64,armhf signed-by=/etc/apt/trusted.gpg.d/packages.microsoft.gpg] https://packages.microsoft.com/repos/code stable main" > /etc/apt/sources.list.d/vscode.list'
    ```

4.  **Enfin, mettez à jour l'index des paquets et installez Visual Studio Code :**

    ```bash
    sudo apt update
    sudo apt install code
    ```

Une fois l'installation terminée, vous pourrez lancer Visual Studio Code depuis votre menu d'applications ou en tapant `code` dans votre terminal.
