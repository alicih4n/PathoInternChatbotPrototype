"""
Update knowledge base: fix errors + add 75 new Q&A pairs to reach 150 total.
Run from: notebooks/chatbot/data/
"""
import json
from pathlib import Path

DATA_DIR = Path(__file__).parent

# ── Load existing ──
with open(DATA_DIR / "knowledge_base_en.json", "r", encoding="utf-8") as f:
    kb_en = json.load(f)
with open(DATA_DIR / "knowledge_base_fr.json", "r", encoding="utf-8") as f:
    kb_fr = json.load(f)

# ══════════════════════════════════════════════════════════════════════════════
# FIXES to existing Q&A pairs
# ══════════════════════════════════════════════════════════════════════════════

EN_FIXES = {
    "en_user_01": {
        "answer": "To get an account on PathoIntern, you need to contact the system administrator. Currently, user registration is handled through the admin panel — an admin user creates your account with your username, password, and assigned role (pathologist, technologist, or admin). Self-registration is not available to maintain controlled access to the clinical triage system. Contact the project team to request access."
    },
    "en_user_02": {
        "answer": "PathoIntern has three user roles: (1) Technologist — can upload patch images into the triage pipeline and view processing status, but cannot submit verdicts or access audit logs. This role is designed for lab staff who prepare and digitize slides. (2) Pathologist — can upload patches, view results, review the worklist, submit verdicts, and view the audit trail. This is the primary clinical user role. (3) Admin — has all pathologist permissions plus user management (creating and managing user accounts) and access to additional about pages (Personas, User Stories, Roadmap)."
    },
    "en_user_03": {
        "answer": "Only authenticated users with the pathologist or admin role can submit verdicts. Technologists cannot submit verdicts — they receive a 403 Forbidden response if they attempt to do so. This enforces the principle of pathologist authority — clinical assessment must come from a licensed professional. Each patch can have only one verdict, and only the original reviewer can update their verdict. For Disagree and Modify verdicts, the pathologist must provide written notes."
    },
    "en_arch_04": {
        "answer": "PathoIntern uses JWT (JSON Web Token) authentication with HS256 signing. Passwords are hashed using bcrypt directly (not passlib, which is unmaintained). There are three roles: technologist, pathologist, and admin. Technologists can upload patches but cannot submit verdicts or access audit logs. Only pathologist and admin roles can submit verdicts. Admin users have additional access to user management and certain about pages. Login is rate-limited to 5 requests per minute per IP using slowapi."
    },
}

FR_FIXES = {
    "fr_user_01": {
        "answer": "Pour obtenir un compte sur PathoIntern, vous devez contacter l'administrateur du système. L'inscription des utilisateurs est gérée via le panneau d'administration — un administrateur crée votre compte avec votre nom d'utilisateur, mot de passe et rôle attribué (pathologiste, technologiste ou administrateur). L'auto-inscription n'est pas disponible pour maintenir un accès contrôlé. Contactez l'équipe du projet pour demander l'accès."
    },
    "fr_user_02": {
        "answer": "PathoIntern a trois rôles : (1) Technologiste — peut télécharger des images de patches dans le pipeline de triage et voir l'état du traitement, mais ne peut pas soumettre de verdicts ni accéder aux journaux d'audit. Ce rôle est conçu pour le personnel de laboratoire qui prépare et numérise les lames. (2) Pathologiste — peut télécharger des patches, voir les résultats, examiner la liste de travail, soumettre des verdicts et consulter la piste d'audit. (3) Administrateur — a toutes les permissions du pathologiste plus la gestion des utilisateurs et l'accès à des pages supplémentaires (Personas, Récits utilisateurs, Feuille de route)."
    },
    "fr_user_03": {
        "answer": "Seuls les utilisateurs authentifiés avec le rôle de pathologiste ou d'administrateur peuvent soumettre des verdicts. Les technologistes ne peuvent pas soumettre de verdicts — ils reçoivent une réponse 403 Interdit s'ils tentent de le faire. Cela applique le principe d'autorité du pathologiste — l'évaluation clinique doit provenir d'un professionnel agréé. Chaque patch ne peut avoir qu'un seul verdict, et seul l'examinateur original peut le mettre à jour."
    },
    "fr_arch_04": {
        "answer": "PathoIntern utilise l'authentification JWT (JSON Web Token) avec signature HS256. Les mots de passe sont hachés avec bcrypt directement (pas passlib, qui n'est plus maintenu). Il y a trois rôles : technologiste, pathologiste et administrateur. Les technologistes peuvent télécharger des patches mais ne peuvent pas soumettre de verdicts ni accéder aux journaux d'audit. Seuls les pathologistes et administrateurs peuvent soumettre des verdicts. La connexion est limitée à 5 requêtes par minute par IP avec slowapi."
    },
}

# Apply fixes
for pairs, fixes in [(kb_en["qa_pairs"], EN_FIXES), (kb_fr["qa_pairs"], FR_FIXES)]:
    for pair in pairs:
        if pair["id"] in fixes:
            pair.update(fixes[pair["id"]])

# ══════════════════════════════════════════════════════════════════════════════
# NEW Q&A pairs (75 EN + 75 FR)
# ══════════════════════════════════════════════════════════════════════════════

NEW_EN = [
    # ── project_overview (8 new) ──
    {
        "id": "en_overview_11", "category": "project_overview",
        "question": "Who is PathoIntern designed for?",
        "answer": "PathoIntern is designed for three primary user groups: (1) Pathologists and hematopathologists who review blood smear slides and need help prioritizing their worklist. (2) Lab technologists who prepare and digitize blood smear slides and upload patch images into the triage pipeline. (3) Laboratory directors who oversee compliance, audit trails, and technology adoption in clinical labs. Six detailed user personas were defined during the design phase to ensure the system meets real clinical workflow needs."
    },
    {
        "id": "en_overview_12", "category": "project_overview",
        "question": "What are the six user personas?",
        "answer": "PathoIntern was designed around six user personas: (1) Dr. Emily Chen — Consultant Hematopathologist, the primary clinical user with final authority over all cases. (2) Michael Thompson — Senior Lab Technologist, responsible for slide preparation and digitization. (3) Dr. Sarah Patel — Internal Medicine Physician, who receives pathology reports and makes treatment decisions. (4) Olivia Martin — Patient, who awaits timely diagnosis and results. (5) Dr. Daniel O'Connor — Laboratory Director, focused on compliance, audit, and technology adoption. (6) Sophie Tremblay — Clinical Informatics Engineer, responsible for deployment, security, and system integration."
    },
    {
        "id": "en_overview_13", "category": "project_overview",
        "question": "How does PathoIntern protect patient safety?",
        "answer": "PathoIntern protects patient safety through multiple architectural safeguards: (1) Non-dismissible safety disclaimers on every results and review page. (2) Non-diagnostic constraint — the system never provides clinical diagnoses or disease probabilities. (3) Pathologist authority — only licensed professionals can submit clinical verdicts. (4) Immutable audit trail — every action is permanently logged with full attribution. (5) No unsupervised decisions — every AI-scored patch requires pathologist review. (6) Confidence thresholds — the system acknowledges uncertainty rather than guessing."
    },
    {
        "id": "en_overview_14", "category": "project_overview",
        "question": "What is the difference between triage and diagnosis?",
        "answer": "Triage is the process of sorting and prioritizing cases by urgency — determining which cases should be reviewed first. Diagnosis is the clinical determination of what condition or disease a patient has. PathoIntern performs triage only: it ranks blood smear patches by how much they deviate from normal patterns, placing the most anomalous cases at the top of the worklist. It never identifies, names, or suggests specific diseases. The pathologist performs the diagnosis after reviewing the prioritized cases."
    },
    {
        "id": "en_overview_15", "category": "project_overview",
        "question": "Can PathoIntern be used for teaching or education?",
        "answer": "While PathoIntern is primarily designed for clinical triage, its similar-patches panel (Resemblance to Known Cases) could be valuable for educational purposes. Trainees can see how the system groups morphologically similar cases and learn to recognize patterns across the reference corpus. However, PathoIntern should never be used as a diagnostic teaching tool — it does not identify or label specific conditions. Any educational use should emphasize the non-diagnostic nature of the system."
    },
    {
        "id": "en_overview_16", "category": "project_overview",
        "question": "How does PathoIntern handle the risk of false negatives?",
        "answer": "A false negative in PathoIntern's context would be a critical case scored as Routine, causing it to appear low on the worklist. PathoIntern mitigates this risk through: (1) Conservative baseline — the anomaly baseline is built exclusively from confirmed normal morphology (RBCs and Leukocytes), so anything with unusual features should score higher. (2) The system is designed as an aid, not a replacement — pathologists still review all cases, the worklist only changes the order. (3) Pathologist verdicts create a feedback loop — if a pathologist disagrees with a tier assignment, that information can inform future model improvements."
    },
    {
        "id": "en_overview_17", "category": "project_overview",
        "question": "What is incremental learning in PathoIntern?",
        "answer": "Incremental learning refers to the system's ability to improve over time through pathologist feedback. When a pathologist submits a verdict (agree, disagree, or modify) with a verdict score, this creates labelled training data that can be used to refine the scoring model in future update cycles. PathoIntern's four mission pillars include incremental learning as a core principle. Currently, verdicts are stored but not yet fed back into the model automatically — this is planned for future iterations."
    },
    {
        "id": "en_overview_18", "category": "project_overview",
        "question": "What regulatory considerations apply to PathoIntern?",
        "answer": "As a non-diagnostic triage tool, PathoIntern is designed to operate below the threshold of a clinical diagnostic device. It does not render diagnoses, suggest treatments, or replace pathologist judgment. However, any future deployment in a clinical setting would need to consider: (1) Institutional review and approval processes. (2) Data privacy regulations (PIPEDA in Canada, HIPAA in the US) for patient specimen images. (3) Laboratory accreditation requirements. (4) Documentation of the system's limitations and intended use. The immutable audit trail and non-diagnostic constraint are architectural safeguards that support regulatory compliance."
    },
    # ── research (5 new) ──
    {
        "id": "en_research_09", "category": "research",
        "question": "What does 95% AUROC mean and why is it significant?",
        "answer": "AUROC (Area Under the Receiver Operating Characteristic curve) is a standard metric for evaluating how well a system distinguishes between two classes — in this case, normal versus anomalous pathology. A score of 95% means the system correctly ranks an anomalous case higher than a normal case 95% of the time. The Dippel et al. (2024) NEJM AI study achieved this level using the same technical approach as PathoIntern (CTransPath embeddings + anomaly detection), providing strong evidence that the methodology is clinically viable for triage prioritization."
    },
    {
        "id": "en_research_10", "category": "research",
        "question": "What is transfer learning in computational pathology?",
        "answer": "Transfer learning is the practice of using a model pretrained on one task (or dataset) and applying its learned representations to a different but related task. CTransPath was pretrained on millions of histopathology images, learning general morphological features. PathoIntern transfers this knowledge to blood smear analysis — instead of training a model from scratch on blood smear images, it uses CTransPath's pretrained feature extractor to generate embeddings that capture meaningful morphological patterns. This is why PathoIntern works well even without a large labelled blood smear training set."
    },
    {
        "id": "en_research_11", "category": "research",
        "question": "Why doesn't PathoIntern use YOLO or CNN classification?",
        "answer": "YOLO and CNN-based classification approaches were deliberately rejected because they align with replacing pathologist judgment rather than assisting it. Classification models output labels like 'malaria positive' or 'leukemia detected' — which are inherently diagnostic claims. PathoIntern uses embedding-based anomaly detection instead, which only measures how much a patch deviates from normal patterns without ever naming or identifying specific conditions. The earlier papers in the project's research table used YOLO/CNN approaches and were replaced with the four current papers that directly support the triage-first, human-in-the-loop paradigm."
    },
    {
        "id": "en_research_12", "category": "research",
        "question": "How many images was CTransPath pretrained on?",
        "answer": "CTransPath was pretrained on approximately 15 million histopathology image patches from over 30,000 whole-slide images spanning multiple tissue types and institutions. This massive pretraining corpus allows CTransPath to learn general morphological features that transfer well to specific applications like blood smear analysis. The Dippel et al. NEJM AI study further validated these embeddings on 17 million histological images from 5,423 biopsy cases."
    },
    {
        "id": "en_research_13", "category": "research",
        "question": "What is self-supervised learning in computational pathology?",
        "answer": "Self-supervised learning is a training paradigm where the model learns representations from unlabelled data by solving pretext tasks (such as predicting masked regions or contrasting augmented views of the same image). Both CTransPath and UNI use self-supervised learning, which is critical in pathology where labelled data is scarce and expensive to produce. This allows models to learn meaningful morphological features from millions of unlabelled slides, then transfer those features to downstream tasks like anomaly detection without needing disease-specific labels."
    },
    # ── architecture (12 new) ──
    {
        "id": "en_arch_10", "category": "architecture",
        "question": "What is rate limiting in PathoIntern?",
        "answer": "PathoIntern implements rate limiting at the application level using slowapi. The login endpoint (POST /api/auth/login) is limited to 5 requests per minute per IP address. Exceeding this limit returns HTTP 429 (Too Many Requests). This prevents brute-force password attacks. The rate limiter instance lives in a dedicated module (app/rate_limit.py) to avoid circular imports. Nginx also provides a secondary rate limiting layer at 10 requests per second with burst capacity of 20."
    },
    {
        "id": "en_arch_11", "category": "architecture",
        "question": "How are passwords stored securely in PathoIntern?",
        "answer": "Passwords are hashed using the bcrypt algorithm before storage — they are never stored in plain text. PathoIntern uses the bcrypt library directly rather than passlib, because passlib is unmaintained and incompatible with bcrypt versions 4.1 and above. The bcrypt algorithm includes automatic salting and a configurable work factor (cost factor of 12 rounds by default), making it resistant to rainbow table attacks and computationally expensive to brute-force."
    },
    {
        "id": "en_arch_12", "category": "architecture",
        "question": "What is the audit middleware?",
        "answer": "The audit middleware (audit_middleware.py) is a FastAPI middleware layer that automatically logs all incoming API requests. It captures the HTTP method, endpoint path, requesting user (if authenticated), IP address, response status code, and timestamp. This provides a baseline activity log independent of the explicit audit log entries created by service-layer operations (uploads, scoring, verdicts). Together, they ensure complete traceability of all system activity."
    },
    {
        "id": "en_arch_13", "category": "architecture",
        "question": "What ports does PathoIntern use?",
        "answer": "PathoIntern uses different ports depending on the environment. In development: Frontend on port 3000, Backend on port 8000, PostgreSQL on port 5432. In QA (qa.pathointern.ca): Frontend on port 3100, Backend on port 8100, PostgreSQL on port 5433. In production (pathointern.ca): Frontend on port 3000, Backend on port 8000, PostgreSQL on port 5434. Nginx reverse-proxies ports 80 (HTTP) and 443 (HTTPS) to the appropriate backend and frontend ports."
    },
    {
        "id": "en_arch_14", "category": "architecture",
        "question": "What is Docker Compose and how does PathoIntern use it?",
        "answer": "Docker Compose is a tool for defining and running multi-container Docker applications. PathoIntern uses Docker Compose to orchestrate three services: the FastAPI backend, the Next.js frontend, and the PostgreSQL database with pgvector. The base docker-compose.yml defines the development configuration, while docker-compose.qa.yml and docker-compose.prod.yml override settings for QA and production environments respectively (different ports, production build targets, environment variables)."
    },
    {
        "id": "en_arch_15", "category": "architecture",
        "question": "How does TLS/HTTPS work in PathoIntern?",
        "answer": "PathoIntern uses Let's Encrypt for free TLS certificates, managed by Certbot on the DigitalOcean droplet. Nginx terminates TLS connections and forwards plain HTTP to the backend and frontend containers. HSTS (HTTP Strict-Transport-Security) headers are enabled with a one-year max-age to force browsers to always use HTTPS. A custom post-renewal hook (reload-nginx.sh) automatically reloads Nginx after certificate renewal, ensuring zero-downtime certificate rotation."
    },
    {
        "id": "en_arch_16", "category": "architecture",
        "question": "What is the Nginx reverse proxy and what does it do?",
        "answer": "Nginx acts as the reverse proxy for PathoIntern, sitting in front of both the backend and frontend services. It handles: (1) TLS termination — accepting HTTPS connections and forwarding as HTTP internally. (2) Routing — directing /api/* requests to the FastAPI backend and all other requests to the Next.js frontend. (3) Rate limiting — enforcing a 10 requests/second general rate zone with burst capacity. (4) Security headers — adding HSTS, X-Frame-Options, and other security headers. (5) The nginx config is symlinked from the repo to /etc/nginx/sites-available/ on the droplet, so git pull + reload propagates edits."
    },
    {
        "id": "en_arch_17", "category": "architecture",
        "question": "What environment variables does PathoIntern need?",
        "answer": "Key environment variables include: DATABASE_URL (PostgreSQL connection string), JWT_SECRET (signing key for authentication tokens), DATA_DIR (path to the data directory for patch images and model weights), CORS_ORIGINS (comma-separated list of allowed frontend origins), ADMIN_USERNAME and ADMIN_PASSWORD (seed admin credentials for first-run setup). The frontend requires NEXT_PUBLIC_API_URL as a build-time argument (not runtime env) because Next.js bakes it into the JavaScript bundle."
    },
    {
        "id": "en_arch_18", "category": "architecture",
        "question": "What is the service layer pattern used in the backend?",
        "answer": "The backend follows a three-layer architecture: (1) API layer (routers) — handles HTTP request/response, validation, and authentication. (2) Service layer — contains business logic (patch_service, embedding_service, scoring_service, verdict_service, audit_service). (3) Data layer (models + database) — SQLAlchemy ORM models and database operations. This separation means API routes are thin — they validate input, call a service function, and return the result. All business rules (like 'only the original reviewer can update a verdict') live in the service layer."
    },
    {
        "id": "en_arch_19", "category": "architecture",
        "question": "How are CORS origins configured?",
        "answer": "CORS (Cross-Origin Resource Sharing) origins are configured via the CORS_ORIGINS environment variable as a comma-separated list of allowed frontend URLs (e.g., 'https://qa.pathointern.ca,https://pathointern.ca'). The config uses a pydantic field validator with a NoDecode annotation to prevent pydantic-settings from trying to JSON-decode the raw string. In development, localhost:3000 is typically included. The FastAPI CORSMiddleware then uses this list to set the Access-Control-Allow-Origin header on API responses."
    },
    {
        "id": "en_arch_20", "category": "architecture",
        "question": "What is multi-stage Docker build?",
        "answer": "Multi-stage Docker build means the Dockerfile has multiple FROM stages — typically a 'development' stage and a 'production' stage. PathoIntern's backend and frontend Dockerfiles both use this pattern. The development stage includes dev tools and runs with hot-reload. The production stage creates an optimized, smaller image with only runtime dependencies. The docker-compose.yml base file targets the development stage, while docker-compose.qa.yml and docker-compose.prod.yml override to target the production stage."
    },
    {
        "id": "en_arch_21", "category": "architecture",
        "question": "How does the frontend build process work?",
        "answer": "The Next.js frontend uses the App Router (introduced in Next.js 14). In development, 'npm run dev' starts a hot-reload server on port 3000. For production, 'npm run build' creates an optimized static build, and 'npm start' serves it. The NEXT_PUBLIC_API_URL environment variable must be set at build time (not runtime) because Next.js inlines it into the JavaScript bundle. The production Docker stage runs the build during image creation and serves the pre-built output."
    },
    # ── data_processing (10 new) ──
    {
        "id": "en_data_09", "category": "data_processing",
        "question": "What is the local GPU pipeline approach?",
        "answer": "The local GPU pipeline is the recommended approach for large-scale data processing. Instead of running the ML pipeline on the CPU-only server, you use a local machine with a GPU (e.g., RTX 4060) to generate embeddings at ~76 patches per second. The steps are: (1) Run ingest and embedding generation locally. (2) Export the database with pg_dump. (3) Ship the data artifacts (patches tarball + database dump) to the server via scp. (4) Import on the server with pg_restore. This avoids multi-hour CPU processing on the droplet."
    },
    {
        "id": "en_data_10", "category": "data_processing",
        "question": "How many patches are in the full Kaggle corpus?",
        "answer": "The full Kaggle Parasite Dataset contains 34,298 blood smear patch images across 8 classes. Of these, 10,371 are normal morphology patches (RBCs and Leukocytes) that form the anomaly detection baseline. The remaining patches include various parasite types and other morphological categories. The entire corpus is populated on the QA environment (qa.pathointern.ca) and serves as the reference pool for similarity search."
    },
    {
        "id": "en_data_11", "category": "data_processing",
        "question": "What are the 8 classes in the Kaggle Parasite Dataset?",
        "answer": "The Kaggle Parasite Dataset contains 8 classes of blood smear patches: (1) RBCs (Red Blood Cells) — normal red blood cell morphology. (2) Leukocyte — normal white blood cell morphology. (3) Plasmodium vivax — a malaria-causing parasite species. (4) Plasmodium falciparum — the most dangerous malaria parasite. (5-8) Additional parasite and morphology classes. RBCs and Leukocyte are treated as 'normal' labels in PathoIntern; all others are non-routine and trigger higher anomaly scores."
    },
    {
        "id": "en_data_12", "category": "data_processing",
        "question": "What is L2 normalization and why is it important?",
        "answer": "L2 normalization converts each embedding vector to a unit vector (length = 1) by dividing by its L2 norm (Euclidean length). PathoIntern L2-normalizes all CTransPath embeddings before storing them in pgvector. This is important because it enables cosine similarity to be computed as a simple dot product: similarity(a, b) = a · b when both vectors are unit length. It also means cosine distance = 1 - dot_product, which simplifies the anomaly scoring math and makes distance comparisons consistent across all patches."
    },
    {
        "id": "en_data_13", "category": "data_processing",
        "question": "What image dimensions does CTransPath expect?",
        "answer": "CTransPath expects input images of 224x224 pixels in RGB format (3 channels). Blood smear patch images are automatically resized to this dimension during preprocessing before being passed through the model. The model uses a Swin-Tiny transformer architecture with a modified ConvStem patch embedding layer that divides the 224x224 input into overlapping patches for the transformer encoder."
    },
    {
        "id": "en_data_14", "category": "data_processing",
        "question": "How are processed artifacts shipped to the server?",
        "answer": "After processing data locally with the GPU pipeline, artifacts are shipped to the server in two ways: (1) The patches tarball (~306 MB) and database dump (~323 MB) are transferred via scp (secure copy) to the droplet. (2) The anomaly baseline file (anomaly_baseline.npz, ~31 MB) is committed to the git repository and deployed automatically through the CI/CD pipeline. On the server, pg_restore imports the database dump, and the patches tarball is extracted to the data directory."
    },
    {
        "id": "en_data_15", "category": "data_processing",
        "question": "What is the anomaly_baseline.npz file?",
        "answer": "The anomaly_baseline.npz is a NumPy archive containing the precomputed embeddings of all normal-morphology patches (RBCs and Leukocytes) from the Kaggle corpus. The current baseline contains 10,371 embeddings and is approximately 31 MB. The AnomalyDetector loads this file at startup and uses it as the reference for k-NN distance calculations. It is stored in the backend/models/ directory and is git-tracked so it auto-deploys with the application."
    },
    {
        "id": "en_data_16", "category": "data_processing",
        "question": "How is the anomaly baseline rebuilt?",
        "answer": "The anomaly baseline is rebuilt using the build_baseline script (python -m app.scripts.build_baseline). This script queries the database for all patches with normal labels (RBCs and Leukocyte), extracts their embeddings from pgvector, and saves them as a NumPy archive (anomaly_baseline.npz). The baseline should be rebuilt whenever the normal reference corpus changes — for example, after ingesting new normal-morphology patches or correcting labels in the existing corpus."
    },
    {
        "id": "en_data_17", "category": "data_processing",
        "question": "What happens if CTransPath model weights are missing?",
        "answer": "If the CTransPath model weights file (ctranspath.pth) is not found in the expected location, the embedding generation endpoint returns a 503 Service Unavailable error with a message distinguishing it from a missing image file (which returns 404). The model weights must be downloaded separately and placed in the backend/models/ directory. The weights are not included in the git repository due to their size (~100 MB)."
    },
    {
        "id": "en_data_18", "category": "data_processing",
        "question": "How does batch embedding generation work?",
        "answer": "The generate_embeddings script (python -m app.scripts.generate_embeddings) processes all patches that have been ingested but do not yet have embeddings. It loads CTransPath once, then iterates through unprocessed patches, generating a 768-dimensional L2-normalized embedding for each one and storing it in pgvector. On a GPU (RTX 4060), this runs at approximately 76 patches per second. The script handles NULL labels gracefully and sorts patches by label for consistent processing order."
    },
    # ── scoring_system (10 new) ──
    {
        "id": "en_scoring_11", "category": "scoring_system",
        "question": "What is k-NN and how is it used for anomaly detection?",
        "answer": "k-NN (k-Nearest Neighbors) is an algorithm that finds the k closest data points to a given query point. In PathoIntern, k-NN with k=10 measures the average cosine distance from a patch's embedding to its 10 nearest neighbors in the normal-morphology baseline. If a patch is morphologically normal, its embedding will be close to many baseline embeddings (low distance). If it contains unusual patterns, it will be far from the normal baseline (high distance), triggering a higher anomaly score."
    },
    {
        "id": "en_scoring_12", "category": "scoring_system",
        "question": "What is cosine distance versus cosine similarity?",
        "answer": "Cosine similarity measures how similar two vectors are, ranging from -1 (opposite) to 1 (identical). Cosine distance is simply 1 minus cosine similarity, so it ranges from 0 (identical) to 2 (opposite). In PathoIntern, because all embeddings are L2-normalized, cosine similarity equals the dot product (a · b), and cosine distance equals 1 - (a · b). Higher cosine distance from the normal baseline means greater morphological deviation and a higher anomaly score."
    },
    {
        "id": "en_scoring_13", "category": "scoring_system",
        "question": "How does the criticality boost work for disease cases?",
        "answer": "When computing the criticality score, the CriticalityScorer examines the top similar patches from the reference corpus. If any of the top-3 most similar patches have non-normal labels (labels that are not RBCs or Leukocyte and are not NULL), a boost is applied to the criticality score. Specifically, the number of non-normal similar cases (disease_count) increases the score. Close matches to known disease cases (high similarity score) provide a larger boost. This ensures that patches resembling known pathological patterns are prioritized even if their raw anomaly distance is moderate."
    },
    {
        "id": "en_scoring_14", "category": "scoring_system",
        "question": "What is the 95th percentile calibration in anomaly scoring?",
        "answer": "The 95th percentile calibration is used to scale raw anomaly distances into a meaningful 0-to-1 range. The AnomalyDetector computes the k-NN distances among the normal baseline patches themselves to find the 95th percentile of within-normal variation. This value is doubled to provide headroom, then used as a reference scale: a patch whose distance equals 2x the normal 95th percentile scores 1.0 (maximum anomaly). This calibration ensures that the anomaly score reflects how unusual a patch is relative to normal variation, not just absolute distance."
    },
    {
        "id": "en_scoring_15", "category": "scoring_system",
        "question": "What is the verdict score and how does it differ from the criticality score?",
        "answer": "The verdict score is a 0-100 integer provided by the pathologist when submitting a verdict. It represents the pathologist's clinical assessment of the patch's priority. The criticality score is the AI-generated 0-100 score from the anomaly detection pipeline. For 'agree' verdicts, the UI auto-populates the verdict score with the criticality score. For 'disagree' or 'modify' verdicts, the pathologist enters their own score, which may differ significantly from the AI's assessment. Both scores are stored and visible in the worklist and audit trail."
    },
    {
        "id": "en_scoring_16", "category": "scoring_system",
        "question": "Why are non-normal reference cases displayed first in the similar patches panel?",
        "answer": "The similar patches panel reorders results to show non-normal (disease) cases before normal cases, while capping at 5 total. This display reordering gives pathologists immediate visual context about potential pathological patterns without requiring them to scroll past normal reference cases. Importantly, only the display order is affected — the raw distance-ordered top-5 results are preserved for the scoring math. The distinction is implemented in scoring_service.py and does not alter the criticality score calculation."
    },
    {
        "id": "en_scoring_17", "category": "scoring_system",
        "question": "Can a pathologist change their verdict after submission?",
        "answer": "Yes. The original reviewer can update their verdict using the PUT /api/verdicts/{patch_id} endpoint. Only the pathologist who originally submitted the verdict can update it — attempts by other users (including admins) return 403 Forbidden with 'Only the original reviewer may update.' When updating, the pathologist can change the verdict type (agree/disagree/modify), the verdict score, and the notes. The update is recorded in the audit trail as a separate event."
    },
    {
        "id": "en_scoring_18", "category": "scoring_system",
        "question": "How does server-side worklist filtering work?",
        "answer": "The worklist endpoint (GET /api/scores/worklist) supports a review_status query parameter with three values: 'all' (default, shows everything), 'pending' (patches without verdicts), and 'reviewed' (patches with verdicts). The endpoint uses a LEFT JOIN with the verdicts table and filters by verdict existence. Pagination and total counts reflect the filtered subset, not the full corpus. The frontend loads tab counts via 3 lightweight API calls on mount and resets the tier filter when switching tabs."
    },
    {
        "id": "en_scoring_19", "category": "scoring_system",
        "question": "What does the scoring reasoning text contain?",
        "answer": "The scoring reasoning is an array of human-readable strings that explain why a patch received its score. It includes: (1) The anomaly distance from the normal baseline. (2) The tier assignment and what it means. (3) A summary of the most similar reference cases and their labels. (4) Whether a criticality boost was applied due to close matches with non-normal cases. The reasoning text is carefully written to use only non-diagnostic language — terms like 'resemblance,' 'pattern deviation,' and 'triage priority' are used instead of banned diagnostic terms."
    },
    {
        "id": "en_scoring_20", "category": "scoring_system",
        "question": "How does batch scoring (score-all) work?",
        "answer": "The batch scoring endpoint (POST /api/scores/score-all) is restricted to admin users only. It iterates through all patches that have embeddings but no scores, computing anomaly scores, similarity searches, and criticality scores for each one. The endpoint returns the count of newly scored patches. Non-admin users receive 403 Forbidden. This is typically run after bulk data ingestion to score the entire corpus. Individual patches can also be scored one at a time via POST /api/scores/score/{patch_id}."
    },
    # ── user_management (12 new) ──
    {
        "id": "en_user_07", "category": "user_management",
        "question": "What is the technologist role in PathoIntern?",
        "answer": "The technologist role represents lab staff who prepare and digitize blood smear slides. In the real clinical workflow, lab technologists handle slide preparation, staining, and scanning — they produce the digital images that pathologists review. In PathoIntern, technologists can upload patch images into the triage pipeline and view processing status, but they cannot submit clinical verdicts, access audit logs, or manage users. This mirrors the real-world separation of duties between lab technologists and pathologists."
    },
    {
        "id": "en_user_08", "category": "user_management",
        "question": "What can a technologist do in PathoIntern?",
        "answer": "Technologists can: (1) Log in with their credentials. (2) Upload blood smear patch images (PNG or JPG) into the triage pipeline. (3) View the processing status of uploaded patches. Technologists are designed to feed images into the system so that pathologists can focus on reviewing and making clinical assessments. The technologist role ensures that upload access does not require full clinical privileges."
    },
    {
        "id": "en_user_09", "category": "user_management",
        "question": "What can a technologist NOT do in PathoIntern?",
        "answer": "Technologists cannot: (1) Submit verdicts — attempting to do so returns 403 Forbidden. (2) Access audit logs — viewing audit entries returns 403 Forbidden. (3) View audit statistics or patch-level audit trails. (4) Manage users or access the admin panel. (5) Access admin-only about pages (Personas, User Stories, Roadmap). These restrictions enforce the principle that clinical assessment must come from licensed pathologists, while operational activities like uploading are handled by lab staff."
    },
    {
        "id": "en_user_10", "category": "user_management",
        "question": "How does user registration work technically?",
        "answer": "User registration is handled through the admin API endpoint POST /api/auth/register, which requires admin-level authentication. The admin provides a username, password, and role (pathologist, technologist, or admin). The backend validates the input (username 3-100 chars, password minimum 8 chars), checks for duplicate usernames (case-insensitive), hashes the password with bcrypt, and creates the user record. There is no self-registration endpoint — all account creation requires an existing admin."
    },
    {
        "id": "en_user_11", "category": "user_management",
        "question": "What happens if I exceed the login rate limit?",
        "answer": "If you exceed 5 login attempts within one minute from the same IP address, the system returns HTTP 429 (Too Many Requests). You must wait until the rate limit window resets before trying again. This protection applies per IP address, so different users at different locations are not affected by each other's attempts. The rate limit is implemented using slowapi at the application level and is separate from the Nginx-level rate limiting."
    },
    {
        "id": "en_user_12", "category": "user_management",
        "question": "How long does a login session last?",
        "answer": "Login sessions are managed through JWT (JSON Web Tokens) with a configurable expiration time. The token is stored in the browser and sent with each API request as a Bearer token in the Authorization header. When the token expires, the user must log in again. The token contains the user's ID, username, and role, allowing the backend to authenticate and authorize each request without querying the database for session state."
    },
    {
        "id": "en_user_13", "category": "user_management",
        "question": "What is the admin user management panel?",
        "answer": "The admin panel is accessible at /admin/users and is restricted to users with the admin role. It allows administrators to: (1) View all registered users and their roles. (2) Create new user accounts with any of the three roles (technologist, pathologist, admin). (3) Manage existing user accounts. The panel provides a form to enter username, password, and role selection. A seed admin account is automatically created on first application startup using the ADMIN_USERNAME and ADMIN_PASSWORD environment variables."
    },
    {
        "id": "en_user_14", "category": "user_management",
        "question": "Can multiple users use PathoIntern at the same time?",
        "answer": "Yes. PathoIntern is a multi-user web application. Multiple pathologists, technologists, and admins can be logged in and working simultaneously. Each user has their own JWT session. The one constraint is the verdict system: each patch can have only one verdict, and only the original reviewer can update it. If two pathologists try to submit verdicts for the same patch, the second submission will be rejected with an error indicating that a verdict already exists."
    },
    {
        "id": "en_user_15", "category": "user_management",
        "question": "What is role-based access control in PathoIntern?",
        "answer": "Role-based access control (RBAC) means that each user is assigned a role (technologist, pathologist, or admin), and the system enforces permissions based on that role. The permission hierarchy is: Technologist < Pathologist < Admin. Key access rules: uploading is allowed for all roles, verdicts require pathologist or admin, audit logs require pathologist or admin, user management requires admin, and admin-only about pages (Personas, Stories, Roadmap) are hidden from non-admin navigation. RBAC is enforced at the API layer — the frontend hides restricted features, but the backend rejects unauthorized requests with 403."
    },
    {
        "id": "en_user_16", "category": "user_management",
        "question": "How is the seed admin account created?",
        "answer": "On first application startup, the backend's lifespan function checks if any admin user exists in the database. If none exists, it automatically creates one using the ADMIN_USERNAME and ADMIN_PASSWORD environment variables. This ensures that every fresh deployment has at least one admin who can then create other user accounts through the admin panel. The seed admin creation is logged in the application startup output."
    },
    {
        "id": "en_user_17", "category": "user_management",
        "question": "Are usernames case-sensitive?",
        "answer": "No. Usernames in PathoIntern are case-insensitive. When a user registers, their username is automatically converted to lowercase before being stored in the database. This means 'DrChen', 'drchen', and 'DRCHEN' are all treated as the same username. Duplicate username checks are also case-insensitive, preventing confusion from similar-looking usernames."
    },
    {
        "id": "en_user_18", "category": "user_management",
        "question": "What is the difference between the three user roles?",
        "answer": "The three roles have progressively broader access: (1) Technologist — upload patches only. Cannot submit verdicts, view audit logs, or manage users. Designed for lab staff who prepare and digitize slides. (2) Pathologist — full clinical access including uploading, viewing results, submitting verdicts, and viewing the audit trail. The primary clinical user role. (3) Admin — all pathologist permissions plus user management (creating/managing accounts) and access to admin-only about pages (Personas, User Stories, Roadmap). The role hierarchy is enforced at the API level."
    },
    # ── team (6 new) ──
    {
        "id": "en_team_07", "category": "team",
        "question": "What institution is PathoIntern associated with?",
        "answer": "PathoIntern is an academic project developed as a college capstone. The project demonstrates the application of AI-assisted triage in clinical pathology, combining machine learning, web development, and healthcare domain knowledge into a production-quality system. The team of four built a complete end-to-end solution over 6 weeks while maintaining rigorous non-diagnostic constraints and audit trail requirements."
    },
    {
        "id": "en_team_08", "category": "team",
        "question": "How long did it take to build Phase 1?",
        "answer": "Phase 1 was built in 6 weeks, organized into 6 one-week sprints, from January to February 23, 2026. The team of four worked in parallel with assigned sprint leads: Sprint 1 (Setup and About), Sprint 2 (Data Pipeline), Sprint 3 (Scoring Engine), Sprint 4 (Integration), Sprint 5 (Review and Polish), Sprint 6 (Demo and Docs). All sprints are completed with 135+ tests passing."
    },
    {
        "id": "en_team_09", "category": "team",
        "question": "What development methodology was used?",
        "answer": "PathoIntern used an Agile sprint-based methodology with weekly sprints. Each sprint had defined goals, assigned leads, and acceptance criteria. The team used a three-tier branching strategy: feature branches for individual work, develop branch as the QA integration branch, and main branch for production. Code changes go through pull requests before merging. The project followed a hybrid of Recommendation A (demo-first rapid build) with selective elements from Recommendation B (research-grounded) approaches."
    },
    {
        "id": "en_team_10", "category": "team",
        "question": "What tools does the team use for development?",
        "answer": "The team uses: Git and GitHub for version control and collaboration, GitHub Actions for CI/CD, Docker and Docker Compose for containerized development and deployment, VS Code as the primary IDE, PostgreSQL with pgvector for the database, and DigitalOcean for cloud hosting. The ML pipeline uses PyTorch with CUDA for GPU-accelerated processing on local development machines. Claude AI was used as a development assistant for architecture design and code generation."
    },
    {
        "id": "en_team_11", "category": "team",
        "question": "What was the hybrid recommendation approach?",
        "answer": "Two MVP execution recommendations were produced: Recommendation A ('Vertical Slice — Demo-First Rapid Build') prioritized a single dataset (Kaggle Parasite), CTransPath embeddings, and delivery certainty. Recommendation B ('Research-Grounded Academic MVP') used three datasets, UNI embeddings, and prioritized academic rigor. The team followed a hybrid approach: start with Recommendation A for lower risk and faster progress, then selectively add Recommendation B elements if ahead of schedule at the Week 4 checkpoint."
    },
    {
        "id": "en_team_12", "category": "team",
        "question": "How were the supporting research papers selected?",
        "answer": "The four supporting research papers were carefully selected to form a cohesive argument chain. Earlier papers found in AI_Blood_Triage_Research_Table.xls focused on YOLO/CNN classification (replacing pathologist judgment) and were deliberately rejected. The four selected papers support PathoIntern's triage-first paradigm: Paper 1 (Khatab) establishes the workload problem, Paper 2 (Baltruschat) proves AI triage works, Paper 3 (Dippel) validates the CTransPath + anomaly detection approach, and Paper 4 (Chen) provides scientific validation for foundation model embeddings."
    },
    # ── phases_roadmap (12 new) ──
    {
        "id": "en_phases_09", "category": "phases_roadmap",
        "question": "What is the QA environment?",
        "answer": "The QA (Quality Assurance) environment is a pre-production testing environment hosted at qa.pathointern.ca on a DigitalOcean droplet. It mirrors the production setup but uses different ports (3100, 8100, 5433) and has its own database. The QA environment is automatically deployed when code is pushed to the develop branch via GitHub Actions. It contains the full Kaggle corpus (34,298 images) and is used for integration testing and UAT (User Acceptance Testing) before changes are promoted to production."
    },
    {
        "id": "en_phases_10", "category": "phases_roadmap",
        "question": "What is the production environment?",
        "answer": "The production environment is the live, public-facing deployment at pathointern.ca. It uses standard ports (3000, 8000, 5434) and is automatically deployed when code is merged to the main branch. Each production deployment creates a git tag (prod-YYYYMMDD-HHMMSS) for traceability. Production has HSTS enabled, TLS via Let's Encrypt, and follows the same Docker Compose orchestration as QA but with production-specific environment variables and build targets."
    },
    {
        "id": "en_phases_11", "category": "phases_roadmap",
        "question": "How do I access the QA site for testing?",
        "answer": "The QA site is accessible at https://qa.pathointern.ca. You need credentials created by an admin user on the QA environment (these are separate from production credentials). Contact the project team to request a QA account. The QA database is independent from production, so any testing activity (uploads, verdicts, etc.) does not affect production data."
    },
    {
        "id": "en_phases_12", "category": "phases_roadmap",
        "question": "How are deployments triggered?",
        "answer": "Deployments are fully automated through GitHub Actions: (1) Pushing to the develop branch triggers the deploy-qa workflow, which SSHs into the droplet, pulls the latest code, and rebuilds the Docker containers for the QA stack. (2) Pushing to the main branch triggers the deploy-prod workflow, which does the same for the production stack and creates a production git tag. (3) The CI workflow runs on every pull request and push to develop/main, running backend tests and building the frontend to catch issues before deployment."
    },
    {
        "id": "en_phases_13", "category": "phases_roadmap",
        "question": "What is a production git tag?",
        "answer": "A production git tag is a git tag automatically created by the deploy-prod GitHub Actions workflow each time code is deployed to production. Tags follow the format prod-YYYYMMDD-HHMMSS (e.g., prod-20260223-143022). This provides a permanent, immutable record of exactly which code version is running in production at any point in time. If a rollback is needed, the team can deploy the code at a previous production tag."
    },
    {
        "id": "en_phases_14", "category": "phases_roadmap",
        "question": "What infrastructure is needed for Phase 2?",
        "answer": "Phase 2 requires significant infrastructure upgrades: (1) GPU compute — UNI (4096-dim) embeddings and whole-slide image processing require GPU acceleration. (2) Storage — WSI files can be tens of gigabytes each, requiring substantially more storage than the patch-based Phase 1. (3) Memory — the droplet must be upgraded from the current 2 GB to at least 8 GB to handle OpenSlide processing and larger embedding models. (4) Institutional data access — real clinical WSI data requires data sharing agreements and ethics approval."
    },
    {
        "id": "en_phases_15", "category": "phases_roadmap",
        "question": "What is the chatbot feature?",
        "answer": "The PathoIntern chatbot is a bilingual (English/French) RAG (Retrieval-Augmented Generation) assistant that answers questions about the PathoIntern project. It uses sentence-transformers for semantic retrieval over a curated knowledge base of 150 Q&A pairs and Ollama with Mistral-7B for local generative responses. The chatbot enforces the non-diagnostic constraint and rejects out-of-scope questions. It was prototyped in Jupyter notebooks and is planned for integration as a plugin feature in the application."
    },
    {
        "id": "en_phases_16", "category": "phases_roadmap",
        "question": "How will the chatbot be integrated into PathoIntern?",
        "answer": "The chatbot integration is planned in three phases: (1) Backend plugin — a chat module at backend/app/chat/ with a feature flag (CHATBOT_ENABLED) and conditionally mounted router. (2) Frontend — a ChatWidget component and /chat page with push-to-talk voice support via the browser's Web Speech API. (3) Deployment — the droplet must be upgraded to 8 GB RAM to run Ollama + Mistral-7B alongside the main application. Access will be tiered: public users get general project Q&A, authenticated users get deeper knowledge about architecture and workflows."
    },
    {
        "id": "en_phases_17", "category": "phases_roadmap",
        "question": "What DigitalOcean droplet specifications are currently used?",
        "answer": "PathoIntern currently runs on a 2 GB RAM DigitalOcean droplet. This is sufficient for the Phase 1 MVP stack (FastAPI + Next.js + PostgreSQL) but only one environment (QA or production) should run at a time. For simultaneous QA and production, the droplet should be upgraded to 4 GB. For Phase 2 with the chatbot (requiring Ollama + Mistral-7B at ~4.5 GB RAM), the droplet must be upgraded to at least 8 GB."
    },
    {
        "id": "en_phases_18", "category": "phases_roadmap",
        "question": "What is LIS/EMR integration planned for Phase 2?",
        "answer": "LIS (Laboratory Information System) and EMR (Electronic Medical Record) integration is planned for Phase 2 to connect PathoIntern with existing clinical workflows. This would allow: (1) Automatic ingestion of digitized slides from the LIS when they are scanned. (2) Pushing triage results and pathologist verdicts back to the EMR for clinical documentation. (3) Linking patient identifiers to slides for clinical context. This integration requires HL7/FHIR standards compliance and institutional IT collaboration."
    },
    {
        "id": "en_phases_19", "category": "phases_roadmap",
        "question": "How will whole-slide image tile extraction work in Phase 2?",
        "answer": "In Phase 2, OpenSlide (via Python bindings) will read whole-slide image files in vendor formats (NDPI, SVS, TIFF). The slide will be divided into a grid of tiles (patches) at a specified magnification level. Each tile will be passed through the UNI foundation model (4096-dim embeddings) for anomaly scoring. The tile-level scores will then be aggregated into a slide-level anomaly score and visualized as a risk heatmap overlay on the OpenSeadragon deep-zoom viewer, highlighting regions that require pathologist attention."
    },
    {
        "id": "en_phases_20", "category": "phases_roadmap",
        "question": "What is the risk heatmap overlay?",
        "answer": "The risk heatmap overlay is a Phase 2 feature that will visualize anomaly scores spatially across a whole-slide image. Using OpenSeadragon's overlay capabilities, each tile's anomaly score will be represented as a semi-transparent color overlay — red/warm for high anomaly regions, blue/cool for normal regions. This gives pathologists an immediate visual guide to which areas of the slide warrant closer examination, without requiring them to review every tile individually."
    },
]

# ── French translations of all 75 new pairs ──
NEW_FR = [
    # ── project_overview (8) ──
    {
        "id": "fr_overview_11", "category": "project_overview",
        "question": "À qui PathoIntern est-il destiné?",
        "answer": "PathoIntern est conçu pour trois groupes d'utilisateurs principaux : (1) Les pathologistes et hématopathologistes qui examinent les lames de frottis sanguins et ont besoin d'aide pour prioriser leur liste de travail. (2) Les technologistes de laboratoire qui préparent et numérisent les lames de frottis sanguins et téléchargent les images dans le pipeline de triage. (3) Les directeurs de laboratoire qui supervisent la conformité, les pistes d'audit et l'adoption technologique. Six personas utilisateurs détaillés ont été définis lors de la phase de conception."
    },
    {
        "id": "fr_overview_12", "category": "project_overview",
        "question": "Quels sont les six personas utilisateurs?",
        "answer": "PathoIntern a été conçu autour de six personas : (1) Dre Emily Chen — Hématopathologiste consultante, l'utilisatrice clinique principale. (2) Michael Thompson — Technologiste de laboratoire principal, responsable de la préparation et numérisation des lames. (3) Dre Sarah Patel — Médecin en médecine interne, reçoit les rapports de pathologie. (4) Olivia Martin — Patiente, attend un diagnostic rapide. (5) Dr Daniel O'Connor — Directeur de laboratoire, axé sur la conformité et l'audit. (6) Sophie Tremblay — Ingénieure en informatique clinique, responsable du déploiement et de la sécurité."
    },
    {
        "id": "fr_overview_13", "category": "project_overview",
        "question": "Comment PathoIntern protège-t-il la sécurité des patients?",
        "answer": "PathoIntern protège la sécurité des patients par plusieurs mesures architecturales : (1) Avertissements de sécurité non supprimables sur chaque page. (2) Contrainte non diagnostique — le système ne fournit jamais de diagnostics cliniques. (3) Autorité du pathologiste — seuls les professionnels agréés peuvent soumettre des verdicts. (4) Piste d'audit immuable — chaque action est enregistrée de façon permanente. (5) Aucune décision non supervisée — chaque patch noté par l'IA nécessite un examen par un pathologiste. (6) Seuils de confiance — le système reconnaît l'incertitude plutôt que de deviner."
    },
    {
        "id": "fr_overview_14", "category": "project_overview",
        "question": "Quelle est la différence entre triage et diagnostic?",
        "answer": "Le triage est le processus de tri et de priorisation des cas par urgence — déterminer quels cas doivent être examinés en premier. Le diagnostic est la détermination clinique de la condition ou maladie d'un patient. PathoIntern effectue uniquement le triage : il classe les patches par déviation par rapport aux motifs normaux, plaçant les cas les plus anormaux en haut de la liste. Il n'identifie, ne nomme ni ne suggère jamais de maladies spécifiques. Le pathologiste effectue le diagnostic après avoir examiné les cas priorisés."
    },
    {
        "id": "fr_overview_15", "category": "project_overview",
        "question": "PathoIntern peut-il être utilisé pour l'enseignement?",
        "answer": "Bien que PathoIntern soit principalement conçu pour le triage clinique, son panneau de patches similaires (Ressemblance aux cas connus) pourrait être utile à des fins éducatives. Les stagiaires peuvent voir comment le système regroupe les cas morphologiquement similaires. Cependant, PathoIntern ne devrait jamais être utilisé comme outil d'enseignement diagnostique — il n'identifie ni n'étiquette de conditions spécifiques. Toute utilisation éducative doit souligner la nature non diagnostique du système."
    },
    {
        "id": "fr_overview_16", "category": "project_overview",
        "question": "Comment PathoIntern gère-t-il le risque de faux négatifs?",
        "answer": "Un faux négatif dans le contexte de PathoIntern serait un cas critique noté comme Routine. PathoIntern atténue ce risque par : (1) Référence conservatrice — la ligne de base d'anomalies est construite exclusivement à partir de morphologie normale confirmée. (2) Le système est une aide, pas un remplacement — les pathologistes examinent toujours tous les cas. (3) Les verdicts des pathologistes créent une boucle de rétroaction — si un pathologiste est en désaccord avec l'attribution de niveau, cette information peut améliorer les futurs modèles."
    },
    {
        "id": "fr_overview_17", "category": "project_overview",
        "question": "Qu'est-ce que l'apprentissage incrémental dans PathoIntern?",
        "answer": "L'apprentissage incrémental fait référence à la capacité du système à s'améliorer au fil du temps grâce aux retours des pathologistes. Quand un pathologiste soumet un verdict (accord, désaccord ou modification) avec un score, cela crée des données d'entraînement étiquetées. Les quatre piliers de mission de PathoIntern incluent l'apprentissage incrémental comme principe fondamental. Actuellement, les verdicts sont stockés mais ne sont pas encore réinjectés automatiquement dans le modèle — c'est prévu pour les futures itérations."
    },
    {
        "id": "fr_overview_18", "category": "project_overview",
        "question": "Quelles considérations réglementaires s'appliquent à PathoIntern?",
        "answer": "En tant qu'outil de triage non diagnostique, PathoIntern est conçu pour fonctionner en dessous du seuil d'un dispositif de diagnostic clinique. Cependant, tout déploiement clinique futur devrait considérer : (1) Les processus d'examen et d'approbation institutionnels. (2) Les réglementations sur la confidentialité des données (PIPEDA au Canada, HIPAA aux États-Unis). (3) Les exigences d'accréditation des laboratoires. (4) La documentation des limitations du système. La piste d'audit immuable et la contrainte non diagnostique sont des mesures architecturales qui soutiennent la conformité réglementaire."
    },
    # ── research (5) ──
    {
        "id": "fr_research_09", "category": "research",
        "question": "Que signifie 95% d'AUROC et pourquoi est-ce important?",
        "answer": "L'AUROC (aire sous la courbe ROC) est une métrique standard évaluant la capacité d'un système à distinguer deux classes — ici, pathologie normale versus anormale. Un score de 95% signifie que le système classe correctement un cas anormal plus haut qu'un cas normal 95% du temps. L'étude Dippel et al. (2024) dans NEJM AI a atteint ce niveau avec la même approche technique que PathoIntern (embeddings CTransPath + détection d'anomalies), fournissant une preuve solide que la méthodologie est cliniquement viable pour la priorisation du triage."
    },
    {
        "id": "fr_research_10", "category": "research",
        "question": "Qu'est-ce que l'apprentissage par transfert en pathologie computationnelle?",
        "answer": "L'apprentissage par transfert consiste à utiliser un modèle pré-entraîné sur une tâche et à appliquer ses représentations apprises à une tâche différente mais apparentée. CTransPath a été pré-entraîné sur des millions d'images d'histopathologie, apprenant des caractéristiques morphologiques générales. PathoIntern transfère ces connaissances à l'analyse de frottis sanguins — au lieu d'entraîner un modèle à partir de zéro, il utilise l'extracteur de caractéristiques pré-entraîné de CTransPath pour générer des embeddings qui capturent des motifs morphologiques significatifs."
    },
    {
        "id": "fr_research_11", "category": "research",
        "question": "Pourquoi PathoIntern n'utilise-t-il pas YOLO ou la classification CNN?",
        "answer": "Les approches YOLO et CNN ont été délibérément rejetées car elles visent à remplacer le jugement du pathologiste plutôt qu'à l'assister. Les modèles de classification produisent des étiquettes comme 'malaria positif' ou 'leucémie détectée' — qui sont des affirmations intrinsèquement diagnostiques. PathoIntern utilise plutôt la détection d'anomalies basée sur les embeddings, qui mesure uniquement la déviation par rapport aux motifs normaux sans jamais nommer ou identifier de conditions spécifiques."
    },
    {
        "id": "fr_research_12", "category": "research",
        "question": "Sur combien d'images CTransPath a-t-il été pré-entraîné?",
        "answer": "CTransPath a été pré-entraîné sur environ 15 millions de patches d'images d'histopathologie provenant de plus de 30 000 lames entières couvrant plusieurs types de tissus et institutions. Ce corpus massif de pré-entraînement permet à CTransPath d'apprendre des caractéristiques morphologiques générales qui se transfèrent bien à des applications spécifiques comme l'analyse de frottis sanguins. L'étude Dippel et al. dans NEJM AI a en outre validé ces embeddings sur 17 millions d'images histologiques."
    },
    {
        "id": "fr_research_13", "category": "research",
        "question": "Qu'est-ce que l'apprentissage auto-supervisé en pathologie computationnelle?",
        "answer": "L'apprentissage auto-supervisé est un paradigme d'entraînement où le modèle apprend des représentations à partir de données non étiquetées en résolvant des tâches prétextes (prédire des régions masquées ou contraster des vues augmentées). CTransPath et UNI utilisent tous deux l'apprentissage auto-supervisé, ce qui est essentiel en pathologie où les données étiquetées sont rares et coûteuses. Cela permet aux modèles d'apprendre des caractéristiques morphologiques significatives à partir de millions de lames non étiquetées."
    },
    # ── architecture (12) ──
    {
        "id": "fr_arch_10", "category": "architecture",
        "question": "Qu'est-ce que la limitation de débit dans PathoIntern?",
        "answer": "PathoIntern implémente une limitation de débit au niveau applicatif avec slowapi. L'endpoint de connexion (POST /api/auth/login) est limité à 5 requêtes par minute par adresse IP. Dépasser cette limite retourne HTTP 429 (Trop de requêtes). Cela empêche les attaques par force brute. Nginx fournit une couche secondaire de limitation à 10 requêtes par seconde avec une capacité de rafale de 20."
    },
    {
        "id": "fr_arch_11", "category": "architecture",
        "question": "Comment les mots de passe sont-ils stockés de manière sécurisée?",
        "answer": "Les mots de passe sont hachés avec l'algorithme bcrypt avant le stockage — ils ne sont jamais stockés en clair. PathoIntern utilise la bibliothèque bcrypt directement plutôt que passlib, car passlib n'est plus maintenu et est incompatible avec bcrypt versions 4.1+. L'algorithme bcrypt inclut un salage automatique et un facteur de coût configurable (12 tours par défaut), le rendant résistant aux attaques par table arc-en-ciel."
    },
    {
        "id": "fr_arch_12", "category": "architecture",
        "question": "Qu'est-ce que le middleware d'audit?",
        "answer": "Le middleware d'audit (audit_middleware.py) est une couche middleware FastAPI qui enregistre automatiquement toutes les requêtes API entrantes. Il capture la méthode HTTP, le chemin, l'utilisateur demandeur, l'adresse IP, le code de statut de la réponse et l'horodatage. Cela fournit un journal d'activité de base indépendant des entrées d'audit explicites créées par les opérations de la couche service."
    },
    {
        "id": "fr_arch_13", "category": "architecture",
        "question": "Quels ports PathoIntern utilise-t-il?",
        "answer": "PathoIntern utilise différents ports selon l'environnement. En développement : Frontend sur le port 3000, Backend sur le port 8000, PostgreSQL sur le port 5432. En QA (qa.pathointern.ca) : Frontend 3100, Backend 8100, PostgreSQL 5433. En production (pathointern.ca) : Frontend 3000, Backend 8000, PostgreSQL 5434. Nginx fait le proxy inverse des ports 80 (HTTP) et 443 (HTTPS) vers les ports appropriés."
    },
    {
        "id": "fr_arch_14", "category": "architecture",
        "question": "Qu'est-ce que Docker Compose et comment PathoIntern l'utilise-t-il?",
        "answer": "Docker Compose est un outil pour définir et exécuter des applications Docker multi-conteneurs. PathoIntern utilise Docker Compose pour orchestrer trois services : le backend FastAPI, le frontend Next.js et la base de données PostgreSQL avec pgvector. Le docker-compose.yml de base définit la configuration de développement, tandis que docker-compose.qa.yml et docker-compose.prod.yml remplacent les paramètres pour les environnements QA et production respectivement."
    },
    {
        "id": "fr_arch_15", "category": "architecture",
        "question": "Comment fonctionne TLS/HTTPS dans PathoIntern?",
        "answer": "PathoIntern utilise Let's Encrypt pour les certificats TLS gratuits, gérés par Certbot sur le droplet DigitalOcean. Nginx termine les connexions TLS et transmet en HTTP aux conteneurs. Les en-têtes HSTS sont activés avec un max-age d'un an pour forcer HTTPS. Un hook post-renouvellement personnalisé (reload-nginx.sh) recharge automatiquement Nginx après le renouvellement des certificats, assurant une rotation sans interruption."
    },
    {
        "id": "fr_arch_16", "category": "architecture",
        "question": "Qu'est-ce que le proxy inverse Nginx?",
        "answer": "Nginx agit comme proxy inverse pour PathoIntern. Il gère : (1) La terminaison TLS — accepte les connexions HTTPS et les transmet en HTTP. (2) Le routage — dirige les requêtes /api/* vers le backend FastAPI et les autres vers le frontend Next.js. (3) La limitation de débit — 10 requêtes/seconde avec rafale. (4) Les en-têtes de sécurité — HSTS, X-Frame-Options, etc. (5) La config nginx est un lien symbolique du repo vers le droplet, donc git pull + reload propage les modifications."
    },
    {
        "id": "fr_arch_17", "category": "architecture",
        "question": "Quelles variables d'environnement PathoIntern nécessite-t-il?",
        "answer": "Variables clés : DATABASE_URL (chaîne de connexion PostgreSQL), JWT_SECRET (clé de signature pour les tokens), DATA_DIR (chemin vers les images et modèles), CORS_ORIGINS (liste séparée par virgules des origines frontend autorisées), ADMIN_USERNAME et ADMIN_PASSWORD (identifiants admin initiaux). Le frontend nécessite NEXT_PUBLIC_API_URL comme argument de compilation (pas d'exécution) car Next.js l'intègre dans le bundle JavaScript."
    },
    {
        "id": "fr_arch_18", "category": "architecture",
        "question": "Qu'est-ce que le patron de couche de service utilisé dans le backend?",
        "answer": "Le backend suit une architecture à trois couches : (1) Couche API (routeurs) — gère les requêtes/réponses HTTP, la validation et l'authentification. (2) Couche de service — contient la logique métier (patch_service, embedding_service, scoring_service, verdict_service, audit_service). (3) Couche de données (modèles + base de données) — modèles ORM SQLAlchemy et opérations de base de données. Les routes API sont minces — elles valident l'entrée, appellent une fonction de service et retournent le résultat."
    },
    {
        "id": "fr_arch_19", "category": "architecture",
        "question": "Comment les origines CORS sont-elles configurées?",
        "answer": "Les origines CORS sont configurées via la variable CORS_ORIGINS comme liste séparée par virgules d'URLs frontend autorisées. La configuration utilise un validateur de champ pydantic avec l'annotation NoDecode pour empêcher pydantic-settings de décoder automatiquement la chaîne en JSON. En développement, localhost:3000 est généralement inclus. Le middleware CORS de FastAPI utilise ensuite cette liste pour définir l'en-tête Access-Control-Allow-Origin."
    },
    {
        "id": "fr_arch_20", "category": "architecture",
        "question": "Qu'est-ce que la construction Docker multi-étapes?",
        "answer": "La construction Docker multi-étapes signifie que le Dockerfile a plusieurs étapes FROM — typiquement une étape 'development' et une étape 'production'. Les Dockerfiles du backend et du frontend PathoIntern utilisent ce patron. L'étape de développement inclut les outils de dev avec rechargement automatique. L'étape de production crée une image optimisée plus petite. Le docker-compose.yml de base cible l'étape development, tandis que les overrides QA et production ciblent l'étape production."
    },
    {
        "id": "fr_arch_21", "category": "architecture",
        "question": "Comment fonctionne le processus de construction du frontend?",
        "answer": "Le frontend Next.js utilise l'App Router (introduit dans Next.js 14). En développement, 'npm run dev' démarre un serveur avec rechargement automatique sur le port 3000. Pour la production, 'npm run build' crée une version statique optimisée, et 'npm start' la sert. La variable NEXT_PUBLIC_API_URL doit être définie à la compilation (pas à l'exécution) car Next.js l'intègre dans le bundle JavaScript."
    },
    # ── data_processing (10) ──
    {
        "id": "fr_data_09", "category": "data_processing",
        "question": "Qu'est-ce que l'approche du pipeline GPU local?",
        "answer": "Le pipeline GPU local est l'approche recommandée pour le traitement de données à grande échelle. Au lieu d'exécuter le pipeline ML sur le serveur CPU, vous utilisez une machine locale avec GPU (ex: RTX 4060) pour générer les embeddings à ~76 patches par seconde. Les étapes : (1) Exécuter l'ingestion et la génération d'embeddings localement. (2) Exporter la base avec pg_dump. (3) Transférer les artefacts via scp. (4) Importer sur le serveur avec pg_restore."
    },
    {
        "id": "fr_data_10", "category": "data_processing",
        "question": "Combien de patches contient le corpus Kaggle complet?",
        "answer": "Le jeu de données Kaggle Parasite complet contient 34 298 images de patches de frottis sanguins réparties en 8 classes. Parmi celles-ci, 10 371 sont des patches de morphologie normale (GR et Leucocytes) qui forment la ligne de base de détection d'anomalies. Les patches restants incluent divers types de parasites. Le corpus entier est peuplé dans l'environnement QA (qa.pathointern.ca)."
    },
    {
        "id": "fr_data_11", "category": "data_processing",
        "question": "Quelles sont les 8 classes du jeu de données Kaggle Parasite?",
        "answer": "Le jeu de données Kaggle Parasite contient 8 classes : (1) GR (Globules Rouges) — morphologie normale. (2) Leucocyte — morphologie normale des globules blancs. (3) Plasmodium vivax — espèce parasitaire causant le paludisme. (4) Plasmodium falciparum — le parasite du paludisme le plus dangereux. (5-8) Classes additionnelles de parasites et morphologie. GR et Leucocyte sont traités comme 'normaux' dans PathoIntern ; tous les autres sont non-routine."
    },
    {
        "id": "fr_data_12", "category": "data_processing",
        "question": "Qu'est-ce que la normalisation L2 et pourquoi est-elle importante?",
        "answer": "La normalisation L2 convertit chaque vecteur d'embedding en vecteur unitaire (longueur = 1) en divisant par sa norme L2. PathoIntern normalise L2 tous les embeddings CTransPath avant de les stocker dans pgvector. C'est important car cela permet de calculer la similarité cosinus comme un simple produit scalaire : similarité(a, b) = a · b quand les deux vecteurs sont unitaires. Cela signifie aussi que la distance cosinus = 1 - produit_scalaire."
    },
    {
        "id": "fr_data_13", "category": "data_processing",
        "question": "Quelles dimensions d'image CTransPath attend-il?",
        "answer": "CTransPath attend des images d'entrée de 224x224 pixels en format RGB (3 canaux). Les images de patches sont automatiquement redimensionnées à cette taille pendant le prétraitement. Le modèle utilise une architecture Swin-Tiny transformer avec une couche d'embedding de patches ConvStem modifiée qui divise l'entrée 224x224 en patches chevauchants pour l'encodeur transformer."
    },
    {
        "id": "fr_data_14", "category": "data_processing",
        "question": "Comment les artefacts traités sont-ils envoyés au serveur?",
        "answer": "Après le traitement local avec le pipeline GPU, les artefacts sont envoyés au serveur de deux manières : (1) L'archive des patches (~306 Mo) et le dump de la base de données (~323 Mo) sont transférés via scp. (2) Le fichier de ligne de base d'anomalies (anomaly_baseline.npz, ~31 Mo) est commité dans le dépôt git et déployé automatiquement via le pipeline CI/CD. Sur le serveur, pg_restore importe le dump."
    },
    {
        "id": "fr_data_15", "category": "data_processing",
        "question": "Qu'est-ce que le fichier anomaly_baseline.npz?",
        "answer": "L'anomaly_baseline.npz est une archive NumPy contenant les embeddings précalculés de tous les patches de morphologie normale (GR et Leucocytes) du corpus Kaggle. La ligne de base actuelle contient 10 371 embeddings et fait environ 31 Mo. L'AnomalyDetector charge ce fichier au démarrage et l'utilise comme référence pour les calculs de distance k-NN. Il est stocké dans backend/models/ et suivi par git."
    },
    {
        "id": "fr_data_16", "category": "data_processing",
        "question": "Comment la ligne de base d'anomalies est-elle reconstruite?",
        "answer": "La ligne de base est reconstruite avec le script build_baseline (python -m app.scripts.build_baseline). Ce script interroge la base pour tous les patches avec des étiquettes normales (GR et Leucocyte), extrait leurs embeddings de pgvector, et les sauvegarde en archive NumPy. La ligne de base doit être reconstruite chaque fois que le corpus de référence normal change — par exemple après l'ingestion de nouveaux patches normaux."
    },
    {
        "id": "fr_data_17", "category": "data_processing",
        "question": "Que se passe-t-il si les poids du modèle CTransPath sont manquants?",
        "answer": "Si le fichier de poids CTransPath (ctranspath.pth) n'est pas trouvé, l'endpoint de génération d'embeddings retourne une erreur 503 Service Indisponible, distincte d'un fichier image manquant (qui retourne 404). Les poids doivent être téléchargés séparément et placés dans le répertoire backend/models/. Ils ne sont pas inclus dans le dépôt git en raison de leur taille (~100 Mo)."
    },
    {
        "id": "fr_data_18", "category": "data_processing",
        "question": "Comment fonctionne la génération d'embeddings par lots?",
        "answer": "Le script generate_embeddings (python -m app.scripts.generate_embeddings) traite tous les patches ingérés mais sans embeddings. Il charge CTransPath une fois, puis itère sur les patches non traités, générant un embedding normalisé L2 de 768 dimensions pour chacun et le stockant dans pgvector. Avec un GPU (RTX 4060), cela s'exécute à environ 76 patches par seconde. Le script gère les étiquettes NULL gracieusement."
    },
    # ── scoring_system (10) ──
    {
        "id": "fr_scoring_11", "category": "scoring_system",
        "question": "Qu'est-ce que k-NN et comment est-il utilisé pour la détection d'anomalies?",
        "answer": "k-NN (k plus proches voisins) est un algorithme qui trouve les k points les plus proches d'un point donné. Dans PathoIntern, k-NN avec k=10 mesure la distance cosinus moyenne entre l'embedding d'un patch et ses 10 voisins les plus proches dans la ligne de base de morphologie normale. Si un patch est morphologiquement normal, son embedding sera proche de nombreux embeddings de référence. S'il contient des motifs inhabituels, il sera éloigné, déclenchant un score d'anomalie plus élevé."
    },
    {
        "id": "fr_scoring_12", "category": "scoring_system",
        "question": "Quelle est la différence entre distance cosinus et similarité cosinus?",
        "answer": "La similarité cosinus mesure la similitude entre deux vecteurs, allant de -1 (opposé) à 1 (identique). La distance cosinus est simplement 1 moins la similarité cosinus, allant de 0 (identique) à 2 (opposé). Dans PathoIntern, comme tous les embeddings sont normalisés L2, la similarité cosinus égale le produit scalaire (a · b), et la distance cosinus égale 1 - (a · b). Une distance cosinus plus élevée signifie une plus grande déviation morphologique."
    },
    {
        "id": "fr_scoring_13", "category": "scoring_system",
        "question": "Comment fonctionne le boost de criticité pour les cas pathologiques?",
        "answer": "Lors du calcul du score de criticité, le CriticalityScorer examine les patches similaires du corpus de référence. Si l'un des 3 patches les plus similaires a une étiquette non-normale (pas GR, pas Leucocyte, pas NULL), un boost est appliqué au score de criticité. Les correspondances proches avec des cas pathologiques connus fournissent un boost plus important. Cela garantit que les patches ressemblant à des motifs pathologiques connus sont priorisés même si leur distance d'anomalie brute est modérée."
    },
    {
        "id": "fr_scoring_14", "category": "scoring_system",
        "question": "Qu'est-ce que la calibration au 95e percentile?",
        "answer": "La calibration au 95e percentile sert à mettre à l'échelle les distances d'anomalie brutes dans une plage de 0 à 1. L'AnomalyDetector calcule les distances k-NN entre les patches normaux eux-mêmes pour trouver le 95e percentile de la variation intra-normale. Cette valeur est doublée pour donner une marge, puis utilisée comme échelle de référence : un patch dont la distance égale 2x le 95e percentile normal obtient 1.0 (anomalie maximale)."
    },
    {
        "id": "fr_scoring_15", "category": "scoring_system",
        "question": "Qu'est-ce que le score de verdict?",
        "answer": "Le score de verdict est un entier de 0 à 100 fourni par le pathologiste lors de la soumission d'un verdict. Il représente l'évaluation clinique du pathologiste. Le score de criticité est le score de 0 à 100 généré par l'IA. Pour les verdicts 'accord', l'UI pré-remplit automatiquement le score de verdict avec le score de criticité. Pour les verdicts 'désaccord' ou 'modification', le pathologiste entre son propre score, qui peut différer significativement de l'évaluation de l'IA."
    },
    {
        "id": "fr_scoring_16", "category": "scoring_system",
        "question": "Pourquoi les cas de référence non-normaux sont-ils affichés en premier?",
        "answer": "Le panneau de patches similaires réordonne les résultats pour montrer les cas non-normaux (pathologiques) avant les cas normaux, tout en plafonnant à 5 au total. Cette réorganisation donne aux pathologistes un contexte visuel immédiat sur les motifs pathologiques potentiels. Seul l'ordre d'affichage est affecté — les résultats bruts ordonnés par distance sont préservés pour le calcul du score. La distinction est implémentée dans scoring_service.py."
    },
    {
        "id": "fr_scoring_17", "category": "scoring_system",
        "question": "Un pathologiste peut-il modifier son verdict après soumission?",
        "answer": "Oui. Le réviseur original peut mettre à jour son verdict via l'endpoint PUT /api/verdicts/{patch_id}. Seul le pathologiste qui a initialement soumis le verdict peut le modifier — les tentatives d'autres utilisateurs (y compris les administrateurs) retournent 403 Interdit. Lors de la mise à jour, le pathologiste peut changer le type de verdict, le score et les notes. La mise à jour est enregistrée dans la piste d'audit."
    },
    {
        "id": "fr_scoring_18", "category": "scoring_system",
        "question": "Comment fonctionne le filtrage côté serveur de la liste de travail?",
        "answer": "L'endpoint de la liste de travail (GET /api/scores/worklist) supporte un paramètre review_status avec trois valeurs : 'all' (défaut), 'pending' (patches sans verdict), et 'reviewed' (patches avec verdict). L'endpoint utilise un LEFT JOIN avec la table des verdicts et filtre par existence de verdict. La pagination et les totaux reflètent le sous-ensemble filtré. Le frontend charge les compteurs via 3 appels API légers au montage."
    },
    {
        "id": "fr_scoring_19", "category": "scoring_system",
        "question": "Que contient le texte de raisonnement du score?",
        "answer": "Le raisonnement est un tableau de chaînes lisibles expliquant pourquoi un patch a reçu son score. Il inclut : (1) La distance d'anomalie par rapport à la ligne de base. (2) L'attribution de niveau et sa signification. (3) Un résumé des cas de référence les plus similaires. (4) Si un boost de criticité a été appliqué. Le texte utilise uniquement un langage non diagnostique — 'ressemblance', 'déviation de motifs', 'priorité de triage' au lieu de termes diagnostiques interdits."
    },
    {
        "id": "fr_scoring_20", "category": "scoring_system",
        "question": "Comment fonctionne la notation par lots (score-all)?",
        "answer": "L'endpoint de notation par lots (POST /api/scores/score-all) est réservé aux administrateurs. Il parcourt tous les patches ayant des embeddings mais pas de scores, calculant les scores d'anomalie, les recherches de similarité et les scores de criticité. L'endpoint retourne le nombre de patches nouvellement notés. Les non-administrateurs reçoivent 403 Interdit. Ceci est typiquement exécuté après une ingestion de données en masse."
    },
    # ── user_management (12) ──
    {
        "id": "fr_user_07", "category": "user_management",
        "question": "Qu'est-ce que le rôle de technologiste dans PathoIntern?",
        "answer": "Le rôle de technologiste représente le personnel de laboratoire qui prépare et numérise les lames de frottis sanguins. Dans PathoIntern, les technologistes peuvent télécharger des images de patches dans le pipeline de triage et voir l'état du traitement, mais ils ne peuvent pas soumettre de verdicts cliniques, accéder aux journaux d'audit ou gérer les utilisateurs. Cela reflète la séparation réelle des tâches entre technologistes et pathologistes."
    },
    {
        "id": "fr_user_08", "category": "user_management",
        "question": "Que peut faire un technologiste dans PathoIntern?",
        "answer": "Les technologistes peuvent : (1) Se connecter avec leurs identifiants. (2) Télécharger des images de patches de frottis sanguins (PNG ou JPG) dans le pipeline de triage. (3) Voir l'état de traitement des patches téléchargés. Les technologistes sont conçus pour alimenter le système en images afin que les pathologistes puissent se concentrer sur l'examen et les évaluations cliniques."
    },
    {
        "id": "fr_user_09", "category": "user_management",
        "question": "Que ne peut PAS faire un technologiste dans PathoIntern?",
        "answer": "Les technologistes ne peuvent pas : (1) Soumettre des verdicts — la tentative retourne 403 Interdit. (2) Accéder aux journaux d'audit — retourne 403 Interdit. (3) Voir les statistiques d'audit ou les pistes d'audit par patch. (4) Gérer les utilisateurs ou accéder au panneau d'administration. (5) Accéder aux pages 'À propos' réservées aux administrateurs (Personas, Récits, Feuille de route). Ces restrictions garantissent que l'évaluation clinique provient de pathologistes agréés."
    },
    {
        "id": "fr_user_10", "category": "user_management",
        "question": "Comment fonctionne techniquement l'inscription des utilisateurs?",
        "answer": "L'inscription est gérée par l'endpoint admin POST /api/auth/register, qui nécessite une authentification admin. L'administrateur fournit un nom d'utilisateur, un mot de passe et un rôle (pathologiste, technologiste ou administrateur). Le backend valide l'entrée (nom 3-100 caractères, mot de passe minimum 8 caractères), vérifie les doublons (insensible à la casse), hache le mot de passe avec bcrypt et crée l'enregistrement. Il n'y a pas d'auto-inscription."
    },
    {
        "id": "fr_user_11", "category": "user_management",
        "question": "Que se passe-t-il si je dépasse la limite de connexion?",
        "answer": "Si vous dépassez 5 tentatives de connexion en une minute depuis la même adresse IP, le système retourne HTTP 429 (Trop de requêtes). Vous devez attendre que la fenêtre de limite se réinitialise. Cette protection s'applique par adresse IP, donc différents utilisateurs à différents endroits ne sont pas affectés par les tentatives des autres. La limite est implémentée avec slowapi au niveau applicatif, séparée de la limitation Nginx."
    },
    {
        "id": "fr_user_12", "category": "user_management",
        "question": "Combien de temps dure une session de connexion?",
        "answer": "Les sessions sont gérées par JWT (JSON Web Tokens) avec un temps d'expiration configurable. Le token est stocké dans le navigateur et envoyé avec chaque requête API comme token Bearer dans l'en-tête Authorization. Quand le token expire, l'utilisateur doit se reconnecter. Le token contient l'ID, le nom d'utilisateur et le rôle, permettant au backend d'authentifier chaque requête sans interroger la base de données."
    },
    {
        "id": "fr_user_13", "category": "user_management",
        "question": "Qu'est-ce que le panneau d'administration des utilisateurs?",
        "answer": "Le panneau d'administration est accessible à /admin/users et réservé aux administrateurs. Il permet de : (1) Voir tous les utilisateurs inscrits et leurs rôles. (2) Créer de nouveaux comptes avec l'un des trois rôles (technologiste, pathologiste, administrateur). (3) Gérer les comptes existants. Un compte admin initial est automatiquement créé au premier démarrage de l'application avec les variables ADMIN_USERNAME et ADMIN_PASSWORD."
    },
    {
        "id": "fr_user_14", "category": "user_management",
        "question": "Plusieurs utilisateurs peuvent-ils utiliser PathoIntern en même temps?",
        "answer": "Oui. PathoIntern est une application web multi-utilisateurs. Plusieurs pathologistes, technologistes et administrateurs peuvent être connectés simultanément. Chaque utilisateur a sa propre session JWT. La seule contrainte est le système de verdicts : chaque patch ne peut avoir qu'un seul verdict, et seul le réviseur original peut le mettre à jour. Si deux pathologistes tentent de soumettre un verdict pour le même patch, la seconde soumission sera rejetée."
    },
    {
        "id": "fr_user_15", "category": "user_management",
        "question": "Qu'est-ce que le contrôle d'accès basé sur les rôles dans PathoIntern?",
        "answer": "Le contrôle d'accès basé sur les rôles (RBAC) signifie que chaque utilisateur se voit attribuer un rôle (technologiste, pathologiste ou administrateur), et le système applique des permissions en fonction de ce rôle. La hiérarchie est : Technologiste < Pathologiste < Administrateur. Règles clés : le téléchargement est autorisé pour tous les rôles, les verdicts nécessitent pathologiste ou admin, les journaux d'audit nécessitent pathologiste ou admin, et la gestion des utilisateurs nécessite admin."
    },
    {
        "id": "fr_user_16", "category": "user_management",
        "question": "Comment le compte administrateur initial est-il créé?",
        "answer": "Au premier démarrage, la fonction lifespan du backend vérifie si un administrateur existe dans la base. Si aucun n'existe, il en crée automatiquement un avec les variables ADMIN_USERNAME et ADMIN_PASSWORD. Cela garantit que chaque nouveau déploiement a au moins un administrateur qui peut ensuite créer d'autres comptes via le panneau d'administration."
    },
    {
        "id": "fr_user_17", "category": "user_management",
        "question": "Les noms d'utilisateur sont-ils sensibles à la casse?",
        "answer": "Non. Les noms d'utilisateur dans PathoIntern sont insensibles à la casse. Lors de l'inscription, le nom d'utilisateur est automatiquement converti en minuscules. Cela signifie que 'DrChen', 'drchen' et 'DRCHEN' sont traités comme le même nom d'utilisateur. Les vérifications de doublons sont également insensibles à la casse."
    },
    {
        "id": "fr_user_18", "category": "user_management",
        "question": "Quelle est la différence entre les trois rôles d'utilisateur?",
        "answer": "Les trois rôles ont un accès progressivement plus large : (1) Technologiste — téléchargement de patches uniquement. Ne peut pas soumettre de verdicts, voir les journaux d'audit ou gérer les utilisateurs. Conçu pour le personnel de laboratoire. (2) Pathologiste — accès clinique complet incluant téléchargement, consultation des résultats, soumission de verdicts et consultation de l'audit. (3) Administrateur — toutes les permissions du pathologiste plus la gestion des utilisateurs et l'accès aux pages réservées aux administrateurs."
    },
    # ── team (6) ──
    {
        "id": "fr_team_07", "category": "team",
        "question": "À quelle institution PathoIntern est-il associé?",
        "answer": "PathoIntern est un projet académique développé comme projet de fin d'études. Le projet démontre l'application du triage assisté par IA en pathologie clinique, combinant apprentissage automatique, développement web et connaissances du domaine de la santé dans un système de qualité production. L'équipe de quatre a construit une solution complète en 6 semaines."
    },
    {
        "id": "fr_team_08", "category": "team",
        "question": "Combien de temps a-t-il fallu pour construire la Phase 1?",
        "answer": "La Phase 1 a été construite en 6 semaines, organisée en 6 sprints d'une semaine, de janvier au 23 février 2026. L'équipe de quatre a travaillé en parallèle avec des responsables de sprint assignés : Sprint 1 (Configuration), Sprint 2 (Pipeline de données), Sprint 3 (Moteur de notation), Sprint 4 (Intégration), Sprint 5 (Examen et peaufinage), Sprint 6 (Démo et documentation). Tous les sprints sont terminés avec plus de 135 tests réussis."
    },
    {
        "id": "fr_team_09", "category": "team",
        "question": "Quelle méthodologie de développement a été utilisée?",
        "answer": "PathoIntern a utilisé une méthodologie Agile avec des sprints hebdomadaires. Chaque sprint avait des objectifs définis, des responsables assignés et des critères d'acceptation. L'équipe a utilisé une stratégie de branchement à trois niveaux : branches de fonctionnalité, branche develop pour l'intégration QA, et branche main pour la production. Le projet a suivi une approche hybride combinant la Recommandation A (construction rapide axée démo) avec des éléments sélectifs de la Recommandation B (fondée sur la recherche)."
    },
    {
        "id": "fr_team_10", "category": "team",
        "question": "Quels outils l'équipe utilise-t-elle?",
        "answer": "L'équipe utilise : Git et GitHub pour le contrôle de version, GitHub Actions pour le CI/CD, Docker et Docker Compose pour le développement et déploiement conteneurisé, VS Code comme IDE principal, PostgreSQL avec pgvector pour la base de données, et DigitalOcean pour l'hébergement cloud. Le pipeline ML utilise PyTorch avec CUDA pour le traitement GPU accéléré. Claude AI a été utilisé comme assistant de développement pour la conception d'architecture et la génération de code."
    },
    {
        "id": "fr_team_11", "category": "team",
        "question": "Qu'est-ce que l'approche de recommandation hybride?",
        "answer": "Deux recommandations d'exécution MVP ont été produites : la Recommandation A ('Tranche verticale — construction rapide axée démo') a priorisé un seul jeu de données (Kaggle Parasite), les embeddings CTransPath et la certitude de livraison. La Recommandation B ('MVP académique fondé sur la recherche') utilisait trois jeux de données et les embeddings UNI. L'équipe a suivi une approche hybride : commencer par la Recommandation A, puis ajouter sélectivement des éléments de la Recommandation B."
    },
    {
        "id": "fr_team_12", "category": "team",
        "question": "Comment les articles de recherche de soutien ont-ils été sélectionnés?",
        "answer": "Les quatre articles ont été sélectionnés pour former une chaîne d'arguments cohérente. Les articles antérieurs trouvés dans AI_Blood_Triage_Research_Table.xls, axés sur YOLO/CNN (remplacement du jugement), ont été rejetés. Les quatre articles sélectionnés soutiennent le paradigme de triage : l'Article 1 (Khatab) établit le problème de charge de travail, l'Article 2 (Baltruschat) prouve que le triage IA fonctionne, l'Article 3 (Dippel) valide CTransPath + détection d'anomalies, et l'Article 4 (Chen) fournit la validation scientifique."
    },
    # ── phases_roadmap (12) ──
    {
        "id": "fr_phases_09", "category": "phases_roadmap",
        "question": "Qu'est-ce que l'environnement QA?",
        "answer": "L'environnement QA (Assurance Qualité) est un environnement de test pré-production hébergé à qa.pathointern.ca sur un droplet DigitalOcean. Il utilise des ports différents (3100, 8100, 5433) et possède sa propre base de données. L'environnement QA est automatiquement déployé quand du code est poussé sur la branche develop. Il contient le corpus Kaggle complet (34 298 images) et est utilisé pour les tests d'intégration et les tests d'acceptation utilisateur."
    },
    {
        "id": "fr_phases_10", "category": "phases_roadmap",
        "question": "Qu'est-ce que l'environnement de production?",
        "answer": "L'environnement de production est le déploiement public accessible à pathointern.ca. Il utilise les ports standard (3000, 8000, 5434) et est automatiquement déployé quand du code est fusionné dans la branche main. Chaque déploiement crée un tag git (prod-AAAAMMJJ-HHMMSS). La production a HSTS activé, TLS via Let's Encrypt, et suit la même orchestration Docker Compose que la QA mais avec des variables spécifiques à la production."
    },
    {
        "id": "fr_phases_11", "category": "phases_roadmap",
        "question": "Comment accéder au site QA pour les tests?",
        "answer": "Le site QA est accessible à https://qa.pathointern.ca. Vous avez besoin d'identifiants créés par un administrateur sur l'environnement QA (séparés des identifiants de production). Contactez l'équipe du projet pour demander un compte QA. La base de données QA est indépendante de la production, donc toute activité de test n'affecte pas les données de production."
    },
    {
        "id": "fr_phases_12", "category": "phases_roadmap",
        "question": "Comment les déploiements sont-ils déclenchés?",
        "answer": "Les déploiements sont entièrement automatisés via GitHub Actions : (1) Pousser sur develop déclenche le workflow deploy-qa qui se connecte en SSH au droplet et reconstruit les conteneurs QA. (2) Pousser sur main déclenche deploy-prod pour la production et crée un tag git. (3) Le workflow CI s'exécute sur chaque pull request, lançant les tests backend et construisant le frontend pour détecter les problèmes avant le déploiement."
    },
    {
        "id": "fr_phases_13", "category": "phases_roadmap",
        "question": "Qu'est-ce qu'un tag git de production?",
        "answer": "Un tag git de production est un tag créé automatiquement par le workflow deploy-prod à chaque déploiement en production. Les tags suivent le format prod-AAAAMMJJ-HHMMSS (ex: prod-20260223-143022). Cela fournit un enregistrement permanent et immuable de la version exacte du code en production. Si un retour en arrière est nécessaire, l'équipe peut déployer le code à un tag précédent."
    },
    {
        "id": "fr_phases_14", "category": "phases_roadmap",
        "question": "Quelle infrastructure est nécessaire pour la Phase 2?",
        "answer": "La Phase 2 nécessite des améliorations significatives : (1) Calcul GPU — les embeddings UNI (4096 dimensions) et le traitement WSI nécessitent une accélération GPU. (2) Stockage — les fichiers WSI peuvent faire des dizaines de gigaoctets chacun. (3) Mémoire — le droplet doit être mis à niveau de 2 Go à au moins 8 Go. (4) Accès aux données institutionnelles — les données WSI cliniques nécessitent des accords de partage de données et une approbation éthique."
    },
    {
        "id": "fr_phases_15", "category": "phases_roadmap",
        "question": "Qu'est-ce que la fonctionnalité chatbot?",
        "answer": "Le chatbot PathoIntern est un assistant RAG bilingue (anglais/français) qui répond aux questions sur le projet. Il utilise sentence-transformers pour la recherche sémantique sur une base de connaissances de 150 paires Q&R et Ollama avec Mistral-7B pour les réponses génératives locales. Le chatbot applique la contrainte non diagnostique et rejette les questions hors sujet. Il a été prototypé en notebooks Jupyter et est prévu pour intégration comme plugin."
    },
    {
        "id": "fr_phases_16", "category": "phases_roadmap",
        "question": "Comment le chatbot sera-t-il intégré dans PathoIntern?",
        "answer": "L'intégration du chatbot est prévue en trois phases : (1) Plugin backend — un module chat à backend/app/chat/ avec un flag de fonctionnalité (CHATBOT_ENABLED) et un routeur conditionnel. (2) Frontend — un composant ChatWidget et une page /chat avec support vocal push-to-talk via l'API Web Speech du navigateur. (3) Déploiement — le droplet doit être mis à niveau à 8 Go de RAM pour exécuter Ollama + Mistral-7B. L'accès sera par niveaux : Q&R générales pour le public, connaissances approfondies pour les utilisateurs authentifiés."
    },
    {
        "id": "fr_phases_17", "category": "phases_roadmap",
        "question": "Quelles spécifications de droplet DigitalOcean sont utilisées?",
        "answer": "PathoIntern fonctionne actuellement sur un droplet DigitalOcean de 2 Go de RAM. C'est suffisant pour la pile Phase 1 MVP mais un seul environnement (QA ou production) devrait fonctionner à la fois. Pour QA et production simultanés, passer à 4 Go. Pour la Phase 2 avec le chatbot (nécessitant Ollama + Mistral-7B à ~4,5 Go de RAM), le droplet doit passer à au moins 8 Go."
    },
    {
        "id": "fr_phases_18", "category": "phases_roadmap",
        "question": "Qu'est-ce que l'intégration LIS/DME prévue pour la Phase 2?",
        "answer": "L'intégration LIS (Système d'Information de Laboratoire) et DME (Dossier Médical Électronique) est prévue pour la Phase 2 pour connecter PathoIntern aux flux cliniques existants. Cela permettrait : (1) L'ingestion automatique des lames numérisées depuis le LIS. (2) Le retour des résultats de triage et verdicts vers le DME pour la documentation clinique. (3) Le lien des identifiants patients aux lames. Cela nécessite la conformité aux standards HL7/FHIR."
    },
    {
        "id": "fr_phases_19", "category": "phases_roadmap",
        "question": "Comment fonctionnera l'extraction de tuiles WSI en Phase 2?",
        "answer": "En Phase 2, OpenSlide (via ses liaisons Python) lira les fichiers WSI en formats vendeurs (NDPI, SVS, TIFF). La lame sera divisée en une grille de tuiles à un niveau de grossissement spécifié. Chaque tuile passera par le modèle UNI (embeddings de 4096 dimensions) pour la notation d'anomalie. Les scores seront agrégés en un score de lame et visualisés comme une carte de chaleur de risque sur le visualiseur OpenSeadragon, mettant en évidence les régions nécessitant l'attention du pathologiste."
    },
    {
        "id": "fr_phases_20", "category": "phases_roadmap",
        "question": "Qu'est-ce que la superposition de carte de chaleur de risque?",
        "answer": "La superposition de carte de chaleur de risque est une fonctionnalité Phase 2 qui visualisera les scores d'anomalie spatialement sur une image de lame entière. En utilisant les capacités de superposition d'OpenSeadragon, le score de chaque tuile sera représenté comme une couleur semi-transparente — rouge/chaud pour les régions à haute anomalie, bleu/froid pour les régions normales. Cela donne aux pathologistes un guide visuel immédiat des zones nécessitant un examen plus approfondi."
    },
]

# ── Append new pairs ──
kb_en["qa_pairs"].extend(NEW_EN)
kb_fr["qa_pairs"].extend(NEW_FR)

# ── Update metadata ──
for kb in [kb_en, kb_fr]:
    kb["metadata"]["total_pairs"] = len(kb["qa_pairs"])
    kb["metadata"]["version"] = "2.0"
    kb["metadata"]["last_updated"] = "2026-04-13"

# ── Save ──
with open(DATA_DIR / "knowledge_base_en.json", "w", encoding="utf-8") as f:
    json.dump(kb_en, f, ensure_ascii=False, indent=2)

with open(DATA_DIR / "knowledge_base_fr.json", "w", encoding="utf-8") as f:
    json.dump(kb_fr, f, ensure_ascii=False, indent=2)

# ── Summary ──
en_cats = {}
for p in kb_en["qa_pairs"]:
    en_cats[p["category"]] = en_cats.get(p["category"], 0) + 1

print(f"EN: {len(kb_en['qa_pairs'])} pairs")
print(f"FR: {len(kb_fr['qa_pairs'])} pairs")
print(f"\nCategory breakdown (EN):")
for cat, count in en_cats.items():
    print(f"  {cat}: {count}")
print(f"\nFixes applied: {len(EN_FIXES)} EN, {len(FR_FIXES)} FR")
print(f"New pairs added: {len(NEW_EN)} EN, {len(NEW_FR)} FR")
