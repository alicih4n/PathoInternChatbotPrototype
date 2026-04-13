# PathoIntern Chatbot -- Knowledge Base Reference

This document contains all 75 English Q&A pairs from the chatbot knowledge base,
organized by category. These are the questions the PathoIntern chatbot can answer.

> **Source**: `data/knowledge_base_en.json` (a matching French version exists in `data/knowledge_base_fr.json`)

---

## Table of Contents

- [Project Overview](#project-overview) (13 questions)
- [Research Foundation](#research-foundation) (8 questions)
- [Architecture & Tech Stack](#architecture--tech-stack) (11 questions)
- [Data Processing & Pipeline](#data-processing--pipeline) (10 questions)
- [Scoring System & Triage](#scoring-system--triage) (12 questions)
- [User Management & Access](#user-management--access) (7 questions)
- [Team](#team) (6 questions)
- [Phases & Roadmap](#phases--roadmap) (8 questions)

---

## Project Overview

### 1. What is PathoIntern?

PathoIntern is a non-diagnostic AI triage assistant for blood smear pathology. It acts as a digital intern — performing first-pass analysis of blood smear patch images, flagging morphological anomalies, and displaying the most anomalous cases at the top of a prioritized worklist. The final clinical interpretation always remains with the licensed pathologist.

### 2. Why was PathoIntern created?

PathoIntern was created to address the growing problem of pathologist workload and burnout. Blood smear review is one of the most cognitively demanding tasks in clinical pathology, and slide volumes are rising 5-10% annually without proportional growth in pathologist capacity. When critical slides are mixed with routine cases, urgent findings can be delayed by hours. PathoIntern ensures that pathologist expertise is always applied first to the cases that need it most.

### 3. What is the vision of PathoIntern?

The vision is simple: No critical blood smear should wait for review. PathoIntern exists to close the gap between rising slide volumes and limited pathologist capacity — not by replacing pathologist expertise, but by ensuring that expertise is always applied first to the cases that need it most.

### 4. What is the mission of PathoIntern?

The mission is to help pathologists prioritize blood smear slides through safe, non-diagnostic AI triage — so expertise is applied where it matters most. PathoIntern is designed to act as a digital intern — one that never sleeps, never fatigues, and never makes a final call.

### 5. Is PathoIntern a diagnostic tool?

No. PathoIntern is explicitly non-diagnostic. It never assigns, suggests, or implies a clinical diagnosis. All output represents pattern similarity to previously reviewed cases and anomaly distance from a normal baseline — for triage prioritization only. The pathologist retains complete authority over every clinical decision. This is an architectural constraint enforced at every layer of the system, not a limitation.

### 6. What does non-diagnostic mean in the context of PathoIntern?

Non-diagnostic means that PathoIntern never provides clinical diagnoses, diagnostic probabilities, or medical advice. Its scores represent how much a blood smear patch deviates from a normal baseline and how similar it is to previously seen cases. These are pattern-based triage signals, not diagnostic conclusions. Banned terms in the system include: diagnosis, diagnostic probability, likely, prediction, classify, and classification.

### 7. What is a digital intern in pathology?

A digital intern is an AI assistant that performs the same first-pass review that a human pathology intern would — looking at slides, flagging anything that appears unusual, and suggesting which cases the senior pathologist should review first. Like a real intern, PathoIntern never makes final clinical decisions. It surfaces patterns and anomalies for expert review.

### 8. What are the four mission pillars of PathoIntern?

The four mission pillars are: (1) First-Pass Analysis — CTransPath encodes each blood smear patch into a 768-dimensional feature vector for quantitative prioritization. (2) Priority by Anomaly Risk — k-NN anomaly detection scores each patch against a normal-cell baseline and maps it to a 0-100 criticality score across four tiers. (3) Incremental Learning — Pathologist verdicts (agree/disagree/modify) feed future model improvement cycles. (4) Transparent and Auditable — Every action is recorded in an immutable audit log with no unsupervised AI decisions.

### 9. What are the explicit non-goals of PathoIntern?

PathoIntern has four explicit non-goals enforced as architectural constraints: (1) No Automated Diagnosis — output is triage priority only. (2) No CBC Data — the system operates on digitized image patches only, no lab values or clinical history. (3) No Unsupervised Decisions — every scored patch requires pathologist review. (4) No Diagnostic Probability — scores are pattern similarity, never probability of disease.

### 10. What problem does PathoIntern solve?

PathoIntern solves the problem of unstructured blood smear review queues. Currently, pathologists review slides in the order they arrive (first-in-first-out), meaning a critical case with blast cells or hemoparasites can sit behind dozens of routine normal slides. PathoIntern analyzes each patch, scores it by anomaly risk, and reorders the worklist so the most critical cases surface first — reducing time-to-review for urgent findings.

### 11. What types of blood cell abnormalities can PathoIntern help with?

PathoIntern's triage system helps prioritize cases involving various morphological findings including: Red cell abnormalities (schistocytes, echinocytes, target cells, spherocytes, sickle cells), Hemoparasites (Plasmodium species causing malaria, Babesia, Trypanosoma), White cell abnormalities (blast cells in acute leukemia, hypersegmented neutrophils, reactive lymphocytes), and Platelet abnormalities (giant platelets, platelet clumping). Note that PathoIntern flags these patterns for pathologist review — it does not identify or name them.

### 12. How does PathoIntern compare to other AI pathology tools?

Most AI pathology tools focus on automated classification — identifying specific diseases from images, which amounts to replacing pathologist judgment. PathoIntern takes a fundamentally different approach: it uses embedding-based anomaly detection to prioritize the review queue without making any diagnostic claims. The AI triages; the pathologist diagnoses. This paradigm was validated by Baltruschat et al. (2021) showing 56% reduction in turnaround time for critical findings. PathoIntern is assistive, not autonomous.

### 13. What makes PathoIntern different from automated blood cell counters?

Automated blood cell counters (CBCs) measure quantitative parameters — cell counts, hemoglobin levels, platelet counts. PathoIntern operates on a completely different level: it analyzes the visual morphology of blood smear patch images to detect anomalous patterns. It does not count cells or measure lab values. Instead, it identifies patches whose morphological embeddings deviate from normal patterns, prioritizing them for expert pathologist review. The two systems are complementary, not competing.


## Research Foundation

### 1. What research papers support PathoIntern?

PathoIntern is grounded in four peer-reviewed publications: (1) Khatab et al. (2024) in Critical Reviews in Clinical Laboratory Sciences — establishes pathologist workload and burnout as the core problem. (2) Baltruschat et al. (2021) in European Radiology — proves AI worklist prioritization reduces critical-case turnaround by 56%. (3) Dippel et al. (2024) in NEJM AI — validates CTransPath embeddings plus anomaly detection for clinical-grade triage. (4) Chen et al. (2024) in Nature Medicine — provides scientific validation for foundation model embeddings in computational pathology.

### 2. What is the workload and burnout problem in pathology?

According to Khatab et al. (2024), pathologist workloads are increasing by approximately 5-10% annually across most departments, yet no standardized tool exists to measure or fairly distribute that workload. Burnout is driven by productivity demands, lack of recognition, and electronic health record burdens. The paper demonstrates that pathologists lack time-limiting factors for case sign-outs, making them uniquely vulnerable to fatigue-related performance degradation, which directly leads to diagnostic errors.

### 3. How does AI worklist prioritization work?

Baltruschat et al. (2021) demonstrated that AI-driven worklist prioritization can reduce turnaround time for critical findings from 80.1 minutes to 35.6 minutes — a 56% reduction. The key insight is that the AI never renders diagnoses — it only reorders the queue by urgency so clinicians see critical cases first. The AI triages; the physician diagnoses. PathoIntern applies this same paradigm to blood smear pathology.

### 4. What is the NEJM AI study about CTransPath?

Dippel et al. (2024) published in NEJM AI used CTransPath foundation model embeddings on 17 million histological images from 5,423 biopsy cases. The system was trained only on normal cases and used anomaly detection to flag rare conditions — achieving 95% AUROC for detecting anomalous pathologies. This is the closest methodological analog to PathoIntern: both use CTransPath 768-dim embeddings, both perform anomaly detection against a normal baseline, and both are designed to flag and prioritize cases for pathologist review.

### 5. What is the UNI foundation model?

UNI is a self-supervised vision transformer developed by Mahmood Lab and published in Nature Medicine (Chen et al., 2024). It was pretrained on over 100 million histopathology images from more than 100,000 diagnostic whole-slide images spanning 20 major tissue types. UNI produces 4096-dimensional embeddings and significantly outperforms CTransPath. PathoIntern plans to upgrade from CTransPath (768-dim) to UNI (4096-dim) in Phase 2.

### 6. How do these research papers connect?

The four papers form a cohesive argument chain: Paper 1 (Khatab) establishes the problem — pathologist workloads cause burnout and diagnostic errors. Paper 2 (Baltruschat) proves the solution paradigm works — AI worklist prioritization reduces turnaround by 56%. Paper 3 (Dippel) validates the exact technical approach — CTransPath plus anomaly detection at clinical-grade performance. Paper 4 (Chen) provides foundational scientific validation — pretrained pathology embeddings generalize across tissue types and tasks.

### 7. What is CTransPath?

CTransPath is a computational pathology foundation model based on the Swin Transformer architecture (Swin-Tiny variant). It encodes histopathology image patches into 768-dimensional feature vectors that capture morphological patterns. PathoIntern uses CTransPath to generate embeddings for each blood smear patch, which are then used for anomaly detection and similarity search. The model uses a modified ConvStem patch embedding layer and requires timm version 0.5.4 specifically.

### 8. Why doesn't PathoIntern use classification?

PathoIntern deliberately avoids classification because classification implies diagnosis. Instead, it uses embedding-based similarity and anomaly detection — measuring how far a patch deviates from normal patterns and which previously reviewed cases it resembles most. This approach is scientifically validated (Dippel et al., 2024) and keeps the system firmly in the non-diagnostic triage space. The previously identified research papers that used YOLO/CNN classification were rejected because they align with replacing pathologist judgment, not assisting it.


## Architecture & Tech Stack

### 1. What tech stack does PathoIntern use?

PathoIntern uses a three-tier architecture: (1) Frontend — Next.js 14 with App Router, TypeScript, and Tailwind CSS, running on port 3000. (2) Backend — Python FastAPI with async SQLAlchemy 2.0, running on port 8000. (3) Database — PostgreSQL 15 with the pgvector extension for vector similarity search. The ML pipeline uses PyTorch with CTransPath (Swin-Tiny) for embedding generation, and timm 0.5.4 is pinned as a required dependency.

### 2. How is the backend structured?

The FastAPI backend has 6 API routers: auth, patches, embeddings, scores, verdicts, and audit. It follows a service layer pattern with dedicated services for each domain: patch_service, embedding_service, scoring_service, verdict_service, audit_service, and data_loader. The ML pipeline includes the CTransPath encoder (ctranspath.py) and scoring algorithms (scoring.py) with AnomalyDetector, SimilaritySearcher, and CriticalityScorer classes.

### 3. What database does PathoIntern use?

PathoIntern uses PostgreSQL 15 with the pgvector extension. The database has 6 tables: users, patches, embeddings, scores, verdicts, and audit_logs. The pgvector extension enables vector similarity search — storing 768-dimensional CTransPath embeddings and performing cosine distance queries to find similar patches. All database operations use async SQLAlchemy 2.0 with asyncpg as the driver.

### 4. How does authentication work in PathoIntern?

PathoIntern uses JWT (JSON Web Token) authentication with HS256 signing. Passwords are hashed using bcrypt directly (not passlib, which is unmaintained). There are two roles: pathologist and admin. Only pathologist and admin roles can submit verdicts. Admin users have additional access to user management and certain about pages. Login is rate-limited to 5 requests per minute per IP using slowapi.

### 5. What is the audit trail?

The audit trail is an immutable, append-only log stored in the audit_logs table. Every action in the system — uploads, embedding generation, scoring, review, verdict submission — is recorded with full attribution (who, what, when). There are no DELETE or UPDATE endpoints for audit logs. This ensures complete traceability and accountability for every AI-assisted triage decision. The audit middleware also logs all API requests.

### 6. How is PathoIntern deployed?

PathoIntern is deployed on a DigitalOcean droplet using Docker Compose. There are two environments: QA (qa.pathointern.ca) and Production (pathointern.ca). Nginx serves as a reverse proxy with TLS termination via Let's Encrypt certificates. CI/CD is handled by GitHub Actions — pushes to the develop branch auto-deploy to QA, pushes to main auto-deploy to production. Multi-stage Docker builds separate development and production targets.

### 7. What is pgvector?

pgvector is a PostgreSQL extension that adds support for vector similarity search. In PathoIntern, each blood smear patch is encoded by CTransPath into a 768-dimensional vector (embedding). These embeddings are stored in a pgvector column, and the system uses cosine distance queries to find the top-k most similar patches in the reference corpus. This powers the 'Resemblance to Known Cases' panel in the review interface.

### 8. How does the frontend communicate with the backend?

The frontend communicates via REST API calls with JWT Bearer token authentication. The API client is centralized in frontend/src/lib/api.ts, which provides typed fetch wrapper functions for all endpoints. Authentication state is managed through a React context (AuthContext.tsx). The frontend runs on Next.js 14 with App Router, and pages are organized under /phase1 (upload, results, review, audit) and /about sections.

### 9. What are the brand colors of PathoIntern?

PathoIntern uses four brand colors: Navy (#1E3A5F) as the primary color for headers and text, Coral (#D64045) for alerts and emphasis, Teal (#2A9D8F) for positive indicators and success states, and Burnt Orange (#E76F51) for secondary accents. These colors are consistently applied across all pages using Tailwind CSS classes.

### 10. Is PathoIntern open source?

PathoIntern is developed as an academic project. The codebase is hosted on GitHub with a development team of four. For questions about access, licensing, or collaboration, contact the project lead Muthuraj Jayakumar.

### 11. What CI/CD pipeline does PathoIntern use?

PathoIntern uses GitHub Actions for CI/CD: The CI workflow (ci.yml) runs backend tests and builds the frontend on every PR and push to develop/main. The deploy-qa workflow (deploy-qa.yml) automatically deploys to qa.pathointern.ca on push to develop. The deploy-prod workflow (deploy-prod.yml) automatically deploys to pathointern.ca on push to main and creates a production git tag. Deployment uses SSH to the droplet and Docker Compose for orchestration.


## Data Processing & Pipeline

### 1. How do I upload a blood smear image?

To upload a blood smear image: (1) Log in with your credentials. (2) Navigate to the Upload page under Phase 1. (3) Select one or more patch images (PNG or JPG format). (4) Click Upload. The system will save each image, generate a CTransPath embedding (768-dimensional vector), compute anomaly and criticality scores, and add the patch to the prioritized worklist. You can then review results on the Results page.

### 2. What image formats does PathoIntern accept?

PathoIntern accepts PNG and JPG image formats for blood smear patch uploads. Images should be pre-extracted patches (cropped regions of a blood smear), not whole-slide images. Whole-slide image support (NDPI, SVS, TIFF formats) is planned for Phase 2.

### 3. What happens after I upload an image?

After upload, the system performs three steps automatically: (1) Embedding generation — CTransPath encodes the image into a 768-dimensional L2-normalized vector and stores it in pgvector. (2) Anomaly scoring — the k-NN AnomalyDetector measures the embedding's distance from the normal-cell baseline. (3) Criticality scoring — the CriticalityScorer combines the anomaly score with similar-case context to produce a 0-100 criticality score and assigns a tier (Urgent, High, Elevated, or Routine). The patch then appears in the worklist.

### 4. What is the Kaggle dataset used in PathoIntern?

PathoIntern's Phase 1 uses the Kaggle Parasite Dataset, which contains 34,298 blood smear patch images across 8 classes. These include normal morphology (RBCs, Leukocytes) and various parasite types. The dataset serves as the reference corpus — the normal images (10,371 RBC and Leukocyte patches) form the anomaly detection baseline, and the full labelled corpus powers the similarity search for the 'Resemblance to Known Cases' panel.

### 5. How are embeddings generated?

Embeddings are generated using the CTransPath model, a Swin-Tiny vision transformer pretrained on computational pathology images. Each blood smear patch is passed through the model, producing a 768-dimensional feature vector. This vector is L2-normalized (converted to a unit vector) before being stored in the pgvector database. The normalization ensures that cosine distance can be computed as a simple dot product subtraction: d(a,b) = 1 - a·b.

### 6. What is the anomaly baseline?

The anomaly baseline is a collection of embeddings from patches with normal morphology — specifically, patches labelled as RBCs (red blood cells) and Leukocytes. The current baseline is built from 10,371 normal patches from the Kaggle corpus. When a new patch is analyzed, the AnomalyDetector measures its k-NN distance (k=10) from this baseline. The further a patch's embedding is from the normal baseline, the higher its anomaly score — indicating it may contain unusual morphological patterns.

### 7. How does the data ingestion pipeline work?

The data ingestion pipeline has four steps: (1) Ingest — the ingest_kaggle script downloads and imports images from the Kaggle dataset, creating patch records in the database. (2) Embed — the generate_embeddings script runs each image through CTransPath and stores the 768-dim vectors in pgvector. (3) Build Baseline — the build_baseline script extracts embeddings for normal patches (RBCs, Leukocytes) and saves them as the anomaly detection baseline (anomaly_baseline.npz). (4) Score — the score_all script computes anomaly and criticality scores for all patches.

### 8. Can I process data on a local machine instead of the server?

Yes. The recommended approach for large-scale data processing is to use a local GPU machine. For example, the Kaggle corpus was processed using a local RTX 4060 GPU at 76.6 patches per second (7.5 minutes total), then shipped to the server via scp and pg_dump. This avoids multi-hour CPU processing on the server. The local GPU pipeline approach is the recommended pattern for future corpus updates.

### 9. What is the difference between anomaly score and criticality score?

The anomaly score is the raw k-NN cosine distance measuring how far a patch's embedding deviates from the normal baseline — it ranges from 0 to 1 where higher means more anomalous. The criticality score is a composite 0-100 integer that combines the anomaly score with additional context from similar-case analysis, including boosts when the patch closely resembles known disease cases. The criticality score is what determines the triage tier and worklist ordering.

### 10. How long does it take to process an image?

Processing time depends on hardware: with a GPU (e.g., RTX 4060), CTransPath processes about 76 patches per second. On CPU, processing is significantly slower but functional. The full pipeline — embedding generation, anomaly scoring, similarity search, and criticality scoring — completes within seconds per patch on GPU hardware. The initial model loading takes a few seconds on first use.


## Scoring System & Triage

### 1. How does the scoring system work?

PathoIntern uses a three-component scoring system: (1) Anomaly Score — k-NN cosine distance from the normal-cell baseline, measuring how much a patch deviates from typical normal morphology. (2) Similarity Search — pgvector finds the top-5 most similar patches from the labelled reference corpus, providing visual context. (3) Criticality Score — a 0-100 composite score that combines anomaly distance with similar-case context, including boosts for close matches to known disease cases. The criticality score determines the triage tier.

### 2. What are the triage tiers?

PathoIntern assigns patches to four triage tiers based on the criticality score: Urgent (score 80-100) — highest anomaly signal, should be reviewed first. High (score 60-79) — significant deviation from normal patterns. Elevated (score 40-59) — moderate anomaly signal. Routine (score 0-39) — closest to normal baseline patterns. The worklist is sorted by criticality score in descending order so the most anomalous cases appear first.

### 3. What does the criticality score represent?

The criticality score is a 0-100 integer that represents how much a blood smear patch deviates from normal morphological patterns for triage prioritization purposes. It is NOT a diagnostic probability. A higher score means the patch's embedding is further from the normal baseline and may resemble known disease cases in the reference corpus. The score combines anomaly distance, similarity to disease cases, and close-match confidence boosts.

### 4. How does anomaly detection work?

The AnomalyDetector uses k-NN (k-nearest neighbors with k=10) cosine distance to measure how far a patch's embedding is from the normal-morphology baseline. Because all embeddings are L2-normalized unit vectors, cosine distance is computed as d(a,b) = 1 - a·b. The 95th percentile of within-normal k-NN distances is used as a calibration reference, doubled to give headroom. A patch deviating by 2x the normal spread scores 1.0 (maximum anomaly).

### 5. What is the similarity search?

The similarity search uses pgvector to find the top-5 most similar patches from the labelled Kaggle reference corpus. Only labelled patches are included in the reference pool — user-uploaded patches (which have no label) are excluded to prevent circular references. The similar patches are displayed in the 'Resemblance to Known Cases' panel with color-coded badges: teal for Normal (RBCs/Leukocyte), coral for Non-routine (disease classes), and grey for Unclassified.

### 6. What does the worklist show?

The worklist displays all scored patches sorted by criticality score in descending order, so the most anomalous cases appear first. Each entry shows the patch image, criticality score, tier badge, and review status. The worklist supports filtering by tier (Urgent, High, Elevated, Routine) and review status (Pending, Reviewed). Pagination and counts are server-side for accuracy. Pathologists work through the list, reviewing cases and submitting verdicts.

### 7. What is a verdict?

A verdict is a pathologist's clinical assessment of a scored patch. There are three verdict types: Agree (the pathologist concurs with the AI tier assignment), Disagree (the pathologist believes the tier is incorrect), and Modify (the pathologist adjusts the assessment). For Disagree and Modify verdicts, the pathologist must provide written notes explaining their reasoning. Each verdict includes a verdict score (0-100) — for Agree, it auto-populates from the criticality score. Only one verdict per patch is allowed, and only the original reviewer can update it.

### 8. What are normal labels in the dataset?

In PathoIntern, the normal labels are RBCs (red blood cells) and Leukocyte. Patches with these labels represent normal blood cell morphology and form the anomaly detection baseline. Any other label (such as Plasmodium vivax, Plasmodium falciparum, etc.) represents a non-routine or disease morphology. Patches with no label (user uploads) are treated as unclassified and are excluded from the reference pool.

### 9. How are the reference cases displayed?

Reference cases are displayed in the 'Resemblance to Known Cases' panel on the review page. The panel shows the top-5 most similar patches from the labelled corpus, with color-coded morphology badges: teal badges for Normal cases (RBCs, Leukocyte), coral badges for Non-routine cases (disease classes), and grey badges for Unclassified cases. The display order prioritizes non-normal cases first to give pathologists immediate context about potential disease patterns.

### 10. What is the safety disclaimer?

Every results and review page in PathoIntern displays a non-dismissible safety disclaimer banner. This banner reminds users that PathoIntern is a non-diagnostic triage assistant and that all clinical decisions must be made by a licensed pathologist. The disclaimer cannot be closed or hidden — it is an architectural constraint, not a user preference. This ensures that no user can interact with AI-generated scores without being aware of the system's non-diagnostic nature.

### 11. How accurate is PathoIntern?

PathoIntern's accuracy should be understood in the context of its role as a triage tool, not a diagnostic system. The underlying approach — CTransPath embeddings plus anomaly detection — has been validated at 95% AUROC in the NEJM AI study by Dippel et al. (2024) for detecting anomalous pathologies in histopathology. PathoIntern uses the same technical paradigm applied to blood smear patches. However, since PathoIntern is non-diagnostic, its value is measured by how well it prioritizes the worklist, not by classification accuracy.

### 12. Can the pathologist override the AI score?

Yes. The verdict system is specifically designed for this. When reviewing a patch, the pathologist can: Agree with the AI's tier and score, Disagree with the assessment (must provide notes explaining why), or Modify the assessment (adjust the score and provide notes). For Disagree and Modify verdicts, the pathologist provides their own verdict score (0-100). This ensures pathologist authority over every clinical decision while creating a feedback loop for system improvement.


## User Management & Access

### 1. How do I get an account on PathoIntern?

To get an account on PathoIntern, you need to contact the system administrator. Currently, user registration is handled through the admin panel — an admin user creates your account with your username, password, and assigned role (pathologist or admin). Self-registration is not available to maintain controlled access to the clinical triage system. Contact the project team to request access.

### 2. What user roles exist in PathoIntern?

PathoIntern has two user roles: (1) Pathologist — can upload patches, view results, review the worklist, submit verdicts, and view the audit trail. This is the primary clinical user role. (2) Admin — has all pathologist permissions plus user management (creating and managing user accounts) and access to additional about pages (Personas, User Stories, Roadmap). Admin users can also submit verdicts.

### 3. Who can submit verdicts?

Only authenticated users with the pathologist or admin role can submit verdicts. This enforces the principle of pathologist authority — clinical assessment must come from a licensed professional. Each patch can have only one verdict, and only the original reviewer can update their verdict. For Disagree and Modify verdicts, the pathologist must provide written notes.

### 4. How do I log in to PathoIntern?

Navigate to the login page at the root URL. Enter your username and password, then click Log In. The system uses JWT authentication — upon successful login, you receive an access token that is stored in your browser. Login is rate-limited to 5 attempts per minute per IP address for security. If you forget your password, contact the system administrator.

### 5. How do I request admin access?

Admin access is granted by an existing admin user through the admin panel at /admin/users. If you need admin privileges, contact the project lead (Muthuraj Jayakumar) or any existing admin user. They can update your role from pathologist to admin through the user management interface. Admin access provides user management capabilities and access to additional project documentation pages.

### 6. What are the password requirements?

Passwords must be at least 8 characters long. Usernames must be at least 3 characters and no more than 100 characters. Usernames are case-insensitive and are automatically converted to lowercase. Passwords are securely hashed using bcrypt before storage — they are never stored in plain text.

### 7. Is there a demo account I can try?

Demo account availability depends on the deployment environment. Contact the project team to request access to the QA environment (qa.pathointern.ca) for evaluation purposes. The admin will create credentials for you with the appropriate role (pathologist or admin).


## Team

### 1. Who built PathoIntern?

PathoIntern was built by a team of four: Muthuraj Jayakumar (Project Lead and ML Architecture), Sumanth Reddy (Backend and Data Pipeline), Lohith Reddy (Frontend and UI/UX), and Ali Ozdemir (Infrastructure and Backend). The team built a production-quality AI triage system in 6 weeks across 6 sprints.

### 2. Who is Muthuraj Jayakumar?

Muthuraj Jayakumar is the Project Lead and ML Architecture lead for PathoIntern. He is responsible for overall project architecture and technical direction, CTransPath model integration and the embedding pipeline, k-NN anomaly detection and criticality scoring engine, and research paper selection and methodology documentation. His tech stack includes Python, PyTorch, CTransPath, FastAPI, and pgvector. He led Sprints 2-3 (Data Pipeline and Scoring Engine).

### 3. Who is Sumanth Reddy?

Sumanth Reddy is the Backend and Data Pipeline developer for PathoIntern. He is responsible for FastAPI backend services and asynchronous API design, PostgreSQL and pgvector database operations, Kaggle dataset download, normalization, and bulk ingestion, and the audit logging system and data integrity. His tech stack includes FastAPI, SQLAlchemy, asyncpg, PostgreSQL, and Alembic. He led Sprints 1-2 (Database schema and Data ingestion).

### 4. Who is Lohith Reddy?

Lohith Reddy is the Frontend and UI/UX developer for PathoIntern. He is responsible for Next.js App Router architecture and page structure, about portal design and responsive Tailwind layouts, upload flow UI, result display, and worklist dashboard, and accessibility, loading states, and error handling. His tech stack includes Next.js 14, TypeScript, Tailwind CSS, and React. He led Sprints 1, 3-5 (About portal, Upload and Results UI).

### 5. Who is Ali Ozdemir?

Ali Ozdemir is the Infrastructure and Backend developer for PathoIntern. He is responsible for Docker Compose orchestration (PostgreSQL, FastAPI, Next.js), pgvector extension setup and database initialization, JWT authentication system and security middleware, and development environment standardization. His tech stack includes Docker, PostgreSQL, pgvector, FastAPI, and JWT. He led Sprint 1 (Infrastructure and Auth) and supports all sprints.

### 6. How was the development organized?

Development was organized into 6 one-week sprints: Sprint 1 — Setup and About (Docker, Auth, DB schema, About portal). Sprint 2 — Data Pipeline (CTransPath integration, data ingestion, pgvector storage). Sprint 3 — Scoring Engine (k-NN scoring, Score API, Results UI). Sprint 4 — Integration (end-to-end testing, upload and results wiring). Sprint 5 — Review and Polish (Audit API, Verdict API, Review panel). Sprint 6 — Demo and Docs (demo script, documentation, polish, deployment). All sprints are completed.


## Phases & Roadmap

### 1. What is Phase 1 of PathoIntern?

Phase 1 is the MVP (Minimum Viable Product) — a patch-based triage system that validates the core concept. It uses pre-extracted patch images (PNG/JPG), the public Kaggle Parasite Dataset, CTransPath for 768-dim embeddings, k-NN anomaly detection, and Docker Compose deployment. Phase 1 was completed on February 23, 2026, across 6 sprints. It delivers a fully functional end-to-end system including upload, embedding, scoring, worklist, verdicts, and audit trail.

### 2. What is Phase 2 of PathoIntern?

Phase 2 extends PathoIntern to full whole-slide image (WSI) integration. It will support WSI formats (NDPI, SVS, TIFF) using OpenSlide for tile extraction, upgrade to the UNI foundation model for 4096-dimensional embeddings, add an OpenSeadragon deep-zoom viewer with risk heatmap overlays, implement slide-level aggregated anomaly scoring, and support LIS/EMR integration. Phase 2 is planned for 8-12 additional weeks and requires institutional WSI data and GPU infrastructure.

### 3. Why are there two phases?

Whole-slide image processing requires institutional data access, high-compute infrastructure, and regulatory pathway planning that cannot be completed in a 6-week academic project. Phase 1 validates the core triage concept — that AI pattern similarity can reliably stratify patches by anomaly risk — with publicly available data and a manageable technical stack. Phase 2 then extends the validated concept to clinical-grade deployment with the feedback collected from Phase 1 pathologist verdicts.

### 4. What is the difference between Phase 1 and Phase 2?

Key differences: Input — Phase 1 uses pre-extracted patches, Phase 2 uses whole-slide images. Embeddings — Phase 1 uses CTransPath (768-dim), Phase 2 uses UNI (4096-dim). Viewer — Phase 1 shows static images, Phase 2 has deep-zoom with heatmap overlays. Dataset — Phase 1 uses public Kaggle data, Phase 2 uses institutional WSI library. Scale — Phase 1 handles under 10,000 patches, Phase 2 targets production continuous ingestion. Phase 1 validates the concept; Phase 2 delivers clinical-grade quality.

### 5. What is the current status of the project?

Phase 1 MVP was completed on February 23, 2026, with all 6 sprints finished and 135+ tests passing. The system is deployed on a DigitalOcean droplet with QA at qa.pathointern.ca and production at pathointern.ca. CI/CD is fully automated via GitHub Actions. The full Kaggle corpus (34,298 images) is populated on QA. Phase 2 (WSI support) is planned but not yet started. The current branch (develop) focuses on infrastructure and CI/CD refinement.

### 6. What is OpenSeadragon?

OpenSeadragon is an open-source, web-based deep-zoom viewer for high-resolution images. In Phase 2 of PathoIntern, OpenSeadragon will be used to display whole-slide images (which can be tens of gigapixels) with smooth pan and zoom capabilities. It will be combined with a risk heatmap overlay, showing pathologists which regions of the slide have the highest anomaly signals based on patch-level scoring.

### 7. What is OpenSlide?

OpenSlide is a C library for reading whole-slide images in various vendor formats (NDPI, SVS, TIFF, etc.). In Phase 2, PathoIntern will use OpenSlide (via its Python bindings) to read whole-slide image files and extract individual tile patches for embedding generation. This replaces the manual patch upload workflow of Phase 1 with automated tile extraction from clinical-grade slide images.

### 8. What is the branching strategy?

PathoIntern follows a three-tier branching strategy: feature branches (feature/*) are created for individual features and merged into the develop branch via pull request. The develop branch serves as the QA integration branch — pushes to develop auto-deploy to qa.pathointern.ca. The main branch is the production branch — pushes to main auto-deploy to pathointern.ca with a production git tag. This ensures all changes are tested in QA before reaching production.
