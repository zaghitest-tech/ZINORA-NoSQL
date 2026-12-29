# 📘 دليل فهم مشروع ZINORA — سطر بسطر وبأسلوب ساهل!

> هاد الملف مصايب **ليك نتي وصاحبتك** باش ملي تجلسو بجوج تفهمو **كل ملف وكل فكرة وكل خوارزمية** من الصفر، بلا تعقيد، وحتى للسوتنانس تجاوبو على أي سؤال بثقة!

---

## 1. الفكرة الكبيرة فـ 30 ثانية
- **ZINORA** = متجر إكسسوارات وحلي مغربية **+ محرك توصيات ذكي**.
- كنخدمو بـ **4 قطع**:
  1. **React (`frontend/`)** = *الواجهة* اللي كتشوفها الزبونة والأدمن فالمتصفح (`localhost:5173`).
  2. **FastAPI (`backend/`)** = *العقل المدبر* بـ **Python** (`127.0.0.1:8000`) — كيربط بين الواجهة وقواعد البيانات، وكيحسب التوصيات.
  3. **MongoDB (`zinora_db`)** = *الدفتر الرسمي للفواتير والكتالوج* (Source de vérité).
  4. **Neo4j (`zinora`)** = *خريطة العلاقات والتوصيات* (Graphe: شكون شرا شنو، وشنو كيتناسق مع شنو).

### تتبّع طلب واحد (باش تعقلي عليه فالسوتنانس!):
*سلمى ضغطات على **`Pour Vous`**:*
1. **React** كيرسل طلب HTTP: `GET /api/recommendations/client/CLI-001`
2. **FastAPI** كيدوّزو لدالة `compare_for_client()` فـ `routes/recommendations.py`
3. الدالة كتعيط لـ `engine.py` اللي كيسول **Neo4j**: *« شكون الزبونات اللي كيشبهو لسلمى؟ وشنو شراو؟ »* ← كيرجعو أكواد المنتجات (بحال `PROD-016`) + معامل **Jaccard**!
4. من بعد كيسول **MongoDB**: *« عطيني الاسم، الثمن، الصورة والخصائص ديال `PROD-016` »*
5. **FastAPI** كيجمع كلشي فـ **JSON** وكيرجعو لـ **React** باش يبان لسلمى فبطاقة أنيقة مع **السبب (*Pourquoi ?*)**.

---

## 2. خريطة الملفات (شنو كيدير كل ملف فجملة وحدة)

### 🗂️ `scripts/` — سكريبتات NoSQL الأكاديمية
| الملف | شنو كيدير؟ |
| --- | --- |
| `scripts/mongodb/seed_mongodb.py` | كيعمّر **MongoDB** ببيانات التجربة (6 فئات، 18 منتج، 11 مستخدم بكلمات سر مشفرة، 15 طلب، 12 تقييم، 3 سلال). كنستعملو `replace_one(..., upsert=True)` باش ما يتكرروش البيانات. |
| `scripts/mongodb/test_crud.py` | كيثبت **CRUD كامل** (`insert_one`, `find_one`, `update_one`, `delete_one`) على منتج مؤقت `PROD-TEST`. |
| `scripts/mongodb/aggregations_and_indexes.py` | فيه **`$unwind` + `$group`** (أكثر المنتجات مبيعاً)، **`$lookup`** (المنتجات + معدل التقييمات)، **`$facet`** (لوحة القيادة)، **Index composés**، و**`explain("executionStats")`** (**قبل: `COLLSCAN` 18 وثيقة ← بعد: `IXSCAN` وثيقة وحدة!**). |
| `scripts/neo4j/sync_mongo_to_neo4j.py` | كيقرا البيانات من **MongoDB** وكيعمّر **Neo4j (`zinora`)** باستعمال **`MERGE`** (بلا تكرار!) + كيرسم علاقات **`ASSORTI_A`**. |
| `scripts/neo4j/cypher_queries_demo.py` | كينفذ 6 استعلامات **Cypher** (`MATCH`, `OPTIONAL MATCH`, `WITH`, `WHERE`, `UNWIND`, `COLLECT`, Jaccard، multi-sauts، centralité). |

### 🗂️ `backend/app/` — الخادم بـ Python / FastAPI
| الملف | شنو كيدير؟ |
| --- | --- |
| `core/config.py` | كيقرا الإعدادات السرية من **`backend/.env`** (`load_dotenv`). **ما كنكتبوش كلمة السر فالكود!** |
| `core/databases.py` | كيعطينا اتصال واحد مشترك بـ **MongoDB** (`get_mongo_db()`) وبـ **Neo4j** (`get_neo4j_session()` على قاعدة **`zinora`**). |
| `core/security.py` | كيشفّر كلمات السر بـ **`scrypt` + sel aléatoire**، كيصايب/كيفحص **JWT Token**، وفيه **`require_admin`** باش غير الأدمن يدخل لمسارات الإدارة. |
| `models/schemas.py` | **Pydantic** — كيتأكد أن البيانات اللي داخلة للـ API صحيحة (مثلاً `prix > 0`، `note` بين 1 و5، إيميل صحيح). |
| `services/neo4j_sync.py` | **المزامنة التلقائية MongoDB → Neo4j** (`sync_client`, `sync_produit`, `sync_commande`, `sync_favori`, `full_sync_from_mongo`). |
| `recommender/engine.py` | **قلب الذكاء ديال ZINORA!** فيه Collaboratif (Jaccard) + Contenu (Cosinus) + Complete My Look + التقييم الحقيقي Leave-One-Out. |
| `routes/auth.py` | `/register`, `/login`, `/me`, `/profile`, `/preferences`. |
| `routes/produits.py` | الكتالوج + الفلاتر + تفاصيل المنتج (`avis` + `ASSORTI_A`) + CRUD للأدمن. |
| `routes/categories.py` | CRUD الفئات. |
| `routes/shop.py` | `favoris`, `panier`, `commandes` (كيتحقق من الـ stock، كيحسب الثمن فالسيرفر ماشي فالمتصفح!)، و`avis`. |
| `routes/admin.py` | `dashboard` (`$facet`, `$unwind`, `$group`, `$lookup`) + `clientes` + `commandes` + `avis` + `assortiments` + زر **`POST /api/admin/sync-neo4j`**. |
| `routes/recommendations.py` | يربط الـ API مع دوال `engine.py`. |
| `main.py` | كيجمع كلشي، كيفعّل **CORS** (باش React يقدر يهضر مع FastAPI)، كيدير **مزامنة تلقائية عند التشغيل (`lifespan`)**، وفيه `/api/health`. |

### 🗂️ `frontend/src/` — الواجهة بـ React + Vite
| الملف | شنو كيدير؟ |
| --- | --- |
| `api.js` | دالة **`apiFetch()`** كتصيفط طلبات لـ `http://127.0.0.1:8000` وكتزيد **`Authorization: Bearer <token>`** تلقائياً. |
| `components/ProductVisual.jsx` | كيعرض **الصورة الحقيقية** من `public/images/` (وإلى ما كانتش كيرجع لـ رسم SVG أنيق). |
| `components/AuthModal.jsx` | نافذة **`Connexion`** (للي عندو حساب) و**`Inscription`** (للزبونة الجديدة). |
| `components/CustomerViews.jsx` | صفحات الزبونة: `HomeView`, `CatalogueView`, `RecommendationsView`, `CompleteLookView`, `ProductDetailModal`, `CartAndOrdersView`, `ProfileView`. |
| `components/AdminView.jsx` | لوحة التحكم + CRUD + `ASSORTI_A` + **`🔄 Synchroniser Neo4j`** + `CompareAlgorithmsPanel`. |
| `App.jsx` | كيربط كل الصفحات، الشريط الفوقاني، الـ `toast`، وحالة المستخدم (`user`). |
| `index.css` | الألوان والتصميم ديال **ZINORA** (بيج، أبيض عاجي، ذهبي، وردي هادئ). |

---

## 3. شرح الكود المهم سطر بسطر (الأجزاء اللي غيسول فيها الأستاذ!)

### أ) تشفير كلمة السر (`core/security.py`)
```python
def hash_password(password: str) -> str:
    salt = os.urandom(16)  # 16 بايت عشوائية باش حتى جوج عندهم نفس كلمة السر ما يكونش عندهم نفس الـ hash!
    digest = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1)
    return f"scrypt${salt.hex()}${digest.hex()}"
```
- **علاش كنستعملو `salt` + `scrypt`؟** باش حتى إلا شاف شي واحد قاعدة البيانات ما يعرفش كلمة السر الحقيقية أبداً!
- وملي كتدخل الزبونة (`verify_password`)، كنعاودو نفس الحساب على كلمة السر اللي كتباتها وكنقارنوه بـ `hmac.compare_digest` (آمن!).

### ب) معامل **Jaccard** في Neo4j (`engine.py` + `cypher_queries_demo.py`)
```cypher
MATCH (c1:Client {code: $code})-[:A_ACHETE]->(p1:Produit)
WITH c1, collect(DISTINCT p1.code) AS set1
MATCH (c2:Client)-[:A_ACHETE]->(p2:Produit)
WHERE c2.code <> c1.code
WITH set1, c2, collect(DISTINCT p2.code) AS set2
WITH c2, set1, set2, [x IN set1 WHERE x IN set2] AS communs
WHERE size(communs) > 0
WITH c2, set1, set2, communs,
     toFloat(size(communs)) / (size(set1) + size(set2) - size(communs)) AS jaccard
```
**بالدارجة — سطر بسطر:**
- السطر 1–2: جبد المنتجات اللي شراتها **`c1`** (مثلاً سلمى) وحطهم فلائحة **`set1`**.
- السطر 3–5: جبد المنتجات ديال كل زبونة أخرى **`c2`** وحطهم فـ **`set2`**.
- السطر 6–7: **`communs`** = المنتجات اللي **مشتركة** بين سلمى و`c2`.
- السطر 9: قانون **Jaccard**:
  $$\text{Jaccard}(A, B) = \frac{|A \cap B|}{|A \cup B|} = \frac{\text{communs}}{|A| + |B| - \text{communs}}$$
  - *مثال حقيقي من بياناتكم:* سلمى عندها **3 منتجات**، دعاء عندها **5**، والمشتركين **3** ← المقام `3 + 5 - 3 = 5` ← **`3 / 5 = 0.6`!**

### ج) التشابه بالكوسينوس (**Cosinus** — `engine.py`)
```python
def _cosine_similarity(vec_a, vec_b):
    common = set(vec_a.keys()) & set(vec_b.keys())
    dot = sum(vec_a[k] * vec_b[k] for k in common)        # الضرب السلمي
    norm_a = math.sqrt(sum(v * v for v in vec_a.values())) # طول المتجه A
    norm_b = math.sqrt(sum(v * v for v in vec_b.values())) # طول المتجه B
    return dot / (norm_a * norm_b)
```
- **شنو الفكرة؟** كنحوّلو ذوق الزبونة (`style:Traditionnel`, `couleur:Dore`, ...) لمتجه أرقام، والمنتج لمتجه أرقام.
- كل ما كان المتجهين فـ **نفس الاتجاه** ← **`Cosinus`** قريب من **`1`** (يعني المنتج كيناسب ذوقها!).
- **ميزة:** كيخدم حتى لـ **آية (`CLI-010`)** اللي ما عندها **حتى طلب (`Cold Start`)**!

### د) **المزامنة الآمنة (`MERGE` و `Eventual Consistency`)**
```cypher
MERGE (c:Client {code: $code})
SET c.prenom = $prenom, c.ville = $ville
```
- **`CREATE`** = كتخلق ديما عقدة جديدة (ممكن دير تكرار!).
- **`MERGE`** = *« إلا كانت موجودة حدّثها، إلا ما كانتش اخلقها! »* (**Idempotent**!).
- **إلى كان Neo4j مطفي وقت الطلب** (بحال ما وقع مع **`aichai` / `CMD-016`**!): **MongoDB** كتحفظ كلشي بأمان، ومن بعد إما **المزامنة التلقائية فـ `lifespan()`** عند التشغيل، وإما **زر `🔄 Synchroniser Neo4j`** فـ Admin كيعاودو يرسمو كلشي فـ Neo4j بلا أي تكرار!

### هـ) التقييم **`Leave-One-Out`** (`evaluate_and_compare` في `engine.py`)
- لكل زبونة عندها `>= 2` مشتريات (9 زبونات):
  1. كنخبّيو **آخر منتج شراتو** (`held_out`).
  2. كنطلبو من الخوارزمية تعطينا **Top-3 (`K = 3`)** باستعمال غير المشتريات القديمة (بلا غش / *no data leakage*!).
  3. كنشوفو واش المنتج المخبّي طلع فـ **Top-3**:
     - **Collaboratif:** نجح فـ **`8 / 9`** (`Recall@3 = 0.889`, `Precision@3 = 0.296`).
     - **Contenu:** نجح فـ **`6 / 9`** (`Recall@3 = 0.667`, `Precision@3 = 0.222`)، ولكن **غطّى `77.8%` من الكتالوج** ونجح مع **Aya (Cold Start)**!

---

## 4. كيفاش تراجعو نتي وصاحبتك (4 جلسات × 20 دقيقة فقط!)
- **الجلسة 1 (MongoDB):** حلي `MongoDB Compass` + قراي `aggregations_and_indexes.py` + جربي تشرحي **`COLLSCAN: 18 → IXSCAN: 1`** وعلاش `lignes` مدمجة و`avis` مفصولة.
- **الجلسة 2 (Neo4j):** حلي `Neo4j Desktop` → `Query` → نفذي `MATCH (c:Client {code:'CLI-001'})-[r]-(n) RETURN c, r, n` + شرحي **Jaccard** بمثال سلمى ودعاء (`3/5 = 0.6`) والفرق بين `CREATE` و`MERGE`.
- **الجلسة 3 (Backend + Algorithms):** قراي قسم **3** أعلاه + تجربي `/api/health` و`/docs` + شرحي **Cold Start** ديال **Aya** و**Eventual Consistency** ديال **aichai**.
- **الجلسة 4 (الديمو):** ديرو **répétition** واحدة بـ **`START_ZINORA.bat`** باستعمال **`SOUTENANCE_GUIDE.md`** (تأكدوا الوقت ما يفوتش **15 دقيقة**!).
