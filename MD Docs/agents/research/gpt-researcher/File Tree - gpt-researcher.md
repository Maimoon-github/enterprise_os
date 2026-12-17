# File Tree: gpt-researcher

**Root Path:** `/enterprise_os/business-os/agents/research`

```
├── 📁 gpt-researcher
│   ├── 📁 .claude
│   │   ├── 📁 references
│   │   │   ├── 📝 adding-features.md
│   │   │   ├── 📝 advanced-patterns.md
│   │   │   ├── 📝 api-reference.md
│   │   │   ├── 📝 architecture.md
│   │   │   ├── 📝 components.md
│   │   │   ├── 📝 config-reference.md
│   │   │   ├── 📝 deep-research.md
│   │   │   ├── 📝 flows.md
│   │   │   ├── 📝 mcp.md
│   │   │   ├── 📝 multi-agents.md
│   │   │   ├── 📝 prompts.md
│   │   │   └── 📝 retrievers.md
│   │   └── 📝 SKILL.md
│   ├── 📁 .codex-plugin
│   │   └── ⚙️ plugin.json
│   ├── 📁 .github
│   │   ├── 📁 ISSUE_TEMPLATE
│   │   │   ├── 📝 bug_report.md
│   │   │   └── 📝 feature_request.md
│   │   ├── 📁 workflows
│   │   │   ├── ⚙️ docker-build.yml
│   │   │   ├── ⚙️ docker-publish.yml
│   │   │   ├── ⚙️ llm-costs.yml
│   │   │   ├── ⚙️ plugin-quality-gate.yml
│   │   │   └── ⚙️ tests.yml
│   │   └── ⚙️ dependabot.yml
│   ├── 📁 backend
│   │   ├── 📁 chat
│   │   │   ├── 🐍 __init__.py
│   │   │   └── 🐍 chat.py
│   │   ├── 📁 memory
│   │   │   ├── 🐍 __init__.py
│   │   │   ├── 🐍 draft.py
│   │   │   └── 🐍 research.py
│   │   ├── 📁 report_type
│   │   │   ├── 📁 basic_report
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 basic_report.py
│   │   │   ├── 📁 deep_research
│   │   │   │   ├── 📝 README.md
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   ├── 🐍 example.py
│   │   │   │   └── 🐍 main.py
│   │   │   ├── 📁 detailed_report
│   │   │   │   ├── 📝 README.md
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 detailed_report.py
│   │   │   └── 🐍 __init__.py
│   │   ├── 📁 server
│   │   │   ├── 🐍 __init__.py
│   │   │   ├── 🐍 agent_discovery.py
│   │   │   ├── 🐍 app.py
│   │   │   ├── 🐍 logging_config.py
│   │   │   ├── 🐍 multi_agent_runner.py
│   │   │   ├── 🐍 report_store.py
│   │   │   ├── 🐍 server_utils.py
│   │   │   └── 🐍 websocket_manager.py
│   │   ├── 📁 styles
│   │   │   └── 🎨 pdf_styles.css
│   │   ├── 🐳 Dockerfile
│   │   ├── 📄 Procfile
│   │   ├── 🐍 __init__.py
│   │   ├── 📄 requirements.txt
│   │   ├── 🐍 run_server.py
│   │   ├── 📄 runtime.txt
│   │   └── 🐍 utils.py
│   ├── 📁 deep_agents
│   │   ├── 📁 benchmark_data
│   │   │   ├── 📁 internal_docs
│   │   │   │   ├── 📁 board
│   │   │   │   │   ├── 📕 board_memo_2026_strategy.pdf
│   │   │   │   │   └── 📝 board_minutes_2024_06.md
│   │   │   │   ├── 📁 engineering
│   │   │   │   │   ├── 📝 oncall_rotation.md
│   │   │   │   │   ├── 📝 simulation_cluster_usage.md
│   │   │   │   │   └── 📝 veltrixos_release_notes_5_0_beta.md
│   │   │   │   ├── 📁 finance
│   │   │   │   │   ├── 📝 erp_migration_notes.md
│   │   │   │   │   └── 📝 expense_policy.md
│   │   │   │   ├── 📁 hr
│   │   │   │   │   ├── 📝 annual_leave_faq.md
│   │   │   │   │   ├── 📝 onboarding_checklist.md
│   │   │   │   │   └── 📝 remote_work_policy.md
│   │   │   │   ├── 📁 it
│   │   │   │   │   ├── 📝 access_review_2026.md
│   │   │   │   │   ├── 📝 incident_process.md
│   │   │   │   │   └── 📝 laptop_runbook.md
│   │   │   │   ├── 📁 legal
│   │   │   │   │   └── 📝 dpa_template_notes.md
│   │   │   │   ├── 📁 marketing
│   │   │   │   │   ├── 📝 brand_guidelines.md
│   │   │   │   │   ├── 📝 event_calendar_2026.md
│   │   │   │   │   └── 📝 website_faq_draft.md
│   │   │   │   ├── 📁 ops
│   │   │   │   │   ├── 📁 archive
│   │   │   │   │   │   ├── 📕 q1_2024_ops_report.pdf
│   │   │   │   │   │   └── 📕 q1_2025_ops_report.pdf
│   │   │   │   │   ├── 📕 q1_2026_ops_report.pdf
│   │   │   │   │   ├── 📝 site_commissioning_playbook.md
│   │   │   │   │   └── 📝 warehouse_safety_bulletin_march2026.md
│   │   │   │   ├── 📁 product
│   │   │   │   │   ├── 📁 archive
│   │   │   │   │   │   └── 📝 vlx500_concept_2025_superseded.md
│   │   │   │   │   └── 📘 vlx500_product_brief.docx
│   │   │   │   ├── 📁 sales
│   │   │   │   │   ├── 📝 customer_reference_program.md
│   │   │   │   │   └── 📝 discount_approval_matrix.md
│   │   │   │   └── 📝 company_overview.md
│   │   │   ├── 📁 internal_docs_src
│   │   │   │   ├── 📝 board_memo_2026_strategy.md
│   │   │   │   ├── 📝 company_overview.md
│   │   │   │   ├── 📝 q1_2026_ops_report.md
│   │   │   │   └── 📝 vlx500_product_brief.md
│   │   │   └── 🐍 build_corpus.py
│   │   ├── 📁 benchmark_results
│   │   │   ├── 📁 drb
│   │   │   │   ├── 📄 baseline-tavily-deepagent_fact_result.txt
│   │   │   │   ├── 📄 baseline-tavily-deepagent_race_result.txt
│   │   │   │   ├── 📄 gptr-deepagent_fact_result.txt
│   │   │   │   └── 📄 gptr-deepagent_race_result.txt
│   │   │   ├── ⚙️ baseline_files_check.json
│   │   │   ├── ⚙️ breadth_2026-07-04_22-39-24.json
│   │   │   ├── ⚙️ breadth_2026-07-04_22-44-58.json
│   │   │   ├── ⚙️ frames_2026-07-04_13-35-12_n20.json
│   │   │   ├── ⚙️ frames_2026-07-04_14-38-19_n20.json
│   │   │   ├── ⚙️ frames_2026-07-04_14-43-11_n20.json
│   │   │   ├── ⚙️ hybrid_2026-07-04_22-06-28.json
│   │   │   ├── ⚙️ hybrid_2026-07-04_22-16-55.json
│   │   │   ├── ⚙️ hybrid_2026-07-04_22-22-39.json
│   │   │   ├── ⚙️ hybrid_2026-07-05_14-29-57.json
│   │   │   ├── ⚙️ hybrid_2026-07-05_14-37-31.json
│   │   │   ├── ⚙️ hybrid_2026-07-05_14-43-50.json
│   │   │   ├── ⚙️ recency_2026-07-04_18-54-47.json
│   │   │   ├── ⚙️ recency_2026-07-04_19-10-24.json
│   │   │   ├── ⚙️ recency_2026-07-04_22-11-41.json
│   │   │   ├── ⚙️ reports_2026-07-04_14-33-21_n8.json
│   │   │   ├── ⚙️ simpleqa_2026-07-04_12-44-58_n2.json
│   │   │   ├── ⚙️ simpleqa_2026-07-04_13-07-09_n30.json
│   │   │   ├── ⚙️ simpleqa_2026-07-04_13-55-24_n30.json
│   │   │   ├── ⚙️ simpleqa_2026-07-04_14-19-50_n30.json
│   │   │   └── ⚙️ simpleqa_2026-07-04_14-40-49_n30.json
│   │   ├── 📝 BENCHMARK.md
│   │   ├── 📝 README.md
│   │   ├── 📝 SHARE_SUMMARY.md
│   │   ├── 🐍 __init__.py
│   │   ├── 🐍 agent.py
│   │   ├── 🐍 benchmark.py
│   │   ├── 🐍 breadth_benchmark.py
│   │   ├── 🐍 drb_generate.py
│   │   ├── 📄 drb_harness.patch
│   │   ├── 🐍 hybrid_benchmark.py
│   │   ├── 🐍 main.py
│   │   ├── 🐍 recency_benchmark.py
│   │   ├── 🐍 report_benchmark.py
│   │   ├── 📄 requirements.txt
│   │   ├── ⚙️ task.json
│   │   └── 🐍 tools.py
│   ├── 📁 docs
│   │   ├── 📁 blog
│   │   │   ├── 📁 2023-09-22-gpt-researcher
│   │   │   │   ├── 🖼️ architecture.png
│   │   │   │   ├── 📝 index.md
│   │   │   │   └── 🖼️ planner.jpeg
│   │   │   ├── 📁 2023-11-12-openai-assistant
│   │   │   │   ├── 🖼️ diagram-1.png
│   │   │   │   ├── 🖼️ diagram-assistant.jpeg
│   │   │   │   └── 📝 index.md
│   │   │   ├── 📁 2024-05-19-gptr-langgraph
│   │   │   │   ├── 🖼️ architecture.jpeg
│   │   │   │   ├── 🖼️ blog-langgraph.jpeg
│   │   │   │   └── 📝 index.md
│   │   │   ├── 📁 2024-09-7-hybrid-research
│   │   │   │   ├── 🖼️ gptr-hybrid.png
│   │   │   │   └── 📝 index.md
│   │   │   ├── 📁 2025-02-26-deep-research
│   │   │   │   └── 📝 index.md
│   │   │   ├── 📁 2025-03-10-stepping-into-the-story
│   │   │   │   └── 📝 index.md
│   │   │   ├── 📁 2026-03-03-gpt-researcher-ag2
│   │   │   │   ├── 📁 img
│   │   │   │   │   ├── 🖼️ gpt-researcher-ag2.webp
│   │   │   │   │   └── 🖼️ pipeline.webp
│   │   │   │   └── 📝 index.md
│   │   │   └── ⚙️ authors.yml
│   │   ├── 📁 discord-bot
│   │   │   ├── 📁 commands
│   │   │   │   └── 📄 ask.js
│   │   │   ├── 🐳 Dockerfile
│   │   │   ├── 📄 Dockerfile.dev
│   │   │   ├── 📄 deploy-commands.js
│   │   │   ├── 📄 gptr-webhook.js
│   │   │   ├── 📄 index.js
│   │   │   ├── ⚙️ package.json
│   │   │   └── 📄 server.js
│   │   ├── 📁 docs
│   │   │   ├── 📁 examples
│   │   │   │   ├── 🐍 custom_prompt.py
│   │   │   │   ├── 📝 detailed_report.md
│   │   │   │   ├── 📄 examples.ipynb
│   │   │   │   ├── 📝 examples.md
│   │   │   │   ├── 📝 hybrid_research.md
│   │   │   │   ├── 📄 pip-run.ipynb
│   │   │   │   ├── 🐍 sample_report.py
│   │   │   │   └── 🐍 sample_sources_only.py
│   │   │   ├── 📁 gpt-researcher
│   │   │   │   ├── 📁 context
│   │   │   │   │   ├── 📁 img
│   │   │   │   │   │   ├── 🖼️ gptr-hybrid.png
│   │   │   │   │   │   ├── 🖼️ nextjs-filter-by-domain.JPG
│   │   │   │   │   │   └── 🖼️ vanilla-filter-by-domains.png
│   │   │   │   │   ├── 📝 azure-storage.md
│   │   │   │   │   ├── 📝 data-ingestion.md
│   │   │   │   │   ├── 📝 filtering-by-domain.md
│   │   │   │   │   ├── 📝 local-docs.md
│   │   │   │   │   ├── 📝 tailored-research.md
│   │   │   │   │   └── 📝 vector-stores.md
│   │   │   │   ├── 📁 frontend
│   │   │   │   │   ├── 📁 img
│   │   │   │   │   │   ├── 🖼️ bot-permissions.png
│   │   │   │   │   │   └── 🖼️ oath2-url-generator.png
│   │   │   │   │   ├── 📝 discord-bot.md
│   │   │   │   │   ├── 📝 embed-script.md
│   │   │   │   │   ├── 📝 introduction.md
│   │   │   │   │   ├── 📝 nextjs-frontend.md
│   │   │   │   │   ├── 📝 react-package.md
│   │   │   │   │   ├── 📝 vanilla-js-frontend.md
│   │   │   │   │   └── 📝 visualizing-websockets.md
│   │   │   │   ├── 📁 getting-started
│   │   │   │   │   ├── 📝 cli.md
│   │   │   │   │   ├── 📝 deploy-on-render.md
│   │   │   │   │   ├── 📝 getting-started-with-docker.md
│   │   │   │   │   ├── 📝 getting-started.md
│   │   │   │   │   ├── 📝 how-to-choose.md
│   │   │   │   │   ├── 📝 introduction.md
│   │   │   │   │   └── 📝 linux-deployment.md
│   │   │   │   ├── 📁 gptr
│   │   │   │   │   ├── 📁 img
│   │   │   │   │   │   └── 🖼️ context-filter-results.png
│   │   │   │   │   ├── 📝 ai-development.md
│   │   │   │   │   ├── 📝 automated-tests.md
│   │   │   │   │   ├── 📝 claude-skill.md
│   │   │   │   │   ├── 📝 config.md
│   │   │   │   │   ├── 📝 context-filter.md
│   │   │   │   │   ├── 📝 deep_research.md
│   │   │   │   │   ├── 📝 example.md
│   │   │   │   │   ├── 📝 image_generation.md
│   │   │   │   │   ├── 📝 npm-package.md
│   │   │   │   │   ├── 📝 pip-package.md
│   │   │   │   │   ├── 📝 querying-the-backend.md
│   │   │   │   │   ├── 📝 scraping.md
│   │   │   │   │   └── 📝 troubleshooting.md
│   │   │   │   ├── 📁 handling-logs
│   │   │   │   │   ├── 📝 all-about-logs.md
│   │   │   │   │   ├── 📝 langsmith-logs.md
│   │   │   │   │   ├── 🖼️ langsmith.png
│   │   │   │   │   ├── 📝 research-observer.md
│   │   │   │   │   └── 📝 simple-logs-example.md
│   │   │   │   ├── 📁 llms
│   │   │   │   │   ├── 📝 llms.md
│   │   │   │   │   ├── 📝 running-with-azure.md
│   │   │   │   │   ├── 📝 running-with-ollama.md
│   │   │   │   │   ├── 📝 supported-llms.md
│   │   │   │   │   └── 📝 testing-your-llm.md
│   │   │   │   ├── 📁 mcp-server
│   │   │   │   │   ├── 📝 advanced-usage.md
│   │   │   │   │   ├── 📝 claude-integration.md
│   │   │   │   │   └── 📝 getting-started.md
│   │   │   │   ├── 📁 multi_agents
│   │   │   │   │   ├── 📝 ag2.md
│   │   │   │   │   ├── 📝 deepagents.md
│   │   │   │   │   └── 📝 langgraph.md
│   │   │   │   ├── 📁 retrievers
│   │   │   │   │   └── 📄 mcp-configs.mdx
│   │   │   │   └── 📁 search-engines
│   │   │   │       ├── 📝 retriever-plugins.md
│   │   │   │       ├── 📝 search-engines.md
│   │   │   │       └── 📝 test-your-retriever.md
│   │   │   ├── 📁 proposals
│   │   │   │   ├── 📝 adaptive-deep-research.md
│   │   │   │   ├── 📝 high-quality-content-scraping-architecture.md
│   │   │   │   ├── 📝 local-server-deployment-guide.md
│   │   │   │   └── 📝 social-media-data-acquisition.md
│   │   │   ├── 📁 reference
│   │   │   │   ├── 📁 config
│   │   │   │   │   ├── 📝 config.md
│   │   │   │   │   └── 📝 singleton.md
│   │   │   │   ├── 📁 processing
│   │   │   │   │   ├── 📝 html.md
│   │   │   │   │   └── 📝 text.md
│   │   │   │   └── ⚙️ sidebar.json
│   │   │   ├── 📝 contribute.md
│   │   │   ├── 📝 faq.md
│   │   │   ├── 📝 roadmap.md
│   │   │   └── 📝 welcome.md
│   │   ├── 📁 npm
│   │   │   ├── 📝 Readme.md
│   │   │   ├── 📄 index.js
│   │   │   └── ⚙️ package.json
│   │   ├── 📁 src
│   │   │   ├── 📁 css
│   │   │   │   └── 🎨 custom.css
│   │   │   └── 📁 pages
│   │   │       ├── 📄 index.js
│   │   │       └── 🎨 index.module.css
│   │   ├── 📁 static
│   │   │   ├── 📁 img
│   │   │   │   ├── 🖼️ ag2-pipeline.webp
│   │   │   │   ├── 🖼️ architecture.png
│   │   │   │   ├── 🖼️ banner1.jpg
│   │   │   │   ├── 🖼️ examples.png
│   │   │   │   ├── 🖼️ gptr-logo-black.png
│   │   │   │   ├── 🖼️ gptr-logo-tile.png
│   │   │   │   ├── 🖼️ gptr-logo-white.png
│   │   │   │   ├── 🖼️ gptr-logo.png
│   │   │   │   └── 🖼️ multi-agent.png
│   │   │   ├── ⚙️ .nojekyll
│   │   │   └── 📄 CNAME
│   │   ├── 📄 CNAME
│   │   ├── 📝 README.md
│   │   ├── 📄 babel.config.js
│   │   ├── 📄 docusaurus.config.mjs
│   │   ├── ⚙️ package.json
│   │   ├── ⚙️ pydoc-markdown.yml
│   │   └── 📄 sidebars.js
│   ├── 📁 evals
│   │   ├── 📁 context_filter
│   │   │   ├── 📁 results
│   │   │   │   ├── ⚙️ pairwise_jev_vs_none.json
│   │   │   │   ├── ⚙️ runs.json
│   │   │   │   ├── ⚙️ scored_vs_embeddings.json
│   │   │   │   ├── ⚙️ scored_vs_embeddings_bm25_bm25_rel_bm25_wide_none_capped.json
│   │   │   │   ├── ⚙️ scored_vs_embeddings_jev_broad.json
│   │   │   │   ├── ⚙️ scored_vs_embeddings_jev_large_jev_wide.json
│   │   │   │   ├── ⚙️ scored_vs_none_bm25_bm25_rel_bm25_wide_none_capped.json
│   │   │   │   ├── ⚙️ scored_vs_none_jev_broad.json
│   │   │   │   ├── ⚙️ scored_vs_none_jev_jev_large_jev_wide_embeddings.json
│   │   │   │   ├── ⚙️ summary_vs_embeddings.json
│   │   │   │   ├── ⚙️ summary_vs_embeddings_bm25_bm25_rel_bm25_wide_none_capped.json
│   │   │   │   ├── ⚙️ summary_vs_embeddings_jev_broad.json
│   │   │   │   ├── ⚙️ summary_vs_embeddings_jev_large_jev_wide.json
│   │   │   │   ├── ⚙️ summary_vs_none_bm25_bm25_rel_bm25_wide_none_capped.json
│   │   │   │   ├── ⚙️ summary_vs_none_jev_broad.json
│   │   │   │   └── ⚙️ summary_vs_none_jev_jev_large_jev_wide_embeddings.json
│   │   │   ├── 📝 README.md
│   │   │   ├── 🐍 __init__.py
│   │   │   ├── 🐍 collect.py
│   │   │   ├── 🐍 judge.py
│   │   │   ├── ⚙️ queries.json
│   │   │   ├── 🐍 replay.py
│   │   │   └── 🖼️ results.png
│   │   ├── 📁 hallucination_eval
│   │   │   ├── 📁 inputs
│   │   │   │   └── 📄 search_queries.jsonl
│   │   │   ├── 📁 results
│   │   │   │   ├── ⚙️ aggregate_results.json
│   │   │   │   └── 📄 evaluation_records.jsonl
│   │   │   ├── 🐍 evaluate.py
│   │   │   ├── 📄 requirements.txt
│   │   │   └── 🐍 run_eval.py
│   │   ├── 📁 quality_eval
│   │   │   ├── 📁 fixtures
│   │   │   │   └── ⚙️ perturbation_fixtures.json
│   │   │   ├── 📝 README.md
│   │   │   ├── 🐍 __init__.py
│   │   │   ├── 🐍 base.py
│   │   │   ├── 🐍 benchmark.py
│   │   │   ├── 🐍 metrics.py
│   │   │   ├── 🐍 perturbation.py
│   │   │   ├── 📄 requirements.txt
│   │   │   ├── 🐍 run_eval.py
│   │   │   └── 🐍 suite.py
│   │   ├── 📁 simple_evals
│   │   │   ├── 📁 logs
│   │   │   │   ├── ⚙️ .gitkeep
│   │   │   │   ├── 📝 README.md
│   │   │   │   ├── 📄 SimpleQA Eval 100 Problems 2-22-25.txt
│   │   │   │   └── 📄 eval_2026-05-29_19-03-20_n3.jsonl
│   │   │   ├── 📁 problems
│   │   │   │   └── 📄 Simple QA Test Set.csv
│   │   │   ├── ⚙️ .gitignore
│   │   │   ├── 🐍 __init__.py
│   │   │   ├── ⚙️ example_output.json
│   │   │   ├── 📄 requirements.txt
│   │   │   ├── 🐍 run_eval.py
│   │   │   └── 🐍 simpleqa_eval.py
│   │   ├── 📝 README.md
│   │   └── 🐍 __init__.py
│   ├── 📁 frontend
│   │   ├── 📁 nextjs
│   │   │   ├── 📁 actions
│   │   │   │   └── 📄 apiActions.ts
│   │   │   ├── 📁 app
│   │   │   │   ├── 📁 (gr)
│   │   │   │   │   ├── 📁 _components
│   │   │   │   │   │   ├── 📄 ArchiveScreen.tsx
│   │   │   │   │   │   ├── 📄 Brief.tsx
│   │   │   │   │   │   ├── 📄 Chat.tsx
│   │   │   │   │   │   ├── 📄 Favicon.tsx
│   │   │   │   │   │   ├── 📄 HomeScreen.tsx
│   │   │   │   │   │   ├── 📄 Lightbox.tsx
│   │   │   │   │   │   ├── 📄 RunScreen.tsx
│   │   │   │   │   │   ├── 📄 Settings.tsx
│   │   │   │   │   │   ├── 📄 Sheet.tsx
│   │   │   │   │   │   ├── 📄 Sources.tsx
│   │   │   │   │   │   ├── 📄 Stages.tsx
│   │   │   │   │   │   ├── 📄 backend.ts
│   │   │   │   │   │   ├── 📄 clipboard.ts
│   │   │   │   │   │   ├── 📄 mode.tsx
│   │   │   │   │   │   ├── 📄 popover.ts
│   │   │   │   │   │   ├── 📄 preferences.ts
│   │   │   │   │   │   ├── 📄 ui.tsx
│   │   │   │   │   │   └── 📄 useReports.ts
│   │   │   │   │   ├── 📁 archive
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 mocks
│   │   │   │   │   │   ├── 📁 _components
│   │   │   │   │   │   │   ├── 📄 MockBar.tsx
│   │   │   │   │   │   │   └── 📄 MockRun.tsx
│   │   │   │   │   │   ├── 📁 _data
│   │   │   │   │   │   │   ├── 📄 archive.ts
│   │   │   │   │   │   │   ├── ⚙️ nvidia-run.json
│   │   │   │   │   │   │   └── 📄 scenarios.ts
│   │   │   │   │   │   ├── 📁 archive
│   │   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   │   ├── 📁 failed
│   │   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   │   ├── 📁 home
│   │   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   │   ├── 📁 report
│   │   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   │   ├── 📁 review
│   │   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   │   ├── 📁 run
│   │   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   │   ├── 📄 layout.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 research
│   │   │   │   │   │   └── 📁 [id]
│   │   │   │   │   │       ├── 📄 ResearchScreen.tsx
│   │   │   │   │   │       └── 📄 page.tsx
│   │   │   │   │   ├── 🎨 gr.css
│   │   │   │   │   ├── 📄 layout.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 api
│   │   │   │   │   ├── 📁 chat
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   └── 📁 reports
│   │   │   │   │       ├── 📁 [id]
│   │   │   │   │       │   ├── 📁 chat
│   │   │   │   │       │   │   └── 📄 route.ts
│   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │       └── 📄 route.ts
│   │   │   │   ├── 📁 classic
│   │   │   │   │   ├── 📁 research
│   │   │   │   │   │   └── 📁 [id]
│   │   │   │   │   │       └── 📄 page.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 🎨 globals.css
│   │   │   │   └── 📄 layout.tsx
│   │   │   ├── 📁 components
│   │   │   │   ├── 📁 Images
│   │   │   │   │   ├── 📄 ImageModal.tsx
│   │   │   │   │   └── 📄 ImagesAlbum.tsx
│   │   │   │   ├── 📁 Langgraph
│   │   │   │   │   └── 📄 Langgraph.js
│   │   │   │   ├── 📁 ResearchBlocks
│   │   │   │   │   ├── 📁 elements
│   │   │   │   │   │   ├── 📄 ChatInput.tsx
│   │   │   │   │   │   ├── 📄 InputArea.tsx
│   │   │   │   │   │   ├── 📄 LogMessage.tsx
│   │   │   │   │   │   ├── 📄 SourceCard.tsx
│   │   │   │   │   │   └── 📄 SubQuestions.tsx
│   │   │   │   │   ├── 📄 AccessReport.tsx
│   │   │   │   │   ├── 📄 ChatInterface.tsx
│   │   │   │   │   ├── 📄 ChatResponse.tsx
│   │   │   │   │   ├── 📄 ImageSection.tsx
│   │   │   │   │   ├── 📄 LogsSection.tsx
│   │   │   │   │   ├── 📄 Question.tsx
│   │   │   │   │   ├── 📄 Report.tsx
│   │   │   │   │   └── 📄 Sources.tsx
│   │   │   │   ├── 📁 Settings
│   │   │   │   │   ├── 📄 ChatBox.tsx
│   │   │   │   │   ├── 📄 FileUpload.tsx
│   │   │   │   │   ├── 📄 LayoutSelector.tsx
│   │   │   │   │   ├── 📄 MCPSelector.tsx
│   │   │   │   │   ├── 📄 Modal.tsx
│   │   │   │   │   ├── 🎨 Settings.css
│   │   │   │   │   └── 📄 ToneSelector.tsx
│   │   │   │   ├── 📁 Task
│   │   │   │   │   ├── 📄 Accordion.tsx
│   │   │   │   │   ├── 📄 AgentLogs.tsx
│   │   │   │   │   ├── 📄 DomainFilter.tsx
│   │   │   │   │   ├── 📄 Report.tsx
│   │   │   │   │   └── 📄 ResearchForm.tsx
│   │   │   │   ├── 📁 layouts
│   │   │   │   │   ├── 📄 CopilotLayout.tsx
│   │   │   │   │   ├── 📄 MobileLayout.tsx
│   │   │   │   │   └── 📄 ResearchPageLayout.tsx
│   │   │   │   ├── 📁 mobile
│   │   │   │   │   ├── 📄 MobileChatPanel.tsx
│   │   │   │   │   ├── 📄 MobileHomeScreen.tsx
│   │   │   │   │   └── 📄 MobileResearchContent.tsx
│   │   │   │   ├── 📁 research
│   │   │   │   │   ├── 📄 CopilotPanel.tsx
│   │   │   │   │   ├── 📄 CopilotResearchContent.tsx
│   │   │   │   │   ├── 📄 NotFoundContent.tsx
│   │   │   │   │   ├── 📄 ResearchContent.tsx
│   │   │   │   │   └── 📄 ResearchPanel.tsx
│   │   │   │   ├── 📄 Footer.tsx
│   │   │   │   ├── 📄 Header.tsx
│   │   │   │   ├── 📄 Hero.tsx
│   │   │   │   ├── 📄 HumanFeedback.tsx
│   │   │   │   ├── 📄 LoadingDots.tsx
│   │   │   │   ├── 📄 ResearchResults.tsx
│   │   │   │   ├── 📄 ResearchSidebar.tsx
│   │   │   │   ├── 📄 SimilarTopics.tsx
│   │   │   │   └── 📄 TypeAnimation.tsx
│   │   │   ├── 📁 config
│   │   │   │   └── 📄 task.ts
│   │   │   ├── 📁 helpers
│   │   │   │   ├── 📄 findDifferences.ts
│   │   │   │   ├── 📄 getHost.ts
│   │   │   │   └── 📄 markdownHelper.ts
│   │   │   ├── 📁 hooks
│   │   │   │   ├── 📄 ResearchHistoryContext.tsx
│   │   │   │   ├── 📄 useAnalytics.ts
│   │   │   │   ├── 📄 useResearchHistory.ts
│   │   │   │   ├── 📄 useScrollHandler.ts
│   │   │   │   └── 📄 useWebSocket.ts
│   │   │   ├── 📁 lib
│   │   │   │   └── 📁 research
│   │   │   │       ├── 📄 brief.ts
│   │   │   │       ├── 📄 citations.ts
│   │   │   │       ├── 📄 events.ts
│   │   │   │       ├── 📄 live.ts
│   │   │   │       ├── 📄 mcp.ts
│   │   │   │       ├── 📄 reports.ts
│   │   │   │       └── 📄 run.ts
│   │   │   ├── 📁 nginx
│   │   │   │   └── ⚙️ default.conf
│   │   │   ├── 📁 public
│   │   │   │   ├── 📁 img
│   │   │   │   │   ├── 📁 agents
│   │   │   │   │   │   ├── 🖼️ academicResearchAgentAvatar.png
│   │   │   │   │   │   ├── 🖼️ businessAnalystAgentAvatar.png
│   │   │   │   │   │   ├── 🖼️ computerSecurityanalystAvatar.png
│   │   │   │   │   │   ├── 🖼️ defaultAgentAvatar.JPG
│   │   │   │   │   │   ├── 🖼️ financeAgentAvatar.png
│   │   │   │   │   │   ├── 🖼️ mathAgentAvatar.png
│   │   │   │   │   │   └── 🖼️ travelAgentAvatar.png
│   │   │   │   │   ├── 🖼️ F.svg
│   │   │   │   │   ├── 🖼️ Info.svg
│   │   │   │   │   ├── 🖼️ W.svg
│   │   │   │   │   ├── 🖼️ arrow-circle-up-right.svg
│   │   │   │   │   ├── 🖼️ arrow-narrow-right.svg
│   │   │   │   │   ├── 🖼️ browser.svg
│   │   │   │   │   ├── 🖼️ chat-check.svg
│   │   │   │   │   ├── 🖼️ chat.svg
│   │   │   │   │   ├── 🖼️ copy-white.svg
│   │   │   │   │   ├── 🖼️ copy.svg
│   │   │   │   │   ├── 🖼️ dinosaur.svg
│   │   │   │   │   ├── 🖼️ discord.svg
│   │   │   │   │   ├── 🖼️ docker-blue.svg
│   │   │   │   │   ├── 🖼️ docker.svg
│   │   │   │   │   ├── 🖼️ dunk.svg
│   │   │   │   │   ├── 🖼️ github-blue.svg
│   │   │   │   │   ├── 🖼️ github-footer.svg
│   │   │   │   │   ├── 🖼️ github.svg
│   │   │   │   │   ├── 🖼️ globe.svg
│   │   │   │   │   ├── 🖼️ gptr-black-logo.png
│   │   │   │   │   ├── 🖼️ gptr-logo.png
│   │   │   │   │   ├── 🖼️ gptr-mark.png
│   │   │   │   │   ├── 🖼️ hiker.svg
│   │   │   │   │   ├── 🖼️ icon _atom_.svg
│   │   │   │   │   ├── 🖼️ icon _dumbell_.svg
│   │   │   │   │   ├── 🖼️ icon _leaf_.svg
│   │   │   │   │   ├── 🖼️ image.svg
│   │   │   │   │   ├── 🖼️ indeed.svg
│   │   │   │   │   ├── 🖼️ link.svg
│   │   │   │   │   ├── 🖼️ message-question-circle.svg
│   │   │   │   │   ├── 🖼️ news.svg
│   │   │   │   │   ├── 🖼️ search.svg
│   │   │   │   │   ├── 🖼️ share.svg
│   │   │   │   │   ├── 🖼️ similarTopics.svg
│   │   │   │   │   ├── 🖼️ sources.svg
│   │   │   │   │   ├── 🖼️ stock.svg
│   │   │   │   │   ├── 🖼️ stock2.svg
│   │   │   │   │   ├── 🖼️ thinking.svg
│   │   │   │   │   ├── 🖼️ white-books.svg
│   │   │   │   │   └── 🖼️ x.svg
│   │   │   │   ├── 🖼️ apple-touch-icon.png
│   │   │   │   ├── 📄 embed.js
│   │   │   │   ├── 📄 favicon.ico
│   │   │   │   ├── 🖼️ icon-192.png
│   │   │   │   ├── 🖼️ icon-512.png
│   │   │   │   ├── 🖼️ icon-maskable-512.png
│   │   │   │   ├── ⚙️ manifest.json
│   │   │   │   ├── 🖼️ next.svg
│   │   │   │   └── 🖼️ vercel.svg
│   │   │   ├── 📁 src
│   │   │   │   ├── 📁 utils
│   │   │   │   │   └── 📄 imageTransformPlugin.js
│   │   │   │   ├── 📄 GPTResearcher.tsx
│   │   │   │   ├── 🎨 index.css
│   │   │   │   ├── 📄 index.d.ts
│   │   │   │   └── 📄 index.ts
│   │   │   ├── 📁 styles
│   │   │   │   └── 🎨 markdown.css
│   │   │   ├── 📁 types
│   │   │   │   ├── 📄 data.ts
│   │   │   │   └── 📄 react-ga4.d.ts
│   │   │   ├── 📁 utils
│   │   │   │   ├── 📄 consolidateBlocks.ts
│   │   │   │   ├── 📄 dataProcessing.ts
│   │   │   │   └── 📄 getLayout.tsx
│   │   │   ├── ⚙️ .babelrc.build.json
│   │   │   ├── ⚙️ .dockerignore
│   │   │   ├── ⚙️ .eslintrc.json
│   │   │   ├── ⚙️ .example.env
│   │   │   ├── ⚙️ .gitignore
│   │   │   ├── ⚙️ .prettierrc
│   │   │   ├── 🐳 Dockerfile
│   │   │   ├── 📄 Dockerfile.dev
│   │   │   ├── 📝 README.md
│   │   │   ├── 📄 next.config.mjs
│   │   │   ├── ⚙️ package.json
│   │   │   ├── ⚙️ package.lib.json
│   │   │   ├── 📄 postcss.config.mjs
│   │   │   ├── 📄 rollup.config.js
│   │   │   ├── 📄 tailwind.config.ts
│   │   │   ├── ⚙️ tsconfig.json
│   │   │   └── ⚙️ tsconfig.lib.json
│   │   ├── 📁 static
│   │   │   ├── 🖼️ academicResearchAgentAvatar.png
│   │   │   ├── 🖼️ businessAnalystAgentAvatar.png
│   │   │   ├── 🖼️ computerSecurityanalystAvatar.png
│   │   │   ├── 🖼️ defaultAgentAvatar.JPG
│   │   │   ├── 📄 favicon.ico
│   │   │   ├── 🖼️ financeAgentAvatar.png
│   │   │   ├── 🖼️ gptr-logo.png
│   │   │   ├── 🖼️ mathAgentAvatar.png
│   │   │   └── 🖼️ travelAgentAvatar.png
│   │   ├── 📁 vendor
│   │   │   ├── 📁 css
│   │   │   ├── 📁 js
│   │   │   ├── 📁 webfonts
│   │   │   │   ├── 📄 fa-brands-400.woff2
│   │   │   │   └── 📄 fa-solid-900.woff2
│   │   │   ├── 📄 LICENSE.bootstrap
│   │   │   ├── 📄 LICENSE.dompurify
│   │   │   ├── 📄 LICENSE.fontawesome
│   │   │   ├── 📄 LICENSE.showdown
│   │   │   └── 📝 README.md
│   │   ├── 📝 README.md
│   │   ├── 🌐 index.html
│   │   ├── 🎨 pdf_styles.css
│   │   ├── 📄 scripts.js
│   │   └── 🎨 styles.css
│   ├── 📁 gpt_researcher
│   │   ├── 📁 actions
│   │   │   ├── 🐍 __init__.py
│   │   │   ├── 🐍 agent_creator.py
│   │   │   ├── 🐍 markdown_processing.py
│   │   │   ├── 🐍 query_processing.py
│   │   │   ├── 🐍 report_generation.py
│   │   │   ├── 🐍 retriever.py
│   │   │   ├── 🐍 utils.py
│   │   │   └── 🐍 web_scraping.py
│   │   ├── 📁 config
│   │   │   ├── 📁 variables
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   ├── 🐍 base.py
│   │   │   │   ├── 🐍 default.py
│   │   │   │   └── ⚙️ test_local.json
│   │   │   ├── 🐍 __init__.py
│   │   │   └── 🐍 config.py
│   │   ├── 📁 context
│   │   │   ├── 🐍 __init__.py
│   │   │   ├── 🐍 compression.py
│   │   │   ├── 🐍 jev_filter.py
│   │   │   ├── 🐍 lexical.py
│   │   │   ├── 🐍 retriever.py
│   │   │   └── 🐍 select.py
│   │   ├── 📁 document
│   │   │   ├── 🐍 __init__.py
│   │   │   ├── 🐍 azure_document_loader.py
│   │   │   ├── 🐍 document.py
│   │   │   ├── 🐍 langchain_document.py
│   │   │   └── 🐍 online_document.py
│   │   ├── 📁 llm_provider
│   │   │   ├── 📁 generic
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 base.py
│   │   │   ├── 📁 image
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   ├── 🐍 image_generator.py
│   │   │   │   └── 🐍 modelslab_image_generator.py
│   │   │   ├── 🐍 __init__.py
│   │   │   └── 🐍 minimax.py
│   │   ├── 📁 mcp
│   │   │   ├── 📝 README.md
│   │   │   ├── 🐍 __init__.py
│   │   │   ├── 🐍 client.py
│   │   │   ├── 🐍 research.py
│   │   │   ├── 🐍 streaming.py
│   │   │   └── 🐍 tool_selector.py
│   │   ├── 📁 memory
│   │   │   ├── 🐍 __init__.py
│   │   │   └── 🐍 embeddings.py
│   │   ├── 📁 retrievers
│   │   │   ├── 📁 arxiv
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 arxiv.py
│   │   │   ├── 📁 bing
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 bing.py
│   │   │   ├── 📁 bocha
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 bocha.py
│   │   │   ├── 📁 brave
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 brave.py
│   │   │   ├── 📁 crw
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 crw.py
│   │   │   ├── 📁 custom
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 custom.py
│   │   │   ├── 📁 duckduckgo
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 duckduckgo.py
│   │   │   ├── 📁 exa
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 exa.py
│   │   │   ├── 📁 getxapi
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 getxapi.py
│   │   │   ├── 📁 google
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 google.py
│   │   │   ├── 📁 groundroute
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 groundroute.py
│   │   │   ├── 📁 mcp
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 retriever.py
│   │   │   ├── 📁 openalex
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 openalex.py
│   │   │   ├── 📁 pubmed_central
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 pubmed_central.py
│   │   │   ├── 📁 searchapi
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 searchapi.py
│   │   │   ├── 📁 searx
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 searx.py
│   │   │   ├── 📁 semantic_scholar
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 semantic_scholar.py
│   │   │   ├── 📁 serpapi
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 serpapi.py
│   │   │   ├── 📁 serper
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 serper.py
│   │   │   ├── 📁 tavily
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 tavily_search.py
│   │   │   ├── 📁 xquik
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 xquik.py
│   │   │   ├── 🐍 __init__.py
│   │   │   ├── 🐍 base.py
│   │   │   └── 🐍 utils.py
│   │   ├── 📁 scraper
│   │   │   ├── 📁 arxiv
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 arxiv.py
│   │   │   ├── 📁 beautiful_soup
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 beautiful_soup.py
│   │   │   ├── 📁 browser
│   │   │   │   ├── 📁 js
│   │   │   │   │   └── 📄 overlay.js
│   │   │   │   ├── 📁 processing
│   │   │   │   │   ├── 🐍 __init__.py
│   │   │   │   │   ├── 🐍 html.py
│   │   │   │   │   └── 🐍 scrape_skills.py
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   ├── 🐍 browser.py
│   │   │   │   └── 🐍 nodriver_scraper.py
│   │   │   ├── 📁 firecrawl
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 firecrawl.py
│   │   │   ├── 📁 pymupdf
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 pymupdf.py
│   │   │   ├── 📁 tavily_extract
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 tavily_extract.py
│   │   │   ├── 📁 web_base_loader
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   └── 🐍 web_base_loader.py
│   │   │   ├── 🐍 __init__.py
│   │   │   ├── 🐍 scraper.py
│   │   │   └── 🐍 utils.py
│   │   ├── 📁 skills
│   │   │   ├── 🐍 __init__.py
│   │   │   ├── 🐍 browser.py
│   │   │   ├── 🐍 context_manager.py
│   │   │   ├── 🐍 curator.py
│   │   │   ├── 🐍 deep_research.py
│   │   │   ├── 🐍 image_generator.py
│   │   │   ├── 🐍 researcher.py
│   │   │   └── 🐍 writer.py
│   │   ├── 📁 utils
│   │   │   ├── 🐍 __init__.py
│   │   │   ├── 🐍 costs.py
│   │   │   ├── 🐍 enum.py
│   │   │   ├── 🐍 llm.py
│   │   │   ├── 🐍 logger.py
│   │   │   ├── 🐍 logging_config.py
│   │   │   ├── 🐍 rate_limiter.py
│   │   │   ├── 🐍 tools.py
│   │   │   ├── 🐍 url_security.py
│   │   │   ├── 🐍 validators.py
│   │   │   └── 🐍 workers.py
│   │   ├── 📁 vector_store
│   │   │   ├── 🐍 __init__.py
│   │   │   └── 🐍 vector_store.py
│   │   ├── 🐍 __init__.py
│   │   ├── 🐍 agent.py
│   │   ├── 🐍 observability.py
│   │   └── 🐍 prompts.py
│   ├── 📁 mcp-server
│   │   └── 📝 README.md
│   ├── 📁 multi_agents
│   │   ├── 📁 ag2
│   │   │   ├── 📁 agents
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   ├── 🐍 editor.py
│   │   │   │   └── 🐍 orchestrator.py
│   │   │   ├── 📝 README.md
│   │   │   ├── 🐍 __init__.py
│   │   │   ├── 🐍 main.py
│   │   │   ├── 📄 requirements.txt
│   │   │   └── ⚙️ task.json
│   │   ├── 📁 agents
│   │   │   ├── 📁 utils
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   ├── 🐍 file_formats.py
│   │   │   │   ├── 🐍 llms.py
│   │   │   │   ├── 🐍 none_sentinels.py
│   │   │   │   ├── 🎨 pdf_styles.css
│   │   │   │   ├── 🐍 utils.py
│   │   │   │   └── 🐍 views.py
│   │   │   ├── 🐍 __init__.py
│   │   │   ├── 🐍 draft_review.py
│   │   │   ├── 🐍 editor.py
│   │   │   ├── 🐍 fact_checker.py
│   │   │   ├── 🐍 fact_review.py
│   │   │   ├── 🐍 human.py
│   │   │   ├── 🐍 orchestrator.py
│   │   │   ├── 🐍 plan_review.py
│   │   │   ├── 🐍 publisher.py
│   │   │   ├── 🐍 researcher.py
│   │   │   ├── 🐍 reviewer.py
│   │   │   ├── 🐍 reviser.py
│   │   │   ├── 🐍 visualizer.py
│   │   │   └── 🐍 writer.py
│   │   ├── 📁 memory
│   │   │   ├── 🐍 __init__.py
│   │   │   ├── 🐍 draft.py
│   │   │   └── 🐍 research.py
│   │   ├── 📝 README.md
│   │   ├── 🐍 __init__.py
│   │   ├── 🐍 agent.py
│   │   ├── ⚙️ langgraph.json
│   │   ├── 🐍 main.py
│   │   ├── ⚙️ package.json
│   │   ├── 📄 requirements.txt
│   │   └── ⚙️ task.json
│   ├── 📁 skills
│   │   └── 📁 gpt-researcher
│   │       └── 📝 SKILL.md
│   ├── 📁 terraform
│   │   ├── 📁 ecr-setup
│   │   │   ├── 📄 main.tf
│   │   │   ├── 📄 outputs.tf
│   │   │   ├── 📄 variables.tf
│   │   │   └── 📄 versions.tf
│   │   ├── 📁 github-actions-setup
│   │   │   ├── 📄 main.tf
│   │   │   ├── 📄 outputs.tf
│   │   │   ├── 📄 variables.tf
│   │   │   └── 📄 versions.tf
│   │   ├── 📄 main.tf
│   │   ├── 📄 outputs.tf
│   │   ├── 📄 variables.tf
│   │   └── 📄 versions.tf
│   ├── 📁 tests
│   │   ├── 📁 backend
│   │   │   ├── 🐍 test_report_chat_route_uniqueness.py
│   │   │   ├── 🐍 test_self_hosted_frontend_assets.py
│   │   │   ├── 🐍 test_websocket_disconnect_cleanup.py
│   │   │   └── 🐍 test_write_md_to_pdf_filename.py
│   │   ├── 📁 chat
│   │   │   ├── 🐍 test_chat_agent_rag_path.py
│   │   │   └── 🐍 test_chat_search_sources.py
│   │   ├── 📁 docs
│   │   │   └── 📕 doc.pdf
│   │   ├── 📁 retrievers
│   │   │   └── 🐍 test_openalex_location_guards.py
│   │   ├── 📁 skills
│   │   │   ├── 🐍 test_deep_research_costs.py
│   │   │   ├── 🐍 test_deep_research_empty_results.py
│   │   │   ├── 🐍 test_deep_research_learnings_context.py
│   │   │   ├── 🐍 test_deep_research_zero_queries.py
│   │   │   ├── 🐍 test_mcp_research_async.py
│   │   │   └── 🐍 test_tavily_mcp_dedupe.py
│   │   ├── 🐍 __init__.py
│   │   ├── 🐍 conftest.py
│   │   ├── 🐍 documents-report-source.py
│   │   ├── 🐍 gptr-logs-handler.py
│   │   ├── 🐍 report-types.py
│   │   ├── 🐍 research_test.py
│   │   ├── 🐍 test-loaders.py
│   │   ├── 🐍 test-openai-llm.py
│   │   ├── 🐍 test-your-embeddings.py
│   │   ├── 🐍 test-your-llm.py
│   │   ├── 🐍 test-your-retriever.py
│   │   ├── 🐍 test_add_references_order.py
│   │   ├── 🐍 test_agent_creator_json_shape.py
│   │   ├── 🐍 test_agent_discovery.py
│   │   ├── 🐍 test_agent_visited_urls.py
│   │   ├── 🐍 test_anthropic_cache_costs.py
│   │   ├── 🐍 test_arxiv_null_fields.py
│   │   ├── 🐍 test_arxiv_scraper.py
│   │   ├── 🐍 test_arxiv_scraper_empty.py
│   │   ├── 🐍 test_azure_document_loader.py
│   │   ├── 🐍 test_bing_query_domains.py
│   │   ├── 🐍 test_bing_retriever_malformed.py
│   │   ├── 🐍 test_bocha_error_handling.py
│   │   ├── 🐍 test_bocha_malformed_results.py
│   │   ├── 🐍 test_bocha_retriever.py
│   │   ├── 🐍 test_brave_malformed_results.py
│   │   ├── 🐍 test_brave_retriever.py
│   │   ├── 🐍 test_browser_pdf_detection.py
│   │   ├── 🐍 test_bs_content_length_invalid.py
│   │   ├── 🐍 test_bs_http_fallback.py
│   │   ├── 🐍 test_bs_session_none.py
│   │   ├── 🐍 test_claude_temperature.py
│   │   ├── 🐍 test_config_default_isolation.py
│   │   ├── 🐍 test_config_file_encoding.py
│   │   ├── 🐍 test_config_reasoning_effort.py
│   │   ├── 🐍 test_construct_subtopics_error_log.py
│   │   ├── 🐍 test_context_compressor_source_url.py
│   │   ├── 🐍 test_convert_env_value_json_repair.py
│   │   ├── 🐍 test_convert_env_value_optional.py
│   │   ├── 🐍 test_costs.py
│   │   ├── 🐍 test_create_agent_json_repair_primary.py
│   │   ├── 🐍 test_crw_malformed_results.py
│   │   ├── 🐍 test_crw_retriever.py
│   │   ├── 🐍 test_crw_retriever_malformed.py
│   │   ├── 🐍 test_custom_retriever_guard.py
│   │   ├── 🐍 test_deep_research_parsing.py
│   │   ├── 🐍 test_deep_research_reasoning_budget.py
│   │   ├── 🐍 test_detailed_report_child_inputs.py
│   │   ├── 🐍 test_document_loader_encoding.py
│   │   ├── 🐍 test_document_loader_error_message.py
│   │   ├── 🐍 test_document_loader_metadata_source.py
│   │   ├── 🐍 test_duckduckgo_normalize.py
│   │   ├── 🐍 test_empty_source_urls_notification.py
│   │   ├── 🐍 test_estimate_embedding_cost_none.py
│   │   ├── 🐍 test_estimate_llm_cost_none.py
│   │   ├── 🐍 test_exa_null_attrs.py
│   │   ├── 🐍 test_exa_search_errors.py
│   │   ├── 🐍 test_exa_similar_contents_errors.py
│   │   ├── 🐍 test_extract_json_with_regex.py
│   │   ├── 🐍 test_filter_urls_guards.py
│   │   ├── 🐍 test_firecrawl_concurrency.py
│   │   ├── 🐍 test_firecrawl_null_session.py
│   │   ├── 🐍 test_get_retrievers_whitespace.py
│   │   ├── 🐍 test_get_text_from_soup_lines.py
│   │   ├── 🐍 test_get_text_from_soup_none.py
│   │   ├── 🐍 test_getxapi_malformed.py
│   │   ├── 🐍 test_google_malformed.py
│   │   ├── 🐍 test_google_search_url_encoding.py
│   │   ├── 🐍 test_google_youtube_host_case.py
│   │   ├── 🐍 test_groundroute_malformed_results.py
│   │   ├── 🐍 test_human_feedback_queue.py
│   │   ├── 🐍 test_image_generator_json_repair.py
│   │   ├── 🐍 test_jev_context_filter.py
│   │   ├── 🐍 test_langchain_document_loader_guards.py
│   │   ├── 🐍 test_legacy_google_embedding_model.py
│   │   ├── 🐍 test_lexical_context_filter.py
│   │   ├── 🐍 test_llm_empty_response_costs.py
│   │   ├── 🐍 test_llm_kwargs_override.py
│   │   ├── 🐍 test_llm_max_tokens.py
│   │   ├── 🐍 test_llm_timeout.py
│   │   ├── 🐍 test_llm_usage_tracking.py
│   │   ├── 🐍 test_logging.py
│   │   ├── 🐍 test_logging_output.py
│   │   ├── 🐍 test_logs.py
│   │   ├── 🐍 test_markdown_none_inputs.py
│   │   ├── 🐍 test_markdown_section_text.py
│   │   ├── 🐍 test_mcp.py
│   │   ├── 🐍 test_mcp_client_config.py
│   │   ├── 🐍 test_mcp_client_non_dict_config.py
│   │   ├── 🐍 test_mcp_client_uppercase_url_schemes.py
│   │   ├── 🐍 test_mcp_config_values.py
│   │   ├── 🐍 test_mcp_tool_selector_json_repair.py
│   │   ├── 🐍 test_mcp_tool_selector_max_tools.py
│   │   ├── 🐍 test_minimax_provider.py
│   │   ├── 🐍 test_module_stub_isolation.py
│   │   ├── 🐍 test_multi_agents_call_model.py
│   │   ├── 🐍 test_multi_agents_draft_revisions.py
│   │   ├── 🐍 test_multi_agents_env_order.py
│   │   ├── 🐍 test_multi_agents_fact_revisions.py
│   │   ├── 🐍 test_multi_agents_plan_revisions.py
│   │   ├── 🐍 test_multi_agents_revision_caps.py
│   │   ├── 🐍 test_multi_agents_route_bindings.py
│   │   ├── 🐍 test_multi_agents_sibling_sections.py
│   │   ├── 🐍 test_nebius_provider.py
│   │   ├── 🐍 test_new_agents.py
│   │   ├── 🐍 test_none_accept_sentinels.py
│   │   ├── 🐍 test_online_document_extension.py
│   │   ├── 🐍 test_openalex_malformed_results.py
│   │   ├── 🐍 test_package_imports.py
│   │   ├── 🐍 test_parse_dimension.py
│   │   ├── 🐍 test_parse_dimension_none.py
│   │   ├── 🐍 test_planning_sources.py
│   │   ├── 🐍 test_process_scraped_data_guards.py
│   │   ├── 🐍 test_prompt_family.py
│   │   ├── 🐍 test_publisher_layout_guards.py
│   │   ├── 🐍 test_pubmed_central_returns_list.py
│   │   ├── 🐍 test_pubmed_central_text.py
│   │   ├── 🐍 test_pubmed_pmid_mapping.py
│   │   ├── 🐍 test_pubmed_title_itertext.py
│   │   ├── 🐍 test_pymupdf_tempfile_cleanup.py
│   │   ├── 🐍 test_quality_metrics.py
│   │   ├── 🐍 test_quick_search.py
│   │   ├── 🐍 test_quick_search_summary_context.py
│   │   ├── 🐍 test_rate_limiter_configure.py
│   │   ├── 🐍 test_report_generation_available_images.py
│   │   ├── 🐍 test_report_generation_error_handling.py
│   │   ├── 🐍 test_report_generator_live_websocket.py
│   │   ├── 🐍 test_research_conductor_complement_context.py
│   │   ├── 🐍 test_research_conductor_retrieval.py
│   │   ├── 🐍 test_research_observability.py
│   │   ├── 🐍 test_researcher_logging.py
│   │   ├── 🐍 test_retriever_plugins.py
│   │   ├── 🐍 test_retriever_requires_scraping.py
│   │   ├── 🐍 test_reviewer_guidelines_guard.py
│   │   ├── 🐍 test_scraper_arxiv_hostname.py
│   │   ├── 🐍 test_scraper_content_quality.py
│   │   ├── 🐍 test_scraper_extract_title.py
│   │   ├── 🐍 test_scraper_get_scraper.py
│   │   ├── 🐍 test_scraper_images_class_guard.py
│   │   ├── 🐍 test_scraper_pdf_retry.py
│   │   ├── 🐍 test_scraper_run_guards.py
│   │   ├── 🐍 test_searchapi_missing_keys.py
│   │   ├── 🐍 test_searchapi_query_domains.py
│   │   ├── 🐍 test_searchapi_retriever_none.py
│   │   ├── 🐍 test_searx_malformed_results.py
│   │   ├── 🐍 test_security_fix.py
│   │   ├── 🐍 test_semantic_scholar_retriever.py
│   │   ├── 🐍 test_semantic_scholar_sort.py
│   │   ├── 🐍 test_serpapi_malformed_results.py
│   │   ├── 🐍 test_serpapi_retriever_malformed.py
│   │   ├── 🐍 test_serper_non_dict_payload.py
│   │   ├── 🐍 test_serper_retriever.py
│   │   ├── 🐍 test_serper_returns_list.py
│   │   ├── 🐍 test_source_curator_json_parsing.py
│   │   ├── 🐍 test_sub_query_normalization.py
│   │   ├── 🐍 test_tavily_extract_malformed.py
│   │   ├── 🐍 test_tavily_malformed.py
│   │   ├── 🐍 test_tavily_non_dict_response.py
│   │   ├── 🐍 test_url_security.py
│   │   ├── 🐍 test_utils_token_cost_guard.py
│   │   ├── 🐍 test_vector_store_doc_guards.py
│   │   ├── 🐍 test_vector_store_empty_load.py
│   │   ├── 🐍 test_visualizer_none_sentinel.py
│   │   ├── 🐍 test_web_base_loader_docs_guard.py
│   │   ├── 🐍 test_web_base_loader_enrichment_guard.py
│   │   ├── 🐍 test_websocket_manager.py
│   │   ├── 🐍 test_xquik_null_fields.py
│   │   └── 🐍 vector-store.py
│   ├── ⚙️ .cursorignore
│   ├── ⚙️ .cursorrules
│   ├── ⚙️ .dockerignore
│   ├── ⚙️ .env.example
│   ├── ⚙️ .gitignore
│   ├── ⚙️ .mcp.json
│   ├── 📝 CODE_OF_CONDUCT.md
│   ├── 📝 CONTRIBUTING.md
│   ├── 📝 CURSOR_RULES.md
│   ├── 🐳 Dockerfile
│   ├── 📄 Dockerfile.fullstack
│   ├── 📄 LICENSE
│   ├── 📄 Procfile
│   ├── 📝 README-ja_JP.md
│   ├── 📝 README-ko_KR.md
│   ├── 📝 README-ru_RU.md
│   ├── 📝 README-zh_CN.md
│   ├── 📝 README.md
│   ├── 📝 SECURITY.md
│   ├── 📄 citation.cff
│   ├── 🐍 cli.py
│   ├── ⚙️ docker-compose.yml
│   ├── 🐍 json_schema_generator.py
│   ├── ⚙️ langgraph.json
│   ├── 🐍 main.py
│   ├── ⚙️ poetry.toml
│   ├── ⚙️ pyproject.toml
│   ├── ⚙️ render.yaml
│   └── 📄 requirements.txt
├── ⚙️ .gitkeep
└── 📝 README.md
```

---