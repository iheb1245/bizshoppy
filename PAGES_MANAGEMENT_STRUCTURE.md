# Structure Détaillée - Page Gestion des Pages (Seller Website)

## 📋 Vue d'ensemble
La page **Gestion des Pages** permet aux vendeurs de gérer le contenu et la visibilité des pages de leur boutique en ligne. Elle est accessible via `/seller/website/gestion-des-pages`.

---

## 🏗️ Architecture Générale

```
SellerGuard (Protection d'authentification)
└── SellerAppLayout
    └── Main Content (bg-gray-50/50 min-h-screen)
        ├── En-tête avec titre et bouton "Ajouter une Page"
        ├── Section Principale (2 colonnes)
        │   ├── Colonne Gauche (2/3)
        │   │   └── Liste des Pages Actuelles
        │   └── Colonne Droite (1/3)
        │       ├── Modèles de Page
        │       └── Aperçu Visibilité
        └── Modèles de Structure Récents
```

---

## 📐 Composants Principaux

### 1. **En-tête (Header Section)**

**Localisation** : Haut de la page

**Éléments** :
- **Breadcrumb** : Configuration > Pages
- **Titre** : "Gestion des Pages" avec icône FileText
- **Description** : "Gérez le contenu et la visibilité des pages de votre boutique en ligne."
- **Bouton CTA** : "+ Ajouter une Page" (bg-blue-600)

**Code Structure** :
```tsx
<div className="flex justify-between items-start mb-8">
  <div>
    <p className="text-xs text-gray-400">Breadcrumb</p>
    <h1 className="text-2xl font-semibold">Gestion des Pages</h1>
    <p className="text-sm text-gray-500">Description...</p>
  </div>
  <button className="flex items-center gap-2 px-6 py-3 bg-blue-600">
    + Ajouter une Page
  </button>
</div>
```

---

### 2. **Section Principale (Main Content Grid)**

**Grille** : `grid-cols-1 lg:grid-cols-3` (Gap: 6)

#### 2.1. **Colonne Gauche - Liste des Pages Actuelles (lg:col-span-2)**

**Conteneur** : Carte blanche arrondie avec bordure grise

**Sous-sections** :

##### 2.1.1. **En-tête du Tableau**
```
┌─ Titre + Icône FileText
├─ Boutons de filtrage/tri
│  ├─ Filtre (SlidersHorizontal)
│  └─ Tri (ArrowUpDown)
```

**Style** : Fond gris pâle, bordure inférieure

##### 2.1.2. **Colonnes du Tableau**

| Colonne | Largeur | Contenu | Alignment |
|---------|---------|---------|-----------|
| NOM DE LA PAGE | col-span-2 | Icône type + Nom + Slug | Gauche |
| VISIBILITÉ | 1 | Badge (Public/Sous-domaine/Masqué) | Centre |
| STATUT | 1 | Badge (Publié/Brouillon) | Centre |
| MODIFIÉ | 1 | Date | Centre |
| ACTIONS | 1 | Bouton Édition | Centre |

##### 2.1.3. **Icônes de Type de Page**

```typescript
pageTypeMeta = {
  home:   { bg: 'bg-blue-50',    color: 'text-blue-500',    icon: Home },
  shop:   { bg: 'bg-orange-50',  color: 'text-orange-500',  icon: ShoppingBag },
  about:  { bg: 'bg-purple-50',  color: 'text-purple-500',  icon: Info },
  promo:  { bg: 'bg-red-50',     color: 'text-red-500',     icon: Megaphone },
  custom: { bg: 'bg-gray-50',    color: 'text-gray-400',    icon: FileText }
}
```

##### 2.1.4. **Badges de Visibilité**

| Type | Style | Label |
|------|-------|-------|
| **public** | bg-green-50, text-green-700 | "Public" |
| **subdomain** | bg-blue-50, text-blue-700 | "Sous-domaine" |
| **hidden** | bg-gray-100, text-gray-600 | "Masqué" |

##### 2.1.5. **Badges de Statut**

| Type | Style | Label |
|------|-------|-------|
| **published** | bg-emerald-50, text-emerald-700 | "Publié" |
| **draft** | bg-amber-50, text-amber-600 | "Brouillon" |

##### 2.1.6. **État Vide (Empty State)**

Affiché quand `pages.length === 0` :

```
┌─────────────────────────┐
│  [Icône FileText grise] │
│   Aucune page créée     │
│  Commencez par créer... │
│  [Bouton Créer première]│
└─────────────────────────┘
```

**Classes** : `flex flex-col items-center justify-center py-20 text-center`

##### 2.1.7. **Ligne de Pagination**

**Localisation** : Bas du tableau (border-top)

**Éléments** :
- Texte : "Dernière synchronisation : [date]"
- Bouton Précédent (disabled si currentPage === 1)
- Numéro de page (cercle bleu)
- Bouton Suivant

---

#### 2.2. **Colonne Droite (1/3) - Deux cartes empilées**

##### 2.2.1. **Modèles de Page**

**Conteneur** : Carte blanche arrondie

**Composants** :
- **En-tête** : 
  - Icône Copy + Titre "Modèles de Page"
  - Bouton "Voir tout" (lien bleu)

- **Contenu** : Liste de 2 modèles (avec scroll possible)
  
  **Modèle 1 - Landing Page Pro** :
  - Gradient : `from-teal-400 to-blue-500`
  - Label : "Landing Page"
  - Description : "Un modèle moderne pour des pages d'autorité captivantes."
  
  **Modèle 2 - Catalogue Épuré** :
  - Gradient : `from-gray-300 to-gray-400`
  - Label : "Catalogue"
  - Description : "Parfait pour présenter un catalogue produit clair et simple."

**Structure d'une carte modèle** :
```tsx
<button>
  <div className="relative h-28 bg-gradient-to-br overflow-hidden">
    <span>Titre du modèle</span>
    <div className="absolute bottom-2 left-2">Label</div>
  </div>
  <div className="px-3 py-2.5">
    <p className="text-xs text-gray-500">Description</p>
  </div>
</button>
```

##### 2.2.2. **Aperçu Visibilité**

**Conteneur** : Carte bg-blue-600 (texte blanc)

**Éléments** :
- **Titre** : "Aperçu Visibilité" (text-white, font-bold)

- **Grille 2 colonnes** :
  - Colonne 1 : Nombre de pages publiques
    - Fond : `bg-white/15`
    - Valeur : `text-3xl font-bold text-white`
    - Label : "PAGES PUBLIQUES" (uppercase, text-blue-100)
  
  - Colonne 2 : Nombre de pages en brouillon
    - Fond : `bg-white/15`
    - Valeur : `text-3xl font-bold text-white`
    - Label : "EN BROUILLON" (uppercase, text-blue-100)

- **Info ligne** : (bg-white/10, rounded-xl)
  - Icône Cloud (text-blue-200)
  - Texte : "Votre site est actuellement en ligne sur [URL]"
  - Couleur texte : text-blue-100
  - URL : underline, cursor-pointer, font-semibold

---

### 3. **Section Inférieure - Modèles de Structure Récents**

**Grille** : `grid-cols-1 sm:grid-cols-2 lg:grid-cols-4` (Gap: 5)

**En-tête** :
- **Titre** : "Modèles de structure récents" (text-xl font-bold)
- **Bouton** : "Parcourir la bibliothèque" (text-blue-600, avec ChevronRight)

#### **Types de Modèles** (4 modèles) :

##### 3.1. **Portfolio Studio**
- **Variant** : portfolio
- **Gradient hauteur** : `h-36 bg-gradient-to-br from-gray-800 to-gray-900`
- **Contenu visuel** : Barres vertes horizontales
- **Titre** : "Portfolio Studio"
- **Description** : "Idéal pour les créatifs et agences."

##### 3.2. **Blog Tech**
- **Variant** : blog
- **Gradient hauteur** : `h-36 bg-gradient-to-br from-blue-100 to-blue-200`
- **Contenu visuel** : Cercles (icônes de profil)
- **Titre** : "Blog Tech"
- **Description** : "Structure optimisée pour la lecture."

##### 3.3. **Tableau de Bord**
- **Variant** : dashboard
- **Gradient hauteur** : `h-36 bg-gradient-to-br from-blue-500 to-blue-700`
- **Contenu visuel** : Graphique en barres
- **Titre** : "Tableau de Bord"
- **Description** : "Interface complexe de gestion de données."

##### 3.4. **Page Vierge**
- **Variant** : blank
- **Style** : Bordure pointillée `border-2 border-dashed`
- **Couleur** : `border-gray-200` → hover: `border-blue-300`
- **Icône** : FileText grise (hover: blue)
- **Titre** : "Page Vierge"
- **Description** : "Commencez de zéro avec votre propre design."

**Style commun des cartes** :
```tsx
className="bg-white rounded-2xl border border-gray-100 shadow-sm overflow-hidden 
           hover:shadow-md hover:-translate-y-0.5 transition-all duration-200 cursor-pointer"
```

---

## 🗂️ Interface Page

### **Interface Page**

```typescript
interface Page {
  id: string;
  name: string;                    // Nom de la page
  slug: string;                    // URL slug
  type: 'home' | 'shop' | 'about' | 'promo' | 'custom';
  visibility: 'public' | 'subdomain' | 'hidden';
  status: 'published' | 'draft';
  updatedAt: Date | null;
}
```

---

## 🎨 Palette de Couleurs et Styles

| Élément | Couleur | Classes |
|---------|---------|---------|
| Fond principal | Gris très pâle | `bg-gray-50/50` |
| Cartes | Blanc | `bg-white` |
| Titre principal | Gris foncé | `text-gray-900` |
| Texte secondaire | Gris moyen | `text-gray-500` |
| Bouton primaire | Bleu | `bg-blue-600 hover:bg-blue-700` |
| Bordures | Gris léger | `border-gray-100` |
| Ombre | Légère | `shadow-sm` |

---

## 🔄 États et Comportements

### **État Gestion Pagination**

```typescript
const [currentPage, setCurrentPage] = useState(1);

handlePreviousPage()  // Math.max(1, currentPage - 1)
handleNextPage()      // currentPage + 1
```

### **État Visibilité**

```typescript
const [visibility, setVisibility] = useState({
  publicPages: 0,      // Nombre de pages publiques
  draftPages: 0,       // Nombre de pages en brouillon
  siteUrl: '',         // URL du site
  isOnline: false      // Statut en ligne
});
```

### **État Synchronisation**

```typescript
const [lastSync, setLastSync] = useState<Date | null>(null);
// Affichage : "Dernière synchronisation : [date]"
```

---

## 🛠️ Actions Utilisateur

| Action | Fonction | Destination |
|--------|----------|-------------|
| Cliquer "+ Ajouter une Page" | `handleCreatePage()` | Formulaire création |
| Cliquer "Voir tout" (modèles) | `handleViewAllTemplates()` | Bibliothèque complète |
| Cliquer "Parcourir la bibliothèque" | `handleBrowseLibrary()` | Galerie modèles |
| Cliquer icône édition (ligne) | Éditer la page | Éditeur de page |
| Cliquer "Précédent" | `handlePreviousPage()` | Page précédente |
| Cliquer "Suivant" | `handleNextPage()` | Page suivante |
| Cliquer modèle page | Utiliser modèle | Éditeur avec modèle |
| Cliquer bouton filtre | Ouvrir menu filtres | Options de filtrage |
| Cliquer bouton tri | Ouvrir menu tri | Options de tri |

---

## 📱 Responsivité

| Breakpoint | Layout |
|------------|--------|
| **Mobile** | Une colonne pleine largeur |
| **Tablet** | 2 colonnes (modèles: 2 par 2) |
| **Desktop** | 3 colonnes (liste 2/3, droite 1/3) |
| **Large** | 4 modèles en ligne |

**Classes utilisées** :
- `lg:col-span-2` / `lg:col-span-3` (grid columns)
- `grid-cols-1 sm:grid-cols-2 lg:grid-cols-4` (modèles)
- `flex-col gap-4 lg:flex-row` (en-tête)

---

## 🔐 Sécurité et Authentification

- **Protection** : Composant `<SellerGuard>` enveloppe la page
- **Contexte** : `useSellerAuth()` pour accès utilisateur
- **Route** : Protégée par guards

---

## 📄 Route et Fichiers

| Élément | Chemin |
|---------|--------|
| **Page** | `/seller/website/gestion-des-pages` |
| **Fichier** | `app/seller/website/gestion-des-pages/page.tsx` |
| **Guard** | `components/seller/SellerGuard.tsx` |
| **Layout** | `components/seller/SellerAppLayout.tsx` |
| **Composant Vide** | `components/seller/website/PagesManagement.tsx` (empty) |

---

## 🎯 Points Clés

✅ **Interface épurée** et moderne  
✅ **Responsive** sur tous les appareils  
✅ **Empty state** géré (aucune page)  
✅ **Pagination** intégrée  
✅ **Modèles** pré-construits  
✅ **Badges** de statut et visibilité  
✅ **Aperçu** des statistiques  
✅ **Navigation** intuitive  

---

## 🚀 Améliorations Possibles

1. **Recherche** : Barre de recherche pour filtrer les pages
2. **Bulk Actions** : Sélection multiple et actions groupées
3. **Drag & Drop** : Réorganiser l'ordre des pages
4. **Export** : Exporter la liste des pages
5. **Aperçu** : Vue préalable des pages
6. **Versioning** : Historique des versions de pages
7. **Collaboration** : Partage et permissions
