# File Tree: support

**Root Path:** `/enterprise_os/business-os/agents/support`

```
├── 📁 chattermate.chat
│   ├── 📁 .claude
│   │   └── 📁 skills
│   │       └── 📁 write-e2e-test
│   │           └── 📝 SKILL.md
│   ├── 📁 .github
│   │   ├── 📁 ISSUE_TEMPLATE
│   │   │   ├── 📝 bug_report.md
│   │   │   └── 📝 feature_request.md
│   │   ├── 📁 actions
│   │   │   └── 📁 e2e-setup
│   │   │       └── ⚙️ action.yml
│   │   ├── 📁 images
│   │   │   ├── 🖼️ aiconfig-dark.webp
│   │   │   ├── 🖼️ aiconfig-light.webp
│   │   │   ├── 🖼️ analytics-dark.webp
│   │   │   ├── 🖼️ analytics-light.webp
│   │   │   ├── 🖼️ customization-dark.webp
│   │   │   ├── 🖼️ customization-light.webp
│   │   │   ├── 🖼️ faq-dark.webp
│   │   │   ├── 🖼️ faq-light.webp
│   │   │   ├── 🖼️ help-center.webp
│   │   │   ├── 🖼️ inbox-dark.webp
│   │   │   ├── 🖼️ inbox-light.webp
│   │   │   ├── 🖼️ integrations-dark.webp
│   │   │   ├── 🖼️ integrations-light.webp
│   │   │   ├── 🖼️ logo-dark.svg
│   │   │   ├── 🖼️ logo.svg
│   │   │   ├── 🖼️ mcp-dark.webp
│   │   │   ├── 🖼️ mcp-light.webp
│   │   │   ├── 🖼️ people-dark.webp
│   │   │   ├── 🖼️ people-light.webp
│   │   │   ├── 🖼️ person-dark.webp
│   │   │   ├── 🖼️ person-light.webp
│   │   │   ├── 🖼️ tickets-dark.webp
│   │   │   ├── 🖼️ tickets-light.webp
│   │   │   ├── 🖼️ widget.webp
│   │   │   ├── 🖼️ workflow-dark.webp
│   │   │   └── 🖼️ workflow-light.webp
│   │   ├── 📁 workflows
│   │   │   ├── ⚙️ e2e.yml
│   │   │   ├── ⚙️ publish-images.yml
│   │   │   └── ⚙️ test.yml
│   │   └── 📝 pull_request_template.md
│   ├── 📁 backend
│   │   ├── 📁 alembic
│   │   │   ├── 📁 versions
│   │   │   │   ├── 🐍 013174e15242_add_priority_to_knowledge_queue.py
│   │   │   │   ├── 🐍 0cf34ff05aee_merge_guardrails_and_chat_initiation.py
│   │   │   │   ├── 🐍 0cf5fa1db0cb_add_teamid_to_agent_sessions.py
│   │   │   │   ├── 🐍 0ee9dbc73d9e_removed_message_node_specific_fields.py
│   │   │   │   ├── 🐍 1493b8279a2f_added_shopify_models.py
│   │   │   │   ├── 🐍 186c65ae9406_added_rating_table.py
│   │   │   │   ├── 🐍 2037204bbebf_add_guardrails_node_type.py
│   │   │   │   ├── 🐍 2381319791e8_merge_multiple_heads.py
│   │   │   │   ├── 🐍 2fd826882d08_add_workflow_history_column.py
│   │   │   │   ├── 🐍 30caca239191_add_jira_config.py
│   │   │   │   ├── 🐍 520df92643e3_added_chattermate_ai_model.py
│   │   │   │   ├── 🐍 52e6ca829bb8_make_user_org_and_role_nullable.py
│   │   │   │   ├── 🐍 537f2b7d4a7c_added_end_chat_support.py
│   │   │   │   ├── 🐍 5b5f936cd9e4_role_remove_name_alone_as_unique.py
│   │   │   │   ├── 🐍 621095beb234_add_mcp_tools_tables.py
│   │   │   │   ├── 🐍 6885c9f36712_add_chat_style_and_widget_position_to_agent_customizations.py
│   │   │   │   ├── 🐍 7991b4fc00d8_added_wlecome_header_and_title.py
│   │   │   │   ├── 🐍 7af9828611e7_add_oauth_state_fields_to_shopify_shops.py
│   │   │   │   ├── 🐍 7fd0447b3d45_workflow_tables_added.py
│   │   │   │   ├── 🐍 85364d188f15_merge_heads.py
│   │   │   │   ├── 🐍 89a4f4898aa4_change_datetime_to_timestamp_with_.py
│   │   │   │   ├── 🐍 910bfe03518b_make_knowledge_queue_user_id_nullable.py
│   │   │   │   ├── 🐍 91a148726029_add_extra_data_to_agent_sessions.py
│   │   │   │   ├── 🐍 9a01e6b653b2_add_agent_shopify_config_with_shop_.py
│   │   │   │   ├── 🐍 9ce623009955_added_new_node_type_user_input.py 14-13-41-620.py
│   │   │   │   ├── 🐍 a1b2c3d4e5f6_add_chat_initiation_messages.py
│   │   │   │   ├── 🐍 a1dbf557bbb0_merge_ai_ticketing_agent_queue_heads.py
│   │   │   │   ├── 🐍 a8efc6b31aa8_merge_crm_and_chat_session_idx_heads.py
│   │   │   │   ├── 🐍 abc123456789_add_file_attachments_table.py
│   │   │   │   ├── 🐍 add_agent_ai_replies_toggle_001.py
│   │   │   │   ├── 🐍 add_agent_guardrail_prompt_001.py
│   │   │   │   ├── 🐍 add_agent_ticketing_toggle_001.py
│   │   │   │   ├── 🐍 add_ai_disclaimer_toggle_001.py
│   │   │   │   ├── 🐍 add_allow_attachments_001.py
│   │   │   │   ├── 🐍 add_allow_new_chat_001.py
│   │   │   │   ├── 🐍 add_allowed_attachment_types_001.py
│   │   │   │   ├── 🐍 add_channel_tables_001.py
│   │   │   │   ├── 🐍 add_chat_session_idx_001.py
│   │   │   │   ├── 🐍 add_crm_customer_syncs_001.py
│   │   │   │   ├── 🐍 add_crm_tables_001_add_crm_tables.py
│   │   │   │   ├── 🐍 add_customer_phone_001_add_customer_phone.py
│   │   │   │   ├── 🐍 add_db_connector_row_scope.py
│   │   │   │   ├── 🐍 add_faq_seo_fields.py
│   │   │   │   ├── 🐍 add_guardrails_layer_001.py
│   │   │   │   ├── 🐍 add_hc_chat_widget_001_add_chat_widget_enabled.py
│   │   │   │   ├── 🐍 add_hc_cta_enabled_001_add_cta_enabled.py
│   │   │   │   ├── 🐍 add_hc_faq_feedback_001_add_faq_feedback.py
│   │   │   │   ├── 🐍 add_hc_faq_slug_001_add_faq_slug.py
│   │   │   │   ├── 🐍 add_hc_faq_url_path_001_add_preserved_paths.py
│   │   │   │   ├── 🐍 add_hc_favicon_url.py
│   │   │   │   ├── 🐍 add_hc_job_meter_001_add_job_metering.py
│   │   │   │   ├── 🐍 add_invest_glassbox_001_add_glassbox.py
│   │   │   │   ├── 🐍 add_investigation_metered.py
│   │   │   │   ├── 🐍 add_investigation_runs_001_add_runs.py
│   │   │   │   ├── 🐍 add_mcp_usage_guidance_001.py
│   │   │   │   ├── 🐍 add_notif_prefs_001_user_notification_settings.py
│   │   │   │   ├── 🐍 add_openai_compat_ai_model_001.py
│   │   │   │   ├── 🐍 add_require_token_auth_001.py
│   │   │   │   ├── 🐍 add_run_connector_status_001.py
│   │   │   │   ├── 🐍 add_sentiment_analysis_001.py
│   │   │   │   ├── 🐍 add_slack_integration_001.py
│   │   │   │   ├── 🐍 add_ticket_csat.py
│   │   │   │   ├── 🐍 add_ticketing_core_001_add_native_ticketing.py
│   │   │   │   ├── 🐍 add_tkt_db_ssh_001_add_ssh.py
│   │   │   │   ├── 🐍 add_tkt_phase4_001_add_phase4.py
│   │   │   │   ├── 🐍 add_widget_apps_001.py
│   │   │   │   ├── 🐍 agent_actions_001.py
│   │   │   │   ├── 🐍 agent_quick_replies_001.py
│   │   │   │   ├── 🐍 auth_session_method_001.py
│   │   │   │   ├── 🐍 auth_sessions_001.py
│   │   │   │   ├── 🐍 b2c3d4e5f6a7_add_customer_meta_data.py
│   │   │   │   ├── 🐍 b365b8447598_initial_version.py
│   │   │   │   ├── 🐍 b7c4e91a2d38_add_agent_queue_and_people_permissions.py
│   │   │   │   ├── 🐍 bdaa7a5d6109_removed_node_specific_fields.py
│   │   │   │   ├── 🐍 c1d2e3f4a5b6_add_premium_chat_styles_and_show_citations.py
│   │   │   │   ├── 🐍 c3d4e5f6a7b8_add_lead_capture.py
│   │   │   │   ├── 🐍 chat_channel_status_001.py
│   │   │   │   ├── 🐍 chattermate_model_gpt6_luna_001.py
│   │   │   │   ├── 🐍 conversation_titles_001.py
│   │   │   │   ├── 🐍 crm_sync_varchar_001_crm_target_varchar.py
│   │   │   │   ├── 🐍 d2e3f4a5b6c7_add_contact_collection_columns.py
│   │   │   │   ├── 🐍 d4e5f6a7b8c9_add_customer_merge.py
│   │   │   │   ├── 🐍 d9a4b9902f80_add_attempts_to_otp_table.py
│   │   │   │   ├── 🐍 dc827ab30bd4_add_progress_tracking_to_knowledge_queue.py
│   │   │   │   ├── 🐍 dd0e5ceefe4b_added_new_node_type.py
│   │   │   │   ├── 🐍 drop_slack_tables_001.py
│   │   │   │   ├── 🐍 e252efacd083_agent_createddate_added.py
│   │   │   │   ├── 🐍 e3f4a5b6c7d8_add_aurora_chat_style.py
│   │   │   │   ├── 🐍 e5f6a7b8c9d0_add_customer_is_authenticated.py
│   │   │   │   ├── 🐍 e65e1b8e7e3c_add_jira_agent_config.py
│   │   │   │   ├── 🐍 erasure_fk_indexes_001.py
│   │   │   │   ├── 🐍 f3dad24474e0_add_rate_limiting_fields_to_agent_model.py
│   │   │   │   ├── 🐍 f4a5b6c7d8e9_add_sunrise_style_and_quick_actions.py
│   │   │   │   ├── 🐍 f7a1c2d3e4b5_add_faq_help_center.py
│   │   │   │   ├── 🐍 fa04f644fc0c_added_user_id_in_rating_table.py
│   │   │   │   ├── 🐍 fcm_tokens_per_device_001.py
│   │   │   │   ├── 🐍 ff48f854bcbf_add_ticket_fields_to_session.py
│   │   │   │   ├── 🐍 hc_article_image_paths.py
│   │   │   │   ├── 🐍 idx_kq_org_status_001.py
│   │   │   │   ├── 🐍 integration_secrets_001.py
│   │   │   │   ├── 🐍 journeys_001.py
│   │   │   │   ├── 🐍 kq_pages_learned_001.py
│   │   │   │   ├── 🐍 merge_hc_url_path_001.py
│   │   │   │   ├── 🐍 merge_reply_limits_gpt6_001.py
│   │   │   │   ├── 🐍 merge_tkt_csat_001.py
│   │   │   │   ├── 🐍 merge_tkt_phone_001.py
│   │   │   │   ├── 🐍 normalise_upload_prefix_001.py
│   │   │   │   ├── 🐍 org_domain_not_unique_001.py
│   │   │   │   ├── 🐍 org_lookup_indexes_001.py
│   │   │   │   ├── 🐍 purge_mangled_crawl_pages_001.py
│   │   │   │   ├── 🐍 relative_hc_upload_urls.py
│   │   │   │   ├── 🐍 repair_agent_role_seed_001.py
│   │   │   │   ├── 🐍 reply_limits_001.py
│   │   │   │   ├── 🐍 session_conversation_key_001.py
│   │   │   │   ├── 🐍 shopify_expiring_tokens_001.py
│   │   │   │   ├── 🐍 user_identities_001.py
│   │   │   │   ├── 🐍 verified_email_key_001.py
│   │   │   │   ├── 🐍 widget_allowed_domains_001.py
│   │   │   │   └── 🐍 widget_key_lookup_001.py
│   │   │   ├── 📄 README
│   │   │   ├── 🐍 env.py
│   │   │   └── 📄 script.py.mako
│   │   ├── 📁 app
│   │   │   ├── 📁 agents
│   │   │   │   ├── 📁 host_actions
│   │   │   │   │   ├── 🐍 __init__.py
│   │   │   │   │   ├── 🐍 spec.py
│   │   │   │   │   ├── 🐍 tools.py
│   │   │   │   │   └── 🐍 turns.py
│   │   │   │   ├── 🐍 channel_products.py
│   │   │   │   ├── 🐍 chat_agent.py
│   │   │   │   ├── 🐍 choice_prompt.py
│   │   │   │   ├── 🐍 encrypted_storage.py
│   │   │   │   ├── 🐍 faq_generator.py
│   │   │   │   ├── 🐍 guardrail_policy.py
│   │   │   │   ├── 🐍 handover_prompt.py
│   │   │   │   ├── 🐍 history_memory.py
│   │   │   │   ├── 🐍 structured_output.py
│   │   │   │   ├── 🐍 ticket_investigator.py
│   │   │   │   └── 🐍 transfer_agent.py
│   │   │   ├── 📁 api
│   │   │   │   ├── 📁 channels
│   │   │   │   │   ├── 🐍 __init__.py
│   │   │   │   │   ├── 🐍 accounts.py
│   │   │   │   │   ├── 🐍 agent_config.py
│   │   │   │   │   ├── 🐍 email.py
│   │   │   │   │   ├── 🐍 line.py
│   │   │   │   │   ├── 🐍 meta.py
│   │   │   │   │   ├── 🐍 slack.py
│   │   │   │   │   ├── 🐍 sms.py
│   │   │   │   │   ├── 🐍 telegram.py
│   │   │   │   │   └── 🐍 whatsapp_messaging.py
│   │   │   │   ├── 📁 help_center
│   │   │   │   │   ├── 🐍 __init__.py
│   │   │   │   │   ├── 🐍 branding.py
│   │   │   │   │   ├── 🐍 domain.py
│   │   │   │   │   ├── 🐍 faqs.py
│   │   │   │   │   └── 🐍 generation.py
│   │   │   │   ├── 📁 webhooks
│   │   │   │   │   ├── 🐍 __init__.py
│   │   │   │   │   ├── 🐍 common.py
│   │   │   │   │   ├── 🐍 email.py
│   │   │   │   │   ├── 🐍 line.py
│   │   │   │   │   ├── 🐍 meta.py
│   │   │   │   │   ├── 🐍 slack.py
│   │   │   │   │   ├── 🐍 sms.py
│   │   │   │   │   └── 🐍 telegram.py
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   ├── 🐍 agent.py
│   │   │   │   ├── 🐍 agent_actions.py
│   │   │   │   ├── 🐍 agent_logo.py
│   │   │   │   ├── 🐍 ai_setup.py
│   │   │   │   ├── 🐍 analytics.py
│   │   │   │   ├── 🐍 chat.py
│   │   │   │   ├── 🐍 crm.py
│   │   │   │   ├── 🐍 file_upload.py
│   │   │   │   ├── 🐍 help_center_images.py
│   │   │   │   ├── 🐍 help_center_public.py
│   │   │   │   ├── 🐍 jira.py
│   │   │   │   ├── 🐍 journeys.py
│   │   │   │   ├── 🐍 knowledge.py
│   │   │   │   ├── 🐍 lead_capture.py
│   │   │   │   ├── 🐍 mcp_tool.py
│   │   │   │   ├── 🐍 notification.py
│   │   │   │   ├── 🐍 organizations.py
│   │   │   │   ├── 🐍 people.py
│   │   │   │   ├── 🐍 roles.py
│   │   │   │   ├── 🐍 session_to_agent.py
│   │   │   │   ├── 🐍 shopify.py
│   │   │   │   ├── 🐍 sso.py
│   │   │   │   ├── 🐍 ticket_db_connectors.py
│   │   │   │   ├── 🐍 ticket_webhooks.py
│   │   │   │   ├── 🐍 tickets.py
│   │   │   │   ├── 🐍 token.py
│   │   │   │   ├── 🐍 user_groups.py
│   │   │   │   ├── 🐍 user_identities.py
│   │   │   │   ├── 🐍 users.py
│   │   │   │   ├── 🐍 widget.py
│   │   │   │   ├── 🐍 widget_actions.py
│   │   │   │   ├── 🐍 widget_apps.py
│   │   │   │   ├── 🐍 widget_chat.py
│   │   │   │   ├── 🐍 widget_common.py
│   │   │   │   ├── 🐍 widget_email_check.py
│   │   │   │   ├── 🐍 widget_feedback.py
│   │   │   │   ├── 🐍 widget_frame.py
│   │   │   │   ├── 🐍 widget_history.py
│   │   │   │   ├── 🐍 widget_journeys.py
│   │   │   │   ├── 🐍 widget_products.py
│   │   │   │   ├── 🐍 widget_suggestions.py
│   │   │   │   ├── 🐍 workflow.py
│   │   │   │   └── 🐍 workflow_node.py
│   │   │   ├── 📁 cards
│   │   │   │   ├── 📁 locales
│   │   │   │   │   ├── ⚙️ ar.json
│   │   │   │   │   ├── ⚙️ da.json
│   │   │   │   │   ├── ⚙️ de.json
│   │   │   │   │   ├── ⚙️ en.json
│   │   │   │   │   ├── ⚙️ es.json
│   │   │   │   │   ├── ⚙️ fi.json
│   │   │   │   │   ├── ⚙️ fr.json
│   │   │   │   │   ├── ⚙️ hi.json
│   │   │   │   │   ├── ⚙️ it.json
│   │   │   │   │   ├── ⚙️ ja.json
│   │   │   │   │   ├── ⚙️ ko.json
│   │   │   │   │   ├── ⚙️ nb.json
│   │   │   │   │   ├── ⚙️ nl.json
│   │   │   │   │   ├── ⚙️ pl.json
│   │   │   │   │   ├── ⚙️ pt.json
│   │   │   │   │   ├── ⚙️ ru.json
│   │   │   │   │   ├── ⚙️ sv.json
│   │   │   │   │   ├── ⚙️ tr.json
│   │   │   │   │   ├── ⚙️ zh-Hant.json
│   │   │   │   │   └── ⚙️ zh.json
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   ├── 🐍 labels.py
│   │   │   │   ├── 🐍 order_card.py
│   │   │   │   ├── 🐍 ticket_card.py
│   │   │   │   └── 🐍 turn_cards.py
│   │   │   ├── 📁 channels
│   │   │   │   ├── 📁 sms
│   │   │   │   │   ├── 🐍 __init__.py
│   │   │   │   │   ├── 🐍 adapter.py
│   │   │   │   │   ├── 🐍 base.py
│   │   │   │   │   ├── 🐍 brevo.py
│   │   │   │   │   ├── 🐍 messagebird.py
│   │   │   │   │   ├── 🐍 plivo.py
│   │   │   │   │   ├── 🐍 sns.py
│   │   │   │   │   ├── 🐍 twilio.py
│   │   │   │   │   └── 🐍 vonage.py
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   ├── 🐍 app_hooks.py
│   │   │   │   ├── 🐍 base.py
│   │   │   │   ├── 🐍 constants.py
│   │   │   │   ├── 🐍 email.py
│   │   │   │   ├── 🐍 instagram.py
│   │   │   │   ├── 🐍 interactive.py
│   │   │   │   ├── 🐍 interactive_limits.py
│   │   │   │   ├── 🐍 line.py
│   │   │   │   ├── 🐍 messenger.py
│   │   │   │   ├── 🐍 meta_base.py
│   │   │   │   ├── 🐍 registry.py
│   │   │   │   ├── 🐍 sent_choices.py
│   │   │   │   ├── 🐍 slack.py
│   │   │   │   ├── 🐍 telegram.py
│   │   │   │   └── 🐍 whatsapp.py
│   │   │   ├── 📁 config
│   │   │   │   └── ⚙️ .gitignore
│   │   │   ├── 📁 core
│   │   │   │   ├── 📁 processor
│   │   │   │   │   ├── 🐍 __init__.py
│   │   │   │   │   └── 🐍 status.py
│   │   │   │   ├── 🐍 agno_telemetry.py
│   │   │   │   ├── 🐍 application.py
│   │   │   │   ├── 🐍 auth.py
│   │   │   │   ├── 🐍 auth_utils.py
│   │   │   │   ├── 🐍 brand.py
│   │   │   │   ├── 🐍 config.py
│   │   │   │   ├── 🐍 cors.py
│   │   │   │   ├── 🐍 crawler_policy.py
│   │   │   │   ├── 🐍 default_templates.py
│   │   │   │   ├── 🐍 edition.py
│   │   │   │   ├── 🐍 encryption.py
│   │   │   │   ├── 🐍 enterprise_hooks.py
│   │   │   │   ├── 🐍 error_handlers.py
│   │   │   │   ├── 🐍 exceptions.py
│   │   │   │   ├── 🐍 external_urls.py
│   │   │   │   ├── 🐍 file_validation.py
│   │   │   │   ├── 🐍 help_center_host.py
│   │   │   │   ├── 🐍 local_file_urls.py
│   │   │   │   ├── 🐍 logger.py
│   │   │   │   ├── 🐍 loop_safe_pool.py
│   │   │   │   ├── 🐍 model_catalog.py
│   │   │   │   ├── 🐍 oauth_state.py
│   │   │   │   ├── 🐍 outbound_http.py
│   │   │   │   ├── 🐍 outbound_policy.py
│   │   │   │   ├── 🐍 params.py
│   │   │   │   ├── 🐍 redis.py
│   │   │   │   ├── 🐍 s3.py
│   │   │   │   ├── 🐍 security.py
│   │   │   │   ├── 🐍 socketio.py
│   │   │   │   └── 🐍 widget_assets.py
│   │   │   ├── 📁 crm
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   ├── 🐍 base.py
│   │   │   │   ├── 🐍 hubspot.py
│   │   │   │   ├── 🐍 mapping.py
│   │   │   │   ├── 🐍 pipedrive.py
│   │   │   │   └── 🐍 registry.py
│   │   │   ├── 📁 enterprise
│   │   │   ├── 📁 journeys
│   │   │   │   ├── 📁 templates
│   │   │   │   │   ├── ⚙️ connect_integration.json
│   │   │   │   │   ├── ⚙️ feature_adoption.json
│   │   │   │   │   ├── ⚙️ saas_onboarding.json
│   │   │   │   │   ├── ⚙️ shopper_first_purchase.json
│   │   │   │   │   ├── ⚙️ stalled_win_back.json
│   │   │   │   │   ├── ⚙️ store_launch.json
│   │   │   │   │   └── ⚙️ trial_to_paid.json
│   │   │   │   └── 🐍 __init__.py
│   │   │   ├── 📁 knowledge
│   │   │   │   ├── 📝 README.md
│   │   │   │   ├── 🐍 chunking.py
│   │   │   │   ├── 🐍 content_summarizer.py
│   │   │   │   ├── 🐍 crawl4ai_fallback.py
│   │   │   │   ├── 🐍 crawl_scope.py
│   │   │   │   ├── 🐍 crawler_identity.py
│   │   │   │   ├── 🐍 deadline.py
│   │   │   │   ├── 🐍 domains.py
│   │   │   │   ├── 🐍 embedder.py
│   │   │   │   ├── 🐍 enhanced_pdf_kb.py
│   │   │   │   ├── 🐍 enhanced_website_kb.py
│   │   │   │   ├── 🐍 enhanced_website_reader.py
│   │   │   │   ├── 🐍 failure_advice.py
│   │   │   │   ├── 🐍 knowledge_base.py
│   │   │   │   ├── 🐍 login_wall.py
│   │   │   │   ├── 🐍 main_content.py
│   │   │   │   ├── 🐍 optimized_pgvector.py
│   │   │   │   ├── 🐍 page_editor.py
│   │   │   │   ├── 🐍 page_fetch.py
│   │   │   │   ├── 🐍 page_sink.py
│   │   │   │   ├── 🐍 pdf_download.py
│   │   │   │   ├── 🐍 pdf_limits.py
│   │   │   │   ├── 🐍 sitemap_parser.py
│   │   │   │   ├── 🐍 sitemap_reader.py
│   │   │   │   ├── 🐍 source_learning.py
│   │   │   │   └── 🐍 url_safety.py
│   │   │   ├── 📁 models
│   │   │   │   ├── 📁 channels
│   │   │   │   │   ├── 🐍 __init__.py
│   │   │   │   │   ├── 🐍 agent_channel_config.py
│   │   │   │   │   ├── 🐍 channel_account.py
│   │   │   │   │   └── 🐍 channel_conversation.py
│   │   │   │   ├── 📁 schemas
│   │   │   │   │   ├── 📁 shopify
│   │   │   │   │   │   ├── 🐍 __init__.py
│   │   │   │   │   │   ├── 🐍 agent_shopify_config.py
│   │   │   │   │   │   └── 🐍 shopify_shop.py
│   │   │   │   │   ├── 🐍 __init__.py
│   │   │   │   │   ├── 🐍 agent.py
│   │   │   │   │   ├── 🐍 agent_action.py
│   │   │   │   │   ├── 🐍 agent_customization.py
│   │   │   │   │   ├── 🐍 ai_config.py
│   │   │   │   │   ├── 🐍 cards.py
│   │   │   │   │   ├── 🐍 channel.py
│   │   │   │   │   ├── 🐍 chat.py
│   │   │   │   │   ├── 🐍 crm.py
│   │   │   │   │   ├── 🐍 faq.py
│   │   │   │   │   ├── 🐍 help_center.py
│   │   │   │   │   ├── 🐍 investigation.py
│   │   │   │   │   ├── 🐍 jira.py
│   │   │   │   │   ├── 🐍 journey.py
│   │   │   │   │   ├── 🐍 lead_capture.py
│   │   │   │   │   ├── 🐍 mcp_tool.py
│   │   │   │   │   ├── 🐍 notification.py
│   │   │   │   │   ├── 🐍 organization.py
│   │   │   │   │   ├── 🐍 pagination.py
│   │   │   │   │   ├── 🐍 people.py
│   │   │   │   │   ├── 🐍 role.py
│   │   │   │   │   ├── 🐍 ticket.py
│   │   │   │   │   ├── 🐍 ticket_db_connector.py
│   │   │   │   │   ├── 🐍 user.py
│   │   │   │   │   ├── 🐍 user_group.py
│   │   │   │   │   ├── 🐍 user_identity.py
│   │   │   │   │   ├── 🐍 widget.py
│   │   │   │   │   ├── 🐍 widget_app.py
│   │   │   │   │   └── 🐍 workflow.py
│   │   │   │   ├── 📁 shopify
│   │   │   │   │   ├── 🐍 __init__.py
│   │   │   │   │   ├── 🐍 agent_shopify_config.py
│   │   │   │   │   ├── 🐍 shopify_compliance_event.py
│   │   │   │   │   └── 🐍 shopify_shop.py
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   ├── 🐍 agent.py
│   │   │   │   ├── 🐍 agent_action.py
│   │   │   │   ├── 🐍 ai_config.py
│   │   │   │   ├── 🐍 auth_session.py
│   │   │   │   ├── 🐍 chat_history.py
│   │   │   │   ├── 🐍 crm.py
│   │   │   │   ├── 🐍 customer.py
│   │   │   │   ├── 🐍 faq.py
│   │   │   │   ├── 🐍 faq_generation_job.py
│   │   │   │   ├── 🐍 fcm_token.py
│   │   │   │   ├── 🐍 file_attachment.py
│   │   │   │   ├── 🐍 guardrail_event.py
│   │   │   │   ├── 🐍 help_center.py
│   │   │   │   ├── 🐍 investigation.py
│   │   │   │   ├── 🐍 jira.py
│   │   │   │   ├── 🐍 journey.py
│   │   │   │   ├── 🐍 knowledge.py
│   │   │   │   ├── 🐍 knowledge_queue.py
│   │   │   │   ├── 🐍 knowledge_to_agent.py
│   │   │   │   ├── 🐍 lead_capture.py
│   │   │   │   ├── 🐍 mcp_tool.py
│   │   │   │   ├── 🐍 notification.py
│   │   │   │   ├── 🐍 notification_settings.py
│   │   │   │   ├── 🐍 organization.py
│   │   │   │   ├── 🐍 permission.py
│   │   │   │   ├── 🐍 rating.py
│   │   │   │   ├── 🐍 role.py
│   │   │   │   ├── 🐍 session_to_agent.py
│   │   │   │   ├── 🐍 ticket.py
│   │   │   │   ├── 🐍 ticket_activity.py
│   │   │   │   ├── 🐍 ticket_db_connector.py
│   │   │   │   ├── 🐍 ticket_settings.py
│   │   │   │   ├── 🐍 user.py
│   │   │   │   ├── 🐍 user_identity.py
│   │   │   │   ├── 🐍 widget.py
│   │   │   │   ├── 🐍 widget_app.py
│   │   │   │   ├── 🐍 workflow.py
│   │   │   │   ├── 🐍 workflow_connection.py
│   │   │   │   └── 🐍 workflow_node.py
│   │   │   ├── 📁 repositories
│   │   │   │   ├── 📁 channels
│   │   │   │   │   ├── 🐍 __init__.py
│   │   │   │   │   ├── 🐍 accounts.py
│   │   │   │   │   ├── 🐍 agent_config.py
│   │   │   │   │   └── 🐍 conversations.py
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   ├── 🐍 agent.py
│   │   │   │   ├── 🐍 agent_action.py
│   │   │   │   ├── 🐍 agent_action_call.py
│   │   │   │   ├── 🐍 agent_shopify_config_repository.py
│   │   │   │   ├── 🐍 ai_config.py
│   │   │   │   ├── 🐍 chat.py
│   │   │   │   ├── 🐍 crm.py
│   │   │   │   ├── 🐍 customer.py
│   │   │   │   ├── 🐍 faq.py
│   │   │   │   ├── 🐍 faq_generation_job.py
│   │   │   │   ├── 🐍 fcm_token.py
│   │   │   │   ├── 🐍 file_attachment.py
│   │   │   │   ├── 🐍 group.py
│   │   │   │   ├── 🐍 guardrail_event.py
│   │   │   │   ├── 🐍 help_center.py
│   │   │   │   ├── 🐍 jira.py
│   │   │   │   ├── 🐍 journey.py
│   │   │   │   ├── 🐍 knowledge.py
│   │   │   │   ├── 🐍 knowledge_queue.py
│   │   │   │   ├── 🐍 knowledge_to_agent.py
│   │   │   │   ├── 🐍 lead_capture.py
│   │   │   │   ├── 🐍 mcp_tool.py
│   │   │   │   ├── 🐍 notification_settings.py
│   │   │   │   ├── 🐍 organization.py
│   │   │   │   ├── 🐍 people.py
│   │   │   │   ├── 🐍 rating.py
│   │   │   │   ├── 🐍 role.py
│   │   │   │   ├── 🐍 session_to_agent.py
│   │   │   │   ├── 🐍 shopify_shop_repository.py
│   │   │   │   ├── 🐍 ticket.py
│   │   │   │   ├── 🐍 user.py
│   │   │   │   ├── 🐍 user_group.py
│   │   │   │   ├── 🐍 widget.py
│   │   │   │   ├── 🐍 widget_app.py
│   │   │   │   ├── 🐍 workflow.py
│   │   │   │   └── 🐍 workflow_node.py
│   │   │   ├── 📁 services
│   │   │   │   ├── 🐍 agent_action_access.py
│   │   │   │   ├── 🐍 agent_ownership.py
│   │   │   │   ├── 🐍 agent_rooms.py
│   │   │   │   ├── 🐍 ai_access.py
│   │   │   │   ├── 🐍 app_first_routing.py
│   │   │   │   ├── 🐍 auth_sessions.py
│   │   │   │   ├── 🐍 business_message.py
│   │   │   │   ├── 🐍 channel_access.py
│   │   │   │   ├── 🐍 channel_chat.py
│   │   │   │   ├── 🐍 channel_replies.py
│   │   │   │   ├── 🐍 channel_status.py
│   │   │   │   ├── 🐍 chat_notifications.py
│   │   │   │   ├── 🐍 chat_scope_roles.py
│   │   │   │   ├── 🐍 contact_capture.py
│   │   │   │   ├── 🐍 conversation_titles.py
│   │   │   │   ├── 🐍 conversation_token.py
│   │   │   │   ├── 🐍 crm_sync.py
│   │   │   │   ├── 🐍 crm_tokens.py
│   │   │   │   ├── 🐍 customer_erasure.py
│   │   │   │   ├── 🐍 db_connector_service.py
│   │   │   │   ├── 🐍 domain_verification.py
│   │   │   │   ├── 🐍 email_check.py
│   │   │   │   ├── 🐍 faq_article_import.py
│   │   │   │   ├── 🐍 faq_generation.py
│   │   │   │   ├── 🐍 faq_import.py
│   │   │   │   ├── 🐍 faq_usage.py
│   │   │   │   ├── 🐍 feature_gate.py
│   │   │   │   ├── 🐍 file_storage.py
│   │   │   │   ├── 🐍 file_upload_service.py
│   │   │   │   ├── 🐍 firebase.py
│   │   │   │   ├── 🐍 handover_payload.py
│   │   │   │   ├── 🐍 help_center_access.py
│   │   │   │   ├── 🐍 help_center_content.py
│   │   │   │   ├── 🐍 help_center_images.py
│   │   │   │   ├── 🐍 help_center_public.py
│   │   │   │   ├── 🐍 help_center_seo.py
│   │   │   │   ├── 🐍 help_center_settings.py
│   │   │   │   ├── 🐍 host_action_runtime.py
│   │   │   │   ├── 🐍 host_prompt.py
│   │   │   │   ├── 🐍 human_routing.py
│   │   │   │   ├── 🐍 image_security.py
│   │   │   │   ├── 🐍 jira.py
│   │   │   │   ├── 🐍 journey_access.py
│   │   │   │   ├── 🐍 journey_engine.py
│   │   │   │   ├── 🐍 journey_runtime.py
│   │   │   │   ├── 🐍 journey_templates.py
│   │   │   │   ├── 🐍 knowledge_source_agent.py
│   │   │   │   ├── 🐍 knowledge_vector_links.py
│   │   │   │   ├── 🐍 launcher.py
│   │   │   │   ├── 🐍 launcher_logo.py
│   │   │   │   ├── 🐍 lead_capture.py
│   │   │   │   ├── 🐍 message_delivery.py
│   │   │   │   ├── 🐍 message_feedback.py
│   │   │   │   ├── 🐍 meta_own_app.py
│   │   │   │   ├── 🐍 notifications.py
│   │   │   │   ├── 🐍 page_suggestions.py
│   │   │   │   ├── 🐍 profile_pictures.py
│   │   │   │   ├── 🐍 public_rate_limit.py
│   │   │   │   ├── 🐍 reply_limits.py
│   │   │   │   ├── 🐍 sentiment.py
│   │   │   │   ├── 🐍 shopify.py
│   │   │   │   ├── 🐍 shopify_app_proxy.py
│   │   │   │   ├── 🐍 shopify_auth_service.py
│   │   │   │   ├── 🐍 shopify_helper_service.py
│   │   │   │   ├── 🐍 shopify_links.py
│   │   │   │   ├── 🐍 shopify_privacy.py
│   │   │   │   ├── 🐍 shopify_product_options.py
│   │   │   │   ├── 🐍 shopify_session.py
│   │   │   │   ├── 🐍 shopify_shop_widget.py
│   │   │   │   ├── 🐍 shopify_tokens.py
│   │   │   │   ├── 🐍 shopify_urls.py
│   │   │   │   ├── 🐍 sign_in_policy.py
│   │   │   │   ├── 🐍 slack_events.py
│   │   │   │   ├── 🐍 socket_rate_limit.py
│   │   │   │   ├── 🐍 sql_guardrails.py
│   │   │   │   ├── 🐍 sso.py
│   │   │   │   ├── 🐍 sso_accounts.py
│   │   │   │   ├── 🐍 sso_providers.py
│   │   │   │   ├── 🐍 sso_signup.py
│   │   │   │   ├── 🐍 sso_state.py
│   │   │   │   ├── 🐍 telegram_webhooks.py
│   │   │   │   ├── 🐍 ticket.py
│   │   │   │   ├── 🐍 ticket_access.py
│   │   │   │   ├── 🐍 ticket_csat.py
│   │   │   │   ├── 🐍 ticket_email.py
│   │   │   │   ├── 🐍 ticket_email_reply.py
│   │   │   │   ├── 🐍 ticket_events.py
│   │   │   │   ├── 🐍 ticket_investigation.py
│   │   │   │   ├── 🐍 ticket_jira.py
│   │   │   │   ├── 🐍 ticket_privacy.py
│   │   │   │   ├── 🐍 usage_metering.py
│   │   │   │   ├── 🐍 user.py
│   │   │   │   ├── 🐍 visitor_history.py
│   │   │   │   ├── 🐍 visitor_payload.py
│   │   │   │   ├── 🐍 whatsapp_outbound.py
│   │   │   │   ├── 🐍 widget_answers.py
│   │   │   │   ├── 🐍 widget_bootstrap.py
│   │   │   │   ├── 🐍 widget_embed_policy.py
│   │   │   │   ├── 🐍 widget_help_center.py
│   │   │   │   ├── 🐍 widget_identity.py
│   │   │   │   ├── 🐍 widget_journeys.py
│   │   │   │   ├── 🐍 widget_plan.py
│   │   │   │   ├── 🐍 widget_reply.py
│   │   │   │   ├── 🐍 widget_ui.py
│   │   │   │   ├── 🐍 workflow.py
│   │   │   │   ├── 🐍 workflow_chat.py
│   │   │   │   ├── 🐍 workflow_conditions.py
│   │   │   │   ├── 🐍 workflow_execution.py
│   │   │   │   └── 🐍 workflow_node.py
│   │   │   ├── 📁 templates
│   │   │   │   └── 📁 help_center
│   │   │   │       ├── 🌐 article.html
│   │   │   │       ├── 🌐 base.html
│   │   │   │       └── 🌐 index.html
│   │   │   ├── 📁 tools
│   │   │   │   ├── 🐍 faq_search.py
│   │   │   │   ├── 🐍 guardrailed_db_toolkit.py
│   │   │   │   ├── 🐍 jira_toolkit.py
│   │   │   │   ├── 🐍 knowledge_search_byagent.py
│   │   │   │   ├── 🐍 mcp_connection.py
│   │   │   │   ├── 🐍 mcp_manager.py
│   │   │   │   ├── 🐍 mcp_outbound.py
│   │   │   │   ├── 🐍 shopify_order_access.py
│   │   │   │   ├── 🐍 shopify_search.py
│   │   │   │   ├── 🐍 shopify_toolkit.py
│   │   │   │   └── 🐍 ticket_toolkit.py
│   │   │   ├── 📁 utils
│   │   │   │   ├── 🐍 agno_continue_patch.py
│   │   │   │   ├── 🐍 agno_eval_guard.py
│   │   │   │   ├── 🐍 agno_gemini_patches.py
│   │   │   │   ├── 🐍 agno_patches.py
│   │   │   │   ├── 🐍 agno_utils.py
│   │   │   │   ├── 🐍 backoff.py
│   │   │   │   ├── 🐍 business_hours.py
│   │   │   │   ├── 🐍 client_ip.py
│   │   │   │   ├── 🐍 domain_check.py
│   │   │   │   ├── 🐍 guardrail_runtime.py
│   │   │   │   ├── 🐍 guardrails.py
│   │   │   │   ├── 🐍 keyed_lock.py
│   │   │   │   ├── 🐍 model_context.py
│   │   │   │   ├── 🐍 phone.py
│   │   │   │   ├── 🐍 rate_limit.py
│   │   │   │   ├── 🐍 response_parser.py
│   │   │   │   ├── 🐍 sanitize.py
│   │   │   │   ├── 🐍 secret_redaction.py
│   │   │   │   ├── 🐍 urls.py
│   │   │   │   └── 🐍 uuids.py
│   │   │   ├── 📁 workers
│   │   │   │   ├── 🐍 chat_auto_closer.py
│   │   │   │   ├── 🐍 conversation_titler.py
│   │   │   │   ├── 🐍 crm_sync.py
│   │   │   │   ├── 🐍 faq_processor.py
│   │   │   │   ├── 🐍 journey_data_purge.py
│   │   │   │   ├── 🐍 knowledge_processor.py
│   │   │   │   ├── 🐍 run_knowledge_processor.py
│   │   │   │   ├── 🐍 shopify_token_keepalive.py
│   │   │   │   └── 🐍 ticket_investigator.py
│   │   │   ├── 🐍 __init__.py
│   │   │   ├── 🐍 database.py
│   │   │   └── 🐍 main.py
│   │   ├── 📁 assets
│   │   │   ├── 🎨 widget.css
│   │   │   └── 📄 widget.js
│   │   ├── 📁 scripts
│   │   │   ├── 🐍 encrypt_chat_at_rest.py
│   │   │   ├── 📄 init-vector.sql
│   │   │   ├── 🐍 preload_models.py
│   │   │   ├── 🐍 prune_offsite_pages.py
│   │   │   ├── 🐍 rechunk_knowledge.py
│   │   │   ├── 📄 start.sh
│   │   │   └── 🐍 test_lead_capture_prompt.py
│   │   ├── 📁 tests
│   │   │   ├── 📁 agent
│   │   │   │   ├── 🐍 test_chat_agent.py
│   │   │   │   ├── 🐍 test_chat_agent_guardrails.py
│   │   │   │   ├── 🐍 test_groq_structured_output.py
│   │   │   │   ├── 🐍 test_transfer_agent.py
│   │   │   │   └── 🐍 test_transfer_agent_connection.py
│   │   │   ├── 📁 agents
│   │   │   │   ├── 🐍 test_channel_products.py
│   │   │   │   ├── 🐍 test_chat_agent_end_chat.py
│   │   │   │   ├── 🐍 test_chat_agent_lead_capture_prompt.py
│   │   │   │   ├── 🐍 test_chat_agent_overflow_retry.py
│   │   │   │   ├── 🐍 test_chat_agent_tools_with_transfer.py
│   │   │   │   ├── 🐍 test_chat_agent_transfer_prompt.py
│   │   │   │   ├── 🐍 test_encrypted_storage.py
│   │   │   │   ├── 🐍 test_faq_generator.py
│   │   │   │   ├── 🐍 test_guardrail_policy.py
│   │   │   │   ├── 🐍 test_history_memory.py
│   │   │   │   ├── 🐍 test_host_actions.py
│   │   │   │   ├── 🐍 test_quick_replies.py
│   │   │   │   └── 🐍 test_ticket_investigator_agent.py
│   │   │   ├── 📁 api
│   │   │   │   ├── 🐍 conftest.py
│   │   │   │   ├── 🐍 test_agent.py
│   │   │   │   ├── 🐍 test_agent_actions_api.py
│   │   │   │   ├── 🐍 test_agent_logo.py
│   │   │   │   ├── 🐍 test_agent_photo_upload.py
│   │   │   │   ├── 🐍 test_agent_workflow.py
│   │   │   │   ├── 🐍 test_ai_setup.py
│   │   │   │   ├── 🐍 test_analytics.py
│   │   │   │   ├── 🐍 test_auth_sessions_api.py
│   │   │   │   ├── 🐍 test_channels_api.py
│   │   │   │   ├── 🐍 test_chat.py
│   │   │   │   ├── 🐍 test_chat_scope_roles.py
│   │   │   │   ├── 🐍 test_crm_api.py
│   │   │   │   ├── 🐍 test_file_upload.py
│   │   │   │   ├── 🐍 test_help_center_api.py
│   │   │   │   ├── 🐍 test_help_center_images.py
│   │   │   │   ├── 🐍 test_help_center_public.py
│   │   │   │   ├── 🐍 test_help_center_tls_ask.py
│   │   │   │   ├── 🐍 test_jira.py
│   │   │   │   ├── 🐍 test_journeys_api.py
│   │   │   │   ├── 🐍 test_knowledge.py
│   │   │   │   ├── 🐍 test_lead_capture_api.py
│   │   │   │   ├── 🐍 test_mcp_tool.py
│   │   │   │   ├── 🐍 test_meta_channels_api.py
│   │   │   │   ├── 🐍 test_meta_own_app.py
│   │   │   │   ├── 🐍 test_notification.py
│   │   │   │   ├── 🐍 test_org_scoping_guards.py
│   │   │   │   ├── 🐍 test_organizations.py
│   │   │   │   ├── 🐍 test_people_crm_api.py
│   │   │   │   ├── 🐍 test_people_permissions.py
│   │   │   │   ├── 🐍 test_roles.py
│   │   │   │   ├── 🐍 test_session_to_agent.py
│   │   │   │   ├── 🐍 test_shopify_agent_config.py
│   │   │   │   ├── 🐍 test_shopify_api.py
│   │   │   │   ├── 🐍 test_shopify_app_proxy.py
│   │   │   │   ├── 🐍 test_shopify_gdpr_webhooks.py
│   │   │   │   ├── 🐍 test_shopify_privacy_webhooks.py
│   │   │   │   ├── 🐍 test_shopify_update_domain.py
│   │   │   │   ├── 🐍 test_signed_local_files.py
│   │   │   │   ├── 🐍 test_sso.py
│   │   │   │   ├── 🐍 test_static_mounts.py
│   │   │   │   ├── 🐍 test_ticket_db_connectors.py
│   │   │   │   ├── 🐍 test_ticket_email_webhook.py
│   │   │   │   ├── 🐍 test_token.py
│   │   │   │   ├── 🐍 test_user_groups.py
│   │   │   │   ├── 🐍 test_users.py
│   │   │   │   ├── 🐍 test_webhook_form_limits.py
│   │   │   │   ├── 🐍 test_widget.py
│   │   │   │   ├── 🐍 test_widget_actions.py
│   │   │   │   ├── 🐍 test_widget_ai_off.py
│   │   │   │   ├── 🐍 test_widget_chat.py
│   │   │   │   ├── 🐍 test_widget_chat_deleted_conversation.py
│   │   │   │   ├── 🐍 test_widget_chat_enhanced.py
│   │   │   │   ├── 🐍 test_widget_chat_identity.py
│   │   │   │   ├── 🐍 test_widget_chat_workflow.py
│   │   │   │   ├── 🐍 test_widget_display_schema.py
│   │   │   │   ├── 🐍 test_widget_email_check.py
│   │   │   │   ├── 🐍 test_widget_end_chat.py
│   │   │   │   ├── 🐍 test_widget_feedback.py
│   │   │   │   ├── 🐍 test_widget_frame.py
│   │   │   │   ├── 🐍 test_widget_history.py
│   │   │   │   ├── 🐍 test_widget_identity.py
│   │   │   │   ├── 🐍 test_widget_journeys.py
│   │   │   │   ├── 🐍 test_widget_products.py
│   │   │   │   ├── 🐍 test_widget_reply_limits.py
│   │   │   │   ├── 🐍 test_widget_suggestions.py
│   │   │   │   ├── 🐍 test_widget_takeover.py
│   │   │   │   ├── 🐍 test_widget_workflow.py
│   │   │   │   ├── 🐍 test_workflow.py
│   │   │   │   └── 🐍 test_workflow_node_single.py
│   │   │   ├── 📁 cards
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   ├── 🐍 test_card_labels.py
│   │   │   │   └── 🐍 test_status_cards.py
│   │   │   ├── 📁 channels
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   ├── 🐍 test_app_hooks.py
│   │   │   │   ├── 🐍 test_channel_quick_replies.py
│   │   │   │   ├── 🐍 test_email_sms_line_adapters.py
│   │   │   │   ├── 🐍 test_interactive.py
│   │   │   │   ├── 🐍 test_meta_adapters.py
│   │   │   │   ├── 🐍 test_slack_adapter.py
│   │   │   │   ├── 🐍 test_sms_providers.py
│   │   │   │   ├── 🐍 test_smtp_config.py
│   │   │   │   └── 🐍 test_telegram_adapter.py
│   │   │   ├── 📁 core
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   ├── 🐍 test_agno_telemetry.py
│   │   │   │   ├── 🐍 test_auth.py
│   │   │   │   ├── 🐍 test_auth_utils.py
│   │   │   │   ├── 🐍 test_brand_colors.py
│   │   │   │   ├── 🐍 test_config.py
│   │   │   │   ├── 🐍 test_cors_credentials.py
│   │   │   │   ├── 🐍 test_cors_middleware_update.py
│   │   │   │   ├── 🐍 test_cors_org_origins.py
│   │   │   │   ├── 🐍 test_crawler_policy.py
│   │   │   │   ├── 🐍 test_database_fork.py
│   │   │   │   ├── 🐍 test_edition.py
│   │   │   │   ├── 🐍 test_encryption.py
│   │   │   │   ├── 🐍 test_enterprise_hooks.py
│   │   │   │   ├── 🐍 test_error_handlers.py
│   │   │   │   ├── 🐍 test_external_urls.py
│   │   │   │   ├── 🐍 test_file_validation.py
│   │   │   │   ├── 🐍 test_integration_secret_encryption.py
│   │   │   │   ├── 🐍 test_knowledge_base.py
│   │   │   │   ├── 🐍 test_loop_safe_pool.py
│   │   │   │   ├── 🐍 test_oauth_state.py
│   │   │   │   ├── 🐍 test_outbound_http.py
│   │   │   │   ├── 🐍 test_outbound_policy.py
│   │   │   │   ├── 🐍 test_params.py
│   │   │   │   ├── 🐍 test_redis.py
│   │   │   │   ├── 🐍 test_release_connection.py
│   │   │   │   ├── 🐍 test_s3.py
│   │   │   │   ├── 🐍 test_session_off_loop.py
│   │   │   │   ├── 🐍 test_socketio.py
│   │   │   │   ├── 🐍 test_socketio_redis_tls.py
│   │   │   │   ├── 🐍 test_sql_bind_params.py
│   │   │   │   ├── 🐍 test_widget_assets.py
│   │   │   │   └── 🐍 test_widget_channels.py
│   │   │   ├── 📁 crm
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   ├── 🐍 test_crm_hubspot.py
│   │   │   │   ├── 🐍 test_crm_mapping.py
│   │   │   │   └── 🐍 test_crm_pipedrive.py
│   │   │   ├── 📁 knowledge
│   │   │   │   ├── 🐍 test_chunking.py
│   │   │   │   ├── 🐍 test_content_summarizer.py
│   │   │   │   ├── 🐍 test_crawl4ai_fallback.py
│   │   │   │   ├── 🐍 test_crawl_scope.py
│   │   │   │   ├── 🐍 test_crawler_identity.py
│   │   │   │   ├── 🐍 test_domains.py
│   │   │   │   ├── 🐍 test_enhanced_pdf_kb.py
│   │   │   │   ├── 🐍 test_enhanced_website_kb.py
│   │   │   │   ├── 🐍 test_enhanced_website_reader.py
│   │   │   │   ├── 🐍 test_failure_advice.py
│   │   │   │   ├── 🐍 test_login_wall.py
│   │   │   │   ├── 🐍 test_main_content.py
│   │   │   │   ├── 🐍 test_optimized_pgvector.py
│   │   │   │   ├── 🐍 test_page_fetch.py
│   │   │   │   ├── 🐍 test_page_sink.py
│   │   │   │   ├── 🐍 test_pdf_download.py
│   │   │   │   ├── 🐍 test_pdf_limits.py
│   │   │   │   ├── 🐍 test_rechunk_knowledge.py
│   │   │   │   ├── 🐍 test_rechunk_knowledge_transaction.py
│   │   │   │   ├── 🐍 test_sitemap_parser.py
│   │   │   │   ├── 🐍 test_sitemap_reader.py
│   │   │   │   ├── 🐍 test_source_learning.py
│   │   │   │   └── 🐍 test_url_safety.py
│   │   │   ├── 📁 models
│   │   │   │   ├── 🐍 test_customization_schema.py
│   │   │   │   └── 🐍 test_journey_schema.py
│   │   │   ├── 📁 repo
│   │   │   │   ├── 🐍 test_agentrepo.py
│   │   │   │   ├── 🐍 test_ai_configrepo.py
│   │   │   │   ├── 🐍 test_chat_repo.py
│   │   │   │   ├── 🐍 test_crm_repo.py
│   │   │   │   ├── 🐍 test_customer_repo.py
│   │   │   │   ├── 🐍 test_file_attachment_repo.py
│   │   │   │   ├── 🐍 test_group_repo.py
│   │   │   │   ├── 🐍 test_knowledge_queue_repo.py
│   │   │   │   ├── 🐍 test_knowledge_repo.py
│   │   │   │   ├── 🐍 test_knowledge_to_agent_repo.py
│   │   │   │   ├── 🐍 test_lead_capture_repo.py
│   │   │   │   ├── 🐍 test_organization_repo.py
│   │   │   │   ├── 🐍 test_people_repo.py
│   │   │   │   ├── 🐍 test_role_repo.py
│   │   │   │   ├── 🐍 test_session_to_agent_repo.py
│   │   │   │   ├── 🐍 test_user_group_repo.py
│   │   │   │   ├── 🐍 test_user_repo.py
│   │   │   │   └── 🐍 test_widget_repo.py
│   │   │   ├── 📁 repositories
│   │   │   │   ├── 🐍 test_agent_action_repository.py
│   │   │   │   ├── 🐍 test_agent_shopify_config_repository.py
│   │   │   │   ├── 🐍 test_channel_account_auth_failure.py
│   │   │   │   ├── 🐍 test_chat_customer_messages.py
│   │   │   │   ├── 🐍 test_chat_sentiment.py
│   │   │   │   ├── 🐍 test_chat_visibility.py
│   │   │   │   ├── 🐍 test_customer_identify.py
│   │   │   │   ├── 🐍 test_fcm_token.py
│   │   │   │   ├── 🐍 test_guardrail_event.py
│   │   │   │   ├── 🐍 test_jira_repository.py
│   │   │   │   ├── 🐍 test_knowledge_source_limit.py
│   │   │   │   ├── 🐍 test_mcp_tool_repository.py
│   │   │   │   ├── 🐍 test_session_to_agent_repository.py
│   │   │   │   ├── 🐍 test_shopify_shop_repository.py
│   │   │   │   └── 🐍 test_widget_app_repository.py
│   │   │   ├── 📁 service
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   ├── 🐍 test_crm_sync.py
│   │   │   │   ├── 🐍 test_crm_tokens.py
│   │   │   │   ├── 🐍 test_firebase.py
│   │   │   │   ├── 🐍 test_jira.py
│   │   │   │   ├── 🐍 test_lead_capture_service.py
│   │   │   │   ├── 🐍 test_socket_rate_limit.py
│   │   │   │   └── 🐍 test_widget_identity.py
│   │   │   ├── 📁 services
│   │   │   │   ├── 🐍 test_agent_action_access.py
│   │   │   │   ├── 🐍 test_agent_rooms.py
│   │   │   │   ├── 🐍 test_ai_access.py
│   │   │   │   ├── 🐍 test_app_first_routing.py
│   │   │   │   ├── 🐍 test_auth_sessions.py
│   │   │   │   ├── 🐍 test_business_message.py
│   │   │   │   ├── 🐍 test_channel_chat.py
│   │   │   │   ├── 🐍 test_channel_interactions.py
│   │   │   │   ├── 🐍 test_channel_replies.py
│   │   │   │   ├── 🐍 test_channel_status.py
│   │   │   │   ├── 🐍 test_chat_notifications.py
│   │   │   │   ├── 🐍 test_contact_capture.py
│   │   │   │   ├── 🐍 test_conversation_titles.py
│   │   │   │   ├── 🐍 test_conversation_token.py
│   │   │   │   ├── 🐍 test_customer_erasure.py
│   │   │   │   ├── 🐍 test_db_connector_service.py
│   │   │   │   ├── 🐍 test_domain_verification.py
│   │   │   │   ├── 🐍 test_email_check.py
│   │   │   │   ├── 🐍 test_faq_article_import.py
│   │   │   │   ├── 🐍 test_faq_generation.py
│   │   │   │   ├── 🐍 test_faq_import.py
│   │   │   │   ├── 🐍 test_file_upload_service.py
│   │   │   │   ├── 🐍 test_help_center_content.py
│   │   │   │   ├── 🐍 test_help_center_seo.py
│   │   │   │   ├── 🐍 test_help_center_settings.py
│   │   │   │   ├── 🐍 test_host_action_runtime.py
│   │   │   │   ├── 🐍 test_host_prompt.py
│   │   │   │   ├── 🐍 test_human_routing.py
│   │   │   │   ├── 🐍 test_image_security.py
│   │   │   │   ├── 🐍 test_journey_engine.py
│   │   │   │   ├── 🐍 test_journey_runtime.py
│   │   │   │   ├── 🐍 test_knowledge_vector_links.py
│   │   │   │   ├── 🐍 test_launcher.py
│   │   │   │   ├── 🐍 test_launcher_logo.py
│   │   │   │   ├── 🐍 test_message_delivery.py
│   │   │   │   ├── 🐍 test_message_feedback.py
│   │   │   │   ├── 🐍 test_page_suggestions.py
│   │   │   │   ├── 🐍 test_plan_gates.py
│   │   │   │   ├── 🐍 test_profile_pictures.py
│   │   │   │   ├── 🐍 test_reply_limits.py
│   │   │   │   ├── 🐍 test_sentiment.py
│   │   │   │   ├── 🐍 test_shopify_links.py
│   │   │   │   ├── 🐍 test_shopify_product_options.py
│   │   │   │   ├── 🐍 test_shopify_service.py
│   │   │   │   ├── 🐍 test_shopify_session.py
│   │   │   │   ├── 🐍 test_shopify_tokens.py
│   │   │   │   ├── 🐍 test_sign_in_policy.py
│   │   │   │   ├── 🐍 test_sql_guardrails.py
│   │   │   │   ├── 🐍 test_sso_accounts.py
│   │   │   │   ├── 🐍 test_sso_service.py
│   │   │   │   ├── 🐍 test_sso_state.py
│   │   │   │   ├── 🐍 test_surface_guardrails.py
│   │   │   │   ├── 🐍 test_telegram_webhooks.py
│   │   │   │   ├── 🐍 test_ticket_csat.py
│   │   │   │   ├── 🐍 test_ticket_email_threading.py
│   │   │   │   ├── 🐍 test_ticket_investigation.py
│   │   │   │   ├── 🐍 test_ticket_metering.py
│   │   │   │   ├── 🐍 test_ticket_phase4.py
│   │   │   │   ├── 🐍 test_ticket_privacy.py
│   │   │   │   ├── 🐍 test_ticket_service.py
│   │   │   │   ├── 🐍 test_upload_paths.py
│   │   │   │   ├── 🐍 test_user.py
│   │   │   │   ├── 🐍 test_visitor_history.py
│   │   │   │   ├── 🐍 test_visitor_payload.py
│   │   │   │   ├── 🐍 test_widget_answers.py
│   │   │   │   ├── 🐍 test_widget_embed_policy.py
│   │   │   │   ├── 🐍 test_widget_help_center.py
│   │   │   │   ├── 🐍 test_widget_plan.py
│   │   │   │   ├── 🐍 test_widget_reply_choices.py
│   │   │   │   ├── 🐍 test_widget_ui.py
│   │   │   │   ├── 🐍 test_workflow_chat.py
│   │   │   │   ├── 🐍 test_workflow_chat_end_chat.py
│   │   │   │   ├── 🐍 test_workflow_conditions.py
│   │   │   │   ├── 🐍 test_workflow_execution.py
│   │   │   │   ├── 🐍 test_workflow_execution_end_chat.py
│   │   │   │   ├── 🐍 test_workflow_node.py
│   │   │   │   └── 🐍 test_workflow_service.py
│   │   │   ├── 📁 tools
│   │   │   │   ├── 🐍 __init__.py
│   │   │   │   ├── 🐍 test_guardrailed_db_toolkit.py
│   │   │   │   ├── 🐍 test_jira_toolkit.py
│   │   │   │   ├── 🐍 test_knowledge_search_byagent.py
│   │   │   │   ├── 🐍 test_knowledge_search_chunks.py
│   │   │   │   ├── 🐍 test_mcp_manager.py
│   │   │   │   ├── 🐍 test_shopify_order_access.py
│   │   │   │   ├── 🐍 test_shopify_search.py
│   │   │   │   ├── 🐍 test_shopify_toolkit.py
│   │   │   │   └── 🐍 test_ticket_toolkit.py
│   │   │   ├── 📁 utils
│   │   │   │   ├── 🐍 test_agno_continue_patch.py
│   │   │   │   ├── 🐍 test_agno_eval_guard.py
│   │   │   │   ├── 🐍 test_agno_eval_guard_integration.py
│   │   │   │   ├── 🐍 test_agno_gemini_patches.py
│   │   │   │   ├── 🐍 test_agno_patches.py
│   │   │   │   ├── 🐍 test_agno_utils.py
│   │   │   │   ├── 🐍 test_backoff.py
│   │   │   │   ├── 🐍 test_business_hours.py
│   │   │   │   ├── 🐍 test_domain_check.py
│   │   │   │   ├── 🐍 test_guardrail_runtime.py
│   │   │   │   ├── 🐍 test_guardrails_jailbreak.py
│   │   │   │   ├── 🐍 test_keyed_lock.py
│   │   │   │   ├── 🐍 test_model_context.py
│   │   │   │   ├── 🐍 test_offtopic_exercise.py
│   │   │   │   ├── 🐍 test_phone.py
│   │   │   │   ├── 🐍 test_rate_limit.py
│   │   │   │   ├── 🐍 test_response_parser.py
│   │   │   │   ├── 🐍 test_sanitize.py
│   │   │   │   └── 🐍 test_secret_redaction.py
│   │   │   ├── 📁 workers
│   │   │   │   ├── 🐍 test_journey_data_purge.py
│   │   │   │   ├── 🐍 test_knowledge_processor.py
│   │   │   │   ├── 🐍 test_knowledge_processor_abandoned.py
│   │   │   │   └── 🐍 test_knowledge_processor_notifications.py
│   │   │   ├── 📝 README.md
│   │   │   ├── 🐍 __init__.py
│   │   │   ├── 🐍 conftest.py
│   │   │   ├── 🐍 erasure_footprint.py
│   │   │   ├── 🐍 socket_db.py
│   │   │   ├── 🐍 test_lifespan.py
│   │   │   ├── 🐍 test_migrations.py
│   │   │   └── 🐍 test_personal_access_token.py
│   │   ├── 📁 tests_live
│   │   │   ├── 📝 README.md
│   │   │   ├── 🐍 conftest.py
│   │   │   ├── 🐍 test_behaviours_live.py
│   │   │   ├── 🐍 test_guardrails_live.py
│   │   │   ├── 🐍 test_tools_and_handover_live.py
│   │   │   └── 🐍 test_vulnerabilities_live.py
│   │   ├── ⚙️ .coveragerc
│   │   ├── ⚙️ .env.example
│   │   ├── ⚙️ .gitignore
│   │   ├── 🐍 __init__.py
│   │   ├── ⚙️ alembic.ini
│   │   ├── ⚙️ pytest.ini
│   │   └── 📄 requirements.txt
│   ├── 📁 chattermate-test
│   │   ├── 📁 journeys-demo
│   │   │   ├── 📄 check.mjs
│   │   │   ├── 📄 scenarios.mjs
│   │   │   └── 📄 seed.mjs
│   │   ├── ⚙️ .gitignore
│   │   ├── 📝 README.md
│   │   ├── 🌐 index.html
│   │   ├── 🌐 journeys-demo.html
│   │   ├── ⚙️ package-lock.json
│   │   ├── ⚙️ package.json
│   │   ├── 📄 server.js
│   │   ├── 🌐 stub-frame.html
│   │   ├── 🌐 ui-options.html
│   │   └── 🌐 ui-test.html
│   ├── 📁 e2e
│   │   ├── 📁 a11y-baseline
│   │   │   ├── ⚙️ ai-agents-light.json
│   │   │   ├── ⚙️ ai-agents.json
│   │   │   ├── ⚙️ ai-config-light.json
│   │   │   ├── ⚙️ ai-config.json
│   │   │   ├── ⚙️ inbox-light.json
│   │   │   ├── ⚙️ inbox.json
│   │   │   ├── ⚙️ login.json
│   │   │   ├── ⚙️ people-light.json
│   │   │   ├── ⚙️ people.json
│   │   │   ├── ⚙️ tickets-light.json
│   │   │   ├── ⚙️ tickets.json
│   │   │   ├── ⚙️ widget-dark.json
│   │   │   └── ⚙️ widget-light.json
│   │   ├── 📁 scripts
│   │   │   ├── 📄 api-fuzz.sh
│   │   │   ├── 📄 api-types.sh
│   │   │   ├── 📄 precheck.sh
│   │   │   ├── 📄 stack.sh
│   │   │   ├── 📄 upgrade-check.sh
│   │   │   └── 📄 widget-burst.mjs
│   │   ├── 📁 services
│   │   │   ├── 📁 customer-site
│   │   │   │   └── 📄 server.ts
│   │   │   ├── 📁 fake-externals
│   │   │   │   ├── 📄 limits.ts
│   │   │   │   └── 📄 server.ts
│   │   │   ├── 📁 fake-llm
│   │   │   │   ├── 🐍 contract_check.py
│   │   │   │   ├── 📄 protocol.ts
│   │   │   │   └── 📄 server.ts
│   │   │   ├── 📁 fake-mcp
│   │   │   │   └── 📄 server.ts
│   │   │   └── 📁 fake-sso
│   │   │       └── 📄 server.ts
│   │   ├── 📁 specs
│   │   │   ├── 📁 a11y
│   │   │   │   └── 📄 a11y.spec.ts
│   │   │   ├── 📁 actions
│   │   │   │   ├── 📄 actions-tab.spec.ts
│   │   │   │   ├── 📄 in-app-actions.spec.ts
│   │   │   │   └── 📄 site-messages.spec.ts
│   │   │   ├── 📁 agents
│   │   │   │   ├── 📄 agent-editor.spec.ts
│   │   │   │   └── 📄 widget-design.spec.ts
│   │   │   ├── 📁 analytics
│   │   │   │   └── 📄 analytics.spec.ts
│   │   │   ├── 📁 auth
│   │   │   │   ├── 📄 login.spec.ts
│   │   │   │   ├── 📄 sessions.spec.ts
│   │   │   │   └── 📄 sso.spec.ts
│   │   │   ├── 📁 channels
│   │   │   │   ├── 📄 delivery.spec.ts
│   │   │   │   ├── 📄 email.spec.ts
│   │   │   │   ├── 📄 forged-webhooks.spec.ts
│   │   │   │   ├── 📄 handover.spec.ts
│   │   │   │   ├── 📄 needs-reconnect.spec.ts
│   │   │   │   ├── 📄 own-meta-app.spec.ts
│   │   │   │   ├── 📄 replies.spec.ts
│   │   │   │   ├── 📄 reply-buttons.spec.ts
│   │   │   │   └── 📄 retries.spec.ts
│   │   │   ├── 📁 crm
│   │   │   │   ├── 📄 hubspot.org.spec.ts
│   │   │   │   └── 📄 pipedrive.org.spec.ts
│   │   │   ├── 📁 handover
│   │   │   │   ├── 📄 after-hours.org.spec.ts
│   │   │   │   ├── 📄 attachments.spec.ts
│   │   │   │   ├── 📄 handover.spec.ts
│   │   │   │   └── 📄 nobody-online.spec.ts
│   │   │   ├── 📁 help-center
│   │   │   │   ├── 📄 chat-widget.org.spec.ts
│   │   │   │   └── 📄 publishing.org.spec.ts
│   │   │   ├── 📁 integrations
│   │   │   │   ├── 📄 jira.org.spec.ts
│   │   │   │   └── 📄 shopify.org.spec.ts
│   │   │   ├── 📁 journeys
│   │   │   │   ├── 📄 journey-editor.spec.ts
│   │   │   │   └── 📄 journeys.spec.ts
│   │   │   ├── 📁 knowledge
│   │   │   │   ├── 📄 knowledge-agent-linking.spec.ts
│   │   │   │   ├── 📄 knowledge-answer.spec.ts
│   │   │   │   ├── 📄 knowledge-learning.spec.ts
│   │   │   │   ├── 📄 knowledge-lifecycle.spec.ts
│   │   │   │   └── 📄 knowledge-pdf.spec.ts
│   │   │   ├── 📁 leads
│   │   │   │   ├── 📄 lead-capture.spec.ts
│   │   │   │   ├── 📄 people.spec.ts
│   │   │   │   └── 📄 signed-in-people.spec.ts
│   │   │   ├── 📁 mcp
│   │   │   │   └── 📄 connectors.spec.ts
│   │   │   ├── 📁 perf
│   │   │   │   └── 📄 budgets.spec.ts
│   │   │   ├── 📁 security
│   │   │   │   ├── 📄 agent-socket-origin.spec.ts
│   │   │   │   ├── 📄 headers.spec.ts
│   │   │   │   ├── 📄 org-domain-cors.org.spec.ts
│   │   │   │   └── 📄 widget-frame-host.spec.ts
│   │   │   ├── 📁 settings
│   │   │   │   ├── 📄 ai-config.org.spec.ts
│   │   │   │   └── 📄 widget-allowed-domains.spec.ts
│   │   │   ├── 📁 setup
│   │   │   │   └── 📄 org.setup.ts
│   │   │   ├── 📁 team
│   │   │   │   ├── 📄 permissions.spec.ts
│   │   │   │   └── 📄 team.spec.ts
│   │   │   ├── 📁 tickets
│   │   │   │   └── 📄 ai-ticket.spec.ts
│   │   │   ├── 📁 visual
│   │   │   │   └── 📄 widget.spec.ts
│   │   │   ├── 📁 widget
│   │   │   │   ├── 📄 ai-failures.spec.ts
│   │   │   │   ├── 📄 ai-install-prompt.spec.ts
│   │   │   │   ├── 📄 allowed-domains.spec.ts
│   │   │   │   ├── 📄 chat-styles.spec.ts
│   │   │   │   ├── 📄 conversation-history.spec.ts
│   │   │   │   ├── 📄 conversation-ownership.spec.ts
│   │   │   │   ├── 📄 frame-recovery.spec.ts
│   │   │   │   ├── 📄 iframe-snippet.spec.ts
│   │   │   │   ├── 📄 js-api.spec.ts
│   │   │   │   ├── 📄 launcher.spec.ts
│   │   │   │   ├── 📄 legacy-loader.spec.ts
│   │   │   │   ├── 📄 page-suggestions.spec.ts
│   │   │   │   ├── 📄 placement.spec.ts
│   │   │   │   ├── 📄 rating.spec.ts
│   │   │   │   ├── 📄 reply-buttons.spec.ts
│   │   │   │   ├── 📄 strict-csp.spec.ts
│   │   │   │   ├── 📄 token-auth.spec.ts
│   │   │   │   ├── 📄 token-lapse.spec.ts
│   │   │   │   └── 📄 widget-chat.spec.ts
│   │   │   └── 📁 workflows
│   │   │       └── 📄 workflows.spec.ts
│   │   ├── 📁 src
│   │   │   ├── 📁 api
│   │   │   │   ├── 📄 actions.ts
│   │   │   │   ├── 📄 agent-socket.ts
│   │   │   │   ├── 📄 agents.ts
│   │   │   │   ├── 📄 ai.ts
│   │   │   │   ├── 📄 auth.ts
│   │   │   │   ├── 📄 channels.ts
│   │   │   │   ├── 📄 chats.ts
│   │   │   │   ├── 📄 client.ts
│   │   │   │   ├── 📄 crm.ts
│   │   │   │   ├── 📄 customization.ts
│   │   │   │   ├── 📄 help-center.ts
│   │   │   │   ├── 📄 integrations.ts
│   │   │   │   ├── 📄 journeys.ts
│   │   │   │   ├── 📄 knowledge.ts
│   │   │   │   ├── 📄 mcp.ts
│   │   │   │   ├── 📄 organizations.ts
│   │   │   │   ├── 📄 people.ts
│   │   │   │   ├── 📄 schema.d.ts
│   │   │   │   ├── 📄 team.ts
│   │   │   │   ├── 📄 tickets.ts
│   │   │   │   ├── 📄 types.ts
│   │   │   │   ├── 📄 widget-apps.ts
│   │   │   │   ├── 📄 widgets.ts
│   │   │   │   └── 📄 workflows.ts
│   │   │   ├── 📁 channels
│   │   │   │   ├── 📄 chat.ts
│   │   │   │   ├── 📄 email.ts
│   │   │   │   ├── 📄 index.ts
│   │   │   │   ├── 📄 line.ts
│   │   │   │   ├── 📄 meta.ts
│   │   │   │   ├── 📄 slack.ts
│   │   │   │   ├── 📄 sms.ts
│   │   │   │   └── 📄 telegram.ts
│   │   │   ├── 📁 components
│   │   │   │   ├── 📄 chat-widget.ts
│   │   │   │   ├── 📄 sidebar.ts
│   │   │   │   └── 📄 single-sign-on.ts
│   │   │   ├── 📁 fakes
│   │   │   │   ├── 📄 crawl.ts
│   │   │   │   ├── 📄 externals.ts
│   │   │   │   ├── 📄 llm.ts
│   │   │   │   ├── 📄 mailbox.ts
│   │   │   │   └── 📄 mcp.ts
│   │   │   ├── 📁 fixtures
│   │   │   │   ├── 📄 diagnostics.ts
│   │   │   │   ├── 📄 index.ts
│   │   │   │   └── 📄 network.ts
│   │   │   ├── 📁 pages
│   │   │   │   ├── 📄 agent-actions.page.ts
│   │   │   │   ├── 📄 agent-customization.page.ts
│   │   │   │   ├── 📄 agent-journeys.page.ts
│   │   │   │   ├── 📄 agents.page.ts
│   │   │   │   ├── 📄 ai-config.page.ts
│   │   │   │   ├── 📄 dashboard.page.ts
│   │   │   │   ├── 📄 human-agents.page.ts
│   │   │   │   ├── 📄 inbox.page.ts
│   │   │   │   ├── 📄 integrations.page.ts
│   │   │   │   ├── 📄 knowledge.page.ts
│   │   │   │   ├── 📄 login.page.ts
│   │   │   │   ├── 📄 people.page.ts
│   │   │   │   ├── 📄 provider-sign-in.page.ts
│   │   │   │   ├── 📄 setup-wizard.page.ts
│   │   │   │   ├── 📄 setup.page.ts
│   │   │   │   ├── 📄 tickets.page.ts
│   │   │   │   ├── 📄 widget-allowed-domains.page.ts
│   │   │   │   └── 📄 widget-install.page.ts
│   │   │   ├── 📁 support
│   │   │   │   ├── 📄 a11y.ts
│   │   │   │   ├── 📄 clipboard.ts
│   │   │   │   ├── 📄 db.ts
│   │   │   │   ├── 📄 ids.ts
│   │   │   │   ├── 📄 layout.ts
│   │   │   │   ├── 📄 pdf.ts
│   │   │   │   ├── 📄 png.ts
│   │   │   │   ├── 📄 signed-in.ts
│   │   │   │   ├── 📄 step.ts
│   │   │   │   ├── 📄 timeouts.ts
│   │   │   │   ├── 📄 unchanged.ts
│   │   │   │   └── 📄 workers.ts
│   │   │   ├── 📄 env.ts
│   │   │   ├── 📄 index.ts
│   │   │   ├── 📄 org-setup.ts
│   │   │   └── 📄 org-state.ts
│   │   ├── ⚙️ .env.e2e
│   │   ├── ⚙️ .gitignore
│   │   ├── 📝 AUTHORING.md
│   │   ├── 📝 FEATURES.md
│   │   ├── 📄 eslint.config.js
│   │   ├── ⚙️ package-lock.json
│   │   ├── ⚙️ package.json
│   │   ├── 📄 playwright.config.ts
│   │   └── ⚙️ tsconfig.json
│   ├── 📁 frontend
│   │   ├── 📁 .hallmark
│   │   │   └── ⚙️ log.json
│   │   ├── 📁 public
│   │   │   ├── 📁 assets
│   │   │   │   ├── 📁 avatars
│   │   │   │   │   ├── 🖼️ custom-agent.svg
│   │   │   │   │   ├── 🖼️ general-agent.svg
│   │   │   │   │   ├── 🖼️ sales-agent.svg
│   │   │   │   │   ├── 🖼️ support-agent.svg
│   │   │   │   │   └── 🖼️ tech-agent.svg
│   │   │   │   ├── 📁 images
│   │   │   │   │   ├── 🖼️ logo.svg
│   │   │   │   │   └── 🖼️ logo_dark.svg
│   │   │   │   ├── 📄 favicon.ico
│   │   │   │   └── 🖼️ favicon.svg
│   │   │   ├── 📁 images
│   │   │   │   └── 🖼️ logo.svg
│   │   │   ├── 📁 webclient
│   │   │   ├── 🖼️ apple-touch-icon-180x180.png
│   │   │   ├── 📄 config.dev.js
│   │   │   ├── 📄 config.js
│   │   │   ├── 📄 favicon.ico
│   │   │   ├── 🖼️ favicon.svg
│   │   │   ├── 🌐 meta-oauth-callback.html
│   │   │   ├── 🖼️ notification-badge-96.png
│   │   │   ├── 🖼️ pwa-192x192.png
│   │   │   ├── 🖼️ pwa-512x512.png
│   │   │   ├── 🖼️ pwa-maskable-512x512.png
│   │   │   └── 📄 robots.txt
│   │   ├── 📁 scripts
│   │   │   ├── 📄 build-webclient-dev.ts
│   │   │   ├── 📄 build-webclient-prod.ts
│   │   │   ├── 📄 build-widget-dev.ts
│   │   │   ├── 📄 build-widget-docker.ts
│   │   │   ├── 📄 build-widget-prod.ts
│   │   │   ├── 📄 build-widget.ts
│   │   │   ├── 📄 generate-dev-env.ts
│   │   │   ├── 📄 generate-prod-env.ts
│   │   │   ├── 📄 loader-build.ts
│   │   │   └── 📄 loader-css.ts
│   │   ├── 📁 src
│   │   │   ├── 📁 __tests__
│   │   │   │   ├── 📁 components
│   │   │   │   │   ├── 📁 agent
│   │   │   │   │   │   ├── 📄 AgentActionsTab.spec.ts
│   │   │   │   │   │   ├── 📄 AgentChatPreviewPanel.spec.ts
│   │   │   │   │   │   ├── 📄 AgentInstructionsTab.replyButtons.spec.ts
│   │   │   │   │   │   ├── 📄 AgentPanelPreview.spec.ts
│   │   │   │   │   │   ├── 📄 AiInstallPrompt.spec.ts
│   │   │   │   │   │   ├── 📄 CustomizationSection.spec.ts
│   │   │   │   │   │   ├── 📄 LauncherPreviewStage.spec.ts
│   │   │   │   │   │   ├── 📄 UpgradeCard.spec.ts
│   │   │   │   │   │   └── 📄 journeys.spec.ts
│   │   │   │   │   ├── 📁 aiagent
│   │   │   │   │   │   ├── 📄 AIAgentOnboarding.resume.spec.ts
│   │   │   │   │   │   └── 📄 ChatMessage.spec.ts
│   │   │   │   │   ├── 📁 common
│   │   │   │   │   │   └── 📄 GuidanceTextarea.spec.ts
│   │   │   │   │   ├── 📁 faq
│   │   │   │   │   │   ├── 📄 FaqCard.spec.ts
│   │   │   │   │   │   ├── 📄 FaqGenerateBar.spec.ts
│   │   │   │   │   │   ├── 📄 FaqGenerationProgress.spec.ts
│   │   │   │   │   │   ├── 📄 FaqImportModal.spec.ts
│   │   │   │   │   │   ├── 📄 FaqProLockOverlay.upgrade.spec.ts
│   │   │   │   │   │   └── 📄 FaqSeoFields.spec.ts
│   │   │   │   │   ├── 📁 human-agent
│   │   │   │   │   │   └── 📄 UserList.teamLimit.spec.ts
│   │   │   │   │   ├── 📁 integrations
│   │   │   │   │   │   ├── 📄 CopyField.spec.ts
│   │   │   │   │   │   ├── 📄 MessengerPagePicker.spec.ts
│   │   │   │   │   │   ├── 📄 MetaChannelConnect.appSecret.spec.ts
│   │   │   │   │   │   ├── 📄 MetaChannelConnect.reconnect.spec.ts
│   │   │   │   │   │   ├── 📄 MetaChannelConnect.spec.ts
│   │   │   │   │   │   └── 📄 MetaOwnAppWebhook.spec.ts
│   │   │   │   │   ├── 📁 knowledge
│   │   │   │   │   │   ├── 📄 KnowledgeAddSourceModal.agent.spec.ts
│   │   │   │   │   │   ├── 📄 KnowledgeAddSourceModal.scope.spec.ts
│   │   │   │   │   │   └── 📄 KnowledgeExplorer.coverage.spec.ts
│   │   │   │   │   ├── 📁 layout
│   │   │   │   │   │   ├── 📄 BottomNav.spec.ts
│   │   │   │   │   │   └── 📄 navItems.spec.ts
│   │   │   │   │   ├── 📁 notifications
│   │   │   │   │   │   └── 📄 EnablePushPrompt.spec.ts
│   │   │   │   │   ├── 📁 tickets
│   │   │   │   │   │   ├── 📄 InvestigationNoteForm.spec.ts
│   │   │   │   │   │   ├── 📄 TicketConnectorsSection.spec.ts
│   │   │   │   │   │   ├── 📄 TicketInvestigationPanel.spec.ts
│   │   │   │   │   │   └── 📄 TicketSidePanel.spec.ts
│   │   │   │   │   ├── 📄 BaseModal.spec.ts
│   │   │   │   │   ├── 📄 FailedSourceNotice.spec.ts
│   │   │   │   │   ├── 📄 HandlerBadge.spec.ts
│   │   │   │   │   ├── 📄 MessageStatusTicks.spec.ts
│   │   │   │   │   ├── 📄 QuickReplyChips.spec.ts
│   │   │   │   │   ├── 📄 StepLaunch.spec.ts
│   │   │   │   │   ├── 📄 StepTeach.failures.spec.ts
│   │   │   │   │   ├── 📄 StepTeach.learning.spec.ts
│   │   │   │   │   ├── 📄 StepTeach.prefill.spec.ts
│   │   │   │   │   ├── 📄 StepTeach.recovery.spec.ts
│   │   │   │   │   ├── 📄 StepTest.knowledge.spec.ts
│   │   │   │   │   ├── 📄 StepTest.starters.spec.ts
│   │   │   │   │   ├── 📄 UserForm.chatScope.spec.ts
│   │   │   │   │   ├── 📄 VisitorFeedbackMark.spec.ts
│   │   │   │   │   ├── 📄 WhatsAppTemplateSelect.spec.ts
│   │   │   │   │   └── 📄 WidgetAllowedDomains.spec.ts
│   │   │   │   ├── 📁 composables
│   │   │   │   │   ├── 📄 useAnswerFeedback.spec.ts
│   │   │   │   │   ├── 📄 useAuth.logout.spec.ts
│   │   │   │   │   ├── 📄 useBreakpoint.spec.ts
│   │   │   │   │   ├── 📄 useComposer.spec.ts
│   │   │   │   │   ├── 📄 useConversationHistory.spec.ts
│   │   │   │   │   ├── 📄 useConversationToken.spec.ts
│   │   │   │   │   ├── 📄 useCrawlCheck.spec.ts
│   │   │   │   │   ├── 📄 useCurrency.spec.ts
│   │   │   │   │   ├── 📄 useEmailCheck.spec.ts
│   │   │   │   │   ├── 📄 useEmailGate.spec.ts
│   │   │   │   │   ├── 📄 useEndChat.spec.ts
│   │   │   │   │   ├── 📄 useFailedSource.spec.ts
│   │   │   │   │   ├── 📄 useFaqWorkspace.category.spec.ts
│   │   │   │   │   ├── 📄 useFeatureLock.widgetPlan.spec.ts
│   │   │   │   │   ├── 📄 useFrameDocument.spec.ts
│   │   │   │   │   ├── 📄 useHistoryArrival.spec.ts
│   │   │   │   │   ├── 📄 useHostPrompt.spec.ts
│   │   │   │   │   ├── 📄 useJourneys.spec.ts
│   │   │   │   │   ├── 📄 useKnowledgeManagement.url.spec.ts
│   │   │   │   │   ├── 📄 useLauncherSettings.spec.ts
│   │   │   │   │   ├── 📄 useLearningWatch.progress.spec.ts
│   │   │   │   │   ├── 📄 useMCPTools.spec.ts
│   │   │   │   │   ├── 📄 useMessageArrivals.spec.ts
│   │   │   │   │   ├── 📄 useMyAvatar.spec.ts
│   │   │   │   │   ├── 📄 useNewChat.spec.ts
│   │   │   │   │   ├── 📄 useNotificationSettings.spec.ts
│   │   │   │   │   ├── 📄 useOrgInboxRoom.spec.ts
│   │   │   │   │   ├── 📄 useOrganizationSettings.spec.ts
│   │   │   │   │   ├── 📄 usePanelEmail.spec.ts
│   │   │   │   │   ├── 📄 usePanelHostMotion.spec.ts
│   │   │   │   │   ├── 📄 usePanelVisibility.spec.ts
│   │   │   │   │   ├── 📄 usePreviewController.spec.ts
│   │   │   │   │   ├── 📄 usePromptPlace.spec.ts
│   │   │   │   │   ├── 📄 useRating.spec.ts
│   │   │   │   │   ├── 📄 useStagedSourceCap.spec.ts
│   │   │   │   │   ├── 📄 useStickyScroll.spec.ts
│   │   │   │   │   ├── 📄 useSwipeToClose.spec.ts
│   │   │   │   │   ├── 📄 useTypewriter.spec.ts
│   │   │   │   │   ├── 📄 useUnreadBadge.preview.spec.ts
│   │   │   │   │   ├── 📄 useUsers.resetPassword.spec.ts
│   │   │   │   │   ├── 📄 useVisitorIdentity.spec.ts
│   │   │   │   │   ├── 📄 useWidgetAuth.spec.ts
│   │   │   │   │   ├── 📄 useWidgetAuthorize.spec.ts
│   │   │   │   │   ├── 📄 useWidgetCustomization.spec.ts
│   │   │   │   │   ├── 📄 useWidgetDisplay.spec.ts
│   │   │   │   │   ├── 📄 useWidgetPresentation.spec.ts
│   │   │   │   │   ├── 📄 useWidgetSocket.reconnect.spec.ts
│   │   │   │   │   ├── 📄 useWindowSize.spec.ts
│   │   │   │   │   └── 📄 useWorkflowScreens.spec.ts
│   │   │   │   ├── 📁 fixtures
│   │   │   │   │   ├── 📄 permissions.ts
│   │   │   │   │   └── 📄 widget-snippet.txt
│   │   │   │   ├── 📁 layouts
│   │   │   │   │   └── 📄 DashboardLayout.spec.ts
│   │   │   │   ├── 📁 pwa
│   │   │   │   │   └── 📄 register.spec.ts
│   │   │   │   ├── 📁 router
│   │   │   │   │   └── 📄 routePermissions.spec.ts
│   │   │   │   ├── 📁 services
│   │   │   │   │   ├── 📄 api.spec.ts
│   │   │   │   │   ├── 📄 firebase-unregister.spec.ts
│   │   │   │   │   ├── 📄 installUrls.spec.ts
│   │   │   │   │   ├── 📄 knowledge.errors.spec.ts
│   │   │   │   │   └── 📄 sso.spec.ts
│   │   │   │   ├── 📁 stores
│   │   │   │   │   └── 📄 counter.spec.ts
│   │   │   │   ├── 📁 stubs
│   │   │   │   │   └── 📄 pwa-register.ts
│   │   │   │   ├── 📁 utils
│   │   │   │   │   ├── 📄 aiDisclaimer.spec.ts
│   │   │   │   │   ├── 📄 apiError.spec.ts
│   │   │   │   │   ├── 📄 channelAccounts.spec.ts
│   │   │   │   │   ├── 📄 chatActions.spec.ts
│   │   │   │   │   ├── 📄 chatState.spec.ts
│   │   │   │   │   ├── 📄 color.spec.ts
│   │   │   │   │   ├── 📄 endChat.spec.ts
│   │   │   │   │   ├── 📄 knowledgePages.spec.ts
│   │   │   │   │   ├── 📄 mcp.spec.ts
│   │   │   │   │   ├── 📄 messageMatch.spec.ts
│   │   │   │   │   ├── 📄 metaSdk.spec.ts
│   │   │   │   │   ├── 📄 permissions.spec.ts
│   │   │   │   │   ├── 📄 planDisplay.spec.ts
│   │   │   │   │   ├── 📄 planLimits.spec.ts
│   │   │   │   │   ├── 📄 sanitize.spec.ts
│   │   │   │   │   ├── 📄 secretGuard.spec.ts
│   │   │   │   │   ├── 📄 shopifyEmbed.spec.ts
│   │   │   │   │   ├── 📄 subscriptionStorage.spec.ts
│   │   │   │   │   ├── 📄 swOauthCallback.spec.ts
│   │   │   │   │   ├── 📄 text.spec.ts
│   │   │   │   │   ├── 📄 timezones.spec.ts
│   │   │   │   │   ├── 📄 uploadUrl.spec.ts
│   │   │   │   │   ├── 📄 validators.spec.ts
│   │   │   │   │   ├── 📄 visitorFeedback.spec.ts
│   │   │   │   │   ├── 📄 website.spec.ts
│   │   │   │   │   ├── 📄 whatsappLanguages.spec.ts
│   │   │   │   │   ├── 📄 whatsappTemplates.spec.ts
│   │   │   │   │   ├── 📄 widgetEmbed.spec.ts
│   │   │   │   │   ├── 📄 widgetPresence.spec.ts
│   │   │   │   │   └── 📄 widgetTheme.spec.ts
│   │   │   │   ├── 📁 views
│   │   │   │   │   ├── 📁 settings
│   │   │   │   │   │   ├── 📄 AIConfigSettings.spec.ts
│   │   │   │   │   │   └── 📄 OrganizationSettings.spec.ts
│   │   │   │   │   ├── 📄 403.spec.ts
│   │   │   │   │   ├── 📄 ConversationsView.spec.ts
│   │   │   │   │   ├── 📄 HumanAgentView.spec.ts
│   │   │   │   │   ├── 📄 LoginView.spec.ts
│   │   │   │   │   └── 📄 SetupView.spec.ts
│   │   │   │   ├── 📁 webclient
│   │   │   │   │   ├── 📄 ActionConfirmCard.spec.ts
│   │   │   │   │   ├── 📄 actionReceipts.spec.ts
│   │   │   │   │   ├── 📄 answerExtras.spec.ts
│   │   │   │   │   ├── 📄 answerLinks.spec.ts
│   │   │   │   │   ├── 📄 cascade.ts
│   │   │   │   │   ├── 📄 chattermateCspFallback.spec.ts
│   │   │   │   │   ├── 📄 chattermateIdentity.spec.ts
│   │   │   │   │   ├── 📄 chattermateLauncher.spec.ts
│   │   │   │   │   ├── 📄 chattermateLifecycle.spec.ts
│   │   │   │   │   ├── 📄 chattermateLookCache.spec.ts
│   │   │   │   │   ├── 📄 chattermatePanel.spec.ts
│   │   │   │   │   ├── 📄 chattermatePanelModes.spec.ts
│   │   │   │   │   ├── 📄 citations.spec.ts
│   │   │   │   │   ├── 📄 formValidation.spec.ts
│   │   │   │   │   ├── 📄 frameSession.spec.ts
│   │   │   │   │   ├── 📄 hostActionsClient.spec.ts
│   │   │   │   │   ├── 📄 hostBridge.spec.ts
│   │   │   │   │   ├── 📄 journeyClient.spec.ts
│   │   │   │   │   ├── 📄 launcherStyle.spec.ts
│   │   │   │   │   ├── 📄 loaderCompact.spec.ts
│   │   │   │   │   ├── 📄 loaderHarness.ts
│   │   │   │   │   ├── 📄 loaderHostActions.spec.ts
│   │   │   │   │   ├── 📄 loaderPushLayout.spec.ts
│   │   │   │   │   ├── 📄 loaderShopifyCart.spec.ts
│   │   │   │   │   ├── 📄 pageSuggestions.spec.ts
│   │   │   │   │   ├── 📄 panelAnswers.spec.ts
│   │   │   │   │   ├── 📄 panelCards.spec.ts
│   │   │   │   │   ├── 📄 panelCommerce.spec.ts
│   │   │   │   │   ├── 📄 panelComposer.spec.ts
│   │   │   │   │   ├── 📄 panelEmailCheck.spec.ts
│   │   │   │   │   ├── 📄 panelFakeController.ts
│   │   │   │   │   ├── 📄 panelFiles.spec.ts
│   │   │   │   │   ├── 📄 panelForms.spec.ts
│   │   │   │   │   ├── 📄 panelHeader.spec.ts
│   │   │   │   │   ├── 📄 panelHelpCenter.spec.ts
│   │   │   │   │   ├── 📄 panelHistory.spec.ts
│   │   │   │   │   ├── 📄 panelHost.spec.ts
│   │   │   │   │   ├── 📄 panelMessageKind.spec.ts
│   │   │   │   │   ├── 📄 panelMessages.spec.ts
│   │   │   │   │   ├── 📄 panelMotionCss.spec.ts
│   │   │   │   │   ├── 📄 panelStartState.spec.ts
│   │   │   │   │   ├── 📄 panelStatusCards.spec.ts
│   │   │   │   │   ├── 📄 panelStyle.spec.ts
│   │   │   │   │   ├── 📄 panelStylesheets.spec.ts
│   │   │   │   │   ├── 📄 panelTheme.spec.ts
│   │   │   │   │   ├── 📄 panelWidget.spec.ts
│   │   │   │   │   ├── 📄 planFeatures.spec.ts
│   │   │   │   │   ├── 📄 prefetchedWidgetData.spec.ts
│   │   │   │   │   ├── 📄 productChoice.spec.ts
│   │   │   │   │   ├── 📄 products.spec.ts
│   │   │   │   │   ├── 📄 shopifyCart.spec.ts
│   │   │   │   │   ├── 📄 shopifyIdentity.spec.ts
│   │   │   │   │   ├── 📄 widgetAskAiFallback.spec.ts
│   │   │   │   │   ├── 📄 widgetBranding.spec.ts
│   │   │   │   │   ├── 📄 widgetComposer.spec.ts
│   │   │   │   │   ├── 📄 widgetEmailGate.spec.ts
│   │   │   │   │   ├── 📄 widgetEndChatAndRating.spec.ts
│   │   │   │   │   ├── 📄 widgetFonts.spec.ts
│   │   │   │   │   ├── 📄 widgetHarness.ts
│   │   │   │   │   ├── 📄 widgetHostMessages.spec.ts
│   │   │   │   │   ├── 📄 widgetJourneyReplies.spec.ts
│   │   │   │   │   ├── 📄 widgetNewChat.spec.ts
│   │   │   │   │   ├── 📄 widgetPanel.spec.ts
│   │   │   │   │   ├── 📄 widgetPanelKinds.spec.ts
│   │   │   │   │   ├── 📄 widgetProducts.spec.ts
│   │   │   │   │   ├── 📄 widgetStartupRefusal.spec.ts
│   │   │   │   │   └── 📄 widgetWorkflowScreens.spec.ts
│   │   │   │   └── 📄 App.spec.ts
│   │   │   ├── 📁 assets
│   │   │   │   ├── 📁 avatars
│   │   │   │   │   ├── 🖼️ avatar-01-asian-woman-1.png
│   │   │   │   │   ├── 🖼️ avatar-02-black-man-1.png
│   │   │   │   │   ├── 🖼️ avatar-03-white-woman-glasses.png
│   │   │   │   │   ├── 🖼️ avatar-04-south-asian-man-glasses.png
│   │   │   │   │   ├── 🖼️ avatar-05-hijab-woman.png
│   │   │   │   │   ├── 🖼️ avatar-06-latino-man.png
│   │   │   │   │   ├── 🖼️ avatar-07-asian-woman-2.png
│   │   │   │   │   ├── 🖼️ avatar-08-black-woman-curly.png
│   │   │   │   │   ├── 🖼️ avatar-09-white-man-glasses.png
│   │   │   │   │   ├── 🖼️ avatar-10-south-asian-woman.png
│   │   │   │   │   ├── 🖼️ avatar-11-latina-woman.png
│   │   │   │   │   ├── 🖼️ avatar-12-east-asian-man.png
│   │   │   │   │   └── 🖼️ general-agent.svg
│   │   │   │   ├── 📁 icons
│   │   │   │   │   ├── 🖼️ apple.svg
│   │   │   │   │   ├── 🖼️ check.svg
│   │   │   │   │   └── 🖼️ google.svg
│   │   │   │   ├── 📁 styles
│   │   │   │   │   ├── 🎨 base.css
│   │   │   │   │   ├── 🎨 components.css
│   │   │   │   │   ├── 🎨 design-tokens.css
│   │   │   │   │   ├── 🎨 main.css
│   │   │   │   │   └── 🎨 utilities.css
│   │   │   │   ├── 🖼️ aiagent.svg
│   │   │   │   ├── 🖼️ analytics.svg
│   │   │   │   ├── 🖼️ arrow-left.svg
│   │   │   │   ├── 🖼️ avatar.svg
│   │   │   │   ├── 🎨 base.css
│   │   │   │   ├── 🖼️ chat.svg
│   │   │   │   ├── 🖼️ cloudwatch-logo.svg
│   │   │   │   ├── 🖼️ config.svg
│   │   │   │   ├── 🖼️ conversation.svg
│   │   │   │   ├── 🖼️ delete.svg
│   │   │   │   ├── 🖼️ edit.svg
│   │   │   │   ├── 🖼️ elasticsearch-logo.svg
│   │   │   │   ├── 🖼️ email-logo.svg
│   │   │   │   ├── 🖼️ grafana-logo.svg
│   │   │   │   ├── 🖼️ home.svg
│   │   │   │   ├── 🖼️ hubspot-logo.svg
│   │   │   │   ├── 🖼️ humanagent.svg
│   │   │   │   ├── 🖼️ instagram-logo.svg
│   │   │   │   ├── 🖼️ integrations.svg
│   │   │   │   ├── 🖼️ jira-logo.svg
│   │   │   │   ├── 🖼️ knowledge.svg
│   │   │   │   ├── 🖼️ line-logo.svg
│   │   │   │   ├── 🖼️ logo.svg
│   │   │   │   ├── 🖼️ messenger-logo.svg
│   │   │   │   ├── 🖼️ notification.svg
│   │   │   │   ├── 🖼️ organization.svg
│   │   │   │   ├── 🖼️ pipedrive-logo.svg
│   │   │   │   ├── 🖼️ robot.png
│   │   │   │   ├── 🖼️ sendbutton.svg
│   │   │   │   ├── 🖼️ sentry-logo.svg
│   │   │   │   ├── 🖼️ shopify-logo.svg
│   │   │   │   ├── 🖼️ signup_rightview.svg
│   │   │   │   ├── 🖼️ slack-logo.svg
│   │   │   │   ├── 🖼️ sms-logo.svg
│   │   │   │   ├── 🖼️ subscription.svg
│   │   │   │   ├── 🖼️ telegram-logo.svg
│   │   │   │   ├── 🖼️ user.png
│   │   │   │   ├── 🖼️ user.svg
│   │   │   │   ├── 🖼️ view.svg
│   │   │   │   ├── 🖼️ whatsapp-logo.svg
│   │   │   │   ├── 🖼️ widget-apps.svg
│   │   │   │   ├── 🖼️ widget_config.png
│   │   │   │   └── 🖼️ zendesk-logo.svg
│   │   │   ├── 📁 components
│   │   │   │   ├── 📁 agent
│   │   │   │   │   ├── 📁 actions
│   │   │   │   │   │   ├── 📄 ActionEditor.vue
│   │   │   │   │   │   ├── 📄 ActionPolicyBadge.vue
│   │   │   │   │   │   ├── 📄 AgentActionsTab.vue
│   │   │   │   │   │   ├── 📄 actionPolicies.ts
│   │   │   │   │   │   └── 🎨 actions.css
│   │   │   │   │   ├── 📁 journeys
│   │   │   │   │   │   ├── 📄 AgentJourneysTab.vue
│   │   │   │   │   │   ├── 📄 ConditionList.vue
│   │   │   │   │   │   ├── 📄 JourneyEditor.vue
│   │   │   │   │   │   ├── 📄 JourneyFunnel.vue
│   │   │   │   │   │   ├── 📄 StepForm.vue
│   │   │   │   │   │   ├── 📄 TemplateGallery.vue
│   │   │   │   │   │   └── 📄 journeyModel.ts
│   │   │   │   │   ├── 📄 AgentAdvancedTab.vue
│   │   │   │   │   ├── 📄 AgentChatPreviewPanel.vue
│   │   │   │   │   ├── 📄 AgentCustomizationView.vue
│   │   │   │   │   ├── 📄 AgentDetail.vue
│   │   │   │   │   ├── 📄 AgentInstructionsTab.vue
│   │   │   │   │   ├── 📄 AgentIntegrationsTab.vue
│   │   │   │   │   ├── 📄 AgentLeadCaptureTab.vue
│   │   │   │   │   ├── 📄 AgentList.vue
│   │   │   │   │   ├── 📄 AgentMCPToolsTab.vue
│   │   │   │   │   ├── 📄 AgentPanelPreview.vue
│   │   │   │   │   ├── 📄 AgentWidgetTab.vue
│   │   │   │   │   ├── 📄 AgentWorkflowTab.vue
│   │   │   │   │   ├── 📄 AiInstallPromptButton.vue
│   │   │   │   │   ├── 📄 AiInstallPromptPreview.vue
│   │   │   │   │   ├── 📄 ColorSwatchPicker.vue
│   │   │   │   │   ├── 📄 CreateAgentModal.vue
│   │   │   │   │   ├── 📄 CustomizationSection.vue
│   │   │   │   │   ├── 📄 KnowledgeGrid.vue
│   │   │   │   │   ├── 📄 LauncherPreviewStage.vue
│   │   │   │   │   ├── 📄 LauncherSection.vue
│   │   │   │   │   ├── 📄 LauncherUpsell.vue
│   │   │   │   │   ├── 📄 UpgradeCard.vue
│   │   │   │   │   ├── 📄 WidgetAllowedDomains.vue
│   │   │   │   │   └── 📄 featureGates.ts
│   │   │   │   ├── 📁 ai
│   │   │   │   │   └── 📄 AISetup.vue
│   │   │   │   ├── 📁 aiagent
│   │   │   │   │   ├── 📁 onboarding
│   │   │   │   │   │   ├── 📁 steps
│   │   │   │   │   │   │   ├── 📄 StepCreate.vue
│   │   │   │   │   │   │   ├── 📄 StepLaunch.vue
│   │   │   │   │   │   │   ├── 📄 StepTeach.vue
│   │   │   │   │   │   │   ├── 📄 StepTest.vue
│   │   │   │   │   │   │   ├── 📄 TeachTextFallback.vue
│   │   │   │   │   │   │   └── 🎨 step-controls.css
│   │   │   │   │   │   └── 📄 AIAgentOnboarding.vue
│   │   │   │   │   ├── 📄 AIAgentSetup.vue
│   │   │   │   │   └── 📄 ChatMessage.vue
│   │   │   │   ├── 📁 analytics
│   │   │   │   │   ├── 📄 AgentPerformance.vue
│   │   │   │   │   ├── 📄 AnalyticsDashboard.vue
│   │   │   │   │   ├── 📄 CustomerAnalytics.vue
│   │   │   │   │   └── 📄 SentimentAnalytics.vue
│   │   │   │   ├── 📁 auth
│   │   │   │   │   └── 📄 SsoButtons.vue
│   │   │   │   ├── 📁 common
│   │   │   │   │   ├── 📄 BaseModal.vue
│   │   │   │   │   ├── 📄 BrandMark.vue
│   │   │   │   │   ├── 📄 ChannelBadge.vue
│   │   │   │   │   ├── 📄 FileUpload.vue
│   │   │   │   │   ├── 📄 GuidanceTextarea.vue
│   │   │   │   │   ├── 📄 Modal.vue
│   │   │   │   │   ├── 📄 PasswordStrengthMeter.vue
│   │   │   │   │   └── 📄 ToggleSwitch.vue
│   │   │   │   ├── 📁 conversations
│   │   │   │   │   ├── 📄 ChatInfoPanel.vue
│   │   │   │   │   ├── 📄 ConversationChat.vue
│   │   │   │   │   ├── 📄 ConversationFilters.vue
│   │   │   │   │   ├── 📄 ConversationsList.vue
│   │   │   │   │   ├── 📄 HandlerBadge.vue
│   │   │   │   │   ├── 📄 MessageStatusTicks.vue
│   │   │   │   │   ├── 📄 MessageTag.vue
│   │   │   │   │   ├── 📄 NewWhatsAppConversation.vue
│   │   │   │   │   ├── 📄 QuickReplyChips.vue
│   │   │   │   │   ├── 📄 VisitorFeedbackMark.vue
│   │   │   │   │   ├── 📄 WhatsAppTemplatePicker.vue
│   │   │   │   │   └── 📄 WhatsAppTemplateSelect.vue
│   │   │   │   ├── 📁 faq
│   │   │   │   │   ├── 📄 FaqCard.vue
│   │   │   │   │   ├── 📄 FaqCategoryGroup.vue
│   │   │   │   │   ├── 📄 FaqEmptyState.vue
│   │   │   │   │   ├── 📄 FaqGenerateBar.vue
│   │   │   │   │   ├── 📄 FaqGenerationProgress.vue
│   │   │   │   │   ├── 📄 FaqImportModal.vue
│   │   │   │   │   ├── 📄 FaqOrb.vue
│   │   │   │   │   ├── 📄 FaqProLockOverlay.vue
│   │   │   │   │   ├── 📄 FaqSeoFields.vue
│   │   │   │   │   ├── 📄 FaqSourcePicker.vue
│   │   │   │   │   ├── 📄 FaqWorkspace.vue
│   │   │   │   │   ├── 📄 HelpCenterAppearance.vue
│   │   │   │   │   ├── 📄 HelpCenterDomainPanel.vue
│   │   │   │   │   ├── 📄 HelpCenterLogoField.vue
│   │   │   │   │   ├── 📄 HelpCenterPreview.vue
│   │   │   │   │   ├── 📄 HelpCenterPublic.vue
│   │   │   │   │   └── 📄 MarkdownEditor.vue
│   │   │   │   ├── 📁 human-agent
│   │   │   │   │   ├── 📄 GroupForm.vue
│   │   │   │   │   ├── 📄 GroupList.vue
│   │   │   │   │   ├── 📄 ResetPasswordForm.vue
│   │   │   │   │   ├── 📄 RoleForm.vue
│   │   │   │   │   ├── 📄 RoleList.vue
│   │   │   │   │   ├── 📄 UserForm.vue
│   │   │   │   │   ├── 📄 UserGroupForm.vue
│   │   │   │   │   └── 📄 UserList.vue
│   │   │   │   ├── 📁 integrations
│   │   │   │   │   ├── 📄 ChannelConnectModal.vue
│   │   │   │   │   ├── 📄 CopyField.vue
│   │   │   │   │   ├── 📄 MessengerPagePicker.vue
│   │   │   │   │   ├── 📄 MetaChannelConnect.vue
│   │   │   │   │   ├── 📄 MetaOwnAppWebhook.vue
│   │   │   │   │   ├── 📄 TelegramConnectModal.vue
│   │   │   │   │   └── 📄 WhatsAppTemplateManager.vue
│   │   │   │   ├── 📁 jira
│   │   │   │   │   └── 📄 JiraTicketModal.vue
│   │   │   │   ├── 📁 knowledge
│   │   │   │   │   ├── 📄 FailedSourceNotice.vue
│   │   │   │   │   ├── 📄 KnowledgeAddSourceModal.vue
│   │   │   │   │   ├── 📄 KnowledgeExplorer.vue
│   │   │   │   │   ├── 📄 KnowledgeLinkModal.vue
│   │   │   │   │   ├── 📄 KnowledgePageDetail.vue
│   │   │   │   │   ├── 📄 KnowledgePageEditor.vue
│   │   │   │   │   ├── 📄 KnowledgePlanMeters.vue
│   │   │   │   │   ├── 📄 KnowledgeSourceLimitPanel.vue
│   │   │   │   │   └── 📄 KnowledgeSourceTree.vue
│   │   │   │   ├── 📁 layout
│   │   │   │   │   ├── 📄 AppSidebar.vue
│   │   │   │   │   ├── 📄 BottomNav.vue
│   │   │   │   │   ├── 📄 MoreSheet.vue
│   │   │   │   │   ├── 📄 SidebarToggle.vue
│   │   │   │   │   ├── 📄 navIcons.ts
│   │   │   │   │   └── 📄 navItems.ts
│   │   │   │   ├── 📁 notifications
│   │   │   │   │   ├── 📄 EnablePushPrompt.vue
│   │   │   │   │   ├── 📄 NotificationList.vue
│   │   │   │   │   └── 📄 notificationIcons.ts
│   │   │   │   ├── 📁 organization
│   │   │   │   │   └── 📄 Organizations.vue
│   │   │   │   ├── 📁 people
│   │   │   │   │   ├── 📄 PersonDetailDrawer.vue
│   │   │   │   │   └── 📄 PersonJourneys.vue
│   │   │   │   ├── 📁 pwa
│   │   │   │   │   └── 📄 InstallPrompt.vue
│   │   │   │   ├── 📁 tickets
│   │   │   │   │   ├── 📄 EvidenceCitationRow.vue
│   │   │   │   │   ├── 📄 HypothesisCard.vue
│   │   │   │   │   ├── 📄 InvestigationNoteForm.vue
│   │   │   │   │   ├── 📄 LinkedTicketCard.vue
│   │   │   │   │   ├── 📄 TicketActivityFeed.vue
│   │   │   │   │   ├── 📄 TicketAiStateChip.vue
│   │   │   │   │   ├── 📄 TicketApprovalBanner.vue
│   │   │   │   │   ├── 📄 TicketConnectorsSection.vue
│   │   │   │   │   ├── 📄 TicketCreateModal.vue
│   │   │   │   │   ├── 📄 TicketDbConnectorsSection.vue
│   │   │   │   │   ├── 📄 TicketEmptyState.vue
│   │   │   │   │   ├── 📄 TicketFilterBar.vue
│   │   │   │   │   ├── 📄 TicketInvestigationPanel.vue
│   │   │   │   │   ├── 📄 TicketPriorityBadge.vue
│   │   │   │   │   ├── 📄 TicketRcaDoc.vue
│   │   │   │   │   ├── 📄 TicketSidePanel.vue
│   │   │   │   │   ├── 📄 TicketStatusBadge.vue
│   │   │   │   │   └── 📄 ticketMeta.ts
│   │   │   │   ├── 📁 user
│   │   │   │   │   └── 📄 UserSettings.vue
│   │   │   │   ├── 📁 widget-app
│   │   │   │   │   ├── 📄 ApiKeyModal.vue
│   │   │   │   │   ├── 📄 WidgetAppForm.vue
│   │   │   │   │   └── 📄 WidgetAppList.vue
│   │   │   │   └── 📁 workflow
│   │   │   │       ├── 📁 nodes
│   │   │   │       │   ├── 📄 ActionNode.vue
│   │   │   │       │   ├── 📄 ActionNodeConfig.vue
│   │   │   │       │   ├── 📄 ConditionNode.vue
│   │   │   │       │   ├── 📄 ConditionNodeConfig.vue
│   │   │   │       │   ├── 📄 EndNode.vue
│   │   │   │       │   ├── 📄 EndNodeConfig.vue
│   │   │   │       │   ├── 📄 FormNode.vue
│   │   │   │       │   ├── 📄 FormNodeConfig.vue
│   │   │   │       │   ├── 📄 GuardrailsNodeConfig.vue
│   │   │   │       │   ├── 📄 HumanTransferNode.vue
│   │   │   │       │   ├── 📄 HumanTransferNodeConfig.vue
│   │   │   │       │   ├── 📄 LLMNode.vue
│   │   │   │       │   ├── 📄 LLMNodeConfig.vue
│   │   │   │       │   ├── 📄 LandingPageNodeConfig.vue
│   │   │   │       │   ├── 📄 MessageNode.vue
│   │   │   │       │   ├── 📄 MessageNodeConfig.vue
│   │   │   │       │   ├── 📄 UserInputNodeConfig.vue
│   │   │   │       │   ├── 📄 WaitNode.vue
│   │   │   │       │   ├── 📄 WaitNodeConfig.vue
│   │   │   │       │   └── 📄 index.ts
│   │   │   │       ├── 📄 NodeConfigPanel.vue
│   │   │   │       ├── 📄 PropertiesPanel.vue
│   │   │   │       └── 📄 WorkflowBuilder.vue
│   │   │   ├── 📁 composables
│   │   │   │   ├── 📁 __tests__
│   │   │   │   │   ├── 📄 useStickToBottom.spec.ts
│   │   │   │   │   └── 📄 useTypewriter.spec.ts
│   │   │   │   ├── 📄 useAISetup.ts
│   │   │   │   ├── 📄 useActionReceipts.ts
│   │   │   │   ├── 📄 useAgentActions.ts
│   │   │   │   ├── 📄 useAgentAdvanced.ts
│   │   │   │   ├── 📄 useAgentChat.ts
│   │   │   │   ├── 📄 useAgentCreate.ts
│   │   │   │   ├── 📄 useAgentDetail.ts
│   │   │   │   ├── 📄 useAgentEdit.ts
│   │   │   │   ├── 📄 useAgentKnowledgeCoverage.ts
│   │   │   │   ├── 📄 useAgentWorkflow.ts
│   │   │   │   ├── 📄 useAnswerFeedback.ts
│   │   │   │   ├── 📄 useAuth.ts
│   │   │   │   ├── 📄 useBreakpoint.ts
│   │   │   │   ├── 📄 useComposer.ts
│   │   │   │   ├── 📄 useConversationChat.ts
│   │   │   │   ├── 📄 useConversationFiles.ts
│   │   │   │   ├── 📄 useConversationHistory.ts
│   │   │   │   ├── 📄 useConversationToken.ts
│   │   │   │   ├── 📄 useConversationsList.ts
│   │   │   │   ├── 📄 useCopyFeedback.ts
│   │   │   │   ├── 📄 useCrawlCheck.ts
│   │   │   │   ├── 📄 useCurrency.ts
│   │   │   │   ├── 📄 useEmailCheck.ts
│   │   │   │   ├── 📄 useEmailGate.ts
│   │   │   │   ├── 📄 useEndChat.ts
│   │   │   │   ├── 📄 useEnterpriseFeatures.ts
│   │   │   │   ├── 📄 useFailedSource.ts
│   │   │   │   ├── 📄 useFaqWorkspace.ts
│   │   │   │   ├── 📄 useFeatureLock.ts
│   │   │   │   ├── 📄 useForgotPassword.ts
│   │   │   │   ├── 📄 useFrameDocument.ts
│   │   │   │   ├── 📄 useGroups.ts
│   │   │   │   ├── 📄 useHelpCenterSettings.ts
│   │   │   │   ├── 📄 useHistoryArrival.ts
│   │   │   │   ├── 📄 useHostActions.ts
│   │   │   │   ├── 📄 useHostMessages.ts
│   │   │   │   ├── 📄 useHostPrompt.ts
│   │   │   │   ├── 📄 useImageFallback.ts
│   │   │   │   ├── 📄 useJiraIntegration.ts
│   │   │   │   ├── 📄 useJiraTicket.ts
│   │   │   │   ├── 📄 useJourneys.ts
│   │   │   │   ├── 📄 useJourneysAdmin.ts
│   │   │   │   ├── 📄 useKnowledgeExplorer.ts
│   │   │   │   ├── 📄 useKnowledgeManagement.ts
│   │   │   │   ├── 📄 useLauncherSettings.ts
│   │   │   │   ├── 📄 useLearningWatch.ts
│   │   │   │   ├── 📄 useMCPTools.ts
│   │   │   │   ├── 📄 useMessageArrivals.ts
│   │   │   │   ├── 📄 useMetaSignup.ts
│   │   │   │   ├── 📄 useMyAvatar.ts
│   │   │   │   ├── 📄 useNewChat.ts
│   │   │   │   ├── 📄 useNotificationSettings.ts
│   │   │   │   ├── 📄 useNotifications.ts
│   │   │   │   ├── 📄 useOnboardingState.ts
│   │   │   │   ├── 📄 useOnboardingTestChat.ts
│   │   │   │   ├── 📄 useOrgInboxRoom.ts
│   │   │   │   ├── 📄 useOrganizationSettings.ts
│   │   │   │   ├── 📄 usePWAInstall.ts
│   │   │   │   ├── 📄 usePageSuggestions.ts
│   │   │   │   ├── 📄 usePanelEmail.ts
│   │   │   │   ├── 📄 usePanelHostMotion.ts
│   │   │   │   ├── 📄 usePanelVisibility.ts
│   │   │   │   ├── 📄 usePreviewController.ts
│   │   │   │   ├── 📄 useProductOptions.ts
│   │   │   │   ├── 📄 usePromptPlace.ts
│   │   │   │   ├── 📄 useRating.ts
│   │   │   │   ├── 📄 useRoles.ts
│   │   │   │   ├── 📄 useSsoSignIn.ts
│   │   │   │   ├── 📄 useStagedSourceCap.ts
│   │   │   │   ├── 📄 useStickToBottom.ts
│   │   │   │   ├── 📄 useStickyScroll.ts
│   │   │   │   ├── 📄 useSwipeToClose.ts
│   │   │   │   ├── 📄 useTheme.ts
│   │   │   │   ├── 📄 useTicketDetail.ts
│   │   │   │   ├── 📄 useTicketSocket.ts
│   │   │   │   ├── 📄 useTicketingSettings.ts
│   │   │   │   ├── 📄 useTicketsWorkspace.ts
│   │   │   │   ├── 📄 useTypewriter.ts
│   │   │   │   ├── 📄 useUnreadBadge.ts
│   │   │   │   ├── 📄 useUpgradePlan.ts
│   │   │   │   ├── 📄 useUsers.ts
│   │   │   │   ├── 📄 useVisitorIdentity.ts
│   │   │   │   ├── 📄 useVisualViewport.ts
│   │   │   │   ├── 📄 useWidgetAllowedDomains.ts
│   │   │   │   ├── 📄 useWidgetApps.ts
│   │   │   │   ├── 📄 useWidgetAuth.ts
│   │   │   │   ├── 📄 useWidgetAuthorize.ts
│   │   │   │   ├── 📄 useWidgetController.ts
│   │   │   │   ├── 📄 useWidgetCustomization.ts
│   │   │   │   ├── 📄 useWidgetDisplay.ts
│   │   │   │   ├── 📄 useWidgetFiles.ts
│   │   │   │   ├── 📄 useWidgetFrameHost.ts
│   │   │   │   ├── 📄 useWidgetPresentation.ts
│   │   │   │   ├── 📄 useWidgetSocket.ts
│   │   │   │   ├── 📄 useWidgetStyles.ts
│   │   │   │   ├── 📄 useWindowSize.ts
│   │   │   │   ├── 📄 useWorkflowManagement.ts
│   │   │   │   ├── 📄 useWorkflowScreens.ts
│   │   │   │   ├── 📄 useWorkflowValidation.ts
│   │   │   │   └── 📄 widgetControllerParts.ts
│   │   │   ├── 📁 config
│   │   │   │   ├── 📄 api.ts
│   │   │   │   ├── ⚙️ brand-colors.json
│   │   │   │   ├── 📄 brand.ts
│   │   │   │   ├── 📄 docs.ts
│   │   │   │   └── 📄 themeColors.ts
│   │   │   ├── 📁 layouts
│   │   │   │   └── 📄 DashboardLayout.vue
│   │   │   ├── 📁 modules
│   │   │   │   └── 📁 enterprise
│   │   │   ├── 📁 pwa
│   │   │   │   ├── 📄 navigationDenylist.ts
│   │   │   │   ├── 📄 pushContract.ts
│   │   │   │   └── 📄 register.ts
│   │   │   ├── 📁 router
│   │   │   │   ├── 📄 index.ts
│   │   │   │   ├── 📄 landing.ts
│   │   │   │   └── 📄 routePermissions.ts
│   │   │   ├── 📁 services
│   │   │   │   ├── 📄 agent.ts
│   │   │   │   ├── 📄 agentActions.ts
│   │   │   │   ├── 📄 ai.ts
│   │   │   │   ├── 📄 api.ts
│   │   │   │   ├── 📄 auth.ts
│   │   │   │   ├── 📄 channels.ts
│   │   │   │   ├── 📄 chat.ts
│   │   │   │   ├── 📄 crm.ts
│   │   │   │   ├── 📄 faq.ts
│   │   │   │   ├── 📄 firebase.ts
│   │   │   │   ├── 📄 groups.ts
│   │   │   │   ├── 📄 jira.ts
│   │   │   │   ├── 📄 journeys.ts
│   │   │   │   ├── 📄 knowledge.ts
│   │   │   │   ├── 📄 leadCapture.ts
│   │   │   │   ├── 📄 mcp.ts
│   │   │   │   ├── 📄 notification.ts
│   │   │   │   ├── 📄 organization.ts
│   │   │   │   ├── 📄 people.ts
│   │   │   │   ├── 📄 roles.ts
│   │   │   │   ├── 📄 sessionToAgent.ts
│   │   │   │   ├── 📄 shopify.ts
│   │   │   │   ├── 📄 socket.ts
│   │   │   │   ├── 📄 sso.ts
│   │   │   │   ├── 📄 tickets.ts
│   │   │   │   ├── 📄 user.ts
│   │   │   │   ├── 📄 users.ts
│   │   │   │   ├── 📄 widget-app.ts
│   │   │   │   ├── 📄 widget.ts
│   │   │   │   ├── 📄 workflow.ts
│   │   │   │   └── 📄 workflowNode.ts
│   │   │   ├── 📁 stores
│   │   │   │   └── 📄 counter.ts
│   │   │   ├── 📁 types
│   │   │   │   ├── 📄 agent.ts
│   │   │   │   ├── 📄 agentActions.ts
│   │   │   │   ├── 📄 ai.ts
│   │   │   │   ├── 📄 chat.ts
│   │   │   │   ├── 📄 faq.ts
│   │   │   │   ├── 📄 global.d.ts
│   │   │   │   ├── 📄 journeys.ts
│   │   │   │   ├── 📄 knowledge.ts
│   │   │   │   ├── 📄 leadCapture.ts
│   │   │   │   ├── 📄 mcp.ts
│   │   │   │   ├── 📄 organization.ts
│   │   │   │   ├── 📄 people.ts
│   │   │   │   ├── 📄 ticket.ts
│   │   │   │   ├── 📄 timezone-select-js.d.ts
│   │   │   │   ├── 📄 user.ts
│   │   │   │   ├── 📄 widget-app.ts
│   │   │   │   ├── 📄 widget.ts
│   │   │   │   ├── 📄 window.d.ts
│   │   │   │   └── 📄 workflow.ts
│   │   │   ├── 📁 utils
│   │   │   │   ├── 📄 aiDisclaimer.ts
│   │   │   │   ├── 📄 apiError.ts
│   │   │   │   ├── 📄 avatars.ts
│   │   │   │   ├── 📄 channelAccounts.ts
│   │   │   │   ├── 📄 chatActions.ts
│   │   │   │   ├── 📄 chatMarkdown.ts
│   │   │   │   ├── 📄 chatState.ts
│   │   │   │   ├── 📄 chatThemes.ts
│   │   │   │   ├── 📄 color.ts
│   │   │   │   ├── 📄 emitter.ts
│   │   │   │   ├── 📄 endChat.ts
│   │   │   │   ├── 📄 knowledgePages.ts
│   │   │   │   ├── 📄 mcp.ts
│   │   │   │   ├── 📄 messageMatch.ts
│   │   │   │   ├── 📄 metaSdk.ts
│   │   │   │   ├── 📄 orb.ts
│   │   │   │   ├── 📄 permissionGroups.ts
│   │   │   │   ├── 📄 permissions.ts
│   │   │   │   ├── 📄 planDisplay.ts
│   │   │   │   ├── 📄 planLimitToast.ts
│   │   │   │   ├── 📄 sanitize.ts
│   │   │   │   ├── 📄 secretGuard.ts
│   │   │   │   ├── 📄 sessionEvents.ts
│   │   │   │   ├── 📄 setupEvents.ts
│   │   │   │   ├── 📄 shopifyEmbed.ts
│   │   │   │   ├── 📄 shortDate.ts
│   │   │   │   ├── 📄 storage.ts
│   │   │   │   ├── 📄 text.ts
│   │   │   │   ├── 📄 timezones.ts
│   │   │   │   ├── 📄 validators.ts
│   │   │   │   ├── 📄 visitorFeedback.ts
│   │   │   │   ├── 📄 website.ts
│   │   │   │   ├── 📄 whatsappLanguages.ts
│   │   │   │   ├── 📄 whatsappTemplates.ts
│   │   │   │   ├── 📄 widgetEmbed.ts
│   │   │   │   └── 📄 widgetPresence.ts
│   │   │   ├── 📁 views
│   │   │   │   ├── 📁 settings
│   │   │   │   │   ├── 📄 AIConfigSettings.vue
│   │   │   │   │   ├── 📄 IntegrationsSettings.vue
│   │   │   │   │   ├── 📄 OrganizationSettings.vue
│   │   │   │   │   ├── 📄 TicketingSettings.vue
│   │   │   │   │   └── 📄 WidgetAppsSettings.vue
│   │   │   │   ├── 📄 403.vue
│   │   │   │   ├── 📄 AIAgentView.vue
│   │   │   │   ├── 📄 AnalyticsView.vue
│   │   │   │   ├── 📄 ConversationsView.vue
│   │   │   │   ├── 📄 FaqView.vue
│   │   │   │   ├── 📄 HumanAgentView.vue
│   │   │   │   ├── 📄 KnowledgeView.vue
│   │   │   │   ├── 📄 LoginView.vue
│   │   │   │   ├── 📄 PeopleView.vue
│   │   │   │   ├── 📄 SetupView.vue
│   │   │   │   ├── 📄 TicketDetailView.vue
│   │   │   │   ├── 📄 TicketsView.vue
│   │   │   │   └── 📄 UserSettingsView.vue
│   │   │   ├── 📁 webclient
│   │   │   │   ├── 📁 actions
│   │   │   │   │   ├── 📄 hostActionsClient.ts
│   │   │   │   │   └── 📄 receipts.ts
│   │   │   │   ├── 📁 forms
│   │   │   │   │   ├── 📄 options.ts
│   │   │   │   │   └── 📄 validation.ts
│   │   │   │   ├── 📁 journeys
│   │   │   │   │   └── 📄 journeyClient.ts
│   │   │   │   ├── 📁 loader
│   │   │   │   │   ├── 📄 hostActions.js
│   │   │   │   │   ├── 📄 lookCache.js
│   │   │   │   │   ├── 📄 panelHost.js
│   │   │   │   │   ├── 📄 panelMotion.js
│   │   │   │   │   ├── 📄 peekNudge.js
│   │   │   │   │   ├── 📄 pushLayout.js
│   │   │   │   │   ├── 📄 shopifyCart.js
│   │   │   │   │   └── 📄 shopifyIdentity.js
│   │   │   │   ├── 📁 panel
│   │   │   │   │   ├── 📁 history
│   │   │   │   │   │   ├── 📄 ConversationRow.vue
│   │   │   │   │   │   ├── 📄 HistoryScreen.vue
│   │   │   │   │   │   ├── 📄 PastConversation.vue
│   │   │   │   │   │   └── 📄 RecentRow.vue
│   │   │   │   │   ├── 📁 messages
│   │   │   │   │   │   ├── 📁 answer
│   │   │   │   │   │   │   ├── 📄 AnswerActions.vue
│   │   │   │   │   │   │   ├── 📄 AnswerBody.vue
│   │   │   │   │   │   │   ├── 📄 FollowUpChips.vue
│   │   │   │   │   │   │   ├── 📄 LinkCard.vue
│   │   │   │   │   │   │   └── 📄 SourceChips.vue
│   │   │   │   │   │   ├── 📁 products
│   │   │   │   │   │   │   ├── 📄 ProductCard.vue
│   │   │   │   │   │   │   └── 📄 ProductCarousel.vue
│   │   │   │   │   │   ├── 📄 AnswerMessage.vue
│   │   │   │   │   │   ├── 📄 AttachmentList.vue
│   │   │   │   │   │   ├── 📄 EmailCheckCard.vue
│   │   │   │   │   │   ├── 📄 FallbackMessage.vue
│   │   │   │   │   │   ├── 📄 FormCard.vue
│   │   │   │   │   │   ├── 📄 HandoverCard.vue
│   │   │   │   │   │   ├── 📄 HumanMessage.vue
│   │   │   │   │   │   ├── 📄 JoinedDivider.vue
│   │   │   │   │   │   ├── 📄 ProductMessage.vue
│   │   │   │   │   │   ├── 📄 RatingCard.vue
│   │   │   │   │   │   ├── 📄 StatusCard.vue
│   │   │   │   │   │   ├── 📄 UserBubble.vue
│   │   │   │   │   │   └── 📄 UserInputCard.vue
│   │   │   │   │   ├── 📁 screens
│   │   │   │   │   │   ├── 📄 BlockedScreen.vue
│   │   │   │   │   │   ├── 📄 FormFields.vue
│   │   │   │   │   │   ├── 📄 FrontScreen.vue
│   │   │   │   │   │   ├── 📄 FullScreenForm.vue
│   │   │   │   │   │   └── 📄 LandingScreen.vue
│   │   │   │   │   ├── 📄 AgentMark.vue
│   │   │   │   │   ├── 📄 CartBar.vue
│   │   │   │   │   ├── 📄 Composer.vue
│   │   │   │   │   ├── 📄 ConversationEnded.vue
│   │   │   │   │   ├── 📄 EmailCard.vue
│   │   │   │   │   ├── 📄 HelpCenterRow.vue
│   │   │   │   │   ├── 📄 MessageItem.vue
│   │   │   │   │   ├── 📄 MessageList.vue
│   │   │   │   │   ├── 📄 PanelFooter.vue
│   │   │   │   │   ├── 📄 PanelHeader.vue
│   │   │   │   │   ├── 📄 PanelWidget.vue
│   │   │   │   │   ├── 📄 PersonAvatar.vue
│   │   │   │   │   ├── 📄 PreviewModal.vue
│   │   │   │   │   ├── 📄 ProductSheet.vue
│   │   │   │   │   ├── 📄 StagedFiles.vue
│   │   │   │   │   ├── 📄 StartState.vue
│   │   │   │   │   ├── 📄 StartSuggestions.vue
│   │   │   │   │   ├── 📄 StatusBanner.vue
│   │   │   │   │   ├── 📄 SuggestionIcon.vue
│   │   │   │   │   ├── 📄 agent-face.ts
│   │   │   │   │   ├── 📄 answer-extras.ts
│   │   │   │   │   ├── 📄 composer-input.ts
│   │   │   │   │   ├── 📄 controller.ts
│   │   │   │   │   ├── 📄 history-groups.ts
│   │   │   │   │   ├── 📄 message-kind.ts
│   │   │   │   │   ├── 📄 motion-tokens.ts
│   │   │   │   │   ├── 📄 panel-theme.ts
│   │   │   │   │   └── 📄 preview-sample.ts
│   │   │   │   ├── 📄 ActionConfirmCard.vue
│   │   │   │   ├── 📄 ActionReceiptLine.vue
│   │   │   │   ├── 📄 AskAiPanel.vue
│   │   │   │   ├── 📄 AskAiSurface.vue
│   │   │   │   ├── 📄 JourneyPlan.vue
│   │   │   │   ├── 📄 NewChatConfirm.vue
│   │   │   │   ├── 📄 ProductCartButton.vue
│   │   │   │   ├── 📄 SuggestedReplies.vue
│   │   │   │   ├── 📄 WidgetBuilder.vue
│   │   │   │   ├── 📄 answer-links.ts
│   │   │   │   ├── 📄 chattermate.js
│   │   │   │   ├── 📄 citations.ts
│   │   │   │   ├── 📄 clipboard.ts
│   │   │   │   ├── 📄 copy.ts
│   │   │   │   ├── 📄 frame-session.ts
│   │   │   │   ├── 📄 help-center-link.ts
│   │   │   │   ├── 📄 host-bridge.ts
│   │   │   │   ├── 📄 launcher-style.ts
│   │   │   │   ├── 📄 markdown.ts
│   │   │   │   ├── 📄 new-chat.ts
│   │   │   │   ├── 📄 panel-style.ts
│   │   │   │   ├── 📄 plan-features.ts
│   │   │   │   ├── 📄 prefetched-widget-data.ts
│   │   │   │   ├── 📄 product-choice.ts
│   │   │   │   ├── 📄 product-sheet.ts
│   │   │   │   ├── 📄 products.ts
│   │   │   │   ├── 📄 quick-actions.ts
│   │   │   │   ├── 📄 shopify-cart.ts
│   │   │   │   ├── 📄 widget-answers.ts
│   │   │   │   ├── 📄 widget-env.ts
│   │   │   │   ├── 📄 widget-fonts.ts
│   │   │   │   ├── 🎨 widget-motion.css
│   │   │   │   ├── 🎨 widget-panel-answers.css
│   │   │   │   ├── 🎨 widget-panel-cards.css
│   │   │   │   ├── 🎨 widget-panel-commerce.css
│   │   │   │   ├── 🎨 widget-panel-composer.css
│   │   │   │   ├── 🎨 widget-panel-history.css
│   │   │   │   ├── 🎨 widget-panel-messages.css
│   │   │   │   ├── 🎨 widget-panel-screens.css
│   │   │   │   ├── 🎨 widget-panel-shared.css
│   │   │   │   ├── 🎨 widget-panel-start.css
│   │   │   │   ├── 🎨 widget-panel-status.css
│   │   │   │   ├── 🎨 widget-panel.css
│   │   │   │   ├── 🎨 widget-surface.css
│   │   │   │   ├── 📄 widget-theme.ts
│   │   │   │   ├── 🎨 widget.css
│   │   │   │   └── 📄 widget.ts
│   │   │   ├── 📄 App.vue
│   │   │   ├── 📄 main.ts
│   │   │   └── 📄 sw.ts
│   │   ├── ⚙️ .editorconfig
│   │   ├── ⚙️ .env.example
│   │   ├── ⚙️ .gitignore
│   │   ├── ⚙️ .npmrc
│   │   ├── ⚙️ .prettierrc.json
│   │   ├── 📝 README.md
│   │   ├── 📄 docker-entrypoint.sh
│   │   ├── 📄 env.d.ts
│   │   ├── 📄 eslint.config.js
│   │   ├── 🌐 index.html
│   │   ├── ⚙️ nginx.conf
│   │   ├── ⚙️ package-lock.json
│   │   ├── ⚙️ package.json
│   │   ├── ⚙️ tsconfig.app.json
│   │   ├── ⚙️ tsconfig.json
│   │   ├── ⚙️ tsconfig.node.json
│   │   ├── ⚙️ tsconfig.vitest.json
│   │   ├── 📄 vite.config.ts
│   │   ├── 📄 vite.widget.config.ts
│   │   ├── 📄 vite.widget.docker.config.ts
│   │   └── 📄 vitest.config.ts
│   ├── 📁 wordpress
│   │   └── 📦 chattermate-chat.zip
│   ├── ⚙️ .coverage
│   ├── ⚙️ .gitignore
│   ├── ⚙️ .gitmodules
│   ├── 📝 CONTRIBUTING.md
│   ├── 📄 DCO
│   ├── 🐳 Dockerfile
│   ├── 📄 Dockerfile.backend.prod
│   ├── 📄 Dockerfile.frontend
│   ├── 📄 Dockerfile.frontend.prod
│   ├── 📄 Dockerfile.postgres
│   ├── 📝 HELP_CENTER_INFRA.md
│   ├── 📄 LICENSE
│   ├── 📄 NOTICE
│   ├── 📝 README.md
│   ├── ⚙️ docker-compose.prod.yml
│   ├── ⚙️ docker-compose.yml
│   ├── 📄 llms.txt
│   ├── 🐍 relicense_headers.py
│   └── ⚙️ tsconfig.json
├── ⚙️ .gitkeep
└── 📝 README.md
```

---