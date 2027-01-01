# Spécification du format de fichier `.chore`

**Éditeur Chorégraphique ASL-FFE** — documentation du format de sauvegarde XML

| | |
|---|---|
| Statut | Documentation de référence, établie à partir du code de l'éditeur (`serialization/xml_serializer.py`) |
| Format décrit | Celui écrit par l'éditeur V2, identique au format de la V1 (VB.NET) |
| Schéma associé | [`chore.xsd`](./chore.xsd) (XSD 1.0) |
| Licence du logiciel | GNU GPL v3 |

> **Comment lire ce document.** Les sections 1 à 9 décrivent ce que fait réellement l'éditeur aujourd'hui : chaque comportement signalé a été vérifié sur le code.
> Les règles des §6 et §8 sont les invariants à respecter pour produire des fichiers sains ; l'éditeur les maintient, sauf exception signalée (§6.1).
> La section 12 regroupe les **points à décider** pour une vraie standardisation : ce sont des propositions, pas du comportement actuel.

---

## 1. Objet

Le fichier `.chore` contient **une chorégraphie complète** : les informations générales, les combattants, les assistants, et la suite des phrases d'armes avec, pour chaque action, le mouvement de chaque combattant.

Ce document permet à un autre logiciel de **lire** et **écrire** des fichiers `.chore` compatibles avec l'éditeur.

## 2. Caractéristiques générales

| Caractéristique | Valeur |
|---|---|
| Extension | `.chore` |
| Syntaxe | XML 1.0 |
| Encodage | UTF-8 (déclaration `<?xml version="1.0" encoding="utf-8"?>`) |
| Élément racine | `ProjetChoregraphique` |
| Espace de noms | Aucun |
| Numéro de version dans le fichier | Aucun (voir §12.1) |
| Indentation | 2 espaces (purement cosmétique) |
| Casse des balises | Respecter exactement la casse (`PhraseDArmes`, pas `phrasedarmes`) |

## 3. Structure d'ensemble

```
ProjetChoregraphique
├── Titre, Intrigue, Duree, DureeOposition, NomDuClub, Categorie, IsMouvementEnsemble
├── ListeCombattants
│   └── Combattant (0..n)            ← porte un ID
├── ListeAssistants
│   └── Assistant (0..n)
└── ChoregraphieSections
    └── PhraseDArmes (0..n)          ← ordonnée par Numero
        └── ListeActions
            └── Action (0..n)        ← ordonnée par NumeroAction
                └── Mouvements
                    └── Mouvement (0..n)   ← un par combattant, relié par CombattantID
```

**Relations clés :**

- Un `Mouvement` appartient à **un seul combattant** (`CombattantID` → `Combattant/ID`) et à **une seule action**.
- Une `Action` représente **un même instant** : tous ses `Mouvement` se déroulent simultanément.
- `CibleMainDroiteID` et `CibleMainGaucheID` désignent un **autre combattant** par son `ID` (`0` = aucune cible).

## 4. Types de données

| Type | Écriture par l'éditeur | Détail |
|---|---|---|
| **Texte** | Chaîne XML normale | Caractères spéciaux échappés (`&amp;` `&lt;` `&gt;` `&quot;`). Les retours à la ligne sont conservés tels quels. Une valeur vide s'écrit `<Balise/>`. |
| **Entier** | `12` | Entier décimal en base 10. |
| **Booléen** | `true` ou `false` | Toujours en minuscules à l'écriture. |
| **Durée** | `03m:45s` | Texte libre en pratique : l'éditeur ne valide rien (voir §12.3). Valeur par défaut : `00m:00s`. |
| **ID** | Entier ≥ 1 | Identifiant de combattant. |
| **Référence** | Entier ≥ 0 | `ID` d'un combattant, ou `0` pour « aucun ». |

## 5. Référence des éléments

Dans les tableaux, **Défaut** est la valeur retenue par le lecteur de référence quand l'élément est absent du fichier.

### 5.1 `ProjetChoregraphique` (racine)

| Élément | Type | Défaut | Description |
|---|---|---|---|
| `Titre` | Texte | vide | Titre de la chorégraphie. |
| `Intrigue` | Texte (multiligne) | vide | Intrigue, musiques et informations complémentaires destinées aux juges. |
| `Duree` | Durée | `00m:00s` | Durée totale. |
| `DureeOposition` | Durée | `00m:00s` | Durée de la phase d'opposition. **Orthographe historique : un seul « p »**, à conserver (voir §11). |
| `NomDuClub` | Texte | vide | Club présentant la chorégraphie. |
| `Categorie` | Texte | vide | **Valeur dérivée** du nombre de combattants (voir §6.4). |
| `IsMouvementEnsemble` | Booléen | `false` | Distingue *Bataille* et *Ensemble* quand il y a plus de 2 combattants. |
| `ListeCombattants` | Liste de `Combattant` | vide | |
| `ListeAssistants` | Liste de `Assistant` | vide | |
| `ChoregraphieSections` | Liste de `PhraseDArmes` | vide | |

### 5.2 `Combattant`

| Élément | Type | Défaut | Description |
|---|---|---|---|
| `ID` | ID | `0` | Identifiant unique dans le fichier. Référencé par `CombattantID`, `CibleMainDroiteID`, `CibleMainGaucheID`. |
| `Nom` | Texte | vide | Nom de famille. |
| `Prenom` | Texte | vide | Prénom. |
| `NumeroLicence` | Texte | vide | Numéro de licence FFE. Stocké comme **texte** : le format n'en contraint pas le contenu. |
| `Capitaine` | Booléen | `false` | Désigne le capitaine. |

### 5.3 `Assistant`

Les assistants n'ont **pas d'identifiant** : ils ne sont référencés par aucun autre élément.

| Élément | Type | Défaut | Description |
|---|---|---|---|
| `Nom` | Texte | vide | |
| `Prenom` | Texte | vide | |
| `NumeroLicence` | Texte | vide | |
| `Role` | Texte | vide | Texte libre (ex. « Assistant », « Figurant »), pour suivre d'éventuelles évolutions du règlement. Le code de l'éditeur indique que cet élément peut manquer dans certains fichiers V1 (non vérifié sur un fichier V1 réel). |

### 5.4 `PhraseDArmes`

| Élément | Type | Défaut | Description |
|---|---|---|---|
| `Numero` | Entier ≥ 1 | `0` | Rang de la phrase dans la chorégraphie. |
| `DescriptionSection` | Texte | vide | Description de la phrase. |
| `ListeActions` | Liste de `Action` | vide | |

### 5.5 `Action`

| Élément | Type | Défaut | Description |
|---|---|---|---|
| `NumeroAction` | Entier ≥ 1 | `0` | Rang de l'action **au sein de sa phrase** (la numérotation repart à 1 dans chaque phrase). |
| `Mouvements` | Liste de `Mouvement` | vide | |

### 5.6 `Mouvement`

| Élément | Type | Défaut | Description |
|---|---|---|---|
| `CombattantID` | ID | `0` | Combattant qui exécute ce mouvement. |
| `MainDroite` | Texte | vide | Technique de la main droite. |
| `ZoneMainDroite` | Texte | vide | Zone visée par la main droite. |
| `CibleMainDroiteID` | Référence | `0` | Combattant visé par la main droite. |
| `MainGauche` | Texte | vide | Technique de la main gauche. |
| `ZoneMainGauche` | Texte | vide | Zone visée par la main gauche. |
| `CibleMainGaucheID` | Référence | `0` | Combattant visé par la main gauche. |
| `Deplacement` | Texte | vide | Déplacement effectué. |
| `PouvoirForce` | Texte | vide | **Réservé** : lu et écrit par l'éditeur, mais ni affiché dans l'interface ni exporté en PDF (voir §12.6). |
| `Commentaire` | Texte (multiligne) | vide | Note libre. |

Les valeurs de `MainDroite`, `MainGauche`, `ZoneMain*` et `Deplacement` sont du **texte libre** issu d'un vocabulaire personnalisable (voir §9).

## 6. Règles de cohérence

### 6.1 Identifiants
- Les `Combattant/ID` doivent être **uniques** et **≥ 1**. La valeur `0` est réservée au sens « aucun » dans les champs `Cible*ID`.
- Un identifiant **ne doit pas être réutilisé** pour une autre personne. *Note :* l'ancienne interface à fenêtres attribuait `max(ID des combattants présents) + 1`. Après suppression du combattant portant l'ID le plus élevé, ce numéro était donc réattribué au suivant, qui héritait alors des mouvements orphelins de l'ancien (voir §6.3). Des fichiers existants peuvent contenir ce cas.
- Tout `CombattantID` et tout `Cible*ID` non nul doit correspondre à un `Combattant/ID` existant.

### 6.2 Ordre de lecture
- Les phrases se lisent par `Numero` croissant, les actions par `NumeroAction` croissant. **Un lecteur doit trier lui-même** : l'éditeur écrit les actions triées, mais écrit les phrases dans l'ordre de sa liste interne.
- Numérotation attendue : séquentielle, de 1 à n, sans trou. L'éditeur renumérote automatiquement à l'ouverture de l'éditeur de phrases.

### 6.3 Mouvements
- Au plus **un** `Mouvement` par couple (action, combattant). Si le fichier en contient plusieurs, le lecteur de référence retient **le premier**.
- Quand l'éditeur crée une action, il crée un `Mouvement` (vide) **pour chaque combattant**. Un écrivain devrait faire de même, mais un `Mouvement` manquant est toléré : il est lu comme vide.
- Un `Mouvement` dont le `CombattantID` ne correspond à aucun combattant (combattant supprimé) est ignoré à l'affichage et à l'export, mais **conservé** dans le fichier.

### 6.4 `Categorie`
Valeur **dérivée**, calculée ainsi par l'éditeur :

| Nombre de combattants | `IsMouvementEnsemble` | `Categorie` |
|---|---|---|
| 1 | indifférent | `Solo` (V3 ; `Kata` dans les fichiers plus anciens, relu comme `Solo`) |
| 2 | indifférent | `Duel` |
| ≥ 3 | `false` | `Bataille` |
| ≥ 3 | `true` | `Ensemble` |
| 0 | indifférent | `Non définie (Ajoutez des combattants)` |

L'éditeur **recalcule** cette valeur à chaque ouverture et à chaque sauvegarde. Un logiciel tiers devrait faire de même plutôt que de s'y fier. `IsMouvementEnsemble` n'a d'effet qu'à partir de 3 combattants ; sa valeur est conservée même si elle n'a plus d'effet.

### 6.5 Colonnes « Cible »
L'éditeur n'affiche les champs de cible qu'à partir de **3 combattants** (catégories Bataille et Ensemble). Les éléments `Cible*ID` sont néanmoins **toujours écrits** (avec `0` si inutilisés) et un lecteur doit pouvoir les rencontrer à `0` dans un Duel. Un combattant peut être sa propre cible : le format ne l'interdit pas et ne définit pas de sémantique particulière.

## 7. Règles pour les lecteurs (tolérance)

Comportement du lecteur de référence, **vérifié par essais**. Un lecteur tiers doit être au moins aussi tolérant pour ouvrir les fichiers V1.

| Situation | Comportement |
|---|---|
| Élément absent | Valeur par défaut (tableaux §5). Aucune erreur. |
| Élément inconnu | Ignoré. Aucune erreur. |
| Ordre des éléments enfants | Sans importance. |
| Nom de l'élément racine | **Non vérifié** (un fichier racine `<Autre>` est accepté). |
| Attributs `xmlns:xsi` / `xmlns:xsd` sur la racine | Sans effet (typiques des fichiers générés par .NET). |
| Texte | Espaces et retours à la ligne **en début et fin de valeur supprimés** ; ceux du milieu sont conservés. |
| `<Balise/>` | Équivalent à une balise absente ou vide. |
| Booléen | `true`, `1`, `yes`, `oui` (insensible à la casse) = vrai. **Toute autre valeur = faux.** |
| Entier | Forme décimale entière uniquement (`12`, `-3`). Toute autre forme (`abc`, `2.0`, vide) donne **`0`**, sans erreur. |
| Phrases dans le désordre | L'ordre du fichier est conservé à la lecture ; le tri se fait ensuite dans l'éditeur. |
| XML mal formé, fichier introuvable ou illisible | Erreur d'ouverture. C'est, en pratique, le seul cas d'échec. |

> **Conséquence pratique :** le lecteur de référence ne signale quasiment jamais d'erreur. Un fichier corrompu peut donc s'ouvrir « avec succès » mais avec des données à `0` ou vides. Un lecteur tiers voudra probablement valider davantage (voir `chore.xsd`).

## 8. Règles pour les écrivains

Un fichier produit par un logiciel tiers doit :

1. Être encodé en **UTF-8** et commencer par la déclaration XML.
2. Avoir pour racine `ProjetChoregraphique`, **sans espace de noms**.
3. Contenir **tous les éléments** du §5, **dans l'ordre** des tableaux, même vides (`<Balise/>`).
4. Écrire les booléens en `true` / `false` minuscules.
5. Respecter les règles de cohérence du §6 (IDs uniques ≥ 1, références valides, numérotation 1..n).
6. Conserver l'orthographe `DureeOposition`.
7. **Valider** le résultat avec `chore.xsd` avant livraison :

```python
from lxml import etree
schema = etree.XMLSchema(etree.parse("chore.xsd"))
doc = etree.parse("mon_fichier.chore")
if not schema.validate(doc):
    for erreur in schema.error_log:
        print(erreur.message)
```

Le schéma contrôle les types, l'ordre, l'unicité des `ID` et l'unicité d'un mouvement par combattant et par action. Il **ne contrôle pas** que chaque `CombattantID` / `Cible*ID` pointe vers un combattant existant (limite du XSD 1.0 : à vérifier dans votre code).

> `chore.xsd` décrit ce que l'éditeur **écrit**. Il ne doit pas servir à **refuser** à la lecture un fichier V1 ou incomplet.

## 9. Vocabulaire des mouvements (`OptionsMouvements.csv`)

Les champs `MainDroite`, `MainGauche`, `ZoneMainDroite`, `ZoneMainGauche` et `Deplacement` contiennent le **texte** choisi dans les menus déroulants de l'éditeur. Ces menus sont alimentés par un fichier `OptionsMouvements.csv` :

- séparateur : point-virgule `;`
- première ligne : en-tête obligatoire `Main;Deplacement;Zone`
- trois colonnes **indépendantes** : `Main` alimente les deux mains, `Zone` alimente les deux zones, `Deplacement` alimente les déplacements
- une ligne vide doit être conservée en tête de données pour pouvoir choisir « aucune valeur »

**Conséquence pour l'interopérabilité :** le fichier `.chore` stocke le *texte*, pas un code. Deux logiciels ne se comprennent sur ces champs que s'ils partagent le même vocabulaire (voir §12.5).

## 10. Exemple complet

Un duel d'une phrase et d'une action (fichier valide pour `chore.xsd`) :

```xml
<?xml version="1.0" encoding="utf-8"?>
<ProjetChoregraphique>
  <Titre>Le duel de l'aube</Titre>
  <Intrigue>Deux sabreurs se retrouvent.
Musique : thème original.</Intrigue>
  <Duree>03m:45s</Duree>
  <DureeOposition>02m:00s</DureeOposition>
  <NomDuClub>Académie de la Force de Metz</NomDuClub>
  <Categorie>Duel</Categorie>
  <IsMouvementEnsemble>false</IsMouvementEnsemble>
  <ListeCombattants>
    <Combattant>
      <ID>1</ID>
      <Nom>Dupont</Nom>
      <Prenom>Jean</Prenom>
      <NumeroLicence>1234567</NumeroLicence>
      <Capitaine>true</Capitaine>
    </Combattant>
    <Combattant>
      <ID>2</ID>
      <Nom>Martin</Nom>
      <Prenom>Paul</Prenom>
      <NumeroLicence/>
      <Capitaine>false</Capitaine>
    </Combattant>
  </ListeCombattants>
  <ListeAssistants>
    <Assistant>
      <Nom>Durand</Nom>
      <Prenom>Luc</Prenom>
      <NumeroLicence/>
      <Role>Figurant</Role>
    </Assistant>
  </ListeAssistants>
  <ChoregraphieSections>
    <PhraseDArmes>
      <Numero>1</Numero>
      <DescriptionSection>Ouverture : salut et prise de distance</DescriptionSection>
      <ListeActions>
        <Action>
          <NumeroAction>1</NumeroAction>
          <Mouvements>
            <Mouvement>
              <CombattantID>1</CombattantID>
              <MainDroite>Estoc</MainDroite>
              <ZoneMainDroite>Zone 2</ZoneMainDroite>
              <CibleMainDroiteID>0</CibleMainDroiteID>
              <MainGauche>Parade</MainGauche>
              <ZoneMainGauche>Zone 1</ZoneMainGauche>
              <CibleMainGaucheID>0</CibleMainGaucheID>
              <Deplacement>Fente</Deplacement>
              <PouvoirForce/>
              <Commentaire>Attaque directe</Commentaire>
            </Mouvement>
            <Mouvement>
              <CombattantID>2</CombattantID>
              <MainDroite>Parade</MainDroite>
              <ZoneMainDroite/>
              <CibleMainDroiteID>0</CibleMainDroiteID>
              <MainGauche/>
              <ZoneMainGauche/>
              <CibleMainGaucheID>0</CibleMainGaucheID>
              <Deplacement>Esquive</Deplacement>
              <PouvoirForce/>
              <Commentaire/>
            </Mouvement>
          </Mouvements>
        </Action>
      </ListeActions>
    </PhraseDArmes>
  </ChoregraphieSections>
</ProjetChoregraphique>
```

**Extrait d'une Bataille** (3 combattants ou plus) : le combattant `3` vise le combattant `1` de la main droite et le combattant `2` de la main gauche :

```xml
<Mouvement>
  <CombattantID>3</CombattantID>
  <MainDroite>Attaque</MainDroite>
  <ZoneMainDroite>Zone 2</ZoneMainDroite>
  <CibleMainDroiteID>1</CibleMainDroiteID>
  <MainGauche>Parade</MainGauche>
  <ZoneMainGauche>Zone 4</ZoneMainGauche>
  <CibleMainGaucheID>2</CibleMainGaucheID>
  <Deplacement>Fente</Deplacement>
  <PouvoirForce/>
  <Commentaire/>
</Mouvement>
```

## 11. Particularités historiques

- **`DureeOposition`** (un seul « p ») : faute de frappe de la V1, conservée pour que les fichiers restent échangeables dans les deux sens.
- **Origine .NET** : les noms de balises reproduisent ceux de `System.Xml.Serialization.XmlSerializer` de la V1. C'est pourquoi les noms de classes (`PhraseDArmes`) et de propriétés (`ListeActions`) apparaissent tels quels.
- **Compatibilité** : un fichier V2 est relisible par la V1 et inversement. Toute évolution du format doit préserver cette propriété tant que la V1 reste en circulation.

## 12. Points à décider pour la standardisation

Ces points sont des **propositions**. Ils ne décrivent pas le comportement actuel.

### 12.1 Numéro de version du format
Le fichier n'indique pas sa version. Proposition : un attribut `version="1"` sur la racine. Les lecteurs lisent les éléments enfants par nom et ne consultent aucun attribut de la racine, donc la V2 l'ignorerait sans problème. **À vérifier avec la V1 VB.NET** avant adoption : je n'ai pas pu tester si son `XmlSerializer` tolère un attribut inattendu.

### 12.2 `DureeOposition`
Garder la faute (compatibilité maximale) ou la corriger. Si elle est corrigée, les lecteurs devront accepter **les deux** orthographes et les écrivains devront écrire l'ancienne tant que la V1 circule.

### 12.3 Format des durées
Aujourd'hui du texte libre (le manuel de l'éditeur mentionne même qu'on peut saisir `250s`). Proposition de forme normalisée : `^\d{2,}m:\d{2}s$` (ex. `03m:45s`), avec un lecteur qui accepte aussi `250s` et le normalise. Le schéma actuel reste volontairement permissif (`xs:string`) pour ne pas invalider des fichiers existants.

### 12.4 `Categorie`
Valeur dérivée stockée. Proposition : la déclarer **non normative** (à recalculer), et limiter ses valeurs à `Solo` (anciennement `Kata`), `Duel`, `Bataille`, `Ensemble`. La valeur de repli `Non définie (...)` apparaît aujourd'hui dans les fichiers sans combattant.

### 12.5 Vocabulaire commun
Les valeurs de mouvements sont du texte libre : deux clubs avec des CSV différents produisent des fichiers dont les valeurs ne se retrouvent pas dans les menus de l'autre. Pistes : publier un CSV officiel versionné par la fédération, ou documenter que le vocabulaire est propre à chaque utilisateur.

### 12.6 `PouvoirForce`
Présent dans le format, absent de l'interface et du PDF. À définir (sémantique, valeurs) ou à déclarer officiellement « réservé, toujours vide ».

### 12.7 Nettoyage des références orphelines
Supprimer un combattant laisse ses mouvements et d'éventuelles références `Cible*ID` dans le fichier (§6.3). À décider : les purger à la suppression, ou les tolérer indéfiniment.

## 13. Liste de contrôle pour une intégration

**Lecture**
- [ ] Parser XML standard, UTF-8.
- [ ] Ne pas dépendre de l'ordre des balises ni du nom de la racine.
- [ ] Valeurs par défaut du §5 pour tout élément absent.
- [ ] Tolérer `<Balise/>` et les espaces autour des textes.
- [ ] Trier phrases et actions par `Numero` / `NumeroAction`.
- [ ] Ignorer (sans les supprimer) les mouvements dont le combattant n'existe plus.
- [ ] Recalculer `Categorie`.

**Écriture**
- [ ] Respecter le §8 et valider avec `chore.xsd`.
- [ ] Vérifier vous-même l'intégrité des références (le XSD ne le fait pas).
- [ ] Faire un aller-retour avec l'éditeur : ouvrir votre fichier dedans, l'enregistrer, le relire.

**Tests de compatibilité conseillés**
- [ ] Un fichier généré par l'éditeur s'ouvre dans votre logiciel.
- [ ] Un fichier généré par votre logiciel s'ouvre dans l'éditeur **et** s'exporte en PDF sans erreur.
- [ ] Un fichier V1 réel (avec `xmlns:xsi`) s'ouvre dans votre logiciel.
