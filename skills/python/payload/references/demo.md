# Python 多功能工作台 - 部署与使用

## 运行方式（技能自带，不依赖外部后端）
1. 解压本包到你的电脑/服务器
2. 安装依赖：`pip install -r requirements.txt`
3. 启动服务：`python app.py`（默认 127.0.0.1:8125）
4. 把技能包上传 SeaWork，SeaWork 通过本服务调用各工具

## 模块总览
| 模块 | 文件 | 能力 |
|---|---|---|
| 数据读取 | tools/data_io.py | 统一读取 CSV/JSON/Excel/SQLite/文本、数据概览(类型/缺失/数值统计)、SQLite 表清单、行转 Markdown 表格 |
| 采集 | tools/collector.py | 网页/公众号/知乎等正文抓取、B站视频详情、B站UP主投稿列表、正文清洗 |
| 数据分析 | tools/analysis.py | 关键词、词频、统计汇总、图表(柱/折线/饼)、情感、分组聚合、相关系数、线性回归、Markdown报告 |
| 办公文档 | tools/office.py | Word / Excel / PPT / PDF、Word带表格、多Sheet Excel(公式)、Markdown转Word、大纲转PPT |
| 图像处理 | tools/image_ops.py | 缩放/裁剪/旋转/灰度/模糊/调色/水印/格式转换/拼图/批量 |
| 编程辅助 | tools/dev_tools.py | 代码行数统计、代码块提取、正则匹配/替换、常用代码片段、black 格式化 |
| 学习 | tools/study.py | 摘要、关键词、Anki 卡片 CSV、层级大纲转 Markdown |
| 短剧 | tools/drama.py | 短剧分幕大纲、情节点、人物设定、分镜表、对白格式化 |
| 存储检索 | tools/storage.py | SQLite 入库、url 去重、全文/字段检索、按来源/作者列表、统计 |
| 文本工具 | tools/texttools.py | 清洗套件、编码转换、繁简转换(opencc)、实体提取、句子/段落切分、去重、字数统计 |
| 文件工具 | tools/filetools.py | 文件信息、目录树、批量重命名、zip打包/解压、大文件切分/合并 |
| 网络工具 | tools/webtools.py | HTTP 请求、URL 可达性检查、批量检查、文件下载 |
| 教育 | tools/edu.py | 教案、教学PPT大纲、题库(SQLite)、组卷、试卷导出(Markdown/Word) |
| 知识库 | tools/kb.py | 知识条目管理：分类/标签/检索/统计 |
| 内容创作 | tools/content.py | 多平台文案模板、行业模板、标题生成、SEO关键词、LLM提示词 |
| 图片卡片 | tools/cards.py | 竖版文字卡片、横版封面、金句卡（Pillow 绘制，需中文字体） |
| 职业发展 | tools/career.py | 找工作(简历/求职信/面试/求职计划)、兼职接单(报价单/接单清单/副业规划)、学历提升(学习计划/考证/升学路径) |

## 找工作使用示例
- 简历：make_resume(name="张三", title="前端开发", phone="138...", email="a@b.com", skills=["Vue","Python"], experience=[{"company":"某公司","position":"开发","years":"2020-2023","desc":"负责..."}], out_path="resume.docx")
- 简历模板：resume_for(job_type="技术岗")
- 面试题：interview_questions(job_type="技术")
- 求职计划：job_search_plan(target_job="前端开发", weeks=4)
- 求职信：make_cover_letter(company="某公司", position="前端开发", name="张三")
- 复盘：interview_review

## 兼职接单使用示例
- 副业方向：side_income_plan(skills=["写作","设计"], hours_per_week=10)
- 报价单：make_quote_sheet(client="客户A", service="海报设计", price=200, items=[{"name":"主视觉","qty":1,"unit_price":200}], out_path="quote.docx")
- 交付清单：gig_checklist(service="公众号代写")

## 学历提升使用示例（正规渠道）
- 备考计划：study_plan(target="考研", weeks=12, daily_hours=3, subjects=["英语","数学","专业课"])
- 考证路径：certificate_plan(goal="职业资格")
- 升学路线：exam_roadmap(current_degree="大专", target="本科")

## 教育使用示例
- 教案：make_lesson_plan(subject="数学", topic="一元二次方程", grade="初二", objectives="掌握求根公式")
- 教学PPT大纲：make_ppt_outline(course="初中数学", chapters=[{"title":"概念","points":["定义","例子"]}]) → 接 pptx_from_outline
- 建题库：quiz_init(path="quiz.db")
- 入库题目：quiz_add(path="quiz.db", subject="数学", topic="方程", qtype="choice", question="...", options=["A","B"], answer="A")
- 组卷导出：generate_paper(path="quiz.db", title="期中测验", counts={"choice":5,"fill":3,"judge":3}, out_path="paper.docx")

## 知识库使用示例
- 建库：kb_init(path="kb.db")
- 存入：kb_add(path="kb.db", title="文案技巧", category="写作", tags=["文案","技巧"], content="...")
- 检索：kb_search(path="kb.db", keyword="文案")
- 按分类：kb_by_category(path="kb.db", category="写作")

## 内容创作使用示例
- 取模板：copywriting_template(platform="小红书")
- 填模板：make_copywriting(platform="公众号", topic="职场效率", context={"story":"..."})
- 行业场景：industry_template(industry="教育")
- 标题：title_generator(topic="时间管理", style="howto")
- LLM提示词：llm_prompt(platform="短视频", topic="减脂", goal="涨粉")

## 图片卡片合成示例
- 竖版卡片：make_card(title="一周复盘", subtitle="从迷茫到清晰", out_path="card.png")
- 横版封面：make_cover(title="Python入门", author="AI助手", ratio="16:9", out_path="cover.png")
- 金句卡：make_quote_card(quote="种一棵树最好的时间是十年前，其次是现在", author="佚名", out_path="quote.png")

## 亦涛教育站点对接使用示例（v2.10 新增，aiersheng.cc 公开接口）
- 站点概览：aier_overview() → 连通性 + 最新文章/课程/商品数
- 拉文章：aier_articles(page=1, per_page=10)；关键词检索：aier_articles(keyword="数据")
- 拉课程：aier_courses(page=1, per_page=10)（讲师/课时/价格/难度）；详情：aier_course_detail(course_id=19369)
- 拉商品：aier_products(page=1, per_page=10)（价格/销量/库存）
- 同步入库：aier_sync_articles(db_path="workbench.db", max_pages=3) → 按 url 去重 → 配合 db_search / db_stats 本地检索
- 注意：站点有 WAF 限流（偶发 503），模块内置间隔 1.2s + 自动重试；保持低频合规使用

## 数据读取使用示例（v2.8 新增）
- 自动读取（按扩展名分发）：read_data_file(path="data.csv", profile=true) → 返回 headers/rows/total_rows/profile
- 指定 Excel 工作表：read_data_file(path="报表.xlsx", sheet="10月")
- SQLite：sqlite_tables(path="workbench.db") → read_data_file(path="workbench.db", table="articles")
- 只做概览：data_profile(rows=[...], headers=[...])
- 行转 Markdown 表：rows_to_markdown(rows=[...], max_rows=20)

## 典型闭环示例：采集 → 入库 → 检索 → 报告
1. 抓文章：fetch_web_article(url="")
2. 入库：db_add_article(path="workbench.db", url="...", title="标题", source="weixin")
3. 检索：db_search(path="workbench.db", keyword="AI")
4. 统计词频 → 生成报告：word_frequency + make_analysis_report

## 采集新增数据源怎么扩展？
在 `tools/collector.py` 里加一个解析函数，然后在 `app.py` 注册一个端点，
最后在 `SKILL.md` 的 tools 列表里声明即可。全部包内完成，不用重新依赖外部服务。

## 依赖
见 requirements.txt。可选增强：`pip install black`（代码格式化）、
`pip install pandas`（更重度的数据分析，当前模块已用纯 Python 实现基础统计）。

## 合规提醒
- 采集仅限个人学习、低频合规，请勿高频批量抓取、商用分发
- B站/公众号有反爬与时效签名，接口可能需登录或被限流
- 短剧内容仅做结构化创作辅助，剧情与台词质量由 SeaWork 的 LLM 填充
