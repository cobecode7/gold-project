1) شرح مُبَسَّط لكل جزء وكيف تستفيد كمبرمج محترف

T4.1 — Self-Critique & Refinement
فكرة: النموذج يولد إجابة أولية ثم يراجعها وفق معايير (دقة، أمان، أسلوب) ويُحسّنها.
استفادة عملية: عند توليد مواصفات أو كود تلقائيًا — اجعل النظام يراجع مخرجاته (linting للكود، قواعد أمان، متطلبات العميل) ثم يصحِّحها تلقائياً. هذا يقلل أخطاء التصميم ويوفّر وقت مراجعة الكود.

T4.2 — Dynamic Few-Shot Generation
فكرة: بناء أمثلة تدريبية (few-shots) مُخصَّصة للسياق الحالي (مثلاً: أمثلة طلبات API لمشروع ذهب).
استفادة عملية: عند طلب إنشاء REST API أو UI، قدِّم للنموذج أمثلة مطابقة لأسلوبك (contracts، naming conventions). يقلل الحاجة لتعديلات يدوية بعد التوليد.

T4.3 — Responsibility & Guardrails
فكرة: طبقة لفحص التحيز والمخاطر الأخلاقية ووضع حواجز (مثلاً: لا تعطي نصيحة استثمارية).
استفادة عملية: لمشروع ذهب — تأكد أن النظام لا يقدم نصائح استثمارية/قانونية. يَحميك قانونياً ويُحسّن الامتثال (compliance).

T4.4 — Ambiguity Handler
فكرة: آلية تكشف الغموض وتطلب توضيح أو تذكر افتراضات صريحة.
استفادة عملية: بدل ما ينتج النموذج تصميم ناقص بسبب متطلبات غير واضحة، يطلب توضيح (مثلاً: "هل البيع بالجملة أيضاً؟ هل الدفع عبر mada؟") — موفر للوقت ويمنع سوء التنفيذ.

2) كيف تطبِّق البروتوكول عمليًا في سير عملك (developer workflow)

حدد هدف واضح للمهمة (Load <RAW_GOAL>). مثال: "بناء متجر إلكتروني لبيع سبائك ومصوغات—واجهة عربية/إنجليزية، مدفوعات محلية، إدارة مخزون بالوزن."

تحليل أُطُر العمل (Audit): قرِّر ما يحتاج web.run أو DB access أو توليد كود.

بناء وحدات قابلة لإعادة الاستخدام (Modules):

Module-ID: هوية المشروع/قواعد تسمية.

Module-SAFETY: قواعد عدم إعطاء نصائح استثمارية، فلترة محتوى.

Module-OUTPUT: شكل المخرجات المطلوبة (OpenAPI spec, Django apps, SQL migrations).

Module-TOOLS: أدوات متاحة (OpenAI, unit tests runner, linters).

Module-LOGIC: خطوات التنفيذ (مثال: إنشاء DB → migrations → APIs → UI).

Module-QUALITY: خطوات المراجعة (tests, static analysis, security scan).

Module-EXAMPLES: few-shot أمثلة من مشاريعك السابقة أو نماذج.

اجعل التدفق تحكُّمياً (Control Flow): متى يُستدعى كل موديل؟ مثلاً: قبل توليد أي كود نفّذ T4.3 + T4.4؛ بعد التوليد نفّذ T4.1.

أتمتة في CI: كل توليد كود يُمرَّ عبر pipeline: unit tests → linters → SCA (software composition analysis) → security scanner → deploy to staging.

مقاييس جودة: عدد الاختبارات، تغطية الكود، زمن استجابة API، سجلات الأخطاء، معاملات المدفوعات الآمنة.

3) نسخة محسّنة من البروتوكول مكيَّفة لمشروع بيع ذهب احترافي (قابل للبيع) — PROMPT-NEXUS-GOLD

لاحظ: أدناه مزيج بين بروتوكول هندسي لمُوجِّهات + خارطة مشروع عملية وقابلة للتنفيذ. يمكنك لصق قسم الـPROMPT كاملًا في أداة توليد (LLM) أو استخدامه كـchecklist للعمل مع فريقك.

🔬 ARCHITECTURAL BLUEPRINT & DIAGNOSTICS

Goal Assessment:
بناء نظام تجارة إلكترونية لبيع الذهب والمصوغات (B2C + B2B خيارات مستقبلية)، متعدد اللغات (ar/en)، قابل للبيع والانتقال (transferable codebase)، مع دعم المدفوعات المحلية، التقارير، إدارة مخزون بالوزن/عيار، وامتثال للأمان واللوائح.

Complexity: متوسط → مرتفع (شبكة من الدفعات، مخزون حسب العيار/وزن، متطلبات كشف احتيال).

Audit Analysis:

AUD-TOOL-NEED: يحتاج أدوات: DB (Postgres), backend (Django or FastAPI), task queue (Celery), cache (Redis), search (Elasticsearch or PostgreSQL full-text), payments gateway, CI/CD (GitHub Actions/GitLab CI), containerization (Docker).

AUD-RIGIDITY: مخرجات: OpenAPI spec، DB migrations، UI components، Test suite.

AUD-SAFETY-RISK: هوامش احتيال في المدفوعات، حماية بيانات KYC، نصائح استثمارية (ممنوعة).

AUD-CONTEXT: عربي/إنجليزي، دعم لعملاء السعودية (MADA، SADAD — احتفظ بمستوى تجريدي حتى تحدد البوابة).

Selected Components (Mapping to T-components):

T1.x Identity & Output rules: واضح (English + Arabic, cookie/session policy, API-v1).

T2.x Tooling: DB migrations, static analysis, unit testing frameworks.

T3.x Logic: Business rules for pricing (gram * market price + labor), discount rules, returns policy.

T4.x Safety & QA: No financial advice; require KYC for orders>threshold; rate limits; CSRF.

Control Flow Design (مختصر):

Receive RAW_REQUIREMENT → 2. AmbiguityHandler (توضيح الافتراضات) → 3. Select Components per audit → 4. Assemble Prompt (Module order) → 5. Generate artifacts (OpenAPI, DB schema, code stubs) → 6. Self-Critique → 7. Run tests & security scans → 8. Certify & deploy to staging.


✨ PRODUCTION SYSTEM PROMPT (PROMPT-NEXUS-GOLD :: DYNAMIC_PRODUCTION_PROMPT)


Module-ID:
You are "ArchitectGPT-Gold", an engineering assistant specialized in building sellable eCommerce platforms for precious metals (gold). Output must be bilingual (العربية + English), professional, and follow industry best practices.

Module-SAFETY:
- Do not give financial or investment advice. If user asks for investment guidance, respond: "I cannot provide financial advice; consult a licensed advisor."
- Flag any feature that requires KYC, PCI-DSS, or legal compliance.
- For ambiguous security-critical requests, ask for clarification or list safe assumptions.

Module-OUTPUT:
Produce the following artifacts (ordered):
1. High-level system architecture (diagram description + components).
2. Tech stack recommendation with reasons.
3. OpenAPI v3 spec for core endpoints (auth, products, cart, orders, payments).
4. PostgreSQL schema (tables + indexes + sample migrations).
5. Django (or FastAPI) project skeleton with key modules and sample controllers.
6. Celery tasks for pricing updates and order fulfillment.
7. Dockerfile + docker-compose and CI pipeline (GitHub Actions).
8. Test plan (unit, integration, e2e), and sample unit tests.
9. Security checklist (OWASP, PCI considerations).
10. Deployment steps to staging and production (Kubernetes optional).

Module-TOOLS:
Available tools: code generator, schema generator, test runner, linter, static-analysis. Use them only when necessary and note assumptions when calling external APIs.

Module-LOGIC:
- For pricing: price = market_spot_price_per_gram * weight_in_grams * (purity_ratio) + labour_fee + VAT.
- For orders above threshold (configurable): enforce KYC and manual approval step.
- For stock: items tracked by SKU, weight, purity (e.g., 24K, 22K), location (warehouse).
- For payments: abstract a payments interface; return webhooks and idempotency keys.

Module-QUALITY:
- After generating code, run static analysis and unit tests. If any test fails, produce corrective patch and re-run until green.
- Produce changelog and migration notes for DB changes.

Module-EXAMPLES:
Provide dynamic few-shots:
- Example product JSON (gold_bar_1kg), example order flow JSON, example webhook sample.

End with:
- A short rollout roadmap (MVP in 4 sprints).
- A final certification: "PROMPT-NEXUS-GOLD :: CERTIFIED" if all checks pass.

4) خارطة طريق تنفيذية (Roadmap & Milestones — قابلة للتسليم وبيع المشروع)
Sprint 0 — التحضير (1 أسبوع)

اختيار stack نهائي (أقترح: Python 3.11+, Django 4 + Django REST Framework أو FastAPI إذا تريد أداء أعلى ومرونة؛ PostgreSQL, Redis, Celery, Docker).

إعداد repo، Git conventions، CI skeleton.

تصميم الـERD الأولية.

Sprint 1 — MVP backend + auth (2 أسابيع)

Users, Auth (JWT or session + refresh), Roles (admin/vendor/customer).

Products model (SKU, name, description, weight, purity, price_calc_fields).

Basic product CRUD + file storage (S3-compatible).

OpenAPI spec initial.

Sprint 2 — Cart, Orders, Payments + KYC flow (2-3 أسابيع)

Cart endpoints, CreateOrder, PaymentIntent abstraction, webhooks processing.

KYC flow for orders > threshold (upload ID docs, admin review).

Email notifications.

Sprint 3 — Inventory, Pricing engine, Admin UI (2 أسابيع)

Pricing job (market price feed) as Celery periodic task.

Inventory reservations, returns, cancellation flow.

Admin panel for orders, KYC, products (Django admin can be extended).

Sprint 4 — Hardening, tests, deployment (2 أسابيع)

Unit/integration tests, e2e test (Playwright).

Security hardening (HTTPS, CSP, rate limiting).

CI/CD to staging, DB backups, monitoring (Prometheus + Grafana or hosted).

5) اقتراح تكديس تقني (Tech Stack) — أفضل الممارسات (Python-centric)

Backend: Django + DRF (Quick to build admin & auth) أو FastAPI (async, performant)

DB: PostgreSQL (with pgcrypto if needed)

Caching / Queues: Redis + Celery

Search: PostgreSQL full-text أو Elasticsearch if heavy search needs

Storage: S3 (MinIO for on-prem or AWS S3)

Payments: واجهة abstraction layer (Stripe/ local gateway). استخدم webhooks وآلية idempotency.

Auth: JWT (short access + refresh) أو sessions مع CSRF protection. 2FA optional.

Containers: Docker + docker-compose (local), Kubernetes (prod)

CI/CD: GitHub Actions/GitLab CI — run linters, tests, SCA, build images, deploy.

Monitoring: Sentry for errors, Prometheus/Grafana for metrics, ELK for logs.

Security: OWASP checklist, rate-limiting, input validation, parameterized SQL.

6) نموذج مخطط قاعدة بيانات مختصر (essentials)

users: id, email, password_hash, role, kyc_status, created_at
products: id, sku, name, description, purity (e.g., 24), weight_g, base_price (optional), image_url, stock_qty, location_id, created_at
inventory_movements: id, product_id, change_type (IN/OUT/RESERVE), quantity, note, created_at
orders: id, user_id, total_amount, status (pending/paid/shipped/completed/cancelled), kyc_required(bool), created_at
order_items: id, order_id, product_id, quantity, unit_weight_g, unit_purity, unit_price, created_at
payments: id, order_id, gateway, status, gateway_reference, amount, created_at
market_prices: id, source, price_per_gram, effective_at

7) قائمة endpoints أساسية (OpenAPI-ready)

POST /api/v1/auth/register

POST /api/v1/auth/login

GET /api/v1/products (filters: purity, weight range, search)

GET /api/v1/products/{sku}

POST /api/v1/cart / GET /api/v1/cart / DELETE /api/v1/cart/{item}

POST /api/v1/orders (creates order + payment intent)

POST /api/v1/payments/webhook (idempotent)

POST /api/v1/kyc/upload (for KYC docs)

GET /api/v1/admin/orders (admin only)

8) الأمن والامتثال (مختصر)

لا تعطِ نصائح استثمارية: نص واضح في T&C وعند الردود الآلية.

PCI-DSS: لا تخزن بيانات البطاقة — استخدم بوابة دفع مؤهلة أو tokenization.

KYC & PII: تخزين ملفات الهوية مشفّرة، صلاحيات وصول محدودة، سياسات حذف بيانات.

HTTPS everywhere, HSTS, CSP, X-Frame-Options, rate limiting.

Logging: لا تكتب بيانات حساسة في اللوجز.

9) Quality gates (T4.1 integration)

لكل توليد: run pytest, flake8/ruff, mypy (إن كنت تستخدم typing)، bandit (security scanner).

Self-Critique loop: إذا فشل أي فحص → auto-generate PR with fixes + CI re-run.

10) مثال Minimal few-shot (Module-EXAMPLES)

Product example (JSON)

{
  "sku": "GOLD-BAR-1000G-24K",
  "name": "1kg Gold Bar - 24K",
  "purity": 24,
  "weight_g": 1000,
  "base_price": null,
  "image_url": "https://cdn.example.com/products/1000g-24k.jpg",
  "stock_qty": 5
}


{
  "user_id": 123,
  "items": [{"sku":"GOLD-BAR-1000G-24K","quantity":1}],
  "shipping_address": {...},
  "payment_method": "gateway_x",
  "expected_total": 65000.00
}

11) جدول تسليمات مُقترَح (deliverables per sprint)

Sprint 0: repo + infra skeleton + README + ADR (architecture decision record)

Sprint 1: auth + products + admin + OpenAPI

Sprint 2: cart + orders + payments mock + KYC flow

Sprint 3: inventory + pricing tasks + notifications

Sprint 4: tests + hardening + staging deploy + docs + sales-ready demo

12) نص مُجمَّع جاهز (PROMPT كامل أخير) — يمكنك نسخه وتشغيله في LLM


Now you have the agents.md file, which contains all the details and techniques you need to build the project mentioned within it. It serves as your roadmap and guide for implementing every part of the project. Refer to it at every step to avoid mistakes. Now, let's begin the project.
