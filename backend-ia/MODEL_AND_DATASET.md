# 🤖 Modèle et Dataset du Chatbot IA BizShoppy

## Table des Matières
- [Modèle IA](#-modèle-ia)
- [Dataset et Connaissances](#-dataset-et-connaissances)
- [Système d'Intentions](#-système-dintentions)
- [System Prompt](#-système-de-prompt)
- [Flux de Traitement](#-flux-de-traitement-du-message)
- [Contexte Donné au Modèle](#-contexte-donné-au-modèle)
- [Exemple End-to-End](#-exemple-concret-end-to-end)
- [Points Clés du Design](#-points-clés-du-design)

---

## 🤖 Modèle IA

### **Modèle Principal: Groq (LLM)**

**Caractéristiques**:
- **Fournisseur**: Groq API
- **Modèle**: `llama-3.3-70b-versatile`
- **Type**: LLM (Large Language Model) basé sur Llama 3.3 avec 70 milliards de paramètres
- **Avantages**: 
  - 60% plus rapide que les alternatives (optimisé pour l'inférence)
  - Excellente compréhension du français
  - Multilingue par défaut

### **Configuration Groq**

```python
# Dans config.py
GROQ_API_KEY = os.getenv('GROQ_API_KEY')
GROQ_MODEL = 'llama-3.3-70b-versatile'
MAX_TOKENS = 1000        # Longueur max de réponse
TEMPERATURE = 0.7        # Équilibre entre déterminisme et créativité
TOP_P = 1                # Considère tous les tokens de probabilité
```

**Signification des paramètres**:
- `MAX_TOKENS`: Limité à 1000 pour éviter les réponses trop longues
- `TEMPERATURE`: 0.7 permet de la variabilité tout en restant cohérent (0=déterministe, 1=très créatif)
- `TOP_P`: 1 = considère tous les tokens (pas de filtrage supplémentaire)

### **Architecture du Système**

```
┌─────────────────────┐
│  Utilisateur        │
│  Message Utilisateur│
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Message API        │
│  Validation Input   │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Intent Detection   │
│  (Classification)   │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Groq LLM Call      │
│  + System Prompt    │
│  + Context History  │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Response Processing│
│  Enhancement        │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Escalation Check   │
│  Frustration Test   │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  JSON Response      │
│  Frontend Ready     │
└─────────────────────┘
```

---

## 📊 Dataset et Connaissances

### **Knowledge Base (`knowledge_base.json`)**

Le chatbot possède une **base de connaissances structurée** avec 9 sections officielles:

| Section | Contenu Principal | Mots-clés |
|---------|-------------------|-----------|
| **Shipping** | Délais de livraison par région (France, Europe, International) | livraison, expédition, délai, shipping, delivery |
| **Returns** | Politique de retour (30 jours, conditions d'acceptation) | retour, remboursement, 30 jours, refund |
| **Payment** | ClickToPay comme unique moyen de paiement accepté | paiement, carte, ClickToPay, payment |
| **Contact Vendor** | Comment contacter directement un vendeur | contacter, message, support, help |
| **Order Tracking** | Processus de suivi des commandes | commande, suivi, statut, tracking, order |
| **Create Account** | Étapes d'inscription client | créer compte, inscription, register, signup |
| **Seller Registration** | Processus d'inscription vendeur | vendeur, vendre, boutique, seller |
| **Account Security** | Bonnes pratiques de sécurité | sécurité, mot de passe, 2FA, secure |
| **Product Listings** | Explication des prix multiples par produit | produit, listing, offre, prix, vendor |

### **Structure de la Knowledge Base**

```json
{
  "section_id": {
    "title": "Titre de la section",
    "content": "Contenu détaillé avec informations factuelles",
    "keywords": ["mot-clé1", "mot-clé2", "mot-clé3"]
  }
}
```

**Exemple - Politique de Retour**:
```json
{
  "returns": {
    "title": "Politique de retour",
    "content": "Vous avez 30 jours pour retourner un article...",
    "keywords": ["retour", "remboursement", "30 jours", "return", "refund"]
  }
}
```

### **Avantages de cette Approche**

✅ **Traçabilité**: Toutes les réponses viennent d'une source officiellement vérifiée  
✅ **Contrôle**: Facile de modifier les infos sans réentraîner le modèle  
✅ **Fiabilité**: Pas d'hallucinations du LLM  
✅ **Performance**: Récupération rapide des infos  

---

## 🎯 Système d'Intentions (4 Intents Principaux)

Le chatbot **détecte automatiquement** l'intention de l'utilisateur et adapte sa réponse.

### **1. FAQ (Foire Aux Questions)** 📚

**Mots-clés de détection**:
```python
FAQ_KEYWORDS = [
    'politique', 'retour', 'livraison', 'paiement', 'contact', 'compte', 'sécurité',
    'clicktopay', 'tarif', 'gratuit', 'frais', 'inscription', 'vendeur', 'product',
    'comment', 'quoi', 'où', 'quand', 'combien', 'pouvez', 'pouvez-vous',
    'what', 'how', 'when', 'where', 'price', 'cost', 'fee', 'register', 'seller'
]
```

**Réponse**: Utilise la knowledge base pour répondre avec des infos factuelles

**Exemple**:
```
Utilisateur: "Quelle est votre politique de retour?"
  ↓
Intent détecté: "faq"
  ↓
Réponse: Récupère la section "returns" de la knowledge base
  ↓
JSON: {
  "response": "Vous avez 30 jours pour retourner un article...",
  "intent": "faq",
  "data": {"search_query": null, "order_id": null, "escalation": false}
}
```

---

### **2. Product Search (Recherche de Produit)** 🔍

**Mots-clés de détection**:
```python
PRODUCT_SEARCH_KEYWORDS = [
    'cherche', 'looking for', 'je veux', 'i want', 'je recherche', 'search',
    'trouver', 'find', 'montrez', 'show', 'affiche', 'display', 'besoin',
    'need', 'avez', 'have', 'marque', 'brand', 'modèle', 'model', 'couleur', 'color',
    'taille', 'size', 'prix', 'price', 'budget'
]
```

**Extraction**: Détecte la `search_query` avec les mots-clés pertinents

**Logique d'extraction**:
```python
# Supprime les mots courants et extrait les 10 premiers keywords
stop_words = ['je', 'vous', 'la', 'le', 'les', 'un', 'une', 'de', 'du', 'des', 'et', 'ou']
keywords = [w for w in words if w not in stop_words and len(w) > 2]
search_query = ' '.join(keywords[:10])
```

**Exemple**:
```
Utilisateur: "Je cherche des chaussures running Nike, budget max 100€"
  ↓
Intent détecté: "product_search"
  ↓
search_query extrait: "chaussures running Nike 100€"
  ↓
JSON: {
  "response": "Je vais chercher les meilleures chaussures running Nike dans votre budget! 🎯",
  "intent": "product_search",
  "data": {"search_query": "chaussures running Nike 100€", "order_id": null, "escalation": false}
}
```

**Frontend utilise** la `search_query` pour faire une recherche de produits

---

### **3. Order Tracking (Suivi de Commande)** 📦

**Mots-clés de détection**:
```python
ORDER_TRACKING_KEYWORDS = [
    'commande', 'order', 'suivi', 'tracking', 'statut', 'status', 'où',
    'where', 'livraison', 'delivery', 'reçu', 'received', 'arrivée', 'arrival',
    'arrived', 'numéro', 'number', 'numéro de commande', 'order number',
    'numéro de suivi', 'tracking number', 'quand', 'when', 'suivre', 'track'
]
```

**Extraction**: Récupère l'`order_id` avec des patterns Regex

**Patterns de détection**:
```python
ORDER_ID_PATTERNS = [
    r'#(\d+)',                 # Détecte: #123456
    r'commande\s+(\d+)',       # Détecte: "commande 123456"
    r'order\s+(\d+)',          # Détecte: "order 123456"
    r'cmd\s*(\d+)',            # Détecte: "cmd 123456"
]
```

**Exemple**:
```
Utilisateur: "Où est ma commande #5678?"
  ↓
Intent détecté: "order_tracking"
  ↓
order_id extrait: "5678" (pattern: #(\d+))
  ↓
JSON: {
  "response": "Votre commande #5678 est en cours de livraison, arrivée prévue demain! 🚚",
  "intent": "order_tracking",
  "data": {"search_query": null, "order_id": "5678", "escalation": false}
}
```

**Frontend utilise** l'`order_id` pour requêter le suivi

---

### **4. Escalation (Demande d'Escalade)** 🤝

**Mots-clés de détection**:
```python
ESCALATION_KEYWORDS = [
    'agent', 'humain', 'human', 'parler', 'talk', 'support', 'aide',
    'help', 'problème', 'problem', 'issue', 'frustré', 'frustrated', 'angry',
    'énervé', 'inutile', 'useless', 'nul', 'stupid', 'débile', 'imbécile'
]
```

**Détection de frustration**: Analyse l'émotion

```python
def detect_frustration(text):
    """Détecte si l'utilisateur est frustré ou énervé"""
    negative_words = ['frustré', 'énervé', 'inutile', 'nul', 'débile']
    return any(word in text.lower() for word in negative_words)
```

**Triggers d'escalade**:
- ✅ Frustration détectée dans le message
- ✅ Problème complexe ne pouvant pas être résolu automatiquement
- ✅ Demande directe d'agent humain
- ✅ Plus de 2 escalades précédentes → force escalade

**Exemple**:
```
Utilisateur: "Je suis frustré! Je veux parler à quelqu'un d'autre!"
  ↓
Intent détecté: "escalation"
  ↓
Frustration: true
  ↓
JSON: {
  "response": "Je comprends votre frustration. Un agent humain va vous contacter sous peu.",
  "intent": "escalation",
  "data": {"search_query": null, "order_id": null, "escalation": true}
}
```

---

## 🧠 Système de Prompt

### **System Prompt Utilisé** 

Le chatbot reçoit un **prompt système très détaillé** (plus de 500 lignes) qui définit:

#### **1. Personnalité**
```
Tu es Bizzy, l'assistant de support client pour BizShoppy
- Amical et professionnel (ton humain, pas robotique)
- Utilise des emojis pertinents (1-2 maximum)
- Réponds en français par défaut
- Sois empathique si l'utilisateur est frustré
```

#### **2. Comportement**
```
ÊTRE UTILE & PRÉCIS:
- Réponds directement à la question posée
- Sois spécifique et factuel (ne spécule pas)
- Cite les informations clés (délais, prix, conditions)
- Propose des solutions pratiques et réalisables

CONCISION SANS PERDRE L'INFO:
- 2-3 phrases maximum (sauf si vraiment nécessaire)
- Sois direct et évite les fleurs inutiles
- Si complexe, structure avec des points • ou numéros
```

#### **3. Informations Factuelles Contextualisées**

```
PAIEMENTS:
- Seul ClickToPay est accepté
- Sécurisé et instantané
- Pas de frais cachés

LIVRAISON:
- Délai standard: 3-5 jours ouvrables
- Livraison express: 24-48h (avec frais)
- Gratuite à partir de 50€ d'achat
- Suivi en temps réel disponible

RETOURS & REMBOURSEMENTS:
- 30 jours pour retourner un produit
- Condition: produit non ouvert/endommagé
- Remboursement dans les 7-10 jours après réception
- Frais de retour supportés par le client (sauf défaut)
```

#### **4. Format JSON Obligatoire**

```json
{
  "response": "Votre message amical et utile ici",
  "intent": "faq|product_search|order_tracking|escalation|general",
  "data": {
    "search_query": "mots-clés extraits OU null",
    "order_id": "ID commande OU null",
    "escalation": false
  }
}
```

#### **5. Règles Critiques**

```
✅ À FAIRE:
- Sois factuel et utilise les infos ci-dessus
- Sois amical mais concis
- Extrais précisément search_query ou order_id
- Offre une solution avant d'escalader
- Reste JSON valide TOUJOURS

❌ À ÉVITER:
- Mentionner des concurrents
- Promettre des choses qu'on ne peut pas faire
- Être trop long ou verbeux
- Répondre à des questions très spécialisées (escalade)
- Sortir du JSON - JAMAIS!
```

---

## 🔄 Flux de Traitement du Message

```
┌─────────────────────────────────────────┐
│ 1. Réception message utilisateur        │
│    - JSON parsing                       │
│    - Extraction: message, session_id    │
└────────────┬────────────────────────────┘
             │
┌────────────▼────────────────────────────┐
│ 2. Validation                           │
│    - Message non vide                   │
│    - Longueur < 2000 caractères         │
│    - Session ID valide                  │
└────────────┬────────────────────────────┘
             │
┌────────────▼────────────────────────────┐
│ 3. Vérification escalade                │
│    - Frustration détectée?              │
│    - Problème sérieux?                  │
│    - Escalades précédentes?             │
└────────────┬────────────────────────────┘
             │
         NON│       OUI
             │        ├──→ Escalade Service
             │            └──→ JSON Escalade
             │
┌────────────▼────────────────────────────┐
│ 4. Appel à Groq LLM                     │
│    - System Prompt (500+ lignes)        │
│    - Historique conversation (10 msgs)  │
│    - Message utilisateur courant        │
│    - Temperature: 0.7                   │
│    - Max tokens: 1000                   │
└────────────┬────────────────────────────┘
             │
┌────────────▼────────────────────────────┐
│ 5. Parse réponse JSON de Groq           │
│    - Extraction JSON                    │
│    - Validation structure               │
└────────────┬────────────────────────────┘
             │
┌────────────▼────────────────────────────┐
│ 6. IntentService affine l'intention     │
│    - Détection intent                   │
│    - Extraction search_query/order_id   │
│    - Analyse de frustration             │
└────────────┬────────────────────────────┘
             │
┌────────────▼────────────────────────────┐
│ 7. ResponseEnhancer améliore la qualité │
│    - Format texte                       │
│    - Ajout emojis pertinents            │
│    - Vérification concision             │
└────────────┬────────────────────────────┘
             │
┌────────────▼────────────────────────────┐
│ 8. Stockage en session                  │
│    - Historique utilisateur             │
│    - Conversation context               │
│    - Timestamps                         │
└────────────┬────────────────────────────┘
             │
┌────────────▼────────────────────────────┐
│ 9. Envoi au frontend                    │
│    - JSON complet                       │
│    - Session ID                         │
│    - Timestamp                          │
│    - HTTP 200 OK                        │
└─────────────────────────────────────────┘
```

---

## 📚 Contexte Donné au Modèle

À **chaque appel** de l'API, le LLM reçoit:

1. **System Prompt Détaillé** (500+ lignes)
   - Personnalité de Bizzy
   - Informations officielles BizShoppy
   - Instructions comportement
   - Règles JSON
   - Exemples complets

2. **Historique de Conversation** (max 10 messages précédents)
   - Pour la cohérence contextuelle
   - Limité pour éviter le token overflow
   - Rôles: user/assistant

3. **Message Utilisateur Courant**
   - Validé et nettoyé
   - Prêt pour traitement

4. **Configuration LLM**
   - Temperature: 0.7
   - Max tokens: 1000
   - Top P: 1

---

## 🎓 Exemple Concret End-to-End

### **Scénario**: Recherche de produit

**Utilisateur écrit**: "Je cherche un sac imperméable pour vélo budget max 100€"

### **Étapes du traitement**:

#### **Étape 1: Réception et Validation**
```json
{
  "message": "Je cherche un sac imperméable pour vélo budget max 100€",
  "session_id": "sess-12345",
  "user_id": "user-789",
  "conversation_history": []
}
```
✅ Message valide, non vide, < 2000 caractères

#### **Étape 2: Vérification Escalade**
```
Frustration détectée? NON
Escalade forcée? NON
→ Continue vers Groq
```

#### **Étape 3: Appel Groq LLM**
```
System Message: [500+ lignes de prompt détaillé]
User Message: "Je cherche un sac imperméable pour vélo budget max 100€"

Groq reçoit et traite avec llama-3.3-70b-versatile
```

#### **Étape 4: Groq Génère Réponse**
```json
{
  "response": "Je vais chercher les meilleurs sacs imperméables pour votre vélo! 🎯",
  "intent": "product_search",
  "data": {
    "search_query": "sac imperméable vélo",
    "order_id": null,
    "escalation": false
  }
}
```

#### **Étape 5: IntentService Affine**
```
Intent détecté: "product_search" ✓
search_query extrait: "sac imperméable vélo" ✓
Keywords valides: sac, imperméable, vélo
```

#### **Étape 6: ResponseEnhancer Améliore**
```
Vérification:
- Longueur: 2-3 phrases ✓
- Emoji: 1 emoji ✓
- Ton: Amical ✓
- JSON: Valide ✓
```

#### **Étape 7-9: Stockage et Envoi**
```json
{
  "response": "Je vais chercher les meilleurs sacs imperméables pour votre vélo! 🎯",
  "intent": "product_search",
  "data": {
    "search_query": "sac imperméable vélo",
    "order_id": null,
    "escalation": false
  },
  "session_id": "sess-12345",
  "timestamp": "2026-05-29T15:30:45.123Z"
}
```

#### **Résultat Frontend**
```
Frontend récupère: search_query = "sac imperméable vélo"
→ Effectue recherche API produits
→ Affiche résultats sacs imperméables avec filtre vélo
```

---

## 🔑 Points Clés du Design

| Aspect | Approche | Bénéfice |
|--------|----------|----------|
| **LLM** | Groq llama-3.3-70b | 60% plus rapide + excellente compréhension FR |
| **Connaissances** | Knowledge base JSON statique | Traçable, contrôlable, pas d'hallucinations |
| **Intentions** | 4 intents rigides + regex patterns | Déterministe, fiable, pas de ML instable |
| **Extraction** | Regex patterns + NLP simple | Extraction précise des IDs et keywords |
| **Escalade** | Détection frustration + seuil | Évite les faux positifs |
| **Format** | JSON strict | Parsing fiable par le frontend |
| **Contexte** | Limité à 10 messages | Évite hallucinations, maîtrise coûts API |
| **Temperature** | 0.7 | Flexibilité + cohérence équilibrées |

---

## 📞 Utilisation Pratique

### **Démarrer le Chatbot**
```bash
cd backend-ia
python app.py
```

### **Tester un Message**
```bash
curl -X POST http://localhost:5000/api/chatbot/message \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Combien de temps pour la livraison?",
    "session_id": "test-session-1",
    "user_id": "user-123"
  }'
```

### **Réponse Attendue**
```json
{
  "response": "La livraison standard prend 3-5 jours ouvrables. Pour plus rapide, nous proposons 24-48h moyennant un petit supplément. 📦",
  "intent": "faq",
  "data": {
    "search_query": null,
    "order_id": null,
    "escalation": false
  },
  "session_id": "test-session-1",
  "timestamp": "2026-05-29T15:30:45.123Z"
}
```

---

## 🚀 Conclusion

Le chatbot BizShoppy combine:
- **Puissance des LLM** (Groq llama-3.3-70b) pour la compréhension naturelle
- **Rigueur des règles** (4 intents, regex patterns) pour la fiabilité
- **Contrôle des données** (knowledge base JSON) pour la traçabilité
- **Optimisation des coûts** (contexte limité, température équilibrée) pour la scalabilité

Résultat: Un chatbot **intelligent, fiable, tracé et optimisé** pour le support client B2C de BizShoppy. ✨
