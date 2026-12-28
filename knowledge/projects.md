# Jeffrey Arias — Projects

## Templi Orders Engine (June 2026 – present)

The Templi Orders Engine is Templi's internal operations platform: the system the whole team uses to run every custom-branded merchandise order from intake to delivery and profit. Templi sells custom merchandise through a Magento 2 storefront; the Orders Engine sits next to it and tracks each order through staged statuses — intake, artwork proofing, vendor purchase order, production, shipping, delivery and profitability.
Role: Lead Full-stack Developer (primary author, roughly 1,100 of the first ~1,200 commits).
Stack: Next.js 15 (App Router), React 18, TypeScript, Tailwind CSS, Prisma, MongoDB (migrated from SQLite to PostgreSQL to MongoDB), NextAuth, Node.js 24, Railway (Nixpacks), Google Cloud Storage, AWS S3, AWS Lambda + EventBridge, SendGrid, Slack, CopilotKit, LangGraph, Anthropic Claude API.
Integrations: Magento 2 (REST and GraphQL), Trello, Gorgias, QuickBooks, SF Express, UPS, FedEx, Google Drive, Slack, SendGrid.

The Orders Engine started in June 2026 as the Templi Proofing App — a standalone tool for sending design proofs to customers — and within two months Jeffrey grew the same codebase into Templi's full order management system. It now contains several apps that share one login, one database and one role system: the Proofing App, the Orders board and order workspace, a Shipping Costs app, a headless CMS, a CRM workspace, SF Express fulfillment, reporting, and AI agents. Staff sign in with roles (Admin, Artist, Coordinator, Manager, Accounting, Service), with Google OAuth plus password login and admin approval.

Orders Engine core features built by Jeffrey:

- Orders board with grid and list views, filters by assignee, status, due date, labels and profit margin, batch actions such as batch-sending vendor POs, and delta refresh
- Redesigned order workspace: a stage-progress ladder, tabs for Overview, Order Details, Artwork, Conversations, Internal Notes and Fulfillment, an on-time status badge, custom fields, labels, checklists, attachments, @mention comments and an activity timeline
- Reorders detected from Magento and fast-tracked, reusing the previously approved proof
- Vendor purchase orders and invoices pulled from QuickBooks, automatic vendor and coordinator assignment, and per-order Google Drive folders
- Live UPS and FedEx tracking that fills in delivered dates and closes orders automatically
- Two-way Trello sync (card fields, labels, due dates, checklists, comments) with a reconciliation job and database locks
- SF Express warehouse fulfillment: outbound orders with status mapping and tracking, inventory per warehouse, inbound shipments (ASN) with carton labels, inbound kits with a bilingual English/Chinese factory pack PDF, and case packs
- Reports: proof approval time, first-proof turnaround, revisions, fulfillment time, on-time delivery (separating internal from client-caused delays, with CSV export), and profitability by vendor, product and customer
- In-app notifications, Slack direct messages, and email reminders run by scheduled AWS Lambda functions
- An in-house email template system (Handlebars + SendGrid, with a send log) and an HTML-to-PDF template system rendered with headless Chromium (Puppeteer), both exposed to Templi's other apps through token-authenticated APIs
- Monitoring pages with logs of Magento, Trello, Gorgias and Cloud Storage calls and app errors
- AI agents inside the dashboard: a CopilotKit chat connected to LangGraph agent servers (an Orders Engine agent plus UPS, account manager, email marketing, SEO, QA and other agents), and an Agentic Workflows page where agent runs are saved and a person can approve or reject an agent's paused step before it continues

Jeffrey moved the Orders Engine's database twice as it grew — SQLite to PostgreSQL in July 2026, then PostgreSQL to MongoDB in September 2026 with a custom migration script — and runs it on Railway with Google Cloud Storage for files and AWS Lambda for scheduled jobs.

## Templi Proofing App (June 2026 – present, part of the Templi Orders Engine)

The Templi Proofing App is the customer artwork approval tool Jeffrey built for Templi. An artist uploads proof files for a Magento order, the app creates a proof batch with a private expiring link and emails the customer, and the customer approves or rejects each item on a public proof page. Every decision flows back to Magento and Trello and notifies staff. It launched as a standalone app in June 2026 and became the first module of the Templi Orders Engine; the standalone version was retired in September 2026.
Role: Full-stack Developer (sole developer of the proofing flow, plus the Magento-side endpoints).
Stack: Next.js 15, React, TypeScript, Tailwind CSS, Prisma, MongoDB, react-pdf / pdf.js, react-dropzone, SendGrid, Google Cloud Storage, Google Drive API, Apollo Client (Magento GraphQL), Magento 2 (PHP), Railway.

Templi Proofing App features:

- Customer proof page with per-item Approve / Reject, a three-column layout with draggable dividers, zoom-to-fit PDF previews and auto-advance to the next item
- Three proof types: a single design, multiple sizes, or multiple options where the customer picks exactly one
- Revisions: when rejecting, the customer can add notes, replacement artwork and attachments; approvals are locked once given
- A customer–staff conversation thread on each proof, with internal and Trello comments hidden from the customer
- Share-by-email, resend, replace proof and replace approved proof, with already-decided items carried forward
- Expiring links, with approved links kept permanent
- Automatic 24-hour reminder emails plus a manual follow-up button
- Branded SendGrid emails for proof ready, reminders, approvals and rejections, with supplier names and internal IDs kept out of anything the customer sees
- Staff dashboard for active, approved and cancelled proofs, and a proof history on every order
- Artwork handling: a proxy that fixes Magento SVG artwork stored with the wrong content type, bulk download with original filenames, and per-item artwork upload for offline orders
- Trello automation: cards created or moved on approval, proof files attached, and rate-limit retries

On the Magento 2 side, Jeffrey built a dedicated Templi_ProofingApp PHP module. It adds a proof approval API, exposes proofs and artwork on order items through REST, and adds endpoints to set orders in production, set estimated ship and delivery dates (emailing the customer when dates change) and add order comments. Its observers push QuickBooks invoice and PO events back to the proofing app, and outgoing calls are queued and retried.

## Templi Shipping Costs App (December 2026, part of the Templi Orders Engine)

The Shipping Costs app reconciles Templi's weekly UPS invoices against orders, so that every order's profit margin includes the real shipping cost. Staff upload the UPS Billing Data CSV; the app groups charge rows into shipments, matches each one to an order with a set of rules, and posts approved costs to the order, which updates its margin immediately.
Role: Full-stack Developer (sole developer).
Stack: Next.js 15, TypeScript, Prisma, MongoDB, pdf.js, UPS Time in Transit API, d3-geo, Tailwind CSS.

Templi Shipping Costs App features:

- UPS Billing Data CSV import that tolerates layout changes (finds the tracking-number column automatically) and refuses to post unless the rows add up to the invoice total
- Duplicate-invoice protection, with later UPS corrections added on top of an order's existing shipping cost
- Seven matching rules, from strongest to weakest: tracking number, tagged PO number plus ZIP, bare PO number plus ZIP, correction to an already-matched shipment, same-address boxes, samples, and fees sent to overhead
- Rules that earn trust: each rule starts at "ask a person", is promoted to spot-checking and then full automation after 50 clean approvals across at least 3 invoices, and drops a level whenever a person corrects it
- Learned rules: when staff correct a match they can save it as a new rule for that sender and address
- Guardrails that always require a person: shipments over $500, credits over $50, archived, cancelled or delivered orders, and any match that would push an order's margin below 15%
- Review screen with approve, adjust, split a shipment across several orders, undo, bulk approve, and a "profit if approved" preview
- Order profit margin (invoice minus PO minus shipping) shown on order cards and the order page, with color-coded bands and a profitability panel; PO and invoice totals are read from PDF text with pdf.js
- Profitability report by vendor, product, customer and order type, with a monthly trend
- UPS Ground Maps tool: a map of US counties colored by UPS Ground business days from an origin ZIP, built on the UPS Time in Transit API, with county shapes pre-projected using d3-geo so the browser needs no map library

## Templi CMS App (November – December 2026, part of the Templi Orders Engine)

The Templi CMS App is an in-house headless CMS that replaced Hygraph and Builder.io as the content source for the templi.com storefront. Jeffrey built the CMS inside the Templi Orders Engine, migrated all live content off both third-party platforms, and removed Hygraph from the storefront entirely. That removal touched 111 files and was urgent, because the old Hygraph project no longer existed and any fresh build would have failed.
Role: Full-stack Developer (built the headless CMS and led the migration; the team's Page Publisher SEO tool was built alongside it by teammates).
Stack: Next.js 15, React, TypeScript, Prisma, MongoDB, Google Cloud Storage, TipTap, CodeMirror, GraphCommerce (Next.js storefront), Magento 2 GraphQL Mesh, Incremental Static Regeneration (ISR).

Templi CMS App features:

- CMS projects with Schema, Models, Content and Settings tabs, modeled on Hygraph's split between schema and content
- Nine field types (text, rich text, number, boolean, date, enum, asset, reference and embedded model), with entry forms generated from the schema and server-side validation
- Asset uploads to Google Cloud Storage behind stable URLs that redirect to freshly signed links
- Per-project API keys and allowed origins, and a public read API with CORS for the storefront
- On the storefront, homepage rows (hero banner, brands, featured categories, reviews, socials) load from the CMS with ISR every 5 minutes, and a CMS outage skips a row instead of breaking the page
- A new /blog index on templi.com built from published Page Publisher posts, with hero images and on-demand revalidation

Templi CMS migration work by Jeffrey:

- Seeded CMS schemas that mirror the five Hygraph homepage row components field for field
- Migrated live Hygraph content and re-hosted every image on Templi's own Google Cloud Storage, so nothing depends on Hygraph anymore
- Imported 85 blog posts as drafts for review: 66 from Hygraph and 19 from Builder.io (scraped from the live rendered pages because no Builder API key was available), merging authors and skipping duplicates
- Removed Hygraph from the storefront: replaced service pages, footer and promo bar with static content, dropped Hygraph from the GraphQL Mesh, and added redirects

## Templi CRM App (September – December 2026, part of the Templi Orders Engine)

The Templi CRM App is the customer-relationship side of the Templi Orders Engine. It is in its planning and early-build stage. Shipped so far: a Companies directory with AI classification, a Customers area for managing customers' supplies and warehouse stock, and a CRM workspace where the team plans the full CRM against previews built from live order data.
Role: Full-stack Developer.
Stack: Next.js 15, TypeScript, Prisma, MongoDB, Anthropic Claude API (with the web search tool), Magento 2 REST, SF Express API.

Templi CRM App features:

- Companies directory built from Magento customers, with company names normalized so near-duplicates merge into one record, and a resumable background sync that picks up only new or changed customers after the first full run
- AI company classification: Claude, using its web search tool, labels each company by business type (restaurant, café, hospitality, manufacturing and so on) and writes a short reason a person can check; it runs on a schedule and on demand, with database locks
- Company pages showing members and order history
- Customers area: Magento customers and their supplies, warehouse stock linked to SF Express products, and a monthly usage chart comparing observed with expected consumption
- CRM planning workspace: a phased implementation plan of about 34 tickets with owners, statuses and threaded comments, so account managers and accounting can agree on the roadmap
- Live previews built from existing order data: customer health ("slipping" or "at risk" based on how overdue the next order is), lifetime value, progress against account-manager sales quotas, and a 90-day vendor scorecard for on-time shipping and delivery

## MedDigest LLC (2024)

A secure, professional online community platform for verified medical professionals.
Role: Full-stack WordPress Developer.
URL: https://meddigest.com
Stack: WordPress, WordPress Theme Development, WordPress Plugin Development,
BuddyBoss Plugin, PHP, CSS3, CI/CD, GitHub.

Built a HIPAA-conscious community platform where verified medical professionals
can exchange clinical and non-clinical ideas, discuss anonymized patient cases,
share research and clinical guidelines, network across specialties, and
collaborate on medical education and events. Implemented BuddyBoss for
community features including member profiles, groups, forums, and activity feeds.
Custom theme and plugin development handled the verification flow and
anonymization layer for case discussions.

## Templi (2023)

E-commerce and B2B Marketplace platform, optimized for performance and SEO.
Role: Front-end Developer.
URL: https://templi.com
Stack: React, TypeScript, NextJS, GraphQL, Magento2, Tailwind CSS, Jest, Docker, GitHub Actions, GCP, AWS.
I led the front-end development of Templi's marketplace platform, implementing performant SSR pages with Next.js, building GraphQL integrations with a Magento 2 backend, and maintaining a Tailwind-based design system across the platform.

## Hygraph (2022)

Hygraph is a next generation GraphQL-Native Federated Content Platform.
Role: Senior Full-stack Developer.
URL: https://hygraph.com
Stack: React, TypeScript, Node.js, Golang, GraphQL, Jest, Docker, Redis, PostgreSQL, AWS, GitHub.
I worked as a senior full-stack developer on Hygraph's content platform, building GraphQL federation features and React-based UI components. Also contributed to backend services in Golang and Node.js.

## CloudMonitor AI (2021)

Cloud resource monitoring app that monitors cloud consumption costs and identifies cost-saving opportunities across multi-cloud environments.
Role: Senior Full-stack Developer.
URL: https://cloudmonitor.ai
Stack: React, TypeScript, MobX, Material UI, .Net Core, MS SQL Server, Azure, Google Cloud, AWS, GitHub.
I built the front-end dashboard for CloudMonitor AI using React, TypeScript, and MobX, with data visualization of multi-cloud cost metrics across Azure, GCP, and AWS.

## The Plate (2021)

A mobile and web social media platform for cooks and users to share culinary recipes and experiences. Startup company.
Role: Senior Full-stack Developer.
URL: https://www.theplate.org
Stack: React Native, JavaScript, Jest, Symfony, MySQL, Docker, Firebase, Figma, GitHub.
I built the React Native mobile app and contributed to the Symfony PHP backend for this food social media startup, implementing real-time features using Firebase.

## InnoWell (2021)

A mental health and wellbeing tracking and consultation platform for patients, clinicians, and organizations.
Role: Senior Front-end Developer.
URL: https://vimeo.com/321655380
Stack: React, JavaScript, Jest, Material UI, GraphQL, Ruby on Rails, PostgreSQL, Docker, GitHub, Adobe XD.
I developed the front-end of InnoWell's clinical platform using React and GraphQL, working closely with the Ruby on Rails backend team to build patient tracking and consultation workflows.

## Starpay (2019)

A mobile wallet and multi-tier payment platform. Startup company.
Role: Senior Full-stack Developer.
URL: https://play.google.com/store/apps/details?id=ph.com.starpay.wallet
Stack: React, Angular, TypeScript, JavaScript, Node.js, Java, Spring Boot, MySQL, Docker, Firebase, AWS, GitLab.
I worked across the full stack on Starpay's payment platform, building React and Angular front-ends, Node.js microservices, and Java Spring Boot REST APIs for payment processing.

## Wells Fargo DMT (2015)

A task management and custom workflow supervision web application for Wells Fargo.
Role: Senior Full-stack Developer / Lead Developer.
URL: https://www.wellsfargo.com
Stack: JavaScript, jQuery, CSS3, Java/JEE, Java REST API, Spring Boot, MS SQL Server, SVN, MS Azure, Jenkins.
I led the full-stack development of an internal workflow and task management tool at Wells Fargo, building Java REST APIs and jQuery-based front-end interfaces.

## INFOR WS Security (2014)

Web services security layer for REST and SOAP APIs.
Role: Lead Full-stack Developer.
Stack: Java/JEE, Java REST API, Java SOAP, Spring, SVN.
I led the development of a security middleware layer for INFOR's enterprise REST and SOAP web services, implementing authentication, authorization, and request validation.

## INFOR B&P (2010)

A cost forecasting, budgeting and planning web application for enterprise finance teams.
Role: Lead Full-stack Developer.
URL: https://www.infor.com/solutions/financials/enterprise-performance-management
Stack: JavaScript, jQuery, CSS3, Java/JEE, Java SOAP API, Java Server Faces, Spring, Perl, Oracle DB, SVN.
I led full-stack development on INFOR's budgeting and planning module, building JSF-based UI components and Java SOAP services integrated with Oracle DB.

## Database Migrate (2009)

Database migration tool supporting Oracle, MS SQL Server, and MySQL.
Role: Software Developer.
Stack: Java, Spring, Spring DAO, SVN.
A Java-based ETL and migration tool I built to facilitate database migrations across Oracle, SQL Server, and MySQL for enterprise clients.

## EngageOne (2008)

In-demand document designing, management, delivery, and workflow supervision tool.
Role: Software Developer.
URL: https://www.pitneybowes.com/us
Stack: JavaScript, jQuery, CSS, Java/JEE, Java REST API, Struts 2, Spring, MySQL, MS SQL Server, Oracle DB, SVN.
I developed front-end and backend features for Pitney Bowes' EngageOne document management platform, building Struts 2 controllers and jQuery-based UI components.

## Solegy VOIP (2007)

Hosted VoIP infrastructure and software platform to quickly deploy and manage applications and back-office services.
Role: Junior Software Developer.
URL: https://download.cnet.com/developer/solegy/i-6289633
Stack: JavaScript, CSS, Java/JEE, Java REST API, Struts, MySQL, Oracle DB, CVS.
My first professional role. I built front-end components and Java REST APIs for Solegy's hosted VoIP platform.

---

# Personal and Side Projects

## React Native Uber Clone (2023)

My mobile native version of Uber. Uses GCP APIs for map-related functionalities.
Role: Mobile Developer.
URL: https://github.com/jeffrey-arias/my-uber-clone
Stack: React Native, Redux, JavaScript, Expo, Tailwind CSS, Google Cloud APIs, GitHub.
A personal project to sharpen React Native skills, implementing real-time maps, location tracking, and ride request flows using Google Maps and Directions APIs.

## Vanilla JS Webapp (2023)

Highlights that modern responsive applications can still be built using ES6 JavaScript, CSS3, and HTML5 with no external libraries or frameworks. Designed to maximize SEO compliance and performance.
Role: Front-end Developer.
URL: https://github.com/jeffrey-arias/my-vanilla-js-css-html
Stack: JavaScript (ES6), CSS3, HTML5, GitHub.
A deliberate exercise in building a full responsive web app with zero dependencies, demonstrating deep understanding of browser APIs, DOM manipulation, and CSS without any framework.

## React Jest Webapp (2023)

A reusable menu component written in TypeScript to highlight proper unit testing in Jest.
Role: Front-end Developer.
URL: https://github.com/jeffrey-arias/my-sapiaai-menu
Stack: React, TypeScript, Styled Components, Jest, Enzyme.
A focused project demonstrating TypeScript component design and comprehensive unit testing patterns using Jest and Enzyme.

## React GraphQL Pokedex (2021)

My own web app version of the famous Pokedex. Uses Apollo GraphQL to retrieve data from a public API.
Role: Front-end Developer.
URL: https://github.com/jeffrey-arias/pokedex-react-graphql
Stack: React, GraphQL, Apollo, Material UI, JavaScript, GitHub.
A personal GraphQL learning project — built a full Pokedex app consuming a public GraphQL API with Apollo Client, including search, filtering, and detailed Pokemon views.

## React NextJS Woof App (2020)

A responsive TypeScript app implementing server-side rendering through Next.js.
Role: Full-stack Developer.
URL: https://github.com/jeffrey-arias/nextjs-woof-app
Stack: React, TypeScript, Next.js, Material UI, Jest, Sequelize, Docker, PostgreSQL, GitHub.
A full-stack Next.js app built to explore SSR patterns, with a PostgreSQL backend via Sequelize and comprehensive Jest test coverage.

## React Redux XLS Merger (2018)

A React responsive web application that pulls data from a Java Spring Boot REST API and renders a multi-tier graphical interface. Also has an export to PDF function.
Role: Full-stack Developer.
URL: https://github.com/jeffrey-arias/xls-merger-react
Stack: React, Redux-Thunk, Material UI, JavaScript, Sass, Java, Spring Boot, GitHub.
A full-stack tool for merging and visualizing Excel data, with a React/Redux front-end consuming a Java Spring Boot API, including PDF export functionality.

## my-new-portfolio (2025)

Personal developer portfolio refactored from a Create React App class-component setup to a fully modern stack.
Role: Front-end Developer.
URL: https://jeffrey-arias.github.io/my-new-portfolio
Stack: React 18, Vite, Tailwind CSS v3, Context API, Framer Motion, GitHub Actions, GitHub Pages.
Ground-up refactor replacing jQuery, Bootstrap, and class components with React hooks, Context API for theming, Vite for builds, and automated GitHub Actions deployment.

## my-ai-portfolio (2025 – 2026)

A personal AI assistant powered by Retrieval-Augmented Generation (RAG).
Answers questions about Jeffrey Arias as a freelance engineer by indexing
his portfolio, LinkedIn, and personal knowledge base markdown files.
Role: AI Engineer and Full-stack Developer.
URL: https://github.com/jeffrey-arias/my-ai-portfolio
Stack: Python, FastAPI, LangGraph, ChromaDB, Vertex AI embeddings,
Anthropic Claude API, Playwright, BeautifulSoup, Next.js, React,
Tailwind CSS, TypeScript.

This project demonstrates a full RAG pipeline built from scratch:

- Web scraping of JavaScript-rendered pages with Playwright and BeautifulSoup
- Paragraph-aware text chunking with sentence fallback and overlap
- Vertex AI text embeddings stored in ChromaDB (local persistent mode, cosine similarity)
- A LangGraph retrieve-and-grade loop: Claude grades retrieved chunks for
  relevance with structured JSON output, and the graph retries once with a
  wider search if nothing relevant survives
- Streaming Server-Sent Events from FastAPI to a Next.js chat UI, with
  source citations attached to every answer
- Short per-session conversation memory
- Admin-protected API endpoints for re-indexing knowledge files, scraping
  URLs, and listing or removing indexed sources
- Planned: deployment of the backend to GCP Cloud Run and the frontend to
  Vercel with GitHub Actions CI/CD, plus an admin UI

The AI agent doesn't just retrieve and dump text — it grades retrieved
chunks for relevance, loops back if results are poor, then generates
a grounded answer with source attribution.

## my-pokedex-with-ai (2025)

A Pokémon GO–inspired Pokédex web app with an integrated AI assistant.
Built with React 18, Vite, Apollo Client, and GraphQL (graphql-pokeapi).
The UI matches the official Pokémon GO Pokédex palette — teal background,
white card cells, 4-column responsive grid, and monospace numbered sprites.

Features include:

- Live Pokémon search by name via GraphQL
- Detail modal with typewriter name animation and animated stat bars
- Type badges with accurate type color coding
- Responsive layout: 4 cols mobile → 8 cols desktop
- Professor Claude — an AI chat assistant powered by the Claude API,
  scoped strictly to Pokémon knowledge via a server-side system prompt
- Multi-turn conversation history (last 10 turns)
- Quick-prompt pills for common Pokémon questions
- Clear chat button and default chat height for good UX
- Backend API route deployed as a Vercel serverless function (api/chat.js)
- API key and system prompt live server-side — never exposed to the browser
- Deployed to Vercel with GitHub auto-deploy on push to main

Role: Full-stack Developer & AI Integrations Engineer
Live URL: https://my-pokedex-with-ai.vercel.app
GitHub: https://github.com/jeffrey-arias/my-pokedex-with-ai
Stack: React 18, Vite, Apollo Client v3, GraphQL, CSS Modules,
Vercel Serverless Functions, Anthropic Claude API, Vercel AI SDK
