# SmartBank + GraphOracle-AI — Guide d'installation pour débutant (Windows, Linux, macOS)

Ce guide suppose **aucune expérience préalable**. Suivez les étapes dans l'ordre. Comptez 30 à 45 minutes la
première fois, surtout à cause des téléchargements. Ensuite, la démonstration fonctionne **hors ligne**.

> **Ce qu'il faut savoir avant de commencer**
> - SmartBank est une petite application bancaire **fictive**, écrite en Java.
> - GraphOracle-AI est le modèle de recherche **gelé** : on l'applique tel quel, sans le réentraîner.
> - Aucune clé d'API payante, aucun GPU et aucun service d'IA externe ne sont nécessaires.

---

## 1. Matériel minimal

| Élément | Minimum | Recommandé |
|---|---|---|
| Système | Windows 10/11 64 bits, Ubuntu 22.04+, macOS 13+ | — |
| Mémoire (RAM) | 8 Go | 16 Go |
| Disque libre | 3 Go | 5 Go |
| Internet | Seulement pour la première installation | — |

## 2. Installer les logiciels (une seule fois)

### 2.1 Java 17 (ou plus récent)
1. Ouvrez https://adoptium.net, puis choisissez **Temurin 17 (LTS)** pour votre système.
2. Windows : lancez le fichier `.msi` téléchargé et **cochez « Set JAVA_HOME variable »** pendant l'installation.
3. Vérification : ouvrez un **Invite de commandes** (touche Windows, tapez `cmd`, Entrée), puis tapez :
   ```
   java -version
   ```
   La réponse doit contenir `17` (ou `21`). Si la commande est inconnue, redémarrez l'ordinateur et réessayez.

### 2.2 Python 3.11 ou plus récent
1. Ouvrez https://www.python.org/downloads/ et installez la dernière version 3.x.
2. Windows : **cochez « Add python.exe to PATH »** sur le premier écran de l'installateur.
3. Vérification : `python --version` (Windows) ou `python3 --version` (Linux/macOS).

### 2.3 Git
Windows : https://git-scm.com/download/win (gardez toutes les options par défaut). Linux : `sudo apt install git`.
macOS : `xcode-select --install`. Vérification : `git --version`.

### 2.4 Docker Desktop (Windows : recommandé pour l'étape GraphOracle-AI)
Windows/macOS : https://www.docker.com/products/docker-desktop. Après l'installation, lancez Docker Desktop
et attendez que la baleine devienne verte. Vérification : `docker --version`.

> **Pourquoi Docker sous Windows ?** La couche d'exécution de GraphOracle-AI utilise des fonctions du
> système Linux, comme les limites de processus. Sous Windows, elle tourne donc dans un conteneur Linux. Vous
> pouvez aussi utiliser **WSL** (Ubuntu sous Windows) à la place de Docker.

### 2.5 Un éditeur (facultatif)
IntelliJ IDEA Community (https://www.jetbrains.com/idea/download) ou VS Code avec l'« Extension Pack for Java ».

## 3. Récupérer le projet
1. Clonez le dépôt public dans un dossier **sans espaces ni accents**, par exemple `C:\demo` ou `~/demo` :
   `git clone https://github.com/badrelkhalyly-etu-alt/GraphOracle-AI.git`
2. SmartBank se trouve dans le dossier `GraphOracle-AI/smartbank` ; c'est le dossier de travail de toutes les étapes
   ci-dessous. Le dépôt englobant (et son modèle gelé) est détecté automatiquement : rien d'autre à télécharger.
   (Une copie autonome de SmartBank placée à côté d'un dossier `GraphOracle-AI` fonctionne aussi.)

## 4. Lancer la démonstration

### Windows (double-clic dans l'Explorateur)
| Script (dossier `scripts\windows`) | Rôle |
|---|---|
| `01_check_environment.bat` | Vérifie Java, Python, Git et Docker |
| `02_install_dependencies.bat` | **Première fois seulement** : bibliothèques Java (Maven), Python, modèle GraphOracle-AI |
| `03_start_application.bat` | Démarre SmartBank sur http://localhost:8080 |
| `04_run_correct_tests.bat` | Tests JUnit sur la version **correcte** : tous doivent réussir |
| `05_run_defective_tests.bat` | Mêmes tests sur la version **défectueuse** : des échecs sont **attendus** |
| `06_run_graphoracle.bat` | Applique le vrai modèle GraphOracle-AI (via Docker) |
| `07_generate_report.bat` | Ouvre le visualiseur interactif et les rapports CSV |
| `08_stop_application.bat` | Arrête l'application |

`run_complete_demo.bat`, à la racine du projet, enchaîne toutes ces étapes.

### Linux / macOS / WSL
```bash
cd ~/demo/smartbank
./run_complete_demo.sh          # toute la démonstration
./run_graphoracle_only.sh       # seulement GraphOracle-AI (sans Maven)
```

### Docker uniquement
```bash
docker compose up --build                 # SmartBank sur http://localhost:8080
docker compose run --rm graphoracle       # GraphOracle-AI, rapports dans ./reports
```

## 5. Ouvrir dans IntelliJ IDEA
1. Choisissez **File › Open**, sélectionnez le dossier `smartbank`, puis confirmez « Open as Project ».
2. IntelliJ détecte `pom.xml` et importe les modules `smartbank-core` et `smartbank-app`.
3. Pour démarrer l'application, ouvrez `smartbank-app/src/main/java/.../SmartBankApplication.java` et cliquez sur ▶.
4. Pour lancer les tests, faites un clic droit sur `smartbank-core/src/test/java`, puis **Run 'All Tests'**.

## 6. Ce que vous devez voir
- **Application** (http://localhost:8080) : tableau de bord, clients, comptes, dépôts et retraits, virements,
  commissions, historique, et une page « GraphOracle-AI » qui donne accès aux rapports.
- **04** : tous les tests réussissent (`BUILD SUCCESS`).
- **05** : 6 tests de régression sur 10 échouent. C'est normal : ils révèlent les défauts D1 à D8.
- **06 et 07** : un visualiseur s'ouvre dans le navigateur, avec le code à gauche, le graphe au centre et la
  décision à droite.

## 7. En cas de problème
| Symptôme | Solution |
|---|---|
| `java` n'est pas reconnu | Réinstallez Temurin en cochant JAVA_HOME, puis redémarrez |
| `UnsupportedClassVersionError` | Votre Java est trop ancien : installez Java 17 |
| Maven : `Could not resolve dependencies` | Vérifiez la connexion Internet, puis relancez 02 (premier lancement seulement) |
| Python : `No module named sklearn` | Relancez 02, ou `.venv\Scripts\python -m pip install -r graphoracle-bridge\requirements.txt` |
| « GraphOracle-AI repository not found » | Relancez 02, ou définissez la variable `GRAPHORACLE_HOME` |
| « Frozen SEV checksum mismatch » | Le fichier du modèle a été modifié : restaurez-le avec `git checkout -- campaign/models` (ou reclonez) |
| Port 8080 occupé | Lancez `08_stop_application.bat`, ou démarrez avec `set SMARTBANK_PORT=8090` |
| Docker : `cannot connect to the Docker daemon` | Démarrez Docker Desktop et attendez la baleine verte |
| Assertion « focal method not resolved » | Limite connue de l'analyseur, par exemple quand l'assertion porte sur une variable locale : voir le rapport |

## 8. Hors ligne
Après une exécution complète de 02, plus aucun téléchargement n'est nécessaire. Maven garde ses bibliothèques
dans `%USERPROFILE%\.m2` et Python dans `.venv`. Les rapports déjà générés (`reports/`) s'ouvrent sans rien
installer.
