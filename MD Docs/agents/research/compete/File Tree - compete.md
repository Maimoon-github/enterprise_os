# File Tree: compete

**Root Path:** `/enterprise_os/business-os/agents/research`

```
├── 📁 compete
│   ├── 📁 .github
│   │   └── 📁 workflows
│   │       └── ⚙️ pipeline.yml
│   ├── 📁 api
│   │   ├── 📁 routers
│   │   │   ├── 🐍 __init__.py
│   │   │   ├── 🐍 analytics.py
│   │   │   ├── 🐍 competitors.py
│   │   │   ├── 🐍 pipeline.py
│   │   │   ├── 🐍 reports.py
│   │   │   └── 🐍 signals.py
│   │   ├── 🐍 __init__.py
│   │   ├── 🐍 db.py
│   │   ├── 🐍 deps.py
│   │   ├── 🐍 main.py
│   │   ├── 🐍 repository.py
│   │   └── 🐍 schemas.py
│   ├── 📁 blog
│   │   └── 📄 watching-the-competition.mdx
│   ├── 📁 config
│   │   └── ⚙️ competitors.yaml
│   ├── 📁 docs
│   │   ├── 📁 adr
│   │   │   ├── 📝 0001-duckdb-over-postgres.md
│   │   │   ├── 📝 0002-snapshot-diffing.md
│   │   │   ├── 📝 0003-deterministic-pipeline.md
│   │   │   └── 📝 0004-static-snapshot-deploy.md
│   │   ├── 📁 screenshots
│   │   │   ├── 🖼️ changes-light.png
│   │   │   ├── 🖼️ competitor-dark.png
│   │   │   ├── 🖼️ overview-dark.png
│   │   │   ├── 🖼️ overview-light.png
│   │   │   ├── 🖼️ overview-mobile-dark.png
│   │   │   ├── 🖼️ reports-dark.png
│   │   │   └── 🖼️ settings-light.png
│   │   ├── 📝 AGENTS.md
│   │   ├── 📝 ARCHITECTURE.md
│   │   ├── 📝 DATA_MODEL.md
│   │   ├── 📝 DEPLOYMENT.md
│   │   ├── 📝 ROADMAP.md
│   │   └── 📝 RUNBOOK.md
│   ├── 📁 pipeline
│   │   ├── 📁 collect
│   │   │   ├── 🐍 __init__.py
│   │   │   ├── 🐍 base.py
│   │   │   ├── 🐍 dispatch.py
│   │   │   ├── 🐍 dynamic.py
│   │   │   ├── 🐍 jobs.py
│   │   │   ├── 🐍 rss.py
│   │   │   └── 🐍 static.py
│   │   ├── 📁 detect
│   │   │   ├── 🐍 __init__.py
│   │   │   └── 🐍 change.py
│   │   ├── 📁 extract
│   │   │   ├── 🐍 __init__.py
│   │   │   ├── 🐍 embeddings.py
│   │   │   ├── 🐍 llm.py
│   │   │   └── 🐍 runner.py
│   │   ├── 📁 report
│   │   │   ├── 🐍 __init__.py
│   │   │   ├── 🐍 alerts.py
│   │   │   ├── 🐍 generate.py
│   │   │   └── 🐍 pdf.py
│   │   ├── 📁 storage
│   │   │   ├── 🐍 __init__.py
│   │   │   ├── 🐍 duckdb_store.py
│   │   │   └── 🐍 parquet_store.py
│   │   ├── 🐍 __init__.py
│   │   ├── 🐍 cli.py
│   │   ├── 🐍 config.py
│   │   ├── 🐍 logging_setup.py
│   │   ├── 🐍 schemas.py
│   │   └── 🐍 transform.py
│   ├── 📁 scripts
│   │   ├── 🐍 demo.py
│   │   ├── 🐍 export_static_data.py
│   │   ├── 🐍 inspect_marts.py
│   │   ├── 🐍 screenshots.py
│   │   └── 🐍 seed_demo.py
│   ├── 📁 tests
│   │   ├── 🐍 __init__.py
│   │   ├── 🐍 test_api.py
│   │   ├── 🐍 test_collect_base.py
│   │   ├── 🐍 test_collect_sources.py
│   │   ├── 🐍 test_extract.py
│   │   ├── 🐍 test_report.py
│   │   ├── 🐍 test_schemas.py
│   │   └── 🐍 test_storage.py
│   ├── 📁 warehouse
│   │   └── 📁 dbt
│   │       ├── 📁 models
│   │       │   ├── 📁 marts
│   │       │   │   ├── ⚙️ _marts.yml
│   │       │   │   ├── 📄 agg_weekly_competitor.sql
│   │       │   │   ├── 📄 dim_competitors.sql
│   │       │   │   ├── 📄 fct_changes.sql
│   │       │   │   ├── 📄 fct_hiring.sql
│   │       │   │   ├── 📄 fct_pricing_history.sql
│   │       │   │   └── 📄 fct_signal_duplicates.sql
│   │       │   └── 📁 staging
│   │       │       ├── ⚙️ _sources.yml
│   │       │       ├── ⚙️ _staging.yml
│   │       │       ├── 📄 stg_changes.sql
│   │       │       ├── 📄 stg_competitors.sql
│   │       │       ├── 📄 stg_raw_pages.sql
│   │       │       └── 📄 stg_signals.sql
│   │       ├── ⚙️ .gitkeep
│   │       ├── ⚙️ .user.yml
│   │       ├── ⚙️ dbt_project.yml
│   │       └── ⚙️ profiles.yml
│   ├── 📁 web
│   │   ├── 📁 docs
│   │   │   └── 📁 screenshots
│   │   │       ├── 🖼️ dashboard-dark.png
│   │   │       ├── 🖼️ dashboard-light.png
│   │   │       ├── 🖼️ docs-dark.png
│   │   │       ├── 🖼️ docs-light.png
│   │   │       ├── 🖼️ landing-dark.jpg
│   │   │       ├── 🖼️ landing-light.jpg
│   │   │       ├── 🖼️ landing-mobile-dark.jpg
│   │   │       ├── 🖼️ landing-mobile-light.jpg
│   │   │       ├── 🖼️ settings-dark.png
│   │   │       └── 🖼️ settings-light.png
│   │   ├── 📁 public
│   │   │   ├── 📁 api-static
│   │   │   │   ├── 📁 competitors
│   │   │   │   │   ├── 📁 anthropic
│   │   │   │   │   │   ├── ⚙️ cadence.json
│   │   │   │   │   │   ├── ⚙️ hiring.json
│   │   │   │   │   │   └── ⚙️ pricing-history.json
│   │   │   │   │   ├── 📁 cohere
│   │   │   │   │   │   ├── ⚙️ cadence.json
│   │   │   │   │   │   ├── ⚙️ hiring.json
│   │   │   │   │   │   └── ⚙️ pricing-history.json
│   │   │   │   │   ├── 📁 google-deepmind
│   │   │   │   │   │   ├── ⚙️ cadence.json
│   │   │   │   │   │   ├── ⚙️ hiring.json
│   │   │   │   │   │   └── ⚙️ pricing-history.json
│   │   │   │   │   ├── 📁 mistral
│   │   │   │   │   │   ├── ⚙️ cadence.json
│   │   │   │   │   │   ├── ⚙️ hiring.json
│   │   │   │   │   │   └── ⚙️ pricing-history.json
│   │   │   │   │   ├── 📁 openai
│   │   │   │   │   │   ├── ⚙️ cadence.json
│   │   │   │   │   │   ├── ⚙️ hiring.json
│   │   │   │   │   │   └── ⚙️ pricing-history.json
│   │   │   │   │   ├── ⚙️ anthropic.json
│   │   │   │   │   ├── ⚙️ cohere.json
│   │   │   │   │   ├── ⚙️ google-deepmind.json
│   │   │   │   │   ├── ⚙️ mistral.json
│   │   │   │   │   └── ⚙️ openai.json
│   │   │   │   ├── 📁 reports
│   │   │   │   │   ├── ⚙️ report-2026-05-25.json
│   │   │   │   │   ├── 📕 report-2026-05-25.pdf
│   │   │   │   │   ├── ⚙️ report-2026-06-01.json
│   │   │   │   │   └── 📕 report-2026-06-01.pdf
│   │   │   │   ├── ⚙️ changes.json
│   │   │   │   ├── ⚙️ competitors.json
│   │   │   │   ├── ⚙️ overview.json
│   │   │   │   ├── ⚙️ reports.json
│   │   │   │   └── ⚙️ signals.json
│   │   │   ├── 📁 textures
│   │   │   │   ├── 🖼️ grain.svg
│   │   │   │   ├── 🖼️ mesh-ink.svg
│   │   │   │   └── 🖼️ mesh-lime.svg
│   │   │   ├── 🖼️ compete-logo.jpg
│   │   │   ├── 🖼️ compete-logo.svg
│   │   │   ├── 🖼️ compete-logo1.svg
│   │   │   ├── 📄 favicon.ico
│   │   │   ├── 🖼️ footerBackground.jpg
│   │   │   └── 🖼️ heroBackground.jpg
│   │   ├── 📁 scripts
│   │   │   ├── 🐍 shoot.py
│   │   │   └── 🐍 shoot_responsive.py
│   │   ├── 📁 src
│   │   │   ├── 📁 app
│   │   │   │   ├── 📁 (dashboard)
│   │   │   │   │   ├── 📁 changes
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 competitors
│   │   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   │   ├── 📄 competitor-detail.tsx
│   │   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 dashboard
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 reports
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 settings
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 signals
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   └── 📄 layout.tsx
│   │   │   │   ├── 📁 docs
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 notes
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📄 error.tsx
│   │   │   │   ├── 📄 global-error.tsx
│   │   │   │   ├── 🎨 globals.css
│   │   │   │   ├── 📄 layout.tsx
│   │   │   │   ├── 📄 not-found.tsx
│   │   │   │   └── 📄 page.tsx
│   │   │   ├── 📁 components
│   │   │   │   ├── 📁 docs
│   │   │   │   │   └── 📄 docs-toc.tsx
│   │   │   │   ├── 📁 landing
│   │   │   │   │   ├── 📄 count-up.tsx
│   │   │   │   │   ├── 📄 cta.tsx
│   │   │   │   │   ├── 📄 features.tsx
│   │   │   │   │   ├── 📄 hero.tsx
│   │   │   │   │   ├── 📄 how-it-works.tsx
│   │   │   │   │   ├── 📄 landing-footer.tsx
│   │   │   │   │   ├── 📄 landing-nav.tsx
│   │   │   │   │   ├── 📄 live-signal-feed.tsx
│   │   │   │   │   ├── 📄 logo-strip.tsx
│   │   │   │   │   ├── 📄 marquee.tsx
│   │   │   │   │   ├── 📄 prefetch-dashboard.tsx
│   │   │   │   │   ├── 📄 reveal.tsx
│   │   │   │   │   ├── 📄 section-header.tsx
│   │   │   │   │   ├── 📄 signals-showcase.tsx
│   │   │   │   │   └── 📄 texture.tsx
│   │   │   │   ├── 📁 ui
│   │   │   │   │   ├── 📄 badge.tsx
│   │   │   │   │   ├── 📄 button.tsx
│   │   │   │   │   ├── 📄 card.tsx
│   │   │   │   │   ├── 📄 dialog.tsx
│   │   │   │   │   ├── 📄 dropdown-menu.tsx
│   │   │   │   │   ├── 📄 input.tsx
│   │   │   │   │   ├── 📄 label.tsx
│   │   │   │   │   ├── 📄 select.tsx
│   │   │   │   │   ├── 📄 skeleton.tsx
│   │   │   │   │   ├── 📄 switch.tsx
│   │   │   │   │   └── 📄 tabs.tsx
│   │   │   │   ├── 📄 app-shell.tsx
│   │   │   │   ├── 📄 async-state.tsx
│   │   │   │   ├── 📄 brand-logos.tsx
│   │   │   │   ├── 📄 chart-card.tsx
│   │   │   │   ├── 📄 charts.tsx
│   │   │   │   ├── 📄 competitor-avatar.tsx
│   │   │   │   ├── 📄 competitor-form-dialog.tsx
│   │   │   │   ├── 📄 data-table.tsx
│   │   │   │   ├── 📄 empty-state.tsx
│   │   │   │   ├── 📄 markdown.tsx
│   │   │   │   ├── 📄 page-header.tsx
│   │   │   │   ├── 📄 page-transition.tsx
│   │   │   │   ├── 📄 providers.tsx
│   │   │   │   ├── 📄 relative-time.tsx
│   │   │   │   ├── 📄 run-pipeline-button.tsx
│   │   │   │   ├── 📄 signal-badge.tsx
│   │   │   │   ├── 📄 signal-card.tsx
│   │   │   │   ├── 📄 significance.tsx
│   │   │   │   ├── 📄 stat-card.tsx
│   │   │   │   ├── 📄 theme-toggle.tsx
│   │   │   │   └── 📄 timeline.tsx
│   │   │   └── 📁 lib
│   │   │       ├── 📄 api.ts
│   │   │       ├── 📄 hooks.ts
│   │   │       ├── 📄 signal-meta.tsx
│   │   │       ├── 📄 static-store.ts
│   │   │       ├── 📄 types.ts
│   │   │       └── 📄 utils.ts
│   │   ├── ⚙️ .env.example
│   │   ├── ⚙️ .eslintrc.json
│   │   ├── ⚙️ .prettierrc
│   │   ├── 📄 next-env.d.ts
│   │   ├── 📄 next.config.mjs
│   │   ├── ⚙️ package-lock.json
│   │   ├── ⚙️ package.json
│   │   ├── 📄 postcss.config.mjs
│   │   ├── 📄 tailwind.config.ts
│   │   ├── ⚙️ tsconfig.json
│   │   └── ⚙️ vercel.json
│   ├── ⚙️ .env.example
│   ├── ⚙️ .gitignore
│   ├── 📝 CONTRIBUTING.md
│   ├── 📄 LICENSE
│   ├── 📄 Makefile
│   ├── 📝 README.md
│   ├── ⚙️ pyproject.toml
│   └── 📄 uv.lock
├── ⚙️ .gitkeep
└── 📝 README.md
```

---