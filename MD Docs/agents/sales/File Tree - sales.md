# File Tree: sales

**Root Path:** `/enterprise_os/business-os/agents/sales`

```
├── 📁 AgentSDR
│   ├── 📁 .github
│   │   ├── 📁 ISSUE_TEMPLATE
│   │   │   ├── ⚙️ bug_report.yml
│   │   │   ├── ⚙️ config.yml
│   │   │   └── ⚙️ feature_request.yml
│   │   ├── 📁 workflows
│   │   │   ├── ⚙️ ci.yml
│   │   │   ├── ⚙️ codeql.yml
│   │   │   ├── ⚙️ dependency-review.yml
│   │   │   ├── ⚙️ docker.yml
│   │   │   ├── ⚙️ labels.yml
│   │   │   └── ⚙️ stale.yml
│   │   ├── 📄 CODEOWNERS
│   │   ├── 📝 PULL_REQUEST_TEMPLATE.md
│   │   ├── ⚙️ dependabot.yml
│   │   └── ⚙️ labels.yml
│   ├── 📁 db
│   │   ├── 📄 schema.sql
│   │   └── 📄 seed.sql
│   ├── 📁 docker
│   │   └── 📄 entrypoint.sh
│   ├── 📁 docs
│   │   ├── 📁 assets
│   │   │   ├── 📁 readme
│   │   │   │   ├── 📁 logos
│   │   │   │   │   ├── 🖼️ apollo.io.png
│   │   │   │   │   ├── 🖼️ cloudflare.svg
│   │   │   │   │   ├── 🖼️ findymail.com.png
│   │   │   │   │   ├── 🖼️ gmail.svg
│   │   │   │   │   ├── 🖼️ google.svg
│   │   │   │   │   ├── 🖼️ hunter.io.png
│   │   │   │   │   ├── 🖼️ linkedin.svg
│   │   │   │   │   ├── 🖼️ lusha.com.png
│   │   │   │   │   ├── 🖼️ openrouter-dark.svg
│   │   │   │   │   ├── 🖼️ openrouter.svg
│   │   │   │   │   ├── 🖼️ unipile.png
│   │   │   │   │   ├── 🖼️ whatsapp.svg
│   │   │   │   │   └── 🖼️ zerobounce.net.png
│   │   │   │   ├── 🖼️ ai-replies.png
│   │   │   │   ├── 🖼️ analytics.png
│   │   │   │   ├── 🖼️ email.png
│   │   │   │   ├── 🖼️ enrichment.png
│   │   │   │   ├── 🖼️ linkedin.png
│   │   │   │   ├── 🖼️ one-click.png
│   │   │   │   ├── 🖼️ pipeline.png
│   │   │   │   ├── 🖼️ self-host.png
│   │   │   │   ├── 🖼️ three-channels.png
│   │   │   │   └── 🖼️ whatsapp.png
│   │   │   ├── 📁 screenshots
│   │   │   │   ├── 📁 app
│   │   │   │   │   ├── 🖼️ ai-provider.png
│   │   │   │   │   ├── 🖼️ analytics.png
│   │   │   │   │   ├── 🖼️ crm-action-required.png
│   │   │   │   │   ├── 🖼️ crm-pipeline.png
│   │   │   │   │   ├── 🖼️ crm-record.png
│   │   │   │   │   ├── 🖼️ crm-sequence-editor.png
│   │   │   │   │   ├── 🖼️ email-campaign-detail.png
│   │   │   │   │   ├── 🖼️ email-campaign-new.png
│   │   │   │   │   ├── 🖼️ email-campaigns.png
│   │   │   │   │   ├── 🖼️ email-connection.png
│   │   │   │   │   ├── 🖼️ email-rules.png
│   │   │   │   │   ├── 🖼️ google-workspace-connect.png
│   │   │   │   │   ├── 🖼️ help-menu.png
│   │   │   │   │   ├── 🖼️ instructions.png
│   │   │   │   │   ├── 🖼️ knowledge.png
│   │   │   │   │   ├── 🖼️ lead-categories.png
│   │   │   │   │   ├── 🖼️ lead-columns.png
│   │   │   │   │   ├── 🖼️ leads-companies.png
│   │   │   │   │   ├── 🖼️ leads-import.png
│   │   │   │   │   ├── 🖼️ leads-people.png
│   │   │   │   │   ├── 🖼️ linkedin-connection.png
│   │   │   │   │   ├── 🖼️ linkedin-not-connected.png
│   │   │   │   │   ├── 🖼️ linkedin-rules.png
│   │   │   │   │   ├── 🖼️ members.png
│   │   │   │   │   ├── 🖼️ openrouter-connect.png
│   │   │   │   │   ├── 🖼️ organization.png
│   │   │   │   │   ├── 🖼️ r2-connect.png
│   │   │   │   │   ├── 🖼️ table-grid.png
│   │   │   │   │   ├── 🖼️ tables-list.png
│   │   │   │   │   ├── 🖼️ teams.png
│   │   │   │   │   ├── 🖼️ unipile-connect.png
│   │   │   │   │   ├── 🖼️ whatsapp-integrations.png
│   │   │   │   │   └── 🖼️ whatsapp-rules.png
│   │   │   │   ├── 📁 google
│   │   │   │   │   ├── 🖼️ admin-delegation-add-client.jpg
│   │   │   │   │   ├── 🖼️ create-json-key.jpg
│   │   │   │   │   ├── 🖼️ create-service-account.jpg
│   │   │   │   │   ├── 🖼️ gmail-api.jpg
│   │   │   │   │   ├── 🖼️ oauth-client-redirect.jpg
│   │   │   │   │   ├── 🖼️ pubsub-create-topic.jpg
│   │   │   │   │   ├── 🖼️ pubsub-push-subscription.jpg
│   │   │   │   │   ├── 🖼️ pubsub-topic-publisher.jpg
│   │   │   │   │   └── 🖼️ service-account-unique-id.jpg
│   │   │   │   ├── 🖼️ analytics-dark.png
│   │   │   │   ├── 🖼️ analytics.png
│   │   │   │   ├── 🖼️ email-campaigns.png
│   │   │   │   ├── 🖼️ integrations.png
│   │   │   │   ├── 🖼️ leads.png
│   │   │   │   └── 🖼️ tables.png
│   │   │   ├── 📁 video
│   │   │   │   ├── 🖼️ agentsdr-film-poster.jpg
│   │   │   │   ├── 🎬 agentsdr-film.mp4
│   │   │   │   ├── 🖼️ agentsdr-preview.webp
│   │   │   │   ├── 🖼️ connect-google-workspace-poster.jpg
│   │   │   │   └── 🎬 connect-google-workspace.mp4
│   │   │   ├── 🖼️ logo-dark.svg
│   │   │   ├── 🖼️ logo-light.svg
│   │   │   ├── 🖼️ logo.svg
│   │   │   └── 🖼️ social-preview.png
│   │   ├── 📁 crm
│   │   │   ├── 📄 action-required.mdx
│   │   │   ├── 📄 knowledge.mdx
│   │   │   ├── 📄 overview.mdx
│   │   │   ├── 📄 pipeline.mdx
│   │   │   └── 📄 sequences.mdx
│   │   ├── 📁 design
│   │   │   ├── 📝 README.md
│   │   │   ├── 📝 enrichment-plan.md
│   │   │   ├── 📝 people-migration-cutover-rollback-runbook.md
│   │   │   ├── 📝 pre-migration-remediation-plan.md
│   │   │   └── 📝 unified-lead-database.md
│   │   ├── 📁 email
│   │   │   ├── 📄 campaigns.mdx
│   │   │   ├── 📄 connect.mdx
│   │   │   └── 📄 inbox.mdx
│   │   ├── 📁 integrations
│   │   │   ├── 📄 cloudflare-r2.mdx
│   │   │   ├── 📄 enrichment-providers.mdx
│   │   │   ├── 📄 gmail-reply-sync.mdx
│   │   │   ├── 📄 google-sign-in.mdx
│   │   │   ├── 📄 google-workspace.mdx
│   │   │   ├── 📄 langfuse.mdx
│   │   │   ├── 📄 openrouter.mdx
│   │   │   ├── 📄 resend.mdx
│   │   │   └── 📄 unipile.mdx
│   │   ├── 📁 leads
│   │   │   ├── 📄 custom-fields.mdx
│   │   │   ├── 📄 import.mdx
│   │   │   └── 📄 overview.mdx
│   │   ├── 📁 linkedin
│   │   │   ├── 📄 accounts.mdx
│   │   │   ├── 📄 campaigns.mdx
│   │   │   └── 📄 messages.mdx
│   │   ├── 📁 maintainers
│   │   │   ├── 📝 open-source-readiness.md
│   │   │   ├── 📝 releasing.md
│   │   │   ├── 📝 tables-e2e-checklist.md
│   │   │   └── 📝 triage.md
│   │   ├── 📁 multi-tenancy
│   │   │   ├── 📝 conventions.md
│   │   │   ├── 📝 cutover.md
│   │   │   └── 📝 plan.md
│   │   ├── 📁 prisma-history
│   │   │   ├── 📁 migrations
│   │   │   │   ├── 📁 20260516044229_init
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260516053554_add_provider_id_to_lead
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260516054122_make_linkedin_account_optional_on_lead
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260516061607_add_limit_reached
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260516062232_add_account_name
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260516065504_remove_account_lead_relation
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260516070008_add_campaign_name
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260516072120_add_profile_picture_lead_data
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260516072752_add_healine
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260516093412_add_chat_id
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260516105359_add_name_location
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260516142859_add_webhook_events
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260517113554_add_connections_and_messages
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260517114809_simplify_lead_and_message
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260517120118_remove_accepted_at_add_seen_webhook_connection
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260517130830_add_campaigns
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260517190035_add_accept_message_sent_at
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260517190838_add_linkedin_account_profile
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260517191500_campaigns_multiple_senders
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260518000001_add_is_premium
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260518100000_add_job_tracking
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260518110000_webhook_processing_log
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260601120000_add_account_working_hours
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260601130000_add_next_allowed_run
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260601140000_add_invite_retry_and_failed_status
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260603120000_add_search_leads_today
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260731092740_add_campaign_type
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260802103000_allow_lead_per_campaign
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260803120000_add_search_queue
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260803150000_add_search_query_company_name
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260807153000_add_follow_up_3
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   ├── 📁 20260818120000_add_lead_status_completed
│   │   │   │   │   └── 📄 migration.sql
│   │   │   │   └── ⚙️ migration_lock.toml
│   │   │   ├── 📝 README.md
│   │   │   └── 📄 schema.prisma
│   │   ├── 📁 self-hosting
│   │   │   ├── 📄 demo.mdx
│   │   │   ├── 📄 docker-compose.mdx
│   │   │   ├── 📄 dokploy.mdx
│   │   │   ├── 📄 from-source.mdx
│   │   │   ├── 📄 production.mdx
│   │   │   └── 📄 troubleshooting.mdx
│   │   ├── 📁 tables
│   │   │   ├── 📄 ai-columns.mdx
│   │   │   ├── 📄 enrichment.mdx
│   │   │   └── 📄 overview.mdx
│   │   ├── 📁 whatsapp
│   │   │   ├── 📄 accounts.mdx
│   │   │   ├── 📄 calling.mdx
│   │   │   └── 📄 campaigns.mdx
│   │   ├── 📁 whatsapp-campaigns
│   │   │   └── 📝 plan.md
│   │   ├── 📁 workspace
│   │   │   ├── 📄 ai-provider.mdx
│   │   │   ├── 📄 organizations.mdx
│   │   │   └── 📄 sending-rules.mdx
│   │   ├── ⚙️ .mintignore
│   │   ├── 📝 README.md
│   │   ├── 📄 analytics.mdx
│   │   ├── 📄 api.mdx
│   │   ├── 📝 architecture.md
│   │   ├── 📄 concepts.mdx
│   │   ├── 📝 configuration.md
│   │   ├── 📝 database.md
│   │   ├── 📝 development.md
│   │   ├── ⚙️ docs.json
│   │   ├── 📄 help.mdx
│   │   ├── 📄 how-it-works.mdx
│   │   ├── 📄 index.mdx
│   │   ├── 📝 integrations.md
│   │   ├── 📄 quickstart.mdx
│   │   ├── 📝 responsible-use.md
│   │   └── 📝 self-hosting.md
│   ├── 📁 extensions
│   │   └── 📁 whatsapp-recorder
│   │       ├── 📁 src
│   │       │   ├── 📄 background.ts
│   │       │   ├── 📄 bridge.ts
│   │       │   ├── 📄 downsample.test.ts
│   │       │   ├── 📄 downsample.ts
│   │       │   ├── 📄 inbound.test.ts
│   │       │   ├── 📄 inbound.ts
│   │       │   ├── 📄 incoming.test.ts
│   │       │   ├── 📄 incoming.ts
│   │       │   ├── 📄 live-agent.ts
│   │       │   ├── 📄 messages.ts
│   │       │   ├── 📄 options.ts
│   │       │   ├── 📄 origins.test.ts
│   │       │   ├── 📄 origins.ts
│   │       │   ├── 📄 rep-relay.test.ts
│   │       │   ├── 📄 rep-relay.ts
│   │       │   ├── 📄 update.ts
│   │       │   ├── 📄 upload.ts
│   │       │   ├── 📄 wa-agent.ts
│   │       │   ├── 📄 wa-hook.ts
│   │       │   ├── 📄 wa-protocol.ts
│   │       │   ├── 📄 wav.test.ts
│   │       │   └── 📄 wav.ts
│   │       ├── 📁 static
│   │       │   ├── 🖼️ icon-128.png
│   │       │   ├── 🖼️ icon-16.png
│   │       │   ├── 🖼️ icon-32.png
│   │       │   ├── 🖼️ icon-48.png
│   │       │   ├── ⚙️ manifest.json
│   │       │   ├── 🌐 options.html
│   │       │   └── 🌐 update.html
│   │       └── 📄 package.ts
│   ├── 📁 public
│   │   ├── 📁 Integrations - Icon
│   │   │   ├── 🖼️ cloudflare.svg
│   │   │   ├── 🖼️ fullenrich-symbol-black.svg
│   │   │   ├── 🖼️ google.svg
│   │   │   ├── 🖼️ langfuse.svg
│   │   │   ├── 🖼️ microsoft.svg
│   │   │   ├── 🖼️ openrouter.svg
│   │   │   └── 🖼️ unipile.png
│   │   ├── 📁 auth
│   │   │   └── 🖼️ blue-light.webp
│   │   ├── 🖼️ file.svg
│   │   ├── 🖼️ globe.svg
│   │   ├── 🖼️ linkbird-light-theme-logo.svg
│   │   ├── 🖼️ next.svg
│   │   ├── 🖼️ vercel.svg
│   │   └── 🖼️ window.svg
│   ├── 📁 scripts
│   │   ├── 📁 db
│   │   │   ├── 📁 demo
│   │   │   │   ├── 📄 content.ts
│   │   │   │   ├── 📄 context.ts
│   │   │   │   ├── 📄 core.ts
│   │   │   │   ├── 📄 crm.ts
│   │   │   │   ├── 📄 email.ts
│   │   │   │   ├── 📄 finalize.ts
│   │   │   │   ├── 📄 linkedin.ts
│   │   │   │   ├── 📄 whatsapp.ts
│   │   │   │   └── 📄 workspace.ts
│   │   │   ├── 📄 dump-schema.ts
│   │   │   ├── 📄 seed-demo.ts
│   │   │   └── 📄 setup.ts
│   │   ├── 📁 e2e
│   │   │   ├── 📄 auth-policies.ts
│   │   │   ├── 📄 crm-auto-follow-ups.ts
│   │   │   └── 📄 tenancy-isolation.ts
│   │   ├── 📁 examples
│   │   │   ├── 📝 README.md
│   │   │   ├── ⚙️ live-test-person.example.json
│   │   │   ├── 📄 mailboxes.example.txt
│   │   │   └── 📝 sender-knowledge.example.md
│   │   ├── 📁 lib
│   │   │   └── 📄 organization.ts
│   │   ├── 📁 release
│   │   │   └── 📄 prepare-public-repo.ts
│   │   ├── 📄 add-ai-booking-code.ts
│   │   ├── 📄 add-ai-calling-campaigns.ts
│   │   ├── 📄 add-ai-campaign-knowledge.ts
│   │   ├── 📄 add-ai-lead-instructions.ts
│   │   ├── 📄 add-ai-meeting-at.ts
│   │   ├── 📄 add-apollo-lead-columns.js
│   │   ├── 📄 add-apps-array.js
│   │   ├── 📄 add-call-campaign-status.ts
│   │   ├── 📄 add-call-recording-offset.ts
│   │   ├── 📄 add-call-session-agent-persona.ts
│   │   ├── 📄 add-call-session-direction.ts
│   │   ├── 📄 add-call-session-remote-rep.ts
│   │   ├── 📄 add-call-session-timeline.ts
│   │   ├── 📄 add-calling-station-lease.ts
│   │   ├── 📄 add-calling-station-link-fresh.ts
│   │   ├── 📄 add-calling-station-linked-phone.ts
│   │   ├── 📄 add-campaign-target-mode-column.js
│   │   ├── 📄 add-category-columns.js
│   │   ├── 📄 add-channel-settings.ts
│   │   ├── 📄 add-cloak-launcher.ts
│   │   ├── 📄 add-contact-call-status.ts
│   │   ├── 📄 add-crm-ai-instructions.ts
│   │   ├── 📄 add-crm-auto-follow-ups.ts
│   │   ├── 📄 add-crm-calling-instructions.ts
│   │   ├── 📄 add-crm-stage-rank.ts
│   │   ├── 📄 add-crm-whatsapp-channel.ts
│   │   ├── 📄 add-crm-whatsapp-record-channel.ts
│   │   ├── 📄 add-grid-folders.ts
│   │   ├── 📄 add-grid-provider-state.ts
│   │   ├── 📄 add-grid-table-view.ts
│   │   ├── 📄 add-grid-workbooks.ts
│   │   ├── 📄 add-is-parent-company-column.js
│   │   ├── 📄 add-job-runner-columns.js
│   │   ├── 📄 add-mailbox-working-hours.js
│   │   ├── 📄 add-mailboxes.ts
│   │   ├── 📄 add-organization-scope.ts
│   │   ├── 📄 add-people-phone.ts
│   │   ├── 📄 add-people-profile-picture.ts
│   │   ├── 📄 add-qualification-debug-column.js
│   │   ├── 📄 add-targeted-domains-revenue-column.js
│   │   ├── 📄 alter-qualification-tables.js
│   │   ├── 📄 apply-pending-crm-classifications.ts
│   │   ├── 📄 audit-cross-channel-identities.ts
│   │   ├── 📄 audit-email-people-parity.test.mjs
│   │   ├── 📄 audit-email-people-parity.ts
│   │   ├── 📄 audit-legacy-linkedin-identifiers.ts
│   │   ├── 📄 audit-linkedin-message-duplicates.ts
│   │   ├── 📄 audit-linkedin-migration-parity.ts
│   │   ├── 📄 audit-linkedin-provider-collisions.ts
│   │   ├── 📄 backfill-and-cleanup-all-bounce-mailboxes.ts
│   │   ├── 📄 backfill-bounced-recipients.ts
│   │   ├── 📄 backfill-campaign-people.ts
│   │   ├── 📄 backfill-crm-outreach-history.ts
│   │   ├── 📄 backfill-email-recipients.ts
│   │   ├── 📄 backfill-gmail-bounce-suppression.ts
│   │   ├── 📄 check-lead-column-drift.ts
│   │   ├── 📄 check-lead-schema.ts
│   │   ├── 📄 check-organization-scope.ts
│   │   ├── 📄 classify-legacy-raw-conflicts.ts
│   │   ├── 📄 cleanup-actioned-bounce-messages.ts
│   │   ├── 📄 cleanup-crm-identity-exceptions.ts
│   │   ├── 📄 create-api-keys.ts
│   │   ├── 📄 create-auth-tables.ts
│   │   ├── 📄 create-call-campaigns.ts
│   │   ├── 📄 create-call-sessions.ts
│   │   ├── 📄 create-calling-proxies.ts
│   │   ├── 📄 create-calling-stations.ts
│   │   ├── 📄 create-grid-tables.ts
│   │   ├── 📄 create-lead-tables.ts
│   │   ├── 📄 create-mailbox-queue.js
│   │   ├── 📄 create-outreach-tables.js
│   │   ├── 📄 create-people-crm-core.ts
│   │   ├── 📄 create-people-crm-foundation.ts
│   │   ├── 📄 create-people-crm-workflow.ts
│   │   ├── 📄 create-qualification-tables.js
│   │   ├── 📄 create-scheduled-job-runs.ts
│   │   ├── 📄 create-search-batches.ts
│   │   ├── 📄 create-whatsapp-campaign-tables.ts
│   │   ├── 📄 create-whatsapp-tables.ts
│   │   ├── 📄 crm-ai-instruction-blocks.ts
│   │   ├── 📄 export-people-migration-reconciliation.ts
│   │   ├── 📄 finalize-lead-tables.ts
│   │   ├── 📄 finalize-organization-scope.ts
│   │   ├── 📄 mark-linkedin-message-duplicates.ts
│   │   ├── 📄 migrate-env-to-integrations.ts
│   │   ├── 📄 migrate-grid-provider-credentials.ts
│   │   ├── 📄 move-mailbox-to-lead.js
│   │   ├── 📄 normalize-targeted-domains.js
│   │   ├── 📄 precompute-apps.js
│   │   ├── 📄 precompute-category-counts.js
│   │   ├── 📄 preflight-people-migration.ts
│   │   ├── 📄 queue-existing-crm-follow-ups.ts
│   │   ├── 📄 relax-crm-classification-review.ts
│   │   ├── 📄 repair-crm-followups.ts
│   │   ├── 📄 repair-crm-reclassified-drafts.ts
│   │   ├── 📄 repair-crm-stale-step-versions.ts
│   │   ├── 📄 replay-linkedin-webhooks.ts
│   │   ├── 📄 requeue-failed-crm-classifications.ts
│   │   ├── 📄 resolve-legacy-linkedin-identifiers.ts
│   │   ├── 📄 resolve-linkedin-provider-collisions.ts
│   │   ├── 📄 retire-stalled-linkedin-resolutions.ts
│   │   ├── 📄 retry-crm-failed-classifications.ts
│   │   ├── 📄 rollback-people-migration.ts
│   │   ├── 📄 rotate-integration-credentials.ts
│   │   ├── 📄 seed-crm-response-taxonomy.ts
│   │   ├── 📄 seed-crm-sender-knowledge.ts
│   │   ├── 📄 seed-langfuse-prompts.ts
│   │   ├── 📄 snapshot-active-outreach.ts
│   │   ├── 📄 test-integrations-live.ts
│   │   ├── 📄 test-lead-campaign-bridge.ts
│   │   ├── 📄 test-linkedin-webhook-inbox-fixture.sh
│   │   ├── 📄 test-linkedin-webhook-inbox.ts
│   │   ├── 📄 test-people-crm-core.ts
│   │   ├── 📄 test-people-crm-e2e.ts
│   │   ├── 📄 test-people-crm-foundation.ts
│   │   ├── 📄 test-people-crm-workflow.ts
│   │   └── 📄 verify-people-migration.ts
│   ├── 📁 services
│   │   └── 📁 call-worker
│   │       ├── 📁 src
│   │       │   ├── 📄 api.ts
│   │       │   ├── 📄 audioCheck.ts
│   │       │   ├── 📄 config.ts
│   │       │   ├── 📄 extension.test.ts
│   │       │   ├── 📄 extension.ts
│   │       │   ├── 📄 incoming.test.ts
│   │       │   ├── 📄 incoming.ts
│   │       │   ├── 📄 jobs.ts
│   │       │   ├── 📄 launchers.ts
│   │       │   ├── 📄 log.ts
│   │       │   ├── 📄 main.ts
│   │       │   ├── 📄 messaging.test.ts
│   │       │   ├── 📄 messaging.ts
│   │       │   ├── 📄 openStations.test.ts
│   │       │   ├── 📄 openStations.ts
│   │       │   ├── 📄 profiles.ts
│   │       │   ├── 📄 proxyRelay.ts
│   │       │   └── 📄 whatsapp.ts
│   │       ├── ⚙️ .gitignore
│   │       ├── 🐳 Dockerfile
│   │       ├── 📝 README.md
│   │       ├── 📄 bun.lock
│   │       ├── ⚙️ docker-compose.tunnel.yml
│   │       ├── 📄 docker-entrypoint.sh
│   │       ├── ⚙️ package.json
│   │       └── ⚙️ tsconfig.json
│   ├── 📁 src
│   │   ├── 📁 app
│   │   │   ├── 📁 @modal
│   │   │   │   ├── 📁 (.)crm
│   │   │   │   │   └── 📁 records
│   │   │   │   │       ├── 📁 [id]
│   │   │   │   │       │   ├── 📄 loading.tsx
│   │   │   │   │       │   └── 📄 page.tsx
│   │   │   │   │       └── 📄 layout.tsx
│   │   │   │   ├── 📁 (.)settings
│   │   │   │   │   ├── 📁 ai
│   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 api-keys
│   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 appearance
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 columns
│   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 email-accounts
│   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 email-connection
│   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 email-rules
│   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 instructions
│   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 knowledge
│   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 lead-categories
│   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 linkedin-accounts
│   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 linkedin-connection
│   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 linkedin-rules
│   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 members
│   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 organization
│   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 teams
│   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 whatsapp-accounts
│   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 whatsapp-calling
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 whatsapp-connection
│   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 whatsapp-rules
│   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 whatsapp-stations
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📄 layout.tsx
│   │   │   │   │   └── 📄 loading.tsx
│   │   │   │   ├── 📁 [...catchAll]
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   └── 📄 default.tsx
│   │   │   ├── 📁 accept-invitation
│   │   │   │   └── 📁 [id]
│   │   │   │       └── 📄 page.tsx
│   │   │   ├── 📁 analytics
│   │   │   │   ├── 📄 loading.tsx
│   │   │   │   └── 📄 page.tsx
│   │   │   ├── 📁 api
│   │   │   │   ├── 📁 ai
│   │   │   │   │   └── 📁 openrouter
│   │   │   │   │       ├── 📁 models
│   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │       └── 📁 settings
│   │   │   │   │           └── 📄 route.ts
│   │   │   │   ├── 📁 analytics
│   │   │   │   │   └── 📁 [view]
│   │   │   │   │       └── 📄 route.ts
│   │   │   │   ├── 📁 apps
│   │   │   │   │   └── 📁 list
│   │   │   │   │       └── 📄 route.ts
│   │   │   │   ├── 📁 auth
│   │   │   │   │   └── 📁 [...all]
│   │   │   │   │       └── 📄 route.ts
│   │   │   │   ├── 📁 call-recorder
│   │   │   │   │   └── 📁 calls
│   │   │   │   │       └── 📁 [id]
│   │   │   │   │           ├── 📁 agent-token
│   │   │   │   │           │   └── 📄 route.ts
│   │   │   │   │           ├── 📁 finish
│   │   │   │   │           │   └── 📄 route.ts
│   │   │   │   │           ├── 📁 heard-audio
│   │   │   │   │           │   └── 📄 route.ts
│   │   │   │   │           ├── 📁 outcome
│   │   │   │   │           │   └── 📄 route.ts
│   │   │   │   │           ├── 📁 phase
│   │   │   │   │           │   └── 📄 route.ts
│   │   │   │   │           ├── 📁 relay
│   │   │   │   │           │   └── 📄 route.ts
│   │   │   │   │           ├── 📁 started
│   │   │   │   │           │   └── 📄 route.ts
│   │   │   │   │           ├── 📁 upload-url
│   │   │   │   │           │   └── 📄 route.ts
│   │   │   │   │           └── 📄 route.ts
│   │   │   │   ├── 📁 call-worker
│   │   │   │   │   ├── 📁 calls
│   │   │   │   │   │   └── 📁 [id]
│   │   │   │   │   │       ├── 📁 release
│   │   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │   │       ├── 📁 timeline
│   │   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │   │       └── 📄 route.ts
│   │   │   │   │   ├── 📁 claim
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 leases
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 messages
│   │   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   │   └── 📁 result
│   │   │   │   │   │   │       └── 📄 route.ts
│   │   │   │   │   │   └── 📁 claim
│   │   │   │   │   │       └── 📄 route.ts
│   │   │   │   │   └── 📁 stations
│   │   │   │   │       └── 📁 [id]
│   │   │   │   │           ├── 📁 inbound
│   │   │   │   │           │   └── 📄 route.ts
│   │   │   │   │           ├── 📁 incoming
│   │   │   │   │           │   └── 📄 route.ts
│   │   │   │   │           ├── 📁 profile
│   │   │   │   │           │   ├── 📁 upload-url
│   │   │   │   │           │   │   └── 📄 route.ts
│   │   │   │   │           │   └── 📄 route.ts
│   │   │   │   │           └── 📁 state
│   │   │   │   │               └── 📄 route.ts
│   │   │   │   ├── 📁 calling
│   │   │   │   │   ├── 📁 agent
│   │   │   │   │   │   ├── 📁 rehearse
│   │   │   │   │   │   │   ├── 📁 voice
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   └── 📁 voice-sample
│   │   │   │   │   │       └── 📄 route.ts
│   │   │   │   │   ├── 📁 ai-campaigns
│   │   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   │   ├── 📁 launch
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 leads
│   │   │   │   │   │   │   │   ├── 📁 [contactId]
│   │   │   │   │   │   │   │   │   ├── 📁 call
│   │   │   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   │   ├── 📁 import
│   │   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 stations
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 stats
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 campaigns
│   │   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   │   ├── 📁 contacts
│   │   │   │   │   │   │   │   ├── 📁 import
│   │   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 contacts
│   │   │   │   │   │   └── 📁 [id]
│   │   │   │   │   │       ├── 📁 messages
│   │   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │   │       ├── 📁 person
│   │   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │   │       ├── 📁 photo
│   │   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │   │       ├── 📁 stage
│   │   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │   │       └── 📄 route.ts
│   │   │   │   │   ├── 📁 overview
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 photos
│   │   │   │   │   │   └── 📁 [personId]
│   │   │   │   │   │       └── 📁 [file]
│   │   │   │   │   │           └── 📄 route.ts
│   │   │   │   │   ├── 📁 proxies
│   │   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   └── 📁 stations
│   │   │   │   │       ├── 📁 [id]
│   │   │   │   │       │   ├── 📁 ai-settings
│   │   │   │   │       │   │   └── 📄 route.ts
│   │   │   │   │       │   ├── 📁 link
│   │   │   │   │       │   │   └── 📄 route.ts
│   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │       ├── 📁 ai-settings
│   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │       └── 📄 route.ts
│   │   │   │   ├── 📁 calls
│   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   ├── 📁 cancel
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 heard-audio
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 recording
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 relay
│   │   │   │   │   │   │   ├── 📁 hangup
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 transcribe
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   └── 📄 route.ts
│   │   │   │   ├── 📁 campaigns
│   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   ├── 📁 export
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 output
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 run
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 stop
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 stream
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 export
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   └── 📄 route.ts
│   │   │   │   ├── 📁 categories
│   │   │   │   │   └── 📁 counts
│   │   │   │   │       └── 📄 route.ts
│   │   │   │   ├── 📁 crm
│   │   │   │   │   ├── 📁 actions
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 categories
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 classifications
│   │   │   │   │   │   └── 📁 [id]
│   │   │   │   │   │       ├── 📁 acknowledge
│   │   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │   │       └── 📁 undo
│   │   │   │   │   │           └── 📄 route.ts
│   │   │   │   │   ├── 📁 drafts
│   │   │   │   │   │   └── 📁 [id]
│   │   │   │   │   │       ├── 📁 discard
│   │   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │   │       ├── 📁 regenerate
│   │   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │   │       ├── 📁 review
│   │   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │   │       ├── 📁 send
│   │   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │   │       └── 📄 route.ts
│   │   │   │   │   ├── 📁 identity-exceptions
│   │   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 knowledge
│   │   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 overview
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 people
│   │   │   │   │   │   └── 📁 [personId]
│   │   │   │   │   │       └── 📁 dnc
│   │   │   │   │   │           └── 📄 route.ts
│   │   │   │   │   ├── 📁 records
│   │   │   │   │   │   └── 📁 [id]
│   │   │   │   │   │       ├── 📁 [action]
│   │   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │   │       ├── 📁 classification
│   │   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │   │       ├── 📁 draft
│   │   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │   │       ├── 📁 sequence
│   │   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │   │       ├── 📁 stage
│   │   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │   │       └── 📄 route.ts
│   │   │   │   │   ├── 📁 send-attempts
│   │   │   │   │   │   └── 📁 [id]
│   │   │   │   │   │       └── 📁 reconcile
│   │   │   │   │   │           └── 📄 route.ts
│   │   │   │   │   ├── 📁 sequences
│   │   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   │   ├── 📁 publish
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 settings
│   │   │   │   │   │   └── 📁 ai-instructions
│   │   │   │   │   │       └── 📄 route.ts
│   │   │   │   │   └── 📁 subcategories
│   │   │   │   │       ├── 📁 [id]
│   │   │   │   │       │   ├── 📁 sequence
│   │   │   │   │       │   │   └── 📄 route.ts
│   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │       └── 📄 route.ts
│   │   │   │   ├── 📁 debug-env
│   │   │   │   │   └── 📄 route.ts
│   │   │   │   ├── 📁 domains
│   │   │   │   │   └── 📄 route.ts
│   │   │   │   ├── 📁 export
│   │   │   │   │   └── 📄 route.ts
│   │   │   │   ├── 📁 grid
│   │   │   │   │   ├── 📁 ai
│   │   │   │   │   │   ├── 📁 connections
│   │   │   │   │   │   │   └── 📁 [connectionId]
│   │   │   │   │   │   │       └── 📄 route.ts
│   │   │   │   │   │   └── 📁 providers
│   │   │   │   │   │       └── 📁 [providerKey]
│   │   │   │   │   │           └── 📁 connections
│   │   │   │   │   │               └── 📄 route.ts
│   │   │   │   │   ├── 📁 folders
│   │   │   │   │   │   ├── 📁 [folderId]
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 integrations
│   │   │   │   │   │   └── 📁 [integrationKey]
│   │   │   │   │   │       └── 📁 connections
│   │   │   │   │   │           └── 📄 route.ts
│   │   │   │   │   ├── 📁 tables
│   │   │   │   │   │   ├── 📁 [tableId]
│   │   │   │   │   │   │   ├── 📁 ai
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 campaigns
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 cell-details
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 cells
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 changes
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 columns
│   │   │   │   │   │   │   │   ├── 📁 [columnId]
│   │   │   │   │   │   │   │   │   ├── 📁 dedupe
│   │   │   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   │   │   ├── 📁 text-to-columns
│   │   │   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 duplicate
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 enrichments
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 export
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 formula-generate
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 formula-preview
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 import
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 rows
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 run
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 selection
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   └── 📁 workbooks
│   │   │   │   │       ├── 📁 [workbookId]
│   │   │   │   │       │   ├── 📁 tables
│   │   │   │   │       │   │   └── 📁 reorder
│   │   │   │   │       │   │       └── 📄 route.ts
│   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │       └── 📄 route.ts
│   │   │   │   ├── 📁 leads
│   │   │   │   │   ├── 📁 columns
│   │   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   │   ├── 📁 type-preview
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 companies
│   │   │   │   │   │   ├── 📁 suggest
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   └── 📁 people
│   │   │   │   │       ├── 📁 import
│   │   │   │   │       │   ├── 📁 template
│   │   │   │   │       │   │   └── 📄 route.ts
│   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │       └── 📄 route.ts
│   │   │   │   ├── 📁 linkedin
│   │   │   │   │   ├── 📁 accounts
│   │   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 hosted-auth
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 sync
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 analytics
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 campaigns
│   │   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   │   ├── 📁 chart-data
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 merge-fields
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 people
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 preview
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 template
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 upload
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 jobs
│   │   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   │   └── 📁 logs
│   │   │   │   │   │   │       └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 replay-webhooks
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 reset-daily-limits
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 run-outreach
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 run-search-queue
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 leads
│   │   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 bulk-delete
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 ids
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 template
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 upload
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 messages
│   │   │   │   │   │   ├── 📁 connections
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 crm-context
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 send
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 thread
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   └── 📁 unread-replied-count
│   │   │   │   │   │       └── 📄 route.ts
│   │   │   │   │   └── 📁 search
│   │   │   │   │       ├── 📁 batches
│   │   │   │   │       │   ├── 📁 [id]
│   │   │   │   │       │   │   ├── 📁 leads
│   │   │   │   │       │   │   │   └── 📄 route.ts
│   │   │   │   │       │   │   ├── 📁 queries
│   │   │   │   │       │   │   │   ├── 📁 rerun
│   │   │   │   │       │   │   │   │   └── 📄 route.ts
│   │   │   │   │       │   │   │   └── 📄 route.ts
│   │   │   │   │       │   │   ├── 📁 run
│   │   │   │   │       │   │   │   └── 📄 route.ts
│   │   │   │   │       │   │   └── 📄 route.ts
│   │   │   │   │       │   ├── 📁 upload
│   │   │   │   │       │   │   └── 📄 route.ts
│   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │       └── 📁 queue
│   │   │   │   │           ├── 📁 [id]
│   │   │   │   │           │   └── 📄 route.ts
│   │   │   │   │           ├── 📁 results
│   │   │   │   │           │   └── 📄 route.ts
│   │   │   │   │           └── 📁 template
│   │   │   │   │               └── 📄 route.ts
│   │   │   │   ├── 📁 nav
│   │   │   │   │   └── 📁 badges
│   │   │   │   │       └── 📄 route.ts
│   │   │   │   ├── 📁 outreach
│   │   │   │   │   ├── 📁 build-queue
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 campaigns
│   │   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   │   ├── 📁 leads
│   │   │   │   │   │   │   │   ├── 📁 [leadId]
│   │   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   │   ├── 📁 import
│   │   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 merge-fields
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 people
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 preview
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 inbox
│   │   │   │   │   │   ├── 📁 counts
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 drafts
│   │   │   │   │   │   │   └── 📁 [id]
│   │   │   │   │   │   │       ├── 📁 approve
│   │   │   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │   │   │       └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 filter-options
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 leads
│   │   │   │   │   │   │   └── 📁 [id]
│   │   │   │   │   │   │       ├── 📁 crm-context
│   │   │   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │   │   │       ├── 📁 reply
│   │   │   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │   │   │       └── 📁 thread
│   │   │   │   │   │   │           └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 messages
│   │   │   │   │   │   │   └── 📁 [id]
│   │   │   │   │   │   │       ├── 📁 important
│   │   │   │   │   │   │       │   └── 📄 route.ts
│   │   │   │   │   │   │       └── 📁 opened
│   │   │   │   │   │   │           └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 notes
│   │   │   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 tasks
│   │   │   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 mailboxes
│   │   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   │   ├── 📁 send-test
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 signature
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   ├── 📁 working-hours
│   │   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   ├── 📁 watch
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 tick
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 unsubscribe
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   └── 📁 webhooks
│   │   │   │   │       └── 📁 gmail-watch
│   │   │   │   │           └── 📄 route.ts
│   │   │   │   ├── 📁 parent-pending
│   │   │   │   │   └── 📄 route.ts
│   │   │   │   ├── 📁 qualify
│   │   │   │   │   └── 📄 route.ts
│   │   │   │   ├── 📁 settings
│   │   │   │   │   ├── 📁 api-keys
│   │   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 channel-rules
│   │   │   │   │   │   └── 📁 [channel]
│   │   │   │   │   │       └── 📄 route.ts
│   │   │   │   │   └── 📁 integrations
│   │   │   │   │       └── 📁 [key]
│   │   │   │   │           ├── 📁 webhooks
│   │   │   │   │           │   └── 📄 route.ts
│   │   │   │   │           └── 📄 route.ts
│   │   │   │   ├── 📁 setup
│   │   │   │   │   └── 📄 route.ts
│   │   │   │   ├── 📁 targeted-domains
│   │   │   │   │   └── 📁 [domain]
│   │   │   │   │       └── 📁 parent
│   │   │   │   │           └── 📄 route.ts
│   │   │   │   ├── 📁 v1
│   │   │   │   │   └── 📁 campaigns
│   │   │   │   │       ├── 📁 [id]
│   │   │   │   │       │   └── 📁 leads
│   │   │   │   │       │       ├── 📁 stop
│   │   │   │   │       │       │   └── 📄 route.ts
│   │   │   │   │       │       └── 📄 route.ts
│   │   │   │   │       └── 📄 route.ts
│   │   │   │   ├── 📁 webhooks
│   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 calcom
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 connection-accepted
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 message-received
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 unipile-account
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   ├── 📁 unipile-message
│   │   │   │   │   │   └── 📄 route.ts
│   │   │   │   │   └── 📁 whatsapp-message
│   │   │   │   │       └── 📄 route.ts
│   │   │   │   └── 📁 whatsapp
│   │   │   │       ├── 📁 accounts
│   │   │   │       │   ├── 📁 [id]
│   │   │   │       │   │   ├── 📁 backfill
│   │   │   │       │   │   │   └── 📄 route.ts
│   │   │   │       │   │   └── 📄 route.ts
│   │   │   │       │   ├── 📁 sync
│   │   │   │       │   │   └── 📄 route.ts
│   │   │   │       │   └── 📄 route.ts
│   │   │   │       ├── 📁 campaigns
│   │   │   │       │   ├── 📁 [id]
│   │   │   │       │   │   ├── 📁 leads
│   │   │   │       │   │   │   ├── 📁 [leadId]
│   │   │   │       │   │   │   │   └── 📄 route.ts
│   │   │   │       │   │   │   └── 📄 route.ts
│   │   │   │       │   │   ├── 📁 merge-fields
│   │   │   │       │   │   │   └── 📄 route.ts
│   │   │   │       │   │   ├── 📁 preview
│   │   │   │       │   │   │   └── 📄 route.ts
│   │   │   │       │   │   ├── 📁 upload
│   │   │   │       │   │   │   └── 📄 route.ts
│   │   │   │       │   │   └── 📄 route.ts
│   │   │   │       │   ├── 📄 parse.ts
│   │   │   │       │   └── 📄 route.ts
│   │   │   │       ├── 📁 chats
│   │   │   │       │   ├── 📁 [id]
│   │   │   │       │   │   ├── 📁 read
│   │   │   │       │   │   │   └── 📄 route.ts
│   │   │   │       │   │   └── 📄 route.ts
│   │   │   │       │   └── 📄 route.ts
│   │   │   │       ├── 📁 people
│   │   │   │       │   └── 📁 [personId]
│   │   │   │       │       └── 📁 thread
│   │   │   │       │           └── 📄 route.ts
│   │   │   │       └── 📁 send
│   │   │   │           └── 📄 route.ts
│   │   │   ├── 📁 calling
│   │   │   │   ├── 📁 [id]
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 campaigns
│   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 ai
│   │   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   │   └── 📁 new
│   │   │   │   │   │       └── 📄 page.tsx
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 messages
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📄 layout.tsx
│   │   │   │   └── 📄 page.tsx
│   │   │   ├── 📁 campaigns
│   │   │   │   ├── 📁 [id]
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   └── 📄 page.tsx
│   │   │   ├── 📁 crm
│   │   │   │   ├── 📁 actions
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 pipeline
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 records
│   │   │   │   │   └── 📁 [id]
│   │   │   │   │       ├── 📄 loading.tsx
│   │   │   │   │       └── 📄 page.tsx
│   │   │   │   ├── 📁 sequences
│   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   └── 📄 page.tsx
│   │   │   ├── 📁 demo
│   │   │   │   └── 📄 route.ts
│   │   │   ├── 📁 domains
│   │   │   │   └── 📄 page.tsx
│   │   │   ├── 📁 downloads
│   │   │   │   └── 📁 call-recorder
│   │   │   │       └── 📄 route.ts
│   │   │   ├── 📁 forgot-password
│   │   │   │   └── 📄 page.tsx
│   │   │   ├── 📁 leads
│   │   │   │   ├── 📄 loading.tsx
│   │   │   │   └── 📄 page.tsx
│   │   │   ├── 📁 linkedin
│   │   │   │   ├── 📁 campaigns
│   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 new
│   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 connections
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 jobs
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 leads
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 messages
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 search
│   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 webhooks
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📄 layout.tsx
│   │   │   │   └── 📄 page.tsx
│   │   │   ├── 📁 login
│   │   │   │   └── 📄 page.tsx
│   │   │   ├── 📁 onboarding
│   │   │   │   └── 📄 page.tsx
│   │   │   ├── 📁 outreach
│   │   │   │   ├── 📁 campaigns
│   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 new
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 inbox
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 notes
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 tasks
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   └── 📄 layout.tsx
│   │   │   ├── 📁 reset-password
│   │   │   │   ├── 📄 ResetPasswordForm.tsx
│   │   │   │   └── 📄 page.tsx
│   │   │   ├── 📁 settings
│   │   │   │   ├── 📁 ai
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 api-keys
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 appearance
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 columns
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 email-accounts
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 email-connection
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 email-rules
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 instructions
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 knowledge
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 lead-categories
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 linkedin-accounts
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 linkedin-connection
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 linkedin-rules
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 members
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 organization
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 teams
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 whatsapp-accounts
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 whatsapp-calling
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 whatsapp-connection
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 whatsapp-rules
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📁 whatsapp-stations
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📄 layout.tsx
│   │   │   │   ├── 📄 loading.tsx
│   │   │   │   └── 📄 page.tsx
│   │   │   ├── 📁 setup
│   │   │   │   ├── 📄 SetupForm.tsx
│   │   │   │   └── 📄 page.tsx
│   │   │   ├── 📁 sign-in
│   │   │   │   ├── 📄 SignInForm.tsx
│   │   │   │   └── 📄 page.tsx
│   │   │   ├── 📁 sign-up
│   │   │   │   ├── 📄 SignUpForm.tsx
│   │   │   │   └── 📄 page.tsx
│   │   │   ├── 📁 tables
│   │   │   │   ├── 📁 [workbookId]
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   ├── 📄 loading.tsx
│   │   │   │   └── 📄 page.tsx
│   │   │   ├── 📁 unsubscribe
│   │   │   │   └── 📄 page.tsx
│   │   │   ├── 📁 whatsapp
│   │   │   │   ├── 📁 campaigns
│   │   │   │   │   ├── 📁 [id]
│   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📁 new
│   │   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   │   └── 📄 page.tsx
│   │   │   │   │   ├── 📄 loading.tsx
│   │   │   │   │   └── 📄 page.tsx
│   │   │   │   └── 📄 layout.tsx
│   │   │   ├── 🖼️ apple-icon.png
│   │   │   ├── 🎨 globals.css
│   │   │   ├── 🖼️ icon.svg
│   │   │   ├── 📄 layout.tsx
│   │   │   ├── 📄 loading.tsx
│   │   │   ├── 📄 page.tsx
│   │   │   └── 📄 robots.ts
│   │   ├── 📁 components
│   │   │   ├── 📁 ai
│   │   │   │   ├── 📄 AiBrandIcon.tsx
│   │   │   │   └── 📄 ByokSettingsClient.tsx
│   │   │   ├── 📁 alignui
│   │   │   │   ├── 📄 avatar.tsx
│   │   │   │   ├── 📄 badge.tsx
│   │   │   │   ├── 📄 button.tsx
│   │   │   │   ├── 📄 checkbox.tsx
│   │   │   │   ├── 📄 divider.tsx
│   │   │   │   ├── 📄 dropdown.tsx
│   │   │   │   ├── 📄 input.tsx
│   │   │   │   ├── 📄 modal.tsx
│   │   │   │   ├── 📄 pagination.tsx
│   │   │   │   ├── 📄 popover.tsx
│   │   │   │   ├── 📄 segmented-control.tsx
│   │   │   │   ├── 📄 select.tsx
│   │   │   │   ├── 📄 status-badge.tsx
│   │   │   │   ├── 📄 switch.tsx
│   │   │   │   ├── 📄 tab-menu-vertical.tsx
│   │   │   │   ├── 📄 table.tsx
│   │   │   │   ├── 📄 textarea.tsx
│   │   │   │   └── 📄 tooltip.tsx
│   │   │   ├── 📁 analytics
│   │   │   │   ├── 📁 kit
│   │   │   │   │   ├── 📄 BarList.tsx
│   │   │   │   │   ├── 📄 CapacityMeter.tsx
│   │   │   │   │   ├── 📄 ChartCard.tsx
│   │   │   │   │   ├── 📄 ChartLegend.tsx
│   │   │   │   │   ├── 📄 DataTableView.tsx
│   │   │   │   │   ├── 📄 DeltaPill.tsx
│   │   │   │   │   ├── 📄 DonutChart.tsx
│   │   │   │   │   ├── 📄 EmptyChart.tsx
│   │   │   │   │   ├── 📄 ErrorState.tsx
│   │   │   │   │   ├── 📄 Frame.tsx
│   │   │   │   │   ├── 📄 FunnelChart.tsx
│   │   │   │   │   ├── 📄 KpiStrip.tsx
│   │   │   │   │   ├── 📄 ProgressList.tsx
│   │   │   │   │   ├── 📄 RankedList.tsx
│   │   │   │   │   ├── 📄 RateCell.tsx
│   │   │   │   │   ├── 📄 SectionHeading.tsx
│   │   │   │   │   ├── 📄 SegmentedBar.tsx
│   │   │   │   │   ├── 📄 SeriesStats.tsx
│   │   │   │   │   ├── 📄 Sparkline.tsx
│   │   │   │   │   ├── 📄 StatusDotBadge.tsx
│   │   │   │   │   ├── 📄 TickMeter.tsx
│   │   │   │   │   ├── 📄 TimeSeriesChart.tsx
│   │   │   │   │   └── 📄 index.ts
│   │   │   │   ├── 📁 views
│   │   │   │   │   ├── 📄 CrmCards.tsx
│   │   │   │   │   ├── 📄 EmailView.tsx
│   │   │   │   │   ├── 📄 LinkedinView.tsx
│   │   │   │   │   ├── 📄 OverviewView.tsx
│   │   │   │   │   ├── 📄 WhatsappView.tsx
│   │   │   │   │   ├── 📄 index.ts
│   │   │   │   │   └── 📄 types.ts
│   │   │   │   ├── 📄 AnalyticsClient.tsx
│   │   │   │   ├── 📄 range.ts
│   │   │   │   └── 📄 theme.ts
│   │   │   ├── 📁 auth
│   │   │   │   ├── 📄 AuthShell.tsx
│   │   │   │   ├── 📄 AuthShowcase.tsx
│   │   │   │   ├── 📄 GoogleButton.tsx
│   │   │   │   ├── 📄 SessionGate.tsx
│   │   │   │   ├── 📄 fields.tsx
│   │   │   │   └── 📄 safeFrom.ts
│   │   │   ├── 📁 brand
│   │   │   │   ├── 📁 fonts
│   │   │   │   │   ├── 📄 Geist-Medium.woff2
│   │   │   │   │   ├── 📄 Geist-OFL.txt
│   │   │   │   │   └── 📄 Geist-SemiBold.woff2
│   │   │   │   ├── 📄 Logo.tsx
│   │   │   │   ├── 📄 Mascot.tsx
│   │   │   │   ├── 📄 font.ts
│   │   │   │   ├── 🎨 mascot.module.css
│   │   │   │   └── 📄 mascotFrames.ts
│   │   │   ├── 📁 calling
│   │   │   │   ├── 📁 ai
│   │   │   │   │   ├── 📄 AiCampaignDetailClient.tsx
│   │   │   │   │   ├── 📄 AiCampaignOverview.tsx
│   │   │   │   │   ├── 📄 AiCampaignWizard.tsx
│   │   │   │   │   ├── 📄 AiCampaignsSection.tsx
│   │   │   │   │   ├── 📄 AiLeadDrawer.tsx
│   │   │   │   │   ├── 📄 AiLeadsTab.tsx
│   │   │   │   │   ├── 📄 AiSequenceTab.tsx
│   │   │   │   │   ├── 📄 AiSettingsTab.tsx
│   │   │   │   │   ├── 📄 AiStepsEditor.tsx
│   │   │   │   │   ├── 📄 KnowledgePicker.tsx
│   │   │   │   │   ├── 📄 StationHoursEditor.tsx
│   │   │   │   │   ├── 📄 aiShared.tsx
│   │   │   │   │   └── 📄 tabs.ts
│   │   │   │   ├── 📄 CallingPageHeader.tsx
│   │   │   │   ├── 📄 CallingSkeletons.tsx
│   │   │   │   ├── 📄 CampaignClient.tsx
│   │   │   │   ├── 📄 CampaignModals.tsx
│   │   │   │   ├── 📄 CampaignsClient.tsx
│   │   │   │   ├── 📄 CompanyNameField.tsx
│   │   │   │   ├── 📄 ContactPanel.tsx
│   │   │   │   ├── 📄 EditContactModal.tsx
│   │   │   │   ├── 📄 callingShared.tsx
│   │   │   │   ├── 📄 contactTabs.ts
│   │   │   │   ├── 📄 liveCallSelection.test.ts
│   │   │   │   ├── 📄 liveCallSelection.ts
│   │   │   │   └── 📄 useRefreshOnReturn.ts
│   │   │   ├── 📁 calls
│   │   │   │   ├── 📄 AgentOutcomeLine.tsx
│   │   │   │   ├── 📄 AgentRehearsal.tsx
│   │   │   │   ├── 📄 AgentVoiceRehearsal.tsx
│   │   │   │   ├── 📄 CallButton.tsx
│   │   │   │   ├── 📄 CallSessionBadge.tsx
│   │   │   │   ├── 📄 CallsCard.tsx
│   │   │   │   ├── 📄 LiveCallStrip.tsx
│   │   │   │   ├── 📄 RecordingPlayer.tsx
│   │   │   │   ├── 📄 RemoteRepCallBar.tsx
│   │   │   │   ├── 📄 VoicePreviewButton.tsx
│   │   │   │   ├── 📄 callStatus.ts
│   │   │   │   ├── 📄 echoLoopback.ts
│   │   │   │   ├── 📄 fields.tsx
│   │   │   │   ├── 📄 formatElapsed.test.ts
│   │   │   │   ├── 📄 formatElapsed.ts
│   │   │   │   ├── 📄 polling.ts
│   │   │   │   ├── 📄 remoteRepCall.ts
│   │   │   │   ├── 📄 remoteRepStage.test.ts
│   │   │   │   ├── 📄 remoteRepStage.ts
│   │   │   │   └── 📄 useLiveCall.ts
│   │   │   ├── 📁 campaigns
│   │   │   │   ├── 📄 CampaignDetailClient.tsx
│   │   │   │   ├── 📄 CampaignListClient.tsx
│   │   │   │   ├── 📄 CreateCampaignForm.tsx
│   │   │   │   └── 📄 DeleteCampaignButton.tsx
│   │   │   ├── 📁 crm
│   │   │   │   ├── 📄 ActionRowTools.tsx
│   │   │   │   ├── 📄 ContactAvatar.tsx
│   │   │   │   ├── 📄 CrmActionsClient.tsx
│   │   │   │   ├── 📄 CrmAiInstructions.tsx
│   │   │   │   ├── 📄 CrmKnowledgeClient.tsx
│   │   │   │   ├── 📄 CrmLayout.tsx
│   │   │   │   ├── 📄 CrmPipelineClient.tsx
│   │   │   │   ├── 📄 CrmRecordClient.tsx
│   │   │   │   ├── 📄 CrmRecordModal.tsx
│   │   │   │   ├── 📄 CrmSequenceEditor.tsx
│   │   │   │   ├── 📄 CrmSequencesClient.tsx
│   │   │   │   ├── 📄 CrmSettingsClient.tsx
│   │   │   │   ├── 📄 CrmSkeletons.tsx
│   │   │   │   ├── 📄 InboxCrmStrip.tsx
│   │   │   │   ├── 📄 StatusBadge.tsx
│   │   │   │   ├── 📄 crm-utils.ts
│   │   │   │   ├── 📄 recordEvents.ts
│   │   │   │   ├── 📄 recordPrefetch.ts
│   │   │   │   └── 📄 recordQueue.ts
│   │   │   ├── 📁 demo
│   │   │   │   └── 📄 DemoProvider.tsx
│   │   │   ├── 📁 grid
│   │   │   │   ├── 📄 AddColumnMenu.tsx
│   │   │   │   ├── 📄 AiDialog.tsx
│   │   │   │   ├── 📄 CellDetailsPanel.tsx
│   │   │   │   ├── 📄 ColumnConfigDialog.tsx
│   │   │   │   ├── 📄 ColumnMenu.tsx
│   │   │   │   ├── 📄 ColumnsMenu.tsx
│   │   │   │   ├── 📄 CreateCampaignFromGridDialog.tsx
│   │   │   │   ├── 📄 EnrichmentDialog.tsx
│   │   │   │   ├── 📄 FilterPanel.tsx
│   │   │   │   ├── 📄 GridClient.tsx
│   │   │   │   ├── 📄 GridLoader.tsx
│   │   │   │   ├── 📄 ImportDialog.tsx
│   │   │   │   ├── 📄 IntegrationIcon.tsx
│   │   │   │   ├── 📄 MoveTableDialog.tsx
│   │   │   │   ├── 📄 MoveToFolderDialog.tsx
│   │   │   │   ├── 📄 NewWorkbookDialog.tsx
│   │   │   │   ├── 📄 Popover.tsx
│   │   │   │   ├── 📄 SheetIcon.tsx
│   │   │   │   ├── 📄 SortPanel.tsx
│   │   │   │   ├── 📄 WorkbookClient.tsx
│   │   │   │   ├── 📄 WorkbookIcon.tsx
│   │   │   │   ├── 📄 WorkbookListClient.tsx
│   │   │   │   ├── 📄 columnTypes.ts
│   │   │   │   └── 🎨 grid-theme.css
│   │   │   ├── 📁 inbox
│   │   │   │   ├── 📁 shell
│   │   │   │   │   ├── 📄 Conversation.tsx
│   │   │   │   │   ├── 📄 DetailsPanel.tsx
│   │   │   │   │   ├── 📄 InboxRouteSkeleton.tsx
│   │   │   │   │   ├── 📄 InboxShell.tsx
│   │   │   │   │   └── 📄 hotkeys.ts
│   │   │   │   ├── 📄 EmailList.tsx
│   │   │   │   ├── 📄 EmailThread.tsx
│   │   │   │   ├── 📄 FilterPanel.tsx
│   │   │   │   ├── 📄 InboxClient.tsx
│   │   │   │   ├── 📄 InboxNav.tsx
│   │   │   │   ├── 📄 NotesTasksClient.tsx
│   │   │   │   ├── 📄 QuickCreateModal.tsx
│   │   │   │   ├── 📄 ReplyComposer.tsx
│   │   │   │   └── 📄 inboxSections.ts
│   │   │   ├── 📁 leads
│   │   │   │   ├── 📄 AddPeopleToCampaignModal.tsx
│   │   │   │   ├── 📄 CampaignCsvMappingDialog.tsx
│   │   │   │   ├── 📄 ColumnSettings.tsx
│   │   │   │   ├── 📄 CompaniesTable.tsx
│   │   │   │   ├── 📄 LeadCells.tsx
│   │   │   │   ├── 📄 LeadsClient.tsx
│   │   │   │   ├── 📄 LeadsFilterPopover.tsx
│   │   │   │   ├── 📄 PeopleImportModal.tsx
│   │   │   │   ├── 📄 PeopleTable.tsx
│   │   │   │   ├── 📄 SortableHead.tsx
│   │   │   │   └── 📄 leadTypes.ts
│   │   │   ├── 📁 linkedin
│   │   │   │   ├── 📁 campaigns
│   │   │   │   │   ├── 📄 CampaignLeadsTab.tsx
│   │   │   │   │   ├── 📄 CampaignOverview.tsx
│   │   │   │   │   ├── 📄 EditCampaignModal.tsx
│   │   │   │   │   └── 📄 metrics.ts
│   │   │   │   ├── 📁 ui
│   │   │   │   │   ├── 📄 badge.tsx
│   │   │   │   │   ├── 📄 button.tsx
│   │   │   │   │   └── 📄 dialog.tsx
│   │   │   │   ├── 📄 AccountsClient.tsx
│   │   │   │   ├── 📄 CampaignDetailClient.tsx
│   │   │   │   ├── 📄 CampaignsClient.tsx
│   │   │   │   ├── 📄 FilterSelect.tsx
│   │   │   │   ├── 📄 HostedAuth.tsx
│   │   │   │   ├── 📄 JobsClient.tsx
│   │   │   │   ├── 📄 LeadBulkActionBar.tsx
│   │   │   │   ├── 📄 LeadDetailPanel.tsx
│   │   │   │   ├── 📄 LeadSelectCheckbox.tsx
│   │   │   │   ├── 📄 LeadsClient.tsx
│   │   │   │   ├── 📄 LinkBirdLogo.tsx
│   │   │   │   ├── 📄 LinkedInAccountTag.tsx
│   │   │   │   ├── 📄 LinkedInCampaignWizard.tsx
│   │   │   │   ├── 📄 LinkedInPageHeader.tsx
│   │   │   │   ├── 📄 LinkedInSequenceEditor.tsx
│   │   │   │   ├── 📄 ListPagination.tsx
│   │   │   │   ├── 📄 MessagesLayout.tsx
│   │   │   │   ├── 📄 MessagesLoadingSkeleton.tsx
│   │   │   │   ├── 📄 SearchAccountPicker.tsx
│   │   │   │   ├── 📄 SearchBatchDetailClient.tsx
│   │   │   │   ├── 📄 SearchBatchesClient.tsx
│   │   │   │   ├── 📄 SenderAccountAvatar.tsx
│   │   │   │   └── 📄 WebhooksClient.tsx
│   │   │   ├── 📁 nav
│   │   │   │   ├── 📄 CommandPalette.tsx
│   │   │   │   └── 📄 navConfig.ts
│   │   │   ├── 📁 outreach
│   │   │   │   ├── 📁 wizard
│   │   │   │   │   ├── 📄 CampaignWizard.tsx
│   │   │   │   │   ├── 📄 StepLeads.tsx
│   │   │   │   │   ├── 📄 StepName.tsx
│   │   │   │   │   ├── 📄 StepReview.tsx
│   │   │   │   │   └── 📄 StepSequence.tsx
│   │   │   │   ├── 📄 AddMailboxButton.tsx
│   │   │   │   ├── 📄 AnalyticsTab.tsx
│   │   │   │   ├── 📄 CampaignDetailClient.tsx
│   │   │   │   ├── 📄 CampaignListClient.tsx
│   │   │   │   ├── 📄 CampaignProgressRing.tsx
│   │   │   │   ├── 📄 ConnectMailboxDialog.tsx
│   │   │   │   ├── 📄 ImportCampaignLeadsModal.tsx
│   │   │   │   ├── 📄 LeadActivityPanel.tsx
│   │   │   │   ├── 📄 LeadsTab.tsx
│   │   │   │   ├── 📄 MailboxTable.tsx
│   │   │   │   ├── 📄 MailboxesPageClient.tsx
│   │   │   │   ├── 📄 MergeFieldChips.tsx
│   │   │   │   ├── 📄 PreviewModal.tsx
│   │   │   │   ├── 📄 SequenceComposer.tsx
│   │   │   │   ├── 📄 SequenceTab.tsx
│   │   │   │   ├── 📄 SignatureModal.tsx
│   │   │   │   ├── 📄 UnsubscribeClient.tsx
│   │   │   │   └── 📄 WorkingHoursModal.tsx
│   │   │   ├── 📁 page
│   │   │   │   ├── 📄 DocsLink.tsx
│   │   │   │   ├── 📄 EmptyState.tsx
│   │   │   │   ├── 📄 PageHeader.tsx
│   │   │   │   ├── 📄 PageTabs.tsx
│   │   │   │   ├── 📝 README.md
│   │   │   │   ├── 📄 Skeletons.tsx
│   │   │   │   └── 📄 StatRow.tsx
│   │   │   ├── 📁 settings
│   │   │   │   ├── 📁 organization
│   │   │   │   │   ├── 📄 OrgGeneral.tsx
│   │   │   │   │   ├── 📄 OrgMembers.tsx
│   │   │   │   │   ├── 📄 OrgTeams.tsx
│   │   │   │   │   └── 📄 useOrgAccess.ts
│   │   │   │   ├── 📄 AccountLimitDialog.tsx
│   │   │   │   ├── 📄 AccountsOverview.tsx
│   │   │   │   ├── 📄 ApiKeysSettings.tsx
│   │   │   │   ├── 📄 AppearanceSettings.tsx
│   │   │   │   ├── 📄 CallingStationsSettings.tsx
│   │   │   │   ├── 📄 ChannelRulesForm.tsx
│   │   │   │   ├── 📄 ChannelSettingsPages.tsx
│   │   │   │   ├── 📄 InstructionsSettings.tsx
│   │   │   │   ├── 📄 PlatformConnection.tsx
│   │   │   │   ├── 📄 RecorderExtensionCard.tsx
│   │   │   │   ├── 📄 RequiresPlatform.tsx
│   │   │   │   ├── 📄 SettingsKit.tsx
│   │   │   │   ├── 📄 SettingsPage.tsx
│   │   │   │   ├── 📄 SettingsShell.tsx
│   │   │   │   ├── 📄 SettingsSkeletons.tsx
│   │   │   │   └── 📄 settingsNav.ts
│   │   │   ├── 📁 theme
│   │   │   │   ├── 📄 ThemeProvider.tsx
│   │   │   │   └── 📄 ThemeSwitch.tsx
│   │   │   ├── 📁 ui
│   │   │   │   ├── 📄 ActionsMenu.tsx
│   │   │   │   ├── 📄 Badge.tsx
│   │   │   │   ├── 📄 Select.tsx
│   │   │   │   ├── 📄 StatCard.tsx
│   │   │   │   ├── 📄 Tabs.tsx
│   │   │   │   └── 📄 responsive-hero-banner.tsx
│   │   │   ├── 📁 whatsapp
│   │   │   │   ├── 📁 campaigns
│   │   │   │   │   ├── 📄 EditWhatsappCampaignModal.tsx
│   │   │   │   │   ├── 📄 SenderPicker.tsx
│   │   │   │   │   ├── 📄 WhatsappCampaignDetailClient.tsx
│   │   │   │   │   ├── 📄 WhatsappCampaignLeadsTab.tsx
│   │   │   │   │   ├── 📄 WhatsappCampaignOverview.tsx
│   │   │   │   │   ├── 📄 WhatsappCampaignWizard.tsx
│   │   │   │   │   ├── 📄 WhatsappCampaignsClient.tsx
│   │   │   │   │   ├── 📄 WhatsappSequenceEditor.tsx
│   │   │   │   │   ├── 📄 api.ts
│   │   │   │   │   └── 📄 metrics.ts
│   │   │   │   ├── 📄 PersonWhatsappPanel.tsx
│   │   │   │   ├── 📄 WhatsappAccountsClient.tsx
│   │   │   │   ├── 📄 WhatsappLogo.tsx
│   │   │   │   ├── 📄 WhatsappMessagesClient.tsx
│   │   │   │   ├── 📄 WhatsappThread.tsx
│   │   │   │   └── 📄 usePolling.ts
│   │   │   ├── 📄 AppFilter.tsx
│   │   │   ├── 📄 AppShell.tsx
│   │   │   ├── 📄 CategoryFilter.tsx
│   │   │   ├── 📄 DialogProvider.tsx
│   │   │   ├── 📄 DomainsTable.tsx
│   │   │   ├── 📄 ExportModal.tsx
│   │   │   ├── 📄 Filters.tsx
│   │   │   ├── 📄 NavigationProvider.tsx
│   │   │   ├── 📄 Sidebar.tsx
│   │   │   ├── 📄 TableLoadingOverlay.tsx
│   │   │   └── 📄 TableSkeleton.tsx
│   │   ├── 📁 data
│   │   │   ├── ⚙️ apps.json
│   │   │   └── ⚙️ categories.json
│   │   ├── 📁 functions
│   │   │   ├── 📄 resolveProfiles.ts
│   │   │   ├── 📄 sendFollowUps.ts
│   │   │   ├── 📄 sendInvitations.ts
│   │   │   └── 📄 syncAllAccounts.ts
│   │   ├── 📁 hooks
│   │   │   └── 📄 use-tab-observer.ts
│   │   ├── 📁 jobs
│   │   │   ├── 📄 replayLinkedinWebhooks.ts
│   │   │   ├── 📄 resetDailyLimits.ts
│   │   │   ├── 📄 runOutreach.ts
│   │   │   └── 📄 runSearchQueue.ts
│   │   ├── 📁 lib
│   │   │   ├── 📁 ai
│   │   │   │   ├── 📁 providers
│   │   │   │   │   ├── 📄 anthropic.ts
│   │   │   │   │   ├── 📄 google.ts
│   │   │   │   │   ├── 📄 openai.ts
│   │   │   │   │   └── 📄 openrouter.ts
│   │   │   │   ├── 📁 server
│   │   │   │   │   ├── 📄 anthropic.ts
│   │   │   │   │   ├── 📄 google.ts
│   │   │   │   │   ├── 📄 openai.ts
│   │   │   │   │   ├── 📄 openrouter-errors.test.ts
│   │   │   │   │   ├── 📄 openrouter-errors.ts
│   │   │   │   │   ├── 📄 openrouter-runner.ts
│   │   │   │   │   ├── 📄 openrouter.ts
│   │   │   │   │   ├── 📄 registry.ts
│   │   │   │   │   ├── 📄 runtime.ts
│   │   │   │   │   ├── 📄 structuredCompletion.test.ts
│   │   │   │   │   ├── 📄 structuredCompletion.ts
│   │   │   │   │   ├── 📄 types.ts
│   │   │   │   │   └── 📄 verify.ts
│   │   │   │   ├── 📝 README.md
│   │   │   │   ├── 📄 byok.ts
│   │   │   │   ├── 📄 catalog.ts
│   │   │   │   ├── 📄 connections.ts
│   │   │   │   ├── 📄 openrouter-types.test.mjs
│   │   │   │   ├── 📄 openrouter-types.ts
│   │   │   │   └── 📄 types.ts
│   │   │   ├── 📁 analytics
│   │   │   │   ├── 📄 contract.test.ts
│   │   │   │   ├── 📄 contract.ts
│   │   │   │   ├── 📄 crm.server.ts
│   │   │   │   ├── 📄 email.server.ts
│   │   │   │   ├── 📄 linkedin.server.ts
│   │   │   │   ├── 📄 overview.server.ts
│   │   │   │   ├── 📄 server.test.ts
│   │   │   │   ├── 📄 server.ts
│   │   │   │   └── 📄 whatsapp.server.ts
│   │   │   ├── 📁 auth
│   │   │   │   ├── 📄 client.ts
│   │   │   │   ├── 📄 context.ts
│   │   │   │   ├── 📄 email.ts
│   │   │   │   ├── 📄 permissions.ts
│   │   │   │   ├── 📄 schema.ts
│   │   │   │   ├── 📄 server.ts
│   │   │   │   ├── 📄 setup.ts
│   │   │   │   ├── 📄 setupInput.test.ts
│   │   │   │   ├── 📄 setupInput.ts
│   │   │   │   ├── 📄 signup.ts
│   │   │   │   └── 📄 slug.ts
│   │   │   ├── 📁 calls
│   │   │   │   ├── 📁 aiCampaigns
│   │   │   │   │   ├── 📄 api.test.ts
│   │   │   │   │   ├── 📄 api.ts
│   │   │   │   │   ├── 📄 booking.ts
│   │   │   │   │   ├── 📄 brief.server.ts
│   │   │   │   │   ├── 📄 brief.test.ts
│   │   │   │   │   ├── 📄 brief.ts
│   │   │   │   │   ├── 📄 campaigns.server.test.ts
│   │   │   │   │   ├── 📄 campaigns.server.ts
│   │   │   │   │   ├── 📄 client.ts
│   │   │   │   │   ├── 📄 contract.ts
│   │   │   │   │   ├── 📄 engine.ts
│   │   │   │   │   ├── 📄 engineRules.test.ts
│   │   │   │   │   ├── 📄 engineRules.ts
│   │   │   │   │   ├── 📄 internalScheduler.ts
│   │   │   │   │   └── 📄 leadActivity.ts
│   │   │   │   ├── 📄 agentContext.test.ts
│   │   │   │   ├── 📄 agentContext.ts
│   │   │   │   ├── 📄 callTrace.ts
│   │   │   │   ├── 📄 callingInstructions.ts
│   │   │   │   ├── 📄 campaigns.test.ts
│   │   │   │   ├── 📄 campaigns.ts
│   │   │   │   ├── 📄 client.test.ts
│   │   │   │   ├── 📄 client.ts
│   │   │   │   ├── 📄 contactCallStatus.test.ts
│   │   │   │   ├── 📄 contactCallStatus.ts
│   │   │   │   ├── 📄 contract.ts
│   │   │   │   ├── 📄 crmFollowUp.test.ts
│   │   │   │   ├── 📄 crmFollowUp.ts
│   │   │   │   ├── 📄 digits.ts
│   │   │   │   ├── 📄 incoming.ts
│   │   │   │   ├── 📄 leadStage.ts
│   │   │   │   ├── 📄 leadStageRules.test.ts
│   │   │   │   ├── 📄 leadStageRules.ts
│   │   │   │   ├── 📄 liveAgent.test.ts
│   │   │   │   ├── 📄 liveAgent.ts
│   │   │   │   ├── 📄 overview.test.ts
│   │   │   │   ├── 📄 overview.ts
│   │   │   │   ├── 📄 overviewContract.test.ts
│   │   │   │   ├── 📄 overviewContract.ts
│   │   │   │   ├── 📄 overviewFormat.ts
│   │   │   │   ├── 📄 phone.server.ts
│   │   │   │   ├── 📄 phone.test.ts
│   │   │   │   ├── 📄 phone.ts
│   │   │   │   ├── 📄 proxies.ts
│   │   │   │   ├── 📄 recorderRelease.ts
│   │   │   │   ├── 📄 rehearsal.ts
│   │   │   │   ├── 📄 relayPcm.test.ts
│   │   │   │   ├── 📄 relayPcm.ts
│   │   │   │   ├── 📄 relayUplink.test.ts
│   │   │   │   ├── 📄 relayUplink.ts
│   │   │   │   ├── 📄 remoteRep.test.ts
│   │   │   │   ├── 📄 remoteRep.ts
│   │   │   │   ├── 📄 repRelay.server.test.ts
│   │   │   │   ├── 📄 repRelay.server.ts
│   │   │   │   ├── 📄 schema.ts
│   │   │   │   ├── 📄 sessions.test.ts
│   │   │   │   ├── 📄 sessions.ts
│   │   │   │   ├── 📄 stationContract.ts
│   │   │   │   ├── 📄 stationSettings.ts
│   │   │   │   ├── 📄 stations.ts
│   │   │   │   ├── 📄 storage.ts
│   │   │   │   ├── 📄 templates.test.ts
│   │   │   │   ├── 📄 templates.ts
│   │   │   │   ├── 📄 token.test.ts
│   │   │   │   ├── 📄 token.ts
│   │   │   │   ├── 📄 transcriptState.test.ts
│   │   │   │   ├── 📄 transcriptState.ts
│   │   │   │   ├── 📄 transcription.test.ts
│   │   │   │   ├── 📄 transcription.ts
│   │   │   │   ├── 📄 whatsappContact.test.ts
│   │   │   │   └── 📄 whatsappContact.ts
│   │   │   ├── 📁 channels
│   │   │   │   ├── 📄 rules.server.ts
│   │   │   │   ├── 📄 rules.test.ts
│   │   │   │   ├── 📄 rules.ts
│   │   │   │   └── 📄 schema.ts
│   │   │   ├── 📁 crm
│   │   │   │   ├── 📁 ai
│   │   │   │   │   ├── 📄 classify.test.ts
│   │   │   │   │   ├── 📄 classify.ts
│   │   │   │   │   ├── 📄 draft.test.ts
│   │   │   │   │   ├── 📄 draft.ts
│   │   │   │   │   ├── 📄 instructions.test.ts
│   │   │   │   │   ├── 📄 instructions.ts
│   │   │   │   │   └── 📄 types.ts
│   │   │   │   ├── 📄 actionGroups.server.ts
│   │   │   │   ├── 📄 actionGroups.ts
│   │   │   │   ├── 📄 aiSettings.test.ts
│   │   │   │   ├── 📄 aiSettings.ts
│   │   │   │   ├── 📄 api.ts
│   │   │   │   ├── 📄 autoFollowUpRules.test.ts
│   │   │   │   ├── 📄 autoFollowUpRules.ts
│   │   │   │   ├── 📄 autoFollowUps.ts
│   │   │   │   ├── 📄 callHistory.ts
│   │   │   │   ├── 📄 categories.ts
│   │   │   │   ├── 📄 channels.ts
│   │   │   │   ├── 📄 configuration.test.ts
│   │   │   │   ├── 📄 context.test.ts
│   │   │   │   ├── 📄 context.ts
│   │   │   │   ├── 📄 conversations.ts
│   │   │   │   ├── 📄 defaults.ts
│   │   │   │   ├── 📄 draftSender.test.ts
│   │   │   │   ├── 📄 draftSender.ts
│   │   │   │   ├── 📄 drafts.ts
│   │   │   │   ├── 📄 events.ts
│   │   │   │   ├── 📄 handlers.test.ts
│   │   │   │   ├── 📄 handlers.ts
│   │   │   │   ├── 📄 http.test.ts
│   │   │   │   ├── 📄 http.ts
│   │   │   │   ├── 📄 identity.test.ts
│   │   │   │   ├── 📄 identity.ts
│   │   │   │   ├── 📄 inboxContext.server.ts
│   │   │   │   ├── 📄 inboxContext.test.ts
│   │   │   │   ├── 📄 inboxContext.ts
│   │   │   │   ├── 📄 knowledge-service.ts
│   │   │   │   ├── 📄 knowledge.test.ts
│   │   │   │   ├── 📄 knowledge.ts
│   │   │   │   ├── 📄 manualOutbound.test.ts
│   │   │   │   ├── 📄 manualOutbound.ts
│   │   │   │   ├── 📄 operations.ts
│   │   │   │   ├── 📄 outreachHistory.test.ts
│   │   │   │   ├── 📄 outreachHistory.ts
│   │   │   │   ├── 📄 participants.ts
│   │   │   │   ├── 📄 policies.ts
│   │   │   │   ├── 📄 queries.ts
│   │   │   │   ├── 📄 queue.test.ts
│   │   │   │   ├── 📄 queue.ts
│   │   │   │   ├── 📄 records.ts
│   │   │   │   ├── 📄 repository.ts
│   │   │   │   ├── 📄 schema.ts
│   │   │   │   ├── 📄 send.email.test.ts
│   │   │   │   ├── 📄 send.ts
│   │   │   │   ├── 📄 send.whatsapp.test.ts
│   │   │   │   ├── 📄 sequences.ts
│   │   │   │   ├── 📄 stageMove.ts
│   │   │   │   ├── 📄 stateMachine.test.ts
│   │   │   │   ├── 📄 stateMachine.ts
│   │   │   │   ├── 📄 whatsappChannel.test.ts
│   │   │   │   ├── 📄 worker.test.ts
│   │   │   │   └── 📄 worker.ts
│   │   │   ├── 📁 demo
│   │   │   │   ├── 📄 clock.ts
│   │   │   │   ├── 📄 mode.test.ts
│   │   │   │   ├── 📄 mode.ts
│   │   │   │   └── 📄 openrouterCatalog.ts
│   │   │   ├── 📁 email
│   │   │   │   ├── 📄 htmlToText.ts
│   │   │   │   └── 📄 recipients.ts
│   │   │   ├── 📁 format
│   │   │   │   └── 📄 contact.ts
│   │   │   ├── 📁 grid
│   │   │   │   ├── 📁 runners
│   │   │   │   │   ├── 📄 ai.ts
│   │   │   │   │   ├── 📄 enrichment.ts
│   │   │   │   │   ├── 📄 formula.ts
│   │   │   │   │   ├── 📄 guards.test.ts
│   │   │   │   │   ├── 📄 guards.ts
│   │   │   │   │   ├── 📄 http.ts
│   │   │   │   │   ├── 📄 index.ts
│   │   │   │   │   ├── 📄 sandbox.ts
│   │   │   │   │   └── 📄 types.ts
│   │   │   │   ├── 📄 ai-columns.ts
│   │   │   │   ├── 📄 cascade-targets.test.ts
│   │   │   │   ├── 📄 cascade-targets.ts
│   │   │   │   ├── 📄 cell-input.test.ts
│   │   │   │   ├── 📄 cell-input.ts
│   │   │   │   ├── 📄 clipboard.test.mjs
│   │   │   │   ├── 📄 clipboard.ts
│   │   │   │   ├── 📄 column-operations.ts
│   │   │   │   ├── 📄 column-rules.test.ts
│   │   │   │   ├── 📄 columns.ts
│   │   │   │   ├── 📄 csv.test.mjs
│   │   │   │   ├── 📄 csv.ts
│   │   │   │   ├── 📄 enrichments.ts
│   │   │   │   ├── 📄 folders.ts
│   │   │   │   ├── 📄 formula-generator.ts
│   │   │   │   ├── 📄 formula-lookups.ts
│   │   │   │   ├── 📄 http-guard.test.ts
│   │   │   │   ├── 📄 import-rules.test.ts
│   │   │   │   ├── 📄 import.test.mjs
│   │   │   │   ├── 📄 import.ts
│   │   │   │   ├── 📄 json-pointer.ts
│   │   │   │   ├── 📄 pagination.test.mjs
│   │   │   │   ├── 📄 pagination.ts
│   │   │   │   ├── 📄 providers.ts
│   │   │   │   ├── 📄 query-view.test.ts
│   │   │   │   ├── 📄 query.ts
│   │   │   │   ├── 📄 queue.ts
│   │   │   │   ├── 📄 rows.ts
│   │   │   │   ├── 📄 run-request.test.ts
│   │   │   │   ├── 📄 run-request.ts
│   │   │   │   ├── 📄 sanitize.test.ts
│   │   │   │   ├── 📄 sanitize.ts
│   │   │   │   ├── 📄 schema.ts
│   │   │   │   ├── 📄 scope.ts
│   │   │   │   ├── 📄 table-fixes.test.ts
│   │   │   │   ├── 📄 tables.ts
│   │   │   │   ├── 📄 types.ts
│   │   │   │   ├── 📄 validate.test.ts
│   │   │   │   ├── 📄 validate.ts
│   │   │   │   ├── 📄 value-types.ts
│   │   │   │   ├── 📄 workbooks.ts
│   │   │   │   └── 📄 worker.ts
│   │   │   ├── 📁 http
│   │   │   │   ├── 📄 publicAppUrl.ts
│   │   │   │   └── 📄 validate.ts
│   │   │   ├── 📁 inbox
│   │   │   │   ├── 📄 crmContext.server.ts
│   │   │   │   ├── 📄 notesAndTasks.ts
│   │   │   │   ├── 📄 queries.ts
│   │   │   │   ├── 📄 replyRequest.test.ts
│   │   │   │   ├── 📄 replyRequest.ts
│   │   │   │   └── 📄 schema.ts
│   │   │   ├── 📁 integrations
│   │   │   │   ├── 📁 apollo
│   │   │   │   │   ├── 📄 actions.ts
│   │   │   │   │   ├── 📄 definition.ts
│   │   │   │   │   └── 📄 verify.ts
│   │   │   │   ├── 📁 cleanlist
│   │   │   │   │   ├── 📄 actions.test.mjs
│   │   │   │   │   ├── 📄 actions.ts
│   │   │   │   │   ├── 📄 definition.ts
│   │   │   │   │   └── 📄 verify.ts
│   │   │   │   ├── 📁 companyenrich
│   │   │   │   │   ├── 📝 README.md
│   │   │   │   │   ├── 📄 actions.test.ts
│   │   │   │   │   ├── 📄 actions.ts
│   │   │   │   │   ├── 📄 definition.ts
│   │   │   │   │   ├── 📄 filters.ts
│   │   │   │   │   ├── 📄 schemas.ts
│   │   │   │   │   ├── 📄 transport.ts
│   │   │   │   │   └── 📄 verify.ts
│   │   │   │   ├── 📁 contactout
│   │   │   │   │   ├── 📄 actions.ts
│   │   │   │   │   ├── 📄 definition.ts
│   │   │   │   │   └── 📄 verify.ts
│   │   │   │   ├── 📁 findymail
│   │   │   │   │   ├── 📄 actions.ts
│   │   │   │   │   ├── 📄 definition.ts
│   │   │   │   │   └── 📄 verify.ts
│   │   │   │   ├── 📁 fullenrich
│   │   │   │   │   ├── 📄 actions.ts
│   │   │   │   │   ├── 📄 definition.ts
│   │   │   │   │   └── 📄 verify.ts
│   │   │   │   ├── 📁 hunter
│   │   │   │   │   ├── 📄 actions.ts
│   │   │   │   │   ├── 📄 definition.ts
│   │   │   │   │   └── 📄 verify.ts
│   │   │   │   ├── 📁 icypeas
│   │   │   │   │   ├── 📄 actions.ts
│   │   │   │   │   ├── 📄 definition.ts
│   │   │   │   │   └── 📄 verify.ts
│   │   │   │   ├── 📁 leadmagic
│   │   │   │   │   ├── 📄 actions.ts
│   │   │   │   │   ├── 📄 definition.ts
│   │   │   │   │   └── 📄 verify.ts
│   │   │   │   ├── 📁 lusha
│   │   │   │   │   ├── 📄 actions.ts
│   │   │   │   │   ├── 📄 definition.ts
│   │   │   │   │   └── 📄 verify.ts
│   │   │   │   ├── 📁 millionverifier
│   │   │   │   │   ├── 📄 actions.ts
│   │   │   │   │   ├── 📄 definition.ts
│   │   │   │   │   └── 📄 verify.ts
│   │   │   │   ├── 📁 rocketreach
│   │   │   │   │   ├── 📄 actions.ts
│   │   │   │   │   ├── 📄 definition.ts
│   │   │   │   │   └── 📄 verify.ts
│   │   │   │   ├── 📁 semrush
│   │   │   │   │   ├── 📄 actions.ts
│   │   │   │   │   ├── 📄 definition.ts
│   │   │   │   │   └── 📄 verify.ts
│   │   │   │   ├── 📁 server
│   │   │   │   │   ├── 📄 helpers.ts
│   │   │   │   │   ├── 📄 registry.ts
│   │   │   │   │   └── 📄 types.ts
│   │   │   │   ├── 📁 similarweb
│   │   │   │   │   ├── 📄 actions.ts
│   │   │   │   │   ├── 📄 definition.ts
│   │   │   │   │   └── 📄 verify.ts
│   │   │   │   ├── 📁 snov
│   │   │   │   │   ├── 📄 actions.ts
│   │   │   │   │   ├── 📄 definition.ts
│   │   │   │   │   └── 📄 verify.ts
│   │   │   │   ├── 📁 zerobounce
│   │   │   │   │   ├── 📄 actions.ts
│   │   │   │   │   ├── 📄 definition.ts
│   │   │   │   │   └── 📄 verify.ts
│   │   │   │   ├── 📝 README.md
│   │   │   │   ├── 📄 catalog.ts
│   │   │   │   ├── 📄 credential-crypto.ts
│   │   │   │   ├── 📄 credentials.ts
│   │   │   │   ├── 📄 types.ts
│   │   │   │   └── 📄 verification.ts
│   │   │   ├── 📁 leads
│   │   │   │   ├── 📄 campaignAssignments.ts
│   │   │   │   ├── 📄 columns.ts
│   │   │   │   ├── 📄 companyName.test.ts
│   │   │   │   ├── 📄 companyName.ts
│   │   │   │   ├── 📄 gridCampaigns.test.mjs
│   │   │   │   ├── 📄 gridCampaigns.ts
│   │   │   │   ├── 📄 identity.test.mjs
│   │   │   │   ├── 📄 identity.ts
│   │   │   │   ├── 📄 importRows.test.ts
│   │   │   │   ├── 📄 importRows.ts
│   │   │   │   ├── 📄 legacyRaw.test.mjs
│   │   │   │   ├── 📄 legacyRaw.ts
│   │   │   │   ├── 📄 manualImport.test.ts
│   │   │   │   ├── 📄 manualImport.ts
│   │   │   │   ├── 📄 records.test.mjs
│   │   │   │   ├── 📄 records.ts
│   │   │   │   ├── 📄 schema.ts
│   │   │   │   ├── 📄 types.ts
│   │   │   │   ├── 📄 variables.test.mjs
│   │   │   │   └── 📄 variables.ts
│   │   │   ├── 📁 linkedin
│   │   │   │   ├── 📁 messages
│   │   │   │   │   ├── 📄 connectionList.server.ts
│   │   │   │   │   ├── 📄 connectionList.test.mjs
│   │   │   │   │   ├── 📄 connectionList.ts
│   │   │   │   │   ├── 📄 crmContext.server.ts
│   │   │   │   │   ├── 📄 crmContext.ts
│   │   │   │   │   ├── 📄 forwardToAgentSdr.ts
│   │   │   │   │   ├── 📄 inboundMessage.ts
│   │   │   │   │   ├── 📄 ingestCrmReply.ts
│   │   │   │   │   ├── 📄 sendFromInbox.test.ts
│   │   │   │   │   └── 📄 sendFromInbox.ts
│   │   │   │   ├── 📁 webhooks
│   │   │   │   │   ├── 📄 inbox.test.mjs
│   │   │   │   │   └── 📄 inbox.ts
│   │   │   │   ├── 📄 acceptanceMessage.ts
│   │   │   │   ├── 📄 campaignLeadStats.ts
│   │   │   │   ├── 📄 campaignLeads.ts
│   │   │   │   ├── 📄 campaignSequence.test.mjs
│   │   │   │   ├── 📄 campaignSequence.ts
│   │   │   │   ├── 📄 connectedAccounts.server.ts
│   │   │   │   ├── 📄 db.ts
│   │   │   │   ├── 📄 downloadBase64File.ts
│   │   │   │   ├── 📄 exportFailedLeads.ts
│   │   │   │   ├── 📄 filterLeadsClient.ts
│   │   │   │   ├── 📄 hostedAuthUrls.test.ts
│   │   │   │   ├── 📄 hostedAuthUrls.ts
│   │   │   │   ├── 📄 importLeads.test.mjs
│   │   │   │   ├── 📄 importLeads.ts
│   │   │   │   ├── 📄 importLeadsResponse.ts
│   │   │   │   ├── 📄 invitationMessage.ts
│   │   │   │   ├── 📄 inviteRetry.server.ts
│   │   │   │   ├── 📄 inviteRetry.ts
│   │   │   │   ├── 📄 jobLogSummary.ts
│   │   │   │   ├── 📄 jobTracker.ts
│   │   │   │   ├── 📄 leadListFilters.ts
│   │   │   │   ├── 📄 leadListSelect.ts
│   │   │   │   ├── 📄 leadMessages.ts
│   │   │   │   ├── 📄 leadOutreachEligibility.ts
│   │   │   │   ├── 📄 leadSelection.ts
│   │   │   │   ├── 📄 leadsTemplate.ts
│   │   │   │   ├── 📄 legacyIdentifierAudit.test.mjs
│   │   │   │   ├── 📄 linkedInAccountSelect.ts
│   │   │   │   ├── 📄 logInvitePipelineDiagnostics.ts
│   │   │   │   ├── 📄 messageDuplicateAudit.test.mjs
│   │   │   │   ├── 📄 messageDuplicateCleanup.test.mjs
│   │   │   │   ├── 📄 migrationParity.test.mjs
│   │   │   │   ├── 📄 migrationParity.ts
│   │   │   │   ├── 📄 nextAllowedRun.ts
│   │   │   │   ├── 📄 organizations.server.ts
│   │   │   │   ├── 📄 pagination.ts
│   │   │   │   ├── 📄 providerCollision.test.mjs
│   │   │   │   ├── 📄 renderLeadTemplates.test.mjs
│   │   │   │   ├── 📄 renderLeadTemplates.ts
│   │   │   │   ├── 📄 schema.ts
│   │   │   │   ├── 📄 searchAccountPicker.ts
│   │   │   │   ├── 📄 searchBatches.ts
│   │   │   │   ├── 📄 searchLeadLimit.server.ts
│   │   │   │   ├── 📄 searchLeadLimit.ts
│   │   │   │   ├── 📄 searchQueueTemplate.ts
│   │   │   │   ├── 📄 serializeError.ts
│   │   │   │   ├── 📄 timezone.ts
│   │   │   │   ├── 📄 utils.ts
│   │   │   │   └── 📄 workingHours.ts
│   │   │   ├── 📁 migration
│   │   │   │   ├── 📄 controls.test.mjs
│   │   │   │   └── 📄 controls.ts
│   │   │   ├── 📁 observability
│   │   │   │   ├── 📄 langfuse.test.ts
│   │   │   │   ├── 📄 langfuse.ts
│   │   │   │   ├── 📄 langfusePrompts.test.ts
│   │   │   │   ├── 📄 langfusePrompts.ts
│   │   │   │   ├── 📄 langfuseRouting.test.ts
│   │   │   │   └── 📄 langfuseRouting.ts
│   │   │   ├── 📁 outreach
│   │   │   │   ├── 📄 addressHeader.test.ts
│   │   │   │   ├── 📄 addressHeader.ts
│   │   │   │   ├── 📄 buildQueue.ts
│   │   │   │   ├── 📄 campaigns.ts
│   │   │   │   ├── 📄 gmail.test.mjs
│   │   │   │   ├── 📄 gmail.ts
│   │   │   │   ├── 📄 gmailSync.ts
│   │   │   │   ├── 📄 inboundIdentity.test.mjs
│   │   │   │   ├── 📄 inboundIdentity.ts
│   │   │   │   ├── 📄 internalScheduler.ts
│   │   │   │   ├── 📄 leadImport.test.mjs
│   │   │   │   ├── 📄 leadImport.ts
│   │   │   │   ├── 📄 mailboxWatch.ts
│   │   │   │   ├── 📄 mailboxes.ts
│   │   │   │   ├── 📄 orgScope.ts
│   │   │   │   ├── 📄 render.ts
│   │   │   │   ├── 📄 replyBridge.test.ts
│   │   │   │   ├── 📄 replyBridge.ts
│   │   │   │   ├── 📄 scheduler.ts
│   │   │   │   ├── 📄 schema.ts
│   │   │   │   ├── 📄 stopLeads.ts
│   │   │   │   ├── 📄 suppression.ts
│   │   │   │   ├── 📄 unsubscribeToken.test.ts
│   │   │   │   ├── 📄 unsubscribeToken.ts
│   │   │   │   └── 📄 workingHours.ts
│   │   │   ├── 📁 platform
│   │   │   │   ├── 📄 catalog.ts
│   │   │   │   ├── 📄 clients.ts
│   │   │   │   ├── 📄 credentials.ts
│   │   │   │   ├── 📄 unipileWebhooks.test.ts
│   │   │   │   ├── 📄 unipileWebhooks.ts
│   │   │   │   └── 📄 verify.ts
│   │   │   ├── 📁 prompts
│   │   │   │   ├── 📄 calls.ts
│   │   │   │   ├── 📄 crm.test.ts
│   │   │   │   ├── 📄 crm.ts
│   │   │   │   ├── 📄 grid.test.ts
│   │   │   │   ├── 📄 grid.ts
│   │   │   │   ├── 📄 qualification.ts
│   │   │   │   ├── 📄 registry.ts
│   │   │   │   ├── 📄 shared.test.ts
│   │   │   │   ├── 📄 shared.ts
│   │   │   │   ├── 📄 template.test.ts
│   │   │   │   ├── 📄 template.ts
│   │   │   │   ├── 📄 templates.server.ts
│   │   │   │   ├── 📄 templates.ts
│   │   │   │   ├── 📄 transcription.test.ts
│   │   │   │   ├── 📄 transcription.ts
│   │   │   │   └── 📄 types.ts
│   │   │   ├── 📁 publicApi
│   │   │   │   ├── 📄 http.ts
│   │   │   │   ├── 📄 keys.ts
│   │   │   │   ├── 📄 requests.test.ts
│   │   │   │   ├── 📄 requests.ts
│   │   │   │   ├── 📄 schema.ts
│   │   │   │   ├── 📄 token.test.ts
│   │   │   │   └── 📄 token.ts
│   │   │   ├── 📁 qualification
│   │   │   │   ├── 📄 ads.ts
│   │   │   │   ├── 📄 apollo.ts
│   │   │   │   ├── 📄 apolloLink.ts
│   │   │   │   ├── 📄 campaigns.ts
│   │   │   │   ├── 📄 config.ts
│   │   │   │   ├── 📄 domain.ts
│   │   │   │   ├── 📄 index.ts
│   │   │   │   ├── 📄 jobRunner.ts
│   │   │   │   ├── 📄 liveness.ts
│   │   │   │   ├── 📄 parentLookup.ts
│   │   │   │   ├── 📄 qualify.ts
│   │   │   │   ├── 📄 schema.ts
│   │   │   │   └── 📄 types.ts
│   │   │   ├── 📁 scheduler
│   │   │   │   ├── 📄 claims.ts
│   │   │   │   ├── 📄 config.ts
│   │   │   │   ├── 📄 dailyRollover.ts
│   │   │   │   ├── 📄 endpoint.ts
│   │   │   │   ├── 📄 internalScheduler.ts
│   │   │   │   ├── 📄 jobs.ts
│   │   │   │   ├── 📄 schedules.ts
│   │   │   │   ├── 📄 schema.ts
│   │   │   │   ├── 📄 slots.test.ts
│   │   │   │   └── 📄 slots.ts
│   │   │   ├── 📁 tenancy
│   │   │   │   ├── 📄 registry.ts
│   │   │   │   ├── 📄 scope.test.ts
│   │   │   │   └── 📄 scope.ts
│   │   │   ├── 📁 whatsapp
│   │   │   │   ├── 📁 campaigns
│   │   │   │   │   ├── 📄 campaigns.server.ts
│   │   │   │   │   ├── 📄 contract.ts
│   │   │   │   │   ├── 📄 engine.ts
│   │   │   │   │   ├── 📄 engineRules.test.ts
│   │   │   │   │   ├── 📄 engineRules.ts
│   │   │   │   │   ├── 📄 importMapping.test.ts
│   │   │   │   │   ├── 📄 importMapping.ts
│   │   │   │   │   ├── 📄 internalScheduler.ts
│   │   │   │   │   └── 📄 render.ts
│   │   │   │   ├── 📄 accounts.ts
│   │   │   │   ├── 📄 client.ts
│   │   │   │   ├── 📄 contract.ts
│   │   │   │   ├── 📄 crmBridge.ts
│   │   │   │   ├── 📄 delivery.ts
│   │   │   │   ├── 📄 errors.ts
│   │   │   │   ├── 📄 guardrails.test.ts
│   │   │   │   ├── 📄 guardrails.ts
│   │   │   │   ├── 📄 http.ts
│   │   │   │   ├── 📄 messages.ts
│   │   │   │   ├── 📄 parse.test.ts
│   │   │   │   ├── 📄 parse.ts
│   │   │   │   ├── 📄 schema.ts
│   │   │   │   ├── 📄 send.ts
│   │   │   │   ├── 📄 stationMessaging.ts
│   │   │   │   ├── 📄 stationParse.test.ts
│   │   │   │   └── 📄 stationParse.ts
│   │   │   ├── 📄 db.ts
│   │   │   ├── 📄 debugLog.ts
│   │   │   ├── 📄 queries.ts
│   │   │   ├── 📄 schema.ts
│   │   │   ├── 📄 support.test.ts
│   │   │   ├── 📄 support.ts
│   │   │   ├── 📄 timeZone.test.ts
│   │   │   └── 📄 timeZone.ts
│   │   ├── 📁 services
│   │   │   ├── 📄 unipile.service.test.mjs
│   │   │   ├── 📄 unipile.service.ts
│   │   │   ├── 📄 unipile.whatsapp.test.ts
│   │   │   └── 📄 unipile.whatsapp.ts
│   │   ├── 📁 utils
│   │   │   ├── 📄 cn.ts
│   │   │   ├── 📄 polymorphic.ts
│   │   │   ├── 📄 recursive-clone-children.ts
│   │   │   └── 📄 tv.ts
│   │   ├── 📄 instrumentation.ts
│   │   ├── 📄 proxy.test.ts
│   │   └── 📄 proxy.ts
│   ├── 📁 tests
│   │   └── 📁 fixtures
│   │       └── 📄 partial-people-backfill.sql
│   ├── ⚙️ .dockerignore
│   ├── ⚙️ .editorconfig
│   ├── ⚙️ .env.example
│   ├── ⚙️ .gitattributes
│   ├── ⚙️ .gitignore
│   ├── ⚙️ .gitleaksignore
│   ├── ⚙️ .nvmrc
│   ├── 📝 AGENTS.md
│   ├── 📝 CHANGELOG.md
│   ├── 📝 CLAUDE.md
│   ├── 📝 CODE_OF_CONDUCT.md
│   ├── 📝 CONTRIBUTING.md
│   ├── 🐳 Dockerfile
│   ├── 📝 GOVERNANCE.md
│   ├── 📄 LICENSE
│   ├── 📝 README.md
│   ├── 📝 SECURITY.md
│   ├── 📝 SUPPORT.md
│   ├── 📄 bun.lock
│   ├── ⚙️ docker-compose.build.yml
│   ├── ⚙️ docker-compose.external-db.yml
│   ├── ⚙️ docker-compose.yml
│   ├── 📄 drizzle.config.ts
│   ├── 📄 eslint.config.mjs
│   ├── 📄 next.config.ts
│   ├── ⚙️ package.json
│   ├── 📄 postcss.config.mjs
│   └── ⚙️ tsconfig.json
├── ⚙️ .gitkeep
└── 📝 README.md
```

---