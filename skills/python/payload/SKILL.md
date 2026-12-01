---
version: "2.10.0"
name: python
display_name: Python 多功能工作台
display_name_en: Python Workbench
description: Python 全能工作台，能力全部由包内 Python 实现、本地自运行（不依赖外部后端）。覆盖数据文件读取与概览、采集、数据分析与可视化、办公文档、图像处理、编程辅助、学习、短剧、知识库、教育、内容创作、图片卡片、职业发展、视频处理、时间与项目管理、翻译、PDF与OCR、财务记账、报表看板、学校比赛/职称/技能/评语。当用户需要做上述任一工作时触发。
description_zh: Python 全能工作台，能力全部由包内 Python 实现、本地自运行（不依赖外部后端）。覆盖采集、数据分析与可视化、办公文档、图像处理、编程、学习、短剧、存储检索、文本/文件/网络工具、教育、知识库、内容创作、图片卡片、职业发展、视频、时间管理、翻译、PDF与OCR、财务记账、报表看板、成长、教学、创业、一人公司、演讲、会计、跨境、摄影、编程进阶、办公工作流、实习、授课计划、招生、销售、文旅文创、跨境电商、国际留学、网盘资源。AI 生图/生视频/文案由 SeaWork 的 LLM 完成。会计/跨境/留学/招生仅做合规辅助与正规规划，以官方口径为准。
description_en: A self-contained Python workbench skill running fully on the local Python environment (no external backend). Covers collection, data analysis & visualization, office documents, image processing, coding, learning, short-drama, storage & search, text/file/network utilities, education, knowledge base, content creation, image cards, career, video, time management, translation, PDF & OCR, finance, reports & dashboards, growth, teaching, startup, one-person company, speech, accounting, cross-border trade, photography, advanced coding, office workflows, internship, teaching plans, enrollment, sales, cultural tourism, cross-border e-commerce, study abroad, and cloud-disk resources. AI image/video generation and high-quality copywriting are handled by SeaWork's LLM. Accounting/cross-border/study-abroad/enrollment tools provide compliant assistance only.
---

# Python 多功能工作台

一个由包内 Python 全量实现、本地自运行的全能工作台。安装依赖后运行 `python app.py`，即在本机启动 FastAPI 服务（127.0.0.1:8125），全部工具为 POST 端点，通过 HTTP 调用。

## 触发场景

当用户提出以下任一工作时触发本技能：
- 读取本地数据文件（CSV / JSON / Excel / SQLite / 文本）并生成数据概览
- 采集网页 / 公众号文章 / B 站视频信息
- 数据分析、词频、图表、回归、情感分析、报告
- 生成 / 编辑 Word、Excel、PPT、PDF
- 图像缩放裁剪、滤镜、调色、水印、拼图、格式转换、批量处理
- 代码统计、正则、格式化；学习摘要、Anki 卡片、大纲
- 短剧大纲、分幕、分镜、人物、台词
- 网页/公众号内容入库、去重、检索
- 文本清洗、繁简转换、编码、实体提取、切分
- 文件重命名、压缩、切分合并、目录树；HTTP/URL/下载
- 教案、教学 PPT 大纲、题库、组卷、试卷
- 知识库分类、标签、检索
- 文案模板、行业模板、标题、SEO、LLM 提示词
- 文字卡片、封面图、金句卡
- 求职(简历/面试/求职信)、兼职(报价单/接单)、学历(学习计划/考证/升学路径)
- 视频信息、裁剪、拼接、转码、抽帧、音频提取、缩放
- 番茄钟、周/月计划、待办、看板、习惯打卡、GTD
- 中英等多语互译、批量翻译
- PDF 提取、合并、拆分、转图、OCR
- 收支记账、月报、预算、复利/贷款/储蓄计算
- HTML 报表、Excel 汇总、HTML 看板
- 学校比赛、三创赛、职称评审、技能证书、评语
- 教学增强：成绩统计与分布图、课程表、作业单、批改要点、知识点梳理、教学反思、学习小组
- 创业：商业计划书、SWOT、市场规模估算、竞品分析、财务预测、点子评估、MVP、路演大纲
- 一人公司(OPC)：个人品牌定位、内容日历、客户 CRM、收据/发票、运营清单、多平台发布
- 演讲：演讲提纲、演讲稿、字数时间控制、开场/结尾模板、金句、练习清单、讲稿润色
- 财务进阶：汇率换算、个税估算、ROI、NPV/IRR、销货成本、营运资金、财务比率
- 会计：科目表、借贷平衡校验、分录模板、试算平衡、三张报表、折旧、增值税、成本核算（合规辅助）
- 跨境：跨境电商定价、物流成本、关税估算、贸易术语、FOB/CIF 报价、出口退税合规提示、平台费用（合规）
- 摄影：曝光三角、景深、构图法则、拍摄参数建议、EXIF 读取、照片整理、拍摄清单
- 编程进阶：项目脚手架、README、单元测试、API 示例、代码审查、复杂度、git 速查、依赖解析
- 办公工作流：周报、月报、会议纪要、公文、邮件、工作交接、请假、OKR
- 实习管理：实习计划、日志、周报、单位登记、证明、总结、鉴定
- 授课计划：学期进度、课时分配、三维目标、考核方式、课程大纲
- 招生：招生方案、话术 FAQ、咨询登记、报名统计、招生漏斗
- 销售：销售漏斗、跟进、报价单、周报、业绩统计、话术、增销
- 文旅文创：旅游攻略、景点线路、文创策划、文旅文案、非遗介绍、展馆攻略
- 跨境电商运营：选品评估、Listing、关键词、类目、多平台、广告预算、上架计划
- 国际留学：留学规划、院校对比、申请材料、个人陈述、时间线、费用预算、签证
- 网盘资源：资源索引、检索、分类统计、分享链接管理、整理归档

## 启动方式

```bash
pip install -r requirements.txt
python app.py          # 启动服务，默认 127.0.0.1:8125
```

技能包内已带全部模块源码（tools/ 目录）。所有能力由包内代码实现，不依赖外部后端；可选依赖与系统工具见 `requirements.txt`（ffmpeg 用于视频、tesseract 用于 OCR）。

服务可用性自检：`GET /health` 返回版本与端点数；`GET /tools` 自动列出全部工具端点（端点自省，新增能力无需手工登记清单）。

## 工具总览（按模块）

每个工具对应一个 POST 端点，名称即端点路径。参数与调用示例详见 `references/demo.md` 与 `app.py`。

- **采集**：fetch_web_article · fetch_bilibili_video · fetch_bilibili_up
- **亦涛教育对接**：aier_overview · aier_articles · aier_courses · aier_course_detail · aier_products · aier_sync_articles（aiersheng.cc 公开接口，低频合规）
- **数据读取**：read_data_file · data_profile · sqlite_tables · rows_to_markdown
- **数据分析**：extract_keywords · word_frequency · summarize_stats · make_chart · sentiment · group_by · correlation · linear_regression · make_analysis_report
- **办公文档**：write_docx · write_xlsx · write_pptx · to_pdf · write_docx_table · write_xlsx_multi · docx_from_markdown · pptx_from_outline
- **图像处理**：resize · crop · rotate · to_grayscale · blur · adjust · add_watermark · convert_format · concat · batch_process
- **编程辅助**：count_lines · extract_code_blocks · regex_match · regex_replace · code_snippet · format_python
- **学习**：summarize · extract_keywords · make_anki_cards · outline_to_markdown · knowledge_card
- **短剧**：drama_outline · drama_add_beat · drama_episode_beats · drama_character_profile · drama_storyboard · drama_scene_dialogue
- **存储检索**：db_add_article · db_add_articles · db_search · db_list · db_get_content · db_stats · db_dedupe_check
- **文本工具**：clean_text · to_simplified · to_traditional · encoding_convert · extract_entities · split_sentences · split_paragraphs · dedup_lines · count_stats
- **文件工具**：file_info · list_tree · batch_rename · archive_create · archive_extract · split_file · merge_files
- **网络工具**：http_get_text · http_get_json · url_check · batch_url_check · download_file
- **教育**：make_lesson_plan · make_ppt_outline · quiz_add · quiz_add_many · quiz_list · quiz_search · quiz_stats · generate_paper
- **知识库**：kb_add · kb_add_many · kb_search · kb_by_category · kb_by_tag · kb_get · kb_stats
- **内容创作**：copywriting_template · make_copywriting · industry_template · title_generator · seo_keywords · llm_prompt
- **图片卡片**：make_card · make_cover · make_quote_card · card_font_check
- **职业发展**：make_resume · resume_for · interview_questions · job_search_plan · make_cover_letter · interview_review_template · side_income_plan · make_quote_sheet · gig_checklist · study_plan · certificate_plan · exam_roadmap
- **视频处理**：video_info · video_trim · video_concat · video_transcode · video_extract_audio · video_extract_frames · video_resize · video_extract_subtitles · video_health
- **时间与项目管理**：pomodoro_schedule · weekly_plan · monthly_plan · daily_list · board_add · board_list · board_update · board_stats · habit_add · habit_check_in · habit_streak · gtd_classify
- **翻译**：translate · translate_batch · translate_langs
- **PDF 与 OCR**：pdf_extract_text · pdf_merge · pdf_split · pdf_to_images · images_to_pdf · ocr_image · ocr_pdf
- **财务记账**：finance_add · finance_monthly_report · finance_stats · budget_plan · compound_interest · loan_payment · savings_goal
- **报表与看板**：html_report · excel_report · dashboard
- **成长与发展**：contest_plan · sanchuang_plan · contest_brief · title_review_plan · title_review_template · skill_cert_plan · review_templates · review_writer
- **教学增强**：score_stats · score_chart · timetable_maker · homework_sheet · grading_tips · knowledge_map · teaching_reflection · study_group_plan
- **创业辅助**：business_plan · swot_analysis · market_size_estimate · competitor_matrix · financial_forecast · startup_idea_score · mvp_plan · pitch_outline
- **一人公司(OPC)**：brand_positioning · content_calendar · client_crm_init · client_add · client_list · client_update · client_stats · invoice_make · daily_ops_checklist · multi_platform_plan · ops_score
- **演讲辅助**：speech_outline · speech_script · speech_timing · openings_templates · closings_templates · key_sentences · speech_checklist · speech_polish
- **财务进阶**：currency_convert · income_tax_calc · roi_calc · npv_irr · cogs_calc · working_capital · financial_ratios
- **会计辅助**：chart_of_accounts · journal_entry_check · journal_entry · trial_balance · income_statement · balance_sheet · cash_flow_statement · depreciation_calc · vat_calc · cost_allocation
- **跨境贸易**：cross_border_pricing · logistics_cost · customs_duty · incoterms_brief · export_quote_fob · export_quote_cif · tax_rebate_note · platform_cost
- **摄影辅助**：exposure_triple · depth_of_field · composition_rules · shot_setup · exif_read · photo_organize · shooting_checklist · camera_math
- **编程进阶**：project_scaffold · readme_generator · unit_test_template · api_route_example · code_review_checklist · complexity_stats · git_cheatsheet · dependency_check
- **办公工作流**：weekly_report · monthly_report · meeting_minutes · official_notice · email_template · work_handover · leave_note · okr_template
- **实习管理**：intern_plan · intern_log · intern_weekly · intern_unit_register · intern_certificate_template · intern_summary · intern_evaluation · intern_tasks
- **授课计划**：semester_plan · lesson_allocation · teaching_goals · exam_scheme · textbook_plan · weekly_teaching · course_syllabus
- **招生**：enrollment_plan · enrollment_faq · consult_register · consult_list · enrollment_stats · enrollment_funnel · admission_letter_template
- **销售**：sales_funnel · lead_follow_up · quote_sheet · sales_weekly_report · sales_record_add · sales_stats · sales_scripts · upsell_suggest · sales_pipeline
- **文旅文创**：travel_guide · itinerary_route · cultural_product_plan · tourism_copy · heritage_intro · museum_guide · local_characteristics
- **跨境电商运营**：product_selection_score · listing_writer · listing_keywords · category_advice · multi_platform_compare · ad_budget · launch_plan
- **国际留学**：abroad_plan · school_compare · application_checklist · ps_outline · application_timeline · cost_budget · visa_materials · scholarship_hint
- **网盘资源**：resource_index_init · resource_add · resource_list · resource_stats · resource_search · share_link_manage · resource_tidy

## 使用示例

```python
# 本地服务调用（POST 到端点）
import requests
requests.post("http://127.0.0.1:8125/translate",
              json={"text": "你好世界", "to_lang": "en"})
requests.post("http://127.0.0.1:8125/finance_monthly_report",
              json={"year": 2026, "month": 10})
requests.post("http://127.0.0.1:8125/contest_plan",
              json={"contest_name": "创新创业大赛"})
```

详细的分模块使用示例、参数说明与扩展指引见 `references/demo.md`。

## 合规提示

- 采集类仅针对白名单合规站点且低频使用，不做高频批量抓取与商用分发。
- AI 生图 / 生视频 / 高质感文案由 SeaWork 的 LLM 完成，本技能包只做自动化硬功能。
- 学历 / 职称类仅做正规渠道规划（自考/成考/考研/职称/考证），不代办。
