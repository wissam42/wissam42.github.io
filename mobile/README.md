# Application mobile « Invest Wissam »

L'application embarque le site (simulateur, rapport, offres) dans une application
Android et iOS, construite avec [Capacitor](https://capacitorjs.com).

- Identifiant de l'application : `io.github.wissam42.invest` (définitif une fois publié)
- Nom affiché : **Invest Wissam**

Les fichiers du site (`index.html`, `cgv.html`, etc.) restent la seule source :
l'application est recompilée à partir d'eux.

---

## 1. Tester sur un téléphone Android (gratuit, tout de suite)

1. Sur GitHub, onglet **Actions** → **Application Android** → dernière exécution.
2. En bas de la page, télécharger l'artefact **apk-test** (fichier zip).
3. Envoyer le `.apk` sur le téléphone et l'ouvrir (autoriser « sources inconnues »).

## 2. Publier sur le Google Play Store

### a. Créer le compte développeur (une seule fois)
- <https://play.google.com/console> → inscription, **25 $ une fois**.
- Vérification d'identité (pièce d'identité, quelques jours).
- Compte **personnel** : Google impose un test fermé avec **12 testeurs pendant
  14 jours** avant la mise en production. Compte **organisation** (avec numéro
  D-U-N-S, gratuit) : pas de test obligatoire.

### b. Créer la clé de signature (une seule fois, à conserver précieusement)
Sur un ordinateur avec Java :

```bash
keytool -genkeypair -v -keystore upload.jks -alias upload \
  -keyalg RSA -keysize 2048 -validity 10000
base64 -w0 upload.jks > upload.jks.b64   # sur Mac : base64 -i upload.jks -o upload.jks.b64
```

Sauvegarder `upload.jks` et ses mots de passe hors du dépôt (gestionnaire de mots de passe).
**Ne jamais l'ajouter à Git.**

### c. Donner la clé à GitHub
Dépôt GitHub → **Settings → Secrets and variables → Actions → New repository secret** :

| Nom du secret               | Valeur                                  |
|-----------------------------|-----------------------------------------|
| `ANDROID_KEYSTORE_BASE64`   | contenu du fichier `upload.jks.b64`     |
| `ANDROID_KEYSTORE_PASSWORD` | mot de passe du keystore                |
| `ANDROID_KEY_ALIAS`         | `upload`                                |
| `ANDROID_KEY_PASSWORD`      | mot de passe de la clé                  |

Puis **Actions → Application Android → Run workflow**. L'artefact
**aab-play-store** contient le fichier `.aab` à envoyer sur le Play Store.

### d. Fiche Play Store
Dans la Play Console : *Créer une application*, puis remplir :
- **Icône** 512×512 : `icons/icon-512.png`
- **Image de présentation** 1024×500 : à créer (ex. depuis `partage.jpg`)
- **Captures d'écran** téléphone (au moins 2)
- Description courte (80 caractères) et longue
- **Règles de confidentialité** : URL obligatoire (ex. une page `confidentialite.html` du site)
- Questionnaires : classification du contenu, *Sécurité des données*,
  public cible, application financière (outil de calcul, pas de prêt)
- Envoyer le `.aab` dans *Test fermé* puis *Production*.

À chaque modification du site, GitHub recompile l'application avec un numéro de
version plus grand : il suffit d'envoyer le nouveau `.aab`.

## 3. Publier sur l'App Store (iPhone)

Il faut obligatoirement :
- un **Mac** avec Xcode,
- un compte **Apple Developer** (99 $/an).

```bash
cd mobile
npm install
npm run ios        # ouvre le projet dans Xcode
```

Dans Xcode : choisir l'équipe (Signing & Capabilities), puis
*Product → Archive → Distribute App* et compléter la fiche sur
<https://appstoreconnect.apple.com>.

> Apple refuse les applications qui ne sont qu'un site web emballé (règle 4.2).
> Le simulateur hors ligne aide, mais un refus est possible ; ajouter une
> fonction propre à l'application (ex. enregistrer ses simulations, partager le
> rapport en PDF) augmente les chances.

## Sans store : installer le site comme une application (PWA)

Le site est aussi installable directement, sans passer par un store :
- **Android (Chrome)** : menu ⋮ → *Installer l'application*.
- **iPhone (Safari)** : bouton Partager → *Sur l'écran d'accueil*.

## Développement local

```bash
cd mobile
npm install
npm run sync       # copie le site dans l'application
npm run android    # ouvre Android Studio
```

Nécessite Node.js 24 ou plus.
