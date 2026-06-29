# 🌐 Structure Générale - Configuration Site Web Vendeur

## 📍 Vue d'Ensemble

Le système de **Configuration Site Web** du vendeur est organisé en **4 sections principales** accessibles depuis la barre latérale du dashboard. Chaque section gère un aspect différent de la boutique en ligne.

---

## 🗂️ Architecture Générale

```
SellerAppLayout
└── Configuration Site Web
    ├── 1️⃣ Gestion des Pages (/seller/website/gestion-des-pages)
    ├── 2️⃣ Thème & Identité Visuelle (/seller/website/theme)
    ├── 3️⃣ En-tête & Pied de Page (/seller/website/header-footer)
    └── 4️⃣ Optimisation SEO & Social (/seller/website/seo-social)
```

---

## 📋 Les 4 Sections de Configuration

### 1️⃣ **GESTION DES PAGES**
**Route** : `/seller/website/gestion-des-pages`  
**Icône** : FileText  
**Description** : Gérez le contenu et la visibilité des pages de votre boutique

#### Contenu Principal
- ✅ **Liste des pages actuelles** (Tableau paginé)
  - Colonnes : Nom | Visibilité | Statut | Modifié | Actions
  - Types : Home, Shop, About, Promo, Custom
  - Visibilité : Public | Sous-domaine | Masqué
  - Statut : Publié | Brouillon

- ✅ **Modèles de page**
  - Landing Page Pro
  - Catalogue Épuré

- ✅ **Modèles de structure récents**
  - Portfolio Studio
  - Blog Tech
  - Tableau de Bord
  - Page Vierge

- ✅ **Aperçu Visibilité**
  - Nombre de pages publiques
  - Nombre de pages en brouillon
  - URL du site

#### Actions Principales
| Action | Fonction |
|--------|----------|
| + Ajouter une Page | Créer nouvelle page |
| Voir tout | Voir tous les modèles |
| Parcourir la bibliothèque | Accéder galerie complète |
| Éditer page | Modifier page existante |
| Précédent/Suivant | Navigation pagination |

---

### 2️⃣ **THÈME & IDENTITÉ VISUELLE**
**Route** : `/seller/website/theme`  
**Icône** : Paintbrush  
**Description** : Personnalisez l'identité visuelle de votre boutique

#### Composants Principaux

**A. Sélecteur de Couleur Primaire**
```
┌─ Couleurs Prédéfinies
├─ Blue (#2563EB)
├─ Purple (#9333EA)
├─ Green (#16A34A)
├─ Rose (#F43F5E)
└─ Orange (#F97316)
```
- Affichage en temps réel des changements
- Sélection unique
- Aperçu du gradient appliqué

**B. Sélection Police**
```
Polices Disponibles:
├─ Inter
│  ├─ Nom : "Inter"
│  ├─ Description : "Moderne & Neutre"
│  └─ Famille : Inter, sans-serif
└─ Playfair Display
   ├─ Nom : "Playfair Display"
   ├─ Description : "Élégant & Classique"
   └─ Famille : Playfair Display, serif
```
- Aperçu en temps réel
- Descriptions associées

**C. Upload Logo**
- Aperçu du logo
- Bouton Upload
- Bouton Supprimer
- Format accepté : Image

**D. Upload Favicon**
- Aperçu du favicon
- Bouton Upload
- Bouton Supprimer
- Format accepté : ICO/PNG

#### Actions
| Bouton | Fonction |
|--------|----------|
| Sauvegarder | Enregistrer tous les changements |
| PATCH /api/seller/theme | Mise à jour backend |

---

### 3️⃣ **EN-TÊTE & PIED DE PAGE**
**Route** : `/seller/website/header-footer`  
**Icône** : Layout  
**Description** : Configurez la navigation et les informations du pied de page

#### Section EN-TÊTE (Header)

**Navigation Principale**
```
┌─ Navigation Items (Tableau)
│  ├─ Drag Handle (GripVertical)
│  ├─ Type d'élément
│  │  ├─ Home
│  │  ├─ Shop
│  │  ├─ Categories
│  │  ├─ About
│  │  ├─ Contact
│  │  └─ Custom
│  ├─ Lien (href)
│  ├─ Bouton Éditer (Pencil)
│  └─ Bouton Supprimer (Trash2)
└─ Bouton "+ Ajouter"
```

**Options Header**
- ✅ Sticky Header (toggle)
- ✅ Afficher Barre de Recherche (toggle)

#### Section PIED DE PAGE (Footer)

**Configuration Générale**
- 📝 **Copyright Text** : Texte légal
- 📧 **Support Email** : Email d'assistance
- 📄 **Footer Description** : Description boutique

**Réseaux Sociaux**
```
Social Links:
├─ Facebook URL
├─ Instagram URL
└─ Twitter URL
```

**Colonnes Footer**
```
Footer Columns (Éditable):
├─ Colonne 1
│  ├─ Titre
│  └─ Liens (multiples)
├─ Colonne 2
│  ├─ Titre
│  └─ Liens (multiples)
└─ + Ajouter Colonne
```

**Structure Link**
```typescript
{
  id: string
  label: string
  href: string
}
```

#### Actions
| Action | Fonction |
|--------|----------|
| Ajouter NavItem | Ajouter lien navigation |
| Supprimer NavItem | Retirer lien navigation |
| Ajouter Colonne | Créer nouvelle colonne footer |
| Supprimer Colonne | Retirer colonne footer |
| Ajouter Lien | Ajouter lien dans colonne |
| Sauvegarder | PATCH /api/seller/config/navigation |

---

### 4️⃣ **OPTIMISATION SEO & SOCIAL**
**Route** : `/seller/website/seo-social`  
**Icône** : Search  
**Description** : Gérez la visibilité sur les moteurs de recherche et réseaux sociaux

#### Section SEO (Gauche - 3/5)

**Métadonnées**
```
1. Meta Title
   ├─ Limite : 60 caractères
   ├─ Couleur indicateur : Gris → Vert
   └─ Barre de progression

2. Meta Description
   ├─ Limite : 160 caractères
   ├─ Couleur indicateur : Gris → Vert
   └─ Barre de progression
```

**Indicateurs de Couleur** :
- 🔴 > 90% : Rouge (trop long)
- 🟡 70-90% : Ambre (bien)
- 🟢 < 70% : Vert (normal)

**Options SEO**
```
☐ No Index (Bloquer indexation)
☐ Auto Sitemap (Générer automatiquement)
☐ Redirections 301 (Gérer redirections)
```

#### Section Social & OG (Droite - 2/5)

**Réseaux Sociaux**
```
Social Links:
├─ Instagram URL
├─ Facebook URL
└─ Twitter URL
```

**Open Graph Image**
- Aperçu image
- Affichage nom fichier
- Affichage taille fichier
- Bouton Upload
- Bouton Supprimer
- Format accepté : JPG, PNG, WebP

#### Actions
| Bouton | Fonction |
|--------|----------|
| Annuler | Réinitialiser le formulaire |
| Sauvegarder les modifications | PATCH /api/seller/config/seo |

---

## 🎨 Interface Commune (Tous les Pages)

### En-tête Unifié
```
┌─────────────────────────────────────────┐
│ Breadcrumb: Configuration > [Section]   │
│                                         │
│ 📌 Titre Principal                     │
│ Sous-titre / Description               │
└─────────────────────────────────────────┘
```

### Palette de Couleurs Commune
| Élément | Couleur | Code |
|---------|---------|------|
| Fond principal | Gris très pâle | `bg-gray-50/50` |
| Cartes | Blanc | `bg-white` |
| Bordures | Gris léger | `border-gray-100` |
| Texte principal | Noir charbon | `text-gray-900` |
| Texte secondaire | Gris moyen | `text-gray-500` |
| Bouton primaire | Bleu | `bg-blue-600` |
| Bouton hover | Bleu foncé | `bg-blue-700` |

### Structure de Grille
```
Desktop (lg):
- Configuration 3 colonnes adaptée à chaque page
- Largeur min 1024px

Tablet (md):
- 2 colonnes quand possible

Mobile (sm):
- Colonne unique pleine largeur
```

---

## 🔗 Routes API Backend

| Endpoint | Méthode | Fonction |
|----------|---------|----------|
| `/api/seller/pages` | POST | Créer page |
| `/api/seller/pages/:shopId` | GET | Récupérer pages |
| `/api/seller/pages/:pageId` | PATCH | Mettre à jour page |
| `/api/seller/pages/:pageId` | DELETE | Supprimer page |
| `/api/seller/theme` | GET | Récupérer thème |
| `/api/seller/theme` | PATCH | Sauvegarder thème |
| `/api/seller/config/navigation` | GET | Récupérer navigation |
| `/api/seller/config/navigation` | PATCH | Sauvegarder navigation |
| `/api/seller/config/seo` | GET | Récupérer SEO |
| `/api/seller/config/seo` | PATCH | Sauvegarder SEO |

---

## 🔒 Authentification & Protection

Toutes les pages utilisent :
- ✅ **SellerGuard** : Vérification authentification
- ✅ **SellerAppLayout** : Layout principal avec sidebar
- ✅ **Bearer Token** : `localStorage.getItem('sellerAccessToken')`
- ✅ **Credentials** : `credentials: 'include'`

---

## 📊 Fichiers & Structure

### Fichiers Pages
```
app/seller/website/
├── gestion-des-pages/
│   └── page.tsx          (Liste et gestion pages)
├── theme/
│   └── page.tsx          (Thème et apparence)
├── header-footer/
│   └── page.tsx          (Navigation et footer)
└── seo-social/
    └── page.tsx          (SEO et réseaux sociaux)
```

### Fichier Composant
```
components/seller/website/
└── PagesManagement.tsx    (Actuellement vide)
```

---

## 🎯 Flux Utilisateur Typique

```
1. Vendeur accède Dashboard
   ↓
2. Clique "Configuration site web" dans Sidebar
   ↓
3. Choisit une des 4 sections
   ↓
4. Effectue modifications/configuration
   ↓
5. Clique "Sauvegarder" ou équivalent
   ↓
6. API envoie données backend
   ↓
7. Toast success/error affiché
   ↓
8. Changements appliqués au site
```

---

## 🔄 États des Formulaires

### États Globaux (Tous les Formulaires)
```typescript
const [isSaving, setIsSaving] = useState(false);
```

**Comportement** :
- Avant sauvegarde : `false`
- Pendant sauvegarde : `true`
- Bouton affiche "Enregistrement..."
- Requête API envoyée

### Toast Notifications
```typescript
import { toast } from 'sonner';

// Succès
toast.success('Configuration enregistrée !');

// Erreur
toast.error('Erreur lors de la sauvegarde.');
```

---

## 📱 Responsivité Globale

| Breakpoint | Comportement |
|------------|--------------|
| **Mobile (< 640px)** | Une colonne, full width |
| **Tablet (640px - 1024px)** | 2 colonnes si applicable |
| **Desktop (> 1024px)** | Grille multi-colonnes |

---

## 🛠️ Technologies Utilisées

- **Framework** : Next.js 13+ (App Router)
- **UI** : React 18+
- **Styling** : Tailwind CSS
- **Icons** : lucide-react
- **Notifications** : sonner
- **Validation API** : fetch + FormData

---

## 📈 Améliorations Futures

1. **Prévisualisation live** du site pendant édition
2. **Mode brouillon** avec version de test
3. **Collaboration** en temps réel (multi-vendeur)
4. **Undo/Redo** pour les changements
5. **Historique des versions** complet
6. **Export/Import** de configuration
7. **Thèmes prédéfinis** plus nombreux
8. **Analytics intégrées** des pages
9. **A/B testing** pour pages
10. **Intégration CMS** externe

---

## 📌 Points Clés à Retenir

✅ **Architecture modulaire** : 4 sections indépendantes  
✅ **Interface cohérente** : Design système unifié  
✅ **Protection authentification** : Toutes les pages gardées  
✅ **Gestion d'état** : Locale avec localStorage tokens  
✅ **UX intuitive** : Boutons clairs, formulaires simples  
✅ **Mobile-first** : Responsive sur tous les appareils  
✅ **Notifications** : Feedback utilisateur immédiat  
✅ **API RESTful** : Endpoints bien structurés
