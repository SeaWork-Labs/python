"""
Python 多功能工作台 - 本地服务入口（技能自带运行，不依赖外部后端）
运行：python app.py   （默认 127.0.0.1:8125）
WorkBuddy 通过本服务调用各能力工具。
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from tools import (accounting, aier, analysis, cards, career, coding, collector,
                   content, cross_border, cultural, data_io, dev_tools, drama,
                   edu, ecommerce, enrollment, finance, filetools, fintools,
                   growth, image_ops, intern, kb, netdisk, office, officeflow,
                   pdf_ops, persona, photography, plan, report, sales, speech,
                   startup, storage, study, studyabroad, teaching,
                   teaching_plan, texttools, translate, video, webtools)

VERSION = "2.10.0"

app = FastAPI(title="python_workbench", version=VERSION)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    """统一兜底：任何工具异常都返回结构化 JSON，避免 500 裸错误。"""
    return JSONResponse(
        status_code=500,
        content={"ok": False, "error": f"{type(exc).__name__}: {exc}",
                 "endpoint": request.url.path},
    )


@app.get("/health")
def health():
    """健康检查：版本 + 端点数。"""
    return {"ok": True, "service": "python_workbench", "version": VERSION,
            "endpoints": len(app.routes)}


@app.get("/tools")
def tools_list():
    """端点自省：列出全部可用工具（供调用方自动发现）。"""
    posts = sorted({r.path for r in app.routes
                    if "POST" in getattr(r, "methods", set())})
    gets = sorted({r.path for r in app.routes
                   if "GET" in getattr(r, "methods", set())})
    return {"version": VERSION, "post_endpoints": posts,
            "get_endpoints": gets, "total": len(posts)}


@app.get("/")
def index():
    return {"service": "python_workbench", "version": VERSION,
            "docs": "/docs", "health": "/health", "tools": "/tools"}


# ---------- 采集 ----------
class FetchReq(BaseModel):
    url: str
    output_format: str = "markdown"


class BiliVideoReq(BaseModel):
    bvid: str


class BiliUpReq(BaseModel):
    uid: str
    page: int = 1
    page_size: int = 30


@app.post("/fetch_web_article")
def api_fetch_article(req: FetchReq):
    return collector.fetch_web_article(req.url, req.output_format)


@app.post("/fetch_bilibili_video")
def api_bili_video(req: BiliVideoReq):
    return collector.fetch_bilibili_video(req.bvid)


@app.post("/fetch_bilibili_up")
def api_bili_up(req: BiliUpReq):
    return collector.fetch_bilibili_up(req.uid, req.page, req.page_size)


# ---------- 分析 ----------
class KeywordsReq(BaseModel):
    text: str
    top_k: int = 8


class FreqReq(BaseModel):
    texts: List[str]
    top_k: int = 20


class StatsReq(BaseModel):
    rows: List[Dict]
    numeric_fields: List[str]


class ChartReq(BaseModel):
    values: List[float]
    labels: List[str]
    chart_type: str = "bar"
    out_path: str = "chart.png"
    title: str = ""


class SentimentReq(BaseModel):
    text: str


@app.post("/extract_keywords")
def api_keywords(req: KeywordsReq):
    return {"keywords": analysis.extract_keywords(req.text, req.top_k)}


@app.post("/word_frequency")
def api_freq(req: FreqReq):
    return {"frequency": analysis.word_frequency(req.texts, req.top_k)}


@app.post("/summarize_stats")
def api_stats(req: StatsReq):
    return {"stats": analysis.summarize_stats(req.rows, req.numeric_fields)}


@app.post("/make_chart")
def api_chart(req: ChartReq):
    return {"chart_path": analysis.make_chart(req.values, req.labels,
                                              req.chart_type, req.out_path, req.title)}


@app.post("/sentiment")
def api_sentiment(req: SentimentReq):
    return analysis.sentiment(req.text)


# ---------- 办公 ----------
class DocxReq(BaseModel):
    title: str
    paragraphs: List[str]
    out_path: str = "output.docx"


class XlsxReq(BaseModel):
    headers: List[str]
    rows: List[List[Any]]
    out_path: str = "output.xlsx"


class PptxReq(BaseModel):
    slides: List[Dict[str, Any]]
    out_path: str = "output.pptx"
    title: str = ""            # 封面主标题（缺省用第一页 title）
    subtitle: str = ""         # 封面副标题
    theme: str = "blue"        # blue/red/green/dark/gold
    notes: bool = False        # 是否启用演讲备注渲染


class PdfReq(BaseModel):
    title: str
    paragraphs: List[str]
    out_path: str = "output.pdf"


@app.post("/write_docx")
def api_docx(req: DocxReq):
    return {"path": office.write_docx(req.title, req.paragraphs, req.out_path)}


@app.post("/write_xlsx")
def api_xlsx(req: XlsxReq):
    return {"path": office.write_xlsx(req.headers, req.rows, req.out_path)}


@app.post("/write_pptx")
def api_pptx(req: PptxReq):
    return {"path": office.write_pptx(req.slides, req.out_path, req.title,
                                      req.subtitle, req.theme, req.notes)}


@app.post("/to_pdf")
def api_pdf(req: PdfReq):
    return {"path": office.to_pdf(req.title, req.paragraphs, req.out_path)}


# ---------- 图像 ----------
class FilterReq(BaseModel):
    path: str
    out_path: Optional[str] = None


class ResizeReq(BaseModel):
    path: str
    width: int = 0
    height: int = 0
    out_path: Optional[str] = None


class CropReq(BaseModel):
    path: str
    box: List[int]
    out_path: Optional[str] = None


class RotateReq(BaseModel):
    path: str
    degrees: float = 90
    out_path: Optional[str] = None


class AdjustReq(BaseModel):
    path: str
    brightness: float = 1.0
    contrast: float = 1.0
    saturation: float = 1.0
    out_path: Optional[str] = None


class WatermarkReq(BaseModel):
    path: str
    text: str
    out_path: Optional[str] = None


class ConvertReq(BaseModel):
    path: str
    fmt: str = "PNG"
    out_path: Optional[str] = None


class ConcatReq(BaseModel):
    paths: List[str]
    direction: str = "h"
    out_path: str = "concat.png"


class BatchReq(BaseModel):
    paths: List[str]
    action: str
    out_dir: str = "processed"


@app.post("/image_resize")
def api_resize(req: ResizeReq):
    return {"path": image_ops.resize(req.path, req.width, req.height, req.out_path)}


@app.post("/image_crop")
def api_crop(req: CropReq):
    return {"path": image_ops.crop(req.path, req.box, req.out_path)}


@app.post("/image_rotate")
def api_rotate(req: RotateReq):
    return {"path": image_ops.rotate(req.path, req.degrees, out_path=req.out_path)}


@app.post("/image_gray")
def api_gray(req: FilterReq):
    return {"path": image_ops.to_grayscale(req.path, req.out_path)}


@app.post("/image_blur")
def api_blur(req: FilterReq):
    return {"path": image_ops.blur(req.path, out_path=req.out_path)}


@app.post("/image_adjust")
def api_adjust(req: AdjustReq):
    return {"path": image_ops.adjust(req.path, req.brightness, req.contrast,
                                     req.saturation, req.out_path)}


@app.post("/image_watermark")
def api_wm(req: WatermarkReq):
    return {"path": image_ops.add_watermark(req.path, req.text, out_path=req.out_path)}


@app.post("/image_convert")
def api_convert(req: ConvertReq):
    return {"path": image_ops.convert_format(req.path, req.fmt, req.out_path)}


@app.post("/image_concat")
def api_concat(req: ConcatReq):
    return {"path": image_ops.concat(req.paths, req.direction, req.out_path)}


@app.post("/image_batch")
def api_batch(req: BatchReq):
    return {"paths": image_ops.batch_process(req.paths, req.action, req.out_dir)}


# ---------- 编程辅助 ----------
class CountReq(BaseModel):
    path: str
    extensions: Optional[List[str]] = None


class CodeBlockReq(BaseModel):
    markdown: str


class RegexReq(BaseModel):
    pattern: str
    text: str


class RegexReplaceReq(BaseModel):
    pattern: str
    repl: str
    text: str


class SnippetReq(BaseModel):
    keyword: str


class FormatReq(BaseModel):
    source: str


@app.post("/count_lines")
def api_count(req: CountReq):
    return dev_tools.count_lines(req.path, req.extensions)


@app.post("/extract_code_blocks")
def api_codeblocks(req: CodeBlockReq):
    return {"blocks": dev_tools.extract_code_blocks(req.markdown)}


@app.post("/regex_match")
def api_regex(req: RegexReq):
    return {"matches": dev_tools.regex_match(req.pattern, req.text)}


@app.post("/regex_replace")
def api_regex_replace(req: RegexReplaceReq):
    return {"result": dev_tools.regex_replace(req.pattern, req.repl, req.text)}


@app.post("/code_snippet")
def api_snippet(req: SnippetReq):
    return dev_tools.code_snippet(req.keyword)


@app.post("/format_python")
def api_format(req: FormatReq):
    return dev_tools.format_python(req.source)


# ---------- 学习 ----------
class SummaryReq(BaseModel):
    text: str
    max_len: int = 200


class AnkiReq(BaseModel):
    qa_list: List[Dict[str, str]]
    out_path: str = "anki_cards.csv"


class OutlineReq(BaseModel):
    points: List[Dict[str, Any]]


@app.post("/summarize")
def api_summary(req: SummaryReq):
    return {"summary": study.summarize(req.text, req.max_len)}


@app.post("/anki_cards")
def api_anki(req: AnkiReq):
    return {"path": study.make_anki_cards(req.qa_list, req.out_path)}


@app.post("/outline_markdown")
def api_outline(req: OutlineReq):
    return {"markdown": study.outline_to_markdown(req.points)}


class KnowledgeCardReq(BaseModel):
    topic: str
    summary: str
    keywords: List[str]


@app.post("/knowledge_card")
def api_knowledge_card(req: KnowledgeCardReq):
    return study.knowledge_card(req.topic, req.summary, req.keywords)


# ---------- 短剧 ----------
class DramaOutlineReq(BaseModel):
    title: str
    logline: str
    acts: int = 3
    genre: str = "都市"
    episodes: int = 0           # 总集数（可选）
    protagonist: str = ""
    antagonist: str = ""


@app.post("/drama_outline")
def api_drama_outline(req: DramaOutlineReq):
    return drama.drama_outline(req.title, req.logline, req.acts, req.genre,
                               req.episodes, req.protagonist, req.antagonist)


class EpisodeBeatReq(BaseModel):
    episode_no: int
    main_event: str
    duration_s: int = 90
    reversal: str = ""          # 本集爽点/反转
    cliffhanger: str = ""       # 结尾钩子


@app.post("/drama_episode_beats")
def api_drama_episode_beats(req: EpisodeBeatReq):
    """单集拍点表：竖屏短剧 60-120 秒节奏模板 + 本集事件填充。"""
    return drama.episode_beats(req.episode_no, req.main_event,
                               req.duration_s, req.reversal, req.cliffhanger)


class DramaBeatReq(BaseModel):
    act: Dict[str, Any]        # 来自 drama_outline 的某一幕
    beat: str
    hook: str = ""


class DramaProfileReq(BaseModel):
    name: str
    role: str
    arc: str
    traits: List[str]
    goal: str
    speech_style: str = ""
    contradiction: str = ""
    secret: str = ""


class StoryboardReq(BaseModel):
    sequence: List[Dict[str, Any]]   # [{scene, shot, action, dialog, duration, note}]


class SceneDialogueReq(BaseModel):
    lines: List[Dict[str, str]]      # [{character, text, note}]


@app.post("/drama_add_beat")
def api_drama_beat(req: DramaBeatReq):
    return drama.add_beat(req.act, req.beat, req.hook)


@app.post("/drama_character_profile")
def api_drama_profile(req: DramaProfileReq):
    return drama.character_profile(req.name, req.role, req.arc,
                                   req.traits, req.goal, req.speech_style,
                                   req.contradiction, req.secret)


@app.post("/drama_storyboard")
def api_drama_storyboard(req: StoryboardReq):
    return {"storyboard": drama.storyboard(req.sequence)}


@app.post("/drama_scene_dialogue")
def api_drama_dialogue(req: SceneDialogueReq):
    return {"dialogue": drama.scene_dialogue(req.lines)}


# ---------- 存储与检索 ----------
class DbPathReq(BaseModel):
    path: str = "workbench.db"


class AddArticleReq(BaseModel):
    path: str = "workbench.db"
    url: str
    title: str = ""
    author: str = ""
    source: str = ""
    pub_time: str = ""
    content: str = ""


class AddArticlesReq(BaseModel):
    path: str = "workbench.db"
    articles: List[Dict[str, Any]]


class SearchReq(BaseModel):
    path: str = "workbench.db"
    keyword: str
    field: str = "all"
    limit: int = 50


class ListReq(BaseModel):
    path: str = "workbench.db"
    source: Optional[str] = None
    author: Optional[str] = None
    limit: int = 100


class DupReq(BaseModel):
    path: str = "workbench.db"
    url: str


class IdReq(BaseModel):
    path: str = "workbench.db"
    row_id: int


@app.post("/db_init")
def api_db_init(req: DbPathReq):
    return {"path": storage.db_init(req.path)}


@app.post("/db_add_article")
def api_db_add_article(req: AddArticleReq):
    return storage.db_add_article(req.path, req.url, req.title, req.author,
                                  req.source, req.pub_time, req.content)


@app.post("/db_add_articles")
def api_db_add_articles(req: AddArticlesReq):
    return storage.db_add_articles(req.path, req.articles)


@app.post("/db_search")
def api_db_search(req: SearchReq):
    return {"results": storage.db_search(req.path, req.keyword, req.field, req.limit)}


@app.post("/db_list")
def api_db_list(req: ListReq):
    return {"results": storage.db_list(req.path, req.source, req.author, req.limit)}


@app.post("/db_stats")
def api_db_stats(req: DbPathReq):
    return storage.db_stats(req.path)


@app.post("/db_dedupe")
def api_db_dedupe(req: DupReq):
    return storage.db_dedupe_check(req.path, req.url)


@app.post("/db_get_content")
def api_db_get_content(req: IdReq):
    return storage.db_get_content(req.path, req.row_id)


# ---------- 数据分析（深度） ----------
class GroupByReq(BaseModel):
    rows: List[Dict[str, Any]]
    key_field: str
    agg_fields: Optional[List[str]] = None
    agg: str = "sum"


class XYReq(BaseModel):
    x: List[float]
    y: List[float]


class ReportReq(BaseModel):
    title: str
    stats: Optional[Dict[str, Any]] = None
    frequency: Optional[Dict[str, int]] = None
    chart_path: Optional[str] = None
    notes: Optional[str] = None
    out_path: str = "report.md"


@app.post("/group_by")
def api_group(req: GroupByReq):
    return {"groups": analysis.group_by(req.rows, req.key_field, req.agg_fields, req.agg)}


@app.post("/correlation")
def api_corr(req: XYReq):
    return analysis.correlation(req.x, req.y)


@app.post("/linear_regression")
def api_reg(req: XYReq):
    return analysis.linear_regression(req.x, req.y)


@app.post("/make_analysis_report")
def api_report(req: ReportReq):
    return {"path": analysis.make_analysis_report(
        req.title, req.stats, req.frequency, req.chart_path, req.notes, req.out_path)}


# ---------- 数据读取（v2.8 新增） ----------
class ReadDataReq(BaseModel):
    path: str
    sheet: Optional[str] = None        # xlsx 工作表名
    table: Optional[str] = None        # sqlite 表名
    encoding: str = "auto"
    max_rows: int = 50
    profile: bool = True               # 是否同时返回数据概览


class SqliteTablesReq(BaseModel):
    path: str


class MdPreviewReq(BaseModel):
    rows: List[Dict[str, Any]]
    headers: Optional[List[str]] = None
    max_rows: int = 20


@app.post("/read_data_file")
def api_read_data(req: ReadDataReq):
    """统一读取 csv / json / xlsx / sqlite / txt 数据文件。"""
    data = data_io.read_data_file(req.path, req.sheet, req.table or "",
                                  req.encoding, req.max_rows)
    result: Dict[str, Any] = dict(data)
    if req.profile and data.get("rows"):
        result["profile"] = data_io.data_profile(
            data["rows"], data.get("headers"))
    return result


@app.post("/data_profile")
def api_data_profile(req: MdPreviewReq):
    return data_io.data_profile(req.rows, req.headers)


@app.post("/sqlite_tables")
def api_sqlite_tables(req: SqliteTablesReq):
    return {"tables": data_io.sqlite_tables(req.path)}


@app.post("/rows_to_markdown")
def api_rows_md(req: MdPreviewReq):
    return {"markdown": data_io.rows_to_markdown(req.rows, req.headers, req.max_rows)}


# ---------- 办公增强 ----------
class DocxTableReq(BaseModel):
    title: str
    headers: List[str]
    rows: List[List[Any]]
    out_path: str = "table.docx"


class XlsxMultiReq(BaseModel):
    sheets: List[Dict[str, Any]]
    out_path: str = "multi.xlsx"


class MdDocxReq(BaseModel):
    markdown: str
    out_path: str = "from_md.docx"


class OutlinePptxReq(BaseModel):
    points: List[Dict[str, Any]]
    out_path: str = "outline.pptx"
    theme: str = "blue"        # blue/red/green/dark/gold
    subtitle: str = ""         # 封面副标题
    agenda: bool = True        # 是否生成目录页


@app.post("/write_docx_table")
def api_docx_table(req: DocxTableReq):
    return {"path": office.write_docx_table(req.title, req.headers, req.rows, req.out_path)}


@app.post("/write_xlsx_multi")
def api_xlsx_multi(req: XlsxMultiReq):
    return {"path": office.write_xlsx_multi(req.sheets, req.out_path)}


@app.post("/docx_from_markdown")
def api_md_docx(req: MdDocxReq):
    return {"path": office.docx_from_markdown(req.markdown, req.out_path)}


@app.post("/pptx_from_outline")
def api_outline_pptx(req: OutlinePptxReq):
    return {"path": office.pptx_from_outline(req.points, req.out_path,
                                             req.theme, req.subtitle, req.agenda)}


# ---------- 文本工具 ----------
class CleanReq(BaseModel):
    text: str
    remove_html: bool = True
    remove_urls: bool = False
    remove_emojis: bool = True
    collapse: bool = True


class TextReq(BaseModel):
    text: str


class EncConvertReq(BaseModel):
    path: str
    from_enc: str
    to_enc: str = "utf-8"
    out_path: Optional[str] = None


class SplitReq(BaseModel):
    text: str
    mode: str = "sentences"  # sentences / paragraphs


class DedupReq(BaseModel):
    lines: List[str]


@app.post("/clean_text")
def api_clean(req: CleanReq):
    return {"text": texttools.clean_text(req.text, req.remove_html,
                                         req.remove_urls, req.remove_emojis, req.collapse)}


@app.post("/to_simplified")
def api_simplify(req: TextReq):
    return {"text": texttools.to_simplified(req.text)}


@app.post("/to_traditional")
def api_traditional(req: TextReq):
    return {"text": texttools.to_traditional(req.text)}


@app.post("/encoding_convert")
def api_enc(req: EncConvertReq):
    return {"path": texttools.encoding_convert(req.path, req.from_enc, req.to_enc, req.out_path)}


@app.post("/extract_entities")
def api_entities(req: TextReq):
    return texttools.extract_entities(req.text)


@app.post("/split_text")
def api_split(req: SplitReq):
    if req.mode == "paragraphs":
        return {"parts": texttools.split_paragraphs(req.text)}
    return {"parts": texttools.split_sentences(req.text)}


@app.post("/dedup_lines")
def api_dedup(req: DedupReq):
    return {"lines": texttools.dedup_lines(req.lines)}


@app.post("/count_stats")
def api_textstats(req: TextReq):
    return texttools.count_stats(req.text)


# ---------- 文件工具 ----------
class FileInfoReq(BaseModel):
    path: str


class TreeReq(BaseModel):
    path: str
    max_depth: int = 3
    exts: Optional[List[str]] = None


class RenameReq(BaseModel):
    path: str
    pattern: str
    repl: str
    recursive: bool = False


class ArchiveReq(BaseModel):
    paths: List[str]
    out_path: str


class ExtractReq(BaseModel):
    path: str
    out_dir: str


class SplitFileReq(BaseModel):
    path: str
    lines_per: int = 10000
    out_dir: str = "split"


class MergeReq(BaseModel):
    paths: List[str]
    out_path: str


@app.post("/file_info")
def api_file_info(req: FileInfoReq):
    return filetools.file_info(req.path)


@app.post("/list_tree")
def api_tree(req: TreeReq):
    return {"items": filetools.list_tree(req.path, req.max_depth, req.exts)}


@app.post("/batch_rename")
def api_rename(req: RenameReq):
    return filetools.batch_rename(req.path, req.pattern, req.repl, req.recursive)


@app.post("/archive_create")
def api_archive_create(req: ArchiveReq):
    return {"path": filetools.archive_create(req.paths, req.out_path)}


@app.post("/archive_extract")
def api_archive_extract(req: ExtractReq):
    return {"path": filetools.archive_extract(req.path, req.out_dir)}


@app.post("/split_file")
def api_split_file(req: SplitFileReq):
    return filetools.split_file(req.path, req.lines_per, req.out_dir)


@app.post("/merge_files")
def api_merge(req: MergeReq):
    return {"path": filetools.merge_files(req.paths, req.out_path)}


# ---------- 网络工具 ----------
class HttpReq(BaseModel):
    url: str
    timeout: int = 15


class JsonHttpReq(BaseModel):
    url: str
    timeout: int = 15
    params: Optional[Dict[str, Any]] = None


class UrlCheckReq(BaseModel):
    url: str
    timeout: int = 10


class BatchUrlReq(BaseModel):
    urls: List[str]
    timeout: int = 10


class DownloadReq(BaseModel):
    url: str
    out_path: str
    timeout: int = 60


@app.post("/http_get_text")
def api_http_text(req: HttpReq):
    return webtools.http_get_text(req.url, req.timeout)


@app.post("/http_get_json")
def api_http_json(req: JsonHttpReq):
    return webtools.http_get_json(req.url, req.timeout, req.params)


@app.post("/url_check")
def api_url_check(req: UrlCheckReq):
    return webtools.url_check(req.url, req.timeout)


@app.post("/batch_url_check")
def api_batch_url(req: BatchUrlReq):
    return {"results": webtools.batch_url_check(req.urls, req.timeout)}


@app.post("/download_file")
def api_download(req: DownloadReq):
    return webtools.download_file(req.url, req.out_path, req.timeout)


# ---------- 教育 ----------
class LessonPlanReq(BaseModel):
    subject: str
    topic: str
    grade: str = ""
    duration: int = 45
    objectives: str = ""
    key_points: str = ""
    activities: str = ""
    difficult_points: str = ""
    methods: str = ""


class PptOutlineReq(BaseModel):
    course: str
    chapters: List[Dict[str, Any]]


class QuizAddReq(BaseModel):
    path: str = "quiz.db"
    subject: str
    topic: str
    qtype: str
    question: str
    options: Optional[List[str]] = None
    answer: str = ""
    explain: str = ""
    difficulty: str = "中"
    score: float = 0


class QuizAddManyReq(BaseModel):
    path: str = "quiz.db"
    questions: List[Dict[str, Any]]


class QuizListReq(BaseModel):
    path: str = "quiz.db"
    subject: Optional[str] = None
    topic: Optional[str] = None
    qtype: Optional[str] = None
    difficulty: Optional[str] = None   # 易 / 中 / 难
    limit: int = 200


class QuizSearchReq(BaseModel):
    path: str = "quiz.db"
    keyword: str
    limit: int = 100


class PaperReq(BaseModel):
    path: str = "quiz.db"
    title: str = "随堂测验"
    subject: Optional[str] = None
    counts: Optional[Dict[str, int]] = None
    out_path: str = "paper.md"
    duration_minutes: int = 0          # 试卷头显示考试时长
    default_scores: Optional[Dict[str, float]] = None   # 各题型每题分值
    separate_answers: bool = True      # 答案页与试题分离


@app.post("/make_lesson_plan")
def api_lesson_plan(req: LessonPlanReq):
    return edu.make_lesson_plan(req.subject, req.topic, req.grade, req.duration,
                                req.objectives, req.key_points, req.activities,
                                req.difficult_points, req.methods)


@app.post("/make_ppt_outline")
def api_ppt_outline(req: PptOutlineReq):
    return {"outline": edu.make_ppt_outline(req.course, req.chapters)}


@app.post("/quiz_init")
def api_quiz_init(req: DbPathReq):
    return {"path": edu.quiz_init(req.path)}


@app.post("/quiz_add")
def api_quiz_add(req: QuizAddReq):
    return edu.quiz_add(req.path, req.subject, req.topic, req.qtype,
                        req.question, req.options, req.answer, req.explain,
                        req.difficulty, req.score)


@app.post("/quiz_add_many")
def api_quiz_add_many(req: QuizAddManyReq):
    return edu.quiz_add_many(req.path, req.questions)


@app.post("/quiz_list")
def api_quiz_list(req: QuizListReq):
    return {"questions": edu.quiz_list(req.path, req.subject, req.topic,
                                       req.qtype, req.difficulty, req.limit)}


@app.post("/quiz_search")
def api_quiz_search(req: QuizSearchReq):
    return {"questions": edu.quiz_search(req.path, req.keyword, req.limit)}


@app.post("/quiz_stats")
def api_quiz_stats(req: DbPathReq):
    return edu.quiz_stats(req.path)


@app.post("/generate_paper")
def api_paper(req: PaperReq):
    return edu.generate_paper(req.path, req.title, req.subject,
                              req.counts, req.out_path, req.duration_minutes,
                              req.default_scores, req.separate_answers)


# ---------- 知识库 ----------
class KbAddReq(BaseModel):
    path: str = "knowledge.db"
    title: str
    category: str = ""
    tags: Optional[List[str]] = None
    content: str = ""
    source: str = ""


class KbAddManyReq(BaseModel):
    path: str = "knowledge.db"
    items: List[Dict[str, Any]]


class KbSearchReq(BaseModel):
    path: str = "knowledge.db"
    keyword: str
    field: str = "all"
    limit: int = 100


class KbCategoryReq(BaseModel):
    path: str = "knowledge.db"
    category: str
    limit: int = 200


class KbTagReq(BaseModel):
    path: str = "knowledge.db"
    tag: str
    limit: int = 200


@app.post("/kb_init")
def api_kb_init(req: DbPathReq):
    return {"path": kb.kb_init(req.path)}


@app.post("/kb_add")
def api_kb_add(req: KbAddReq):
    return kb.kb_add(req.path, req.title, req.category, req.tags,
                     req.content, req.source)


@app.post("/kb_add_many")
def api_kb_add_many(req: KbAddManyReq):
    return kb.kb_add_many(req.path, req.items)


@app.post("/kb_search")
def api_kb_search(req: KbSearchReq):
    return {"results": kb.kb_search(req.path, req.keyword, req.field, req.limit)}


@app.post("/kb_by_category")
def api_kb_category(req: KbCategoryReq):
    return {"results": kb.kb_by_category(req.path, req.category, req.limit)}


@app.post("/kb_by_tag")
def api_kb_tag(req: KbTagReq):
    return {"results": kb.kb_by_tag(req.path, req.tag, req.limit)}


@app.post("/kb_get")
def api_kb_get(req: IdReq):
    return kb.kb_get(req.path, req.row_id)


@app.post("/kb_stats")
def api_kb_stats(req: DbPathReq):
    return kb.kb_stats(req.path)


# ---------- 内容创作 ----------
class PlatformReq(BaseModel):
    platform: str


class CopywritingReq(BaseModel):
    platform: str
    topic: str
    context: Optional[Dict[str, str]] = None


class IndustryReq(BaseModel):
    industry: str


class TitleReq(BaseModel):
    topic: str
    style: str = "attract"


class LlmPromptReq(BaseModel):
    platform: str
    topic: str
    goal: str = ""
    audience: str = ""
    tone: str = "通俗易懂"
    extra: str = ""


@app.post("/copywriting_template")
def api_copywriting_template(req: PlatformReq):
    return content.copywriting_template(req.platform)


@app.post("/make_copywriting")
def api_make_copywriting(req: CopywritingReq):
    return content.make_copywriting(req.platform, req.topic, req.context)


@app.post("/industry_template")
def api_industry_template(req: IndustryReq):
    return content.industry_template(req.industry)


@app.post("/title_generator")
def api_title_generator(req: TitleReq):
    return {"titles": content.title_generator(req.topic, req.style)}


@app.post("/seo_keywords")
def api_seo_keywords(req: TextReq):
    return {"keywords": content.seo_keywords(req.text, 10)}


@app.post("/llm_prompt")
def api_llm_prompt(req: LlmPromptReq):
    return {"prompt": content.llm_prompt(req.platform, req.topic, req.goal,
                                         req.audience, req.tone, req.extra)}


# ---------- 图片卡片合成 ----------
class CardReq(BaseModel):
    title: str
    subtitle: str = ""
    out_path: str = "card.png"
    width: int = 1080
    height: int = 1920
    bg: str = "dark"
    accent: str = "#FF6B6B"


class CoverReq(BaseModel):
    title: str
    author: str = ""
    out_path: str = "cover.png"
    ratio: str = "16:9"
    accent: str = "#2B6CB0"


class QuoteCardReq(BaseModel):
    quote: str
    author: str = ""
    out_path: str = "quote.png"
    bg: str = "light"


@app.post("/make_card")
def api_make_card(req: CardReq):
    return cards.make_card(req.title, req.subtitle, req.out_path,
                           req.width, req.height, req.bg, req.accent)


@app.post("/make_cover")
def api_make_cover(req: CoverReq):
    return cards.make_cover(req.title, req.author, req.out_path,
                            req.ratio, req.accent)


@app.post("/make_quote_card")
def api_make_quote_card(req: QuoteCardReq):
    return cards.make_quote_card(req.quote, req.author, req.out_path, req.bg)


@app.post("/card_font_check")
def api_card_font_check():
    """检查中文字体是否可用（卡片/封面绘制前置自检）。"""
    font = cards.find_cn_font()
    return {"ok": font is not None, "font_path": font}


# ---------- 职业发展：找工作 ----------
class ResumeReq(BaseModel):
    name: str
    title: str = ""
    phone: str = ""
    email: str = ""
    education: Optional[List[Dict]] = None
    skills: Optional[List[str]] = None
    experience: Optional[List[Dict]] = None
    projects: Optional[List[Dict]] = None
    self_intro: str = ""
    out_path: str = "resume.md"


class JobTypeReq(BaseModel):
    job_type: str


class JobSearchReq(BaseModel):
    target_job: str
    channels: Optional[List[str]] = None
    weeks: int = 4
    goal: str = ""


class CoverLetterReq(BaseModel):
    company: str
    position: str
    name: str
    highlights: Optional[List[str]] = None


@app.post("/make_resume")
def api_make_resume(req: ResumeReq):
    return career.make_resume(req.name, req.title, req.phone, req.email,
                              req.education, req.skills, req.experience,
                              req.projects, req.self_intro, req.out_path)


@app.post("/resume_for")
def api_resume_for(req: JobTypeReq):
    return career.resume_for(req.job_type)


@app.post("/interview_questions")
def api_interview_questions(req: JobTypeReq):
    return career.interview_questions(req.job_type)


@app.post("/job_search_plan")
def api_job_search_plan(req: JobSearchReq):
    return career.job_search_plan(req.target_job, req.channels, req.weeks, req.goal)


@app.post("/make_cover_letter")
def api_cover_letter(req: CoverLetterReq):
    return {"letter": career.make_cover_letter(req.company, req.position,
                                               req.name, req.highlights)}


@app.post("/interview_review")
def api_interview_review():
    return {"template": career.interview_review_template()}


# ---------- 职业发展：兼职接单 ----------
class SideIncomeReq(BaseModel):
    skills: Optional[List[str]] = None
    hours_per_week: int = 10
    goal: str = ""


class QuoteReq(BaseModel):
    client: str
    service: str
    price: float
    items: Optional[List[Dict]] = None
    out_path: str = "quote.docx"


class GigChecklistReq(BaseModel):
    service: str
    deliverables: Optional[List[str]] = None


@app.post("/side_income_plan")
def api_side_income(req: SideIncomeReq):
    return career.side_income_plan(req.skills, req.hours_per_week, req.goal)


@app.post("/make_quote_sheet")
def api_quote(req: QuoteReq):
    return career.make_quote_sheet(req.client, req.service, req.price,
                                   req.items, req.out_path)


@app.post("/gig_checklist")
def api_gig_checklist(req: GigChecklistReq):
    return {"checklist": career.gig_checklist(req.service, req.deliverables)}


# ---------- 职业发展：学历提升（正规渠道） ----------
class StudyPlanReq(BaseModel):
    target: str
    exam_date: str = ""
    weeks: int = 8
    daily_hours: int = 2
    subjects: Optional[List[str]] = None


class GoalReq(BaseModel):
    goal: str = "学历提升"


class RoadmapReq(BaseModel):
    current_degree: str
    target: str


@app.post("/study_plan")
def api_study_plan(req: StudyPlanReq):
    return career.study_plan(req.target, req.exam_date, req.weeks,
                             req.daily_hours, req.subjects)


@app.post("/certificate_plan")
def api_certificate_plan(req: GoalReq):
    return career.certificate_plan(req.goal)


@app.post("/exam_roadmap")
def api_exam_roadmap(req: RoadmapReq):
    return {"roadmap": career.exam_roadmap(req.current_degree, req.target)}


# ---------- 视频处理 ----------
class VidInfoReq(BaseModel):
    path: str


class VidTrimReq(BaseModel):
    input_path: str
    start: float
    duration: float
    out_path: str


class VidConcatReq(BaseModel):
    paths: List[str]
    out_path: str


class VidTranscodeReq(BaseModel):
    input_path: str
    out_path: str
    codec: str = "libx264"
    crf: int = 23
    preset: str = "medium"


class VidAudioReq(BaseModel):
    input_path: str
    out_path: str = "audio.mp3"


class VidFramesReq(BaseModel):
    input_path: str
    out_dir: str = "frames"
    fps: int = 1


class VidResizeReq(BaseModel):
    input_path: str
    width: int = 0
    height: int = 0
    out_path: str = "resized.mp4"


@app.post("/video_info")
def api_video_info(req: VidInfoReq):
    return video.video_info(req.path)


@app.post("/video_trim")
def api_video_trim(req: VidTrimReq):
    return {"path": video.trim_video(req.input_path, req.start, req.duration, req.out_path)}


@app.post("/video_concat")
def api_video_concat(req: VidConcatReq):
    return {"path": video.concat_videos(req.paths, req.out_path)}


@app.post("/video_transcode")
def api_video_transcode(req: VidTranscodeReq):
    return {"path": video.transcode(req.input_path, req.out_path, req.codec, req.crf, req.preset)}


@app.post("/video_extract_audio")
def api_video_audio(req: VidAudioReq):
    return {"path": video.extract_audio(req.input_path, req.out_path)}


@app.post("/video_extract_frames")
def api_video_frames(req: VidFramesReq):
    return video.extract_frames(req.input_path, req.out_dir, req.fps)


@app.post("/video_resize")
def api_video_resize(req: VidResizeReq):
    return {"path": video.resize_video(req.input_path, req.width, req.height, req.out_path)}


class VidSubsReq(BaseModel):
    input_path: str
    out_path: str = "subs.srt"


@app.post("/video_extract_subtitles")
def api_video_subs(req: VidSubsReq):
    return {"path": video.extract_subtitles(req.input_path, req.out_path)}


@app.post("/video_health")
def api_video_health():
    """检查 ffmpeg/ffprobe 是否可用（视频功能前置自检）。"""
    return {"ffmpeg_available": video.ffmpeg_available()}


# ---------- 时间与项目管理 ----------
class PomodoroReq(BaseModel):
    tasks: List[Dict[str, Any]]
    work_min: int = 25
    short_break: int = 5
    long_break: int = 15
    cycles: int = 4


class WeeklyReq(BaseModel):
    goal: str
    days: Optional[List[str]] = None
    hours_per_day: int = 2


class MonthlyReq(BaseModel):
    goal: str
    focus_areas: List[str]
    weeks: int = 4


class DailyReq(BaseModel):
    high_priority: List[str]
    normal: List[str] = []


class BoardAddReq(BaseModel):
    path: str = "plan.db"
    title: str
    status: str = "todo"
    priority: str = "中"
    due: str = ""
    note: str = ""


class BoardListReq(BaseModel):
    path: str = "plan.db"
    status: Optional[str] = None


class BoardUpdateReq(BaseModel):
    path: str = "plan.db"
    task_id: int
    status: str


class HabitAddReq(BaseModel):
    path: str = "habits.db"
    name: str
    target_days: int = 21


class HabitCheckReq(BaseModel):
    path: str = "habits.db"
    habit_id: int
    date: Optional[str] = None


class HabitStreakReq(BaseModel):
    path: str = "habits.db"
    habit_id: int


class GtdReq(BaseModel):
    items: List[str]


@app.post("/pomodoro_schedule")
def api_pomodoro(req: PomodoroReq):
    return {"schedule": plan.pomodoro_schedule(req.tasks, req.work_min,
                                               req.short_break, req.long_break, req.cycles)}


@app.post("/weekly_plan")
def api_weekly(req: WeeklyReq):
    return plan.weekly_plan(req.goal, req.days, req.hours_per_day)


@app.post("/monthly_plan")
def api_monthly(req: MonthlyReq):
    return plan.monthly_plan(req.goal, req.focus_areas, req.weeks)


@app.post("/daily_list")
def api_daily(req: DailyReq):
    return {"list": plan.daily_list(req.high_priority, req.normal)}


@app.post("/board_init")
def api_board_init(req: DbPathReq):
    return {"path": plan.board_init(req.path)}


@app.post("/board_add")
def api_board_add(req: BoardAddReq):
    return plan.board_add(req.path, req.title, req.status, req.priority, req.due, req.note)


@app.post("/board_list")
def api_board_list(req: BoardListReq):
    return {"tasks": plan.board_list(req.path, req.status)}


@app.post("/board_update")
def api_board_update(req: BoardUpdateReq):
    return plan.board_update(req.path, req.task_id, req.status)


@app.post("/board_stats")
def api_board_stats(req: DbPathReq):
    return plan.board_stats(req.path)


@app.post("/habit_init")
def api_habit_init(req: DbPathReq):
    return {"path": plan.habit_init(req.path)}


@app.post("/habit_add")
def api_habit_add(req: HabitAddReq):
    return plan.habit_add(req.path, req.name, req.target_days)


@app.post("/habit_check_in")
def api_habit_check(req: HabitCheckReq):
    return plan.habit_check_in(req.path, req.habit_id, req.date)


@app.post("/habit_streak")
def api_habit_streak(req: HabitStreakReq):
    return plan.habit_streak(req.path, req.habit_id)


@app.post("/gtd_classify")
def api_gtd(req: GtdReq):
    return plan.gtd_classify(req.items)


# ---------- 翻译 ----------
class TransReq(BaseModel):
    text: str
    to_lang: str = "en"
    from_lang: str = "auto"


class TransBatchReq(BaseModel):
    texts: List[str]
    to_lang: str = "en"
    from_lang: str = "auto"


@app.post("/translate")
def api_translate(req: TransReq):
    return translate.translate(req.text, req.to_lang, req.from_lang)


@app.post("/translate_batch")
def api_translate_batch(req: TransBatchReq):
    return {"results": translate.translate_batch(req.texts, req.to_lang, req.from_lang)}


@app.post("/translate_langs")
def api_translate_langs():
    """列出翻译支持的语种代码。"""
    return {"langs": translate.lang_supported()}


# ---------- PDF / OCR ----------
class PdfPathReq(BaseModel):
    path: str


class PdfTextReq(BaseModel):
    path: str
    out_txt: Optional[str] = None


class PdfMergeReq(BaseModel):
    paths: List[str]
    out_path: str


class PdfToImgReq(BaseModel):
    path: str
    out_dir: str = "pdf_imgs"
    dpi: int = 150


class ImgToPdfReq(BaseModel):
    image_paths: List[str]
    out_path: str


class OcrImgReq(BaseModel):
    path: str
    lang: str = "chi_sim+eng"


class OcrPdfReq(BaseModel):
    path: str
    out_dir: str = "ocr_out"
    lang: str = "chi_sim+eng"


@app.post("/pdf_extract_text")
def api_pdf_text(req: PdfTextReq):
    return pdf_ops.pdf_extract_text(req.path, req.out_txt)


@app.post("/pdf_merge")
def api_pdf_merge(req: PdfMergeReq):
    return {"path": pdf_ops.pdf_merge(req.paths, req.out_path)}


@app.post("/pdf_split")
def api_pdf_split(req: PdfPathReq):
    return pdf_ops.pdf_split(req.path)


@app.post("/pdf_to_images")
def api_pdf_to_images(req: PdfToImgReq):
    return pdf_ops.pdf_to_images(req.path, req.out_dir, req.dpi)


@app.post("/images_to_pdf")
def api_images_to_pdf(req: ImgToPdfReq):
    return {"path": pdf_ops.images_to_pdf(req.image_paths, req.out_path)}


@app.post("/ocr_image")
def api_ocr_image(req: OcrImgReq):
    return pdf_ops.ocr_image(req.path, req.lang)


@app.post("/ocr_pdf")
def api_ocr_pdf(req: OcrPdfReq):
    return pdf_ops.ocr_pdf(req.path, req.out_dir, req.lang)


# ---------- 财务记账 ----------
class FinAddReq(BaseModel):
    path: str = "finance.db"
    date: str
    category: str
    amount: float
    kind: str = "expense"
    note: str = ""


class FinMonthReq(BaseModel):
    path: str = "finance.db"
    year: int
    month: int


class BudgetReq(BaseModel):
    income: float
    expense_ratio: float = 0.7
    save_ratio: float = 0.2
    invest_ratio: float = 0.1


class CompoundReq(BaseModel):
    principal: float
    annual_rate: float
    years: int
    times_per_year: int = 12


class LoanReq(BaseModel):
    principal: float
    annual_rate: float
    years: int


class SavingsReq(BaseModel):
    target: float
    annual_rate: float
    years: int


@app.post("/finance_init")
def api_finance_init(req: DbPathReq):
    return {"path": finance.finance_init(req.path)}


@app.post("/finance_add")
def api_finance_add(req: FinAddReq):
    return finance.finance_add(req.path, req.date, req.category, req.amount, req.kind, req.note)


@app.post("/finance_monthly_report")
def api_finance_month(req: FinMonthReq):
    return finance.finance_monthly_report(req.path, req.year, req.month)


@app.post("/finance_stats")
def api_finance_stats(req: DbPathReq):
    return finance.finance_stats(req.path)


@app.post("/budget_plan")
def api_budget(req: BudgetReq):
    return finance.budget_plan(req.income, req.expense_ratio, req.save_ratio, req.invest_ratio)


@app.post("/compound_interest")
def api_compound(req: CompoundReq):
    return finance.compound_interest(req.principal, req.annual_rate, req.years, req.times_per_year)


@app.post("/loan_payment")
def api_loan(req: LoanReq):
    return finance.loan_payment(req.principal, req.annual_rate, req.years)


@app.post("/savings_goal")
def api_savings(req: SavingsReq):
    return finance.savings_goal(req.target, req.annual_rate, req.years)


# ---------- 报表与看板 ----------
class HtmlReportReq(BaseModel):
    title: str
    tables: Optional[List[Dict[str, Any]]] = None
    summary: Optional[str] = None
    out_path: str = "report.html"


class ExcelReportReq(BaseModel):
    sheets: List[Dict[str, Any]]
    out_path: str = "report.xlsx"


class DashboardReq(BaseModel):
    title: str
    metrics: Optional[Dict[str, Any]] = None
    chart_data: Optional[Dict[str, Any]] = None
    tables: Optional[List[Dict[str, Any]]] = None
    out_path: str = "dashboard.html"


@app.post("/html_report")
def api_html_report(req: HtmlReportReq):
    return {"path": report.html_report(req.title, req.tables, req.summary, req.out_path)}


@app.post("/excel_report")
def api_excel_report(req: ExcelReportReq):
    return {"path": report.excel_report(req.sheets, req.out_path)}


@app.post("/dashboard")
def api_dashboard(req: DashboardReq):
    return {"path": report.dashboard(req.title, req.metrics, req.chart_data, req.tables, req.out_path)}


# ---------- 成长与发展 ----------
class ContestPlanReq(BaseModel):
    contest_name: str
    deadline: str = ""
    team_size: int = 4
    requirements: str = ""
    weeks: int = 6             # 备赛总周数（生成周级时间线）


class SanchuangReq(BaseModel):
    project_idea: str = ""
    role: str = ""
    category: str = ""         # 赛道：乡村振兴/跨境电商/产教融合等


class ContestBriefReq(BaseModel):
    contest: str
    category: str = ""


class TitlePlanReq(BaseModel):
    profession: str
    level: str = "中级"


class SkillCertReq(BaseModel):
    skill_area: str


class ReviewTplReq(BaseModel):
    kind: str = "学生评语"


class ReviewReq(BaseModel):
    kind: str = "学生评语"
    name: str
    performance: str = ""
    traits: str = ""
    area: str = ""
    period: str = ""


@app.post("/contest_plan")
def api_contest_plan(req: ContestPlanReq):
    return growth.contest_plan(req.contest_name, req.deadline, req.team_size,
                               req.requirements, req.weeks)


@app.post("/sanchuang_plan")
def api_sanchuang(req: SanchuangReq):
    return growth.sanchuang_plan(req.project_idea, req.role, req.category)


@app.post("/contest_brief")
def api_contest_brief(req: ContestBriefReq):
    return {"brief": growth.contest_brief(req.contest, req.category)}


@app.post("/title_review_plan")
def api_title_plan(req: TitlePlanReq):
    return growth.title_review_plan(req.profession, req.level)


@app.post("/title_review_template")
def api_title_template():
    return {"template": growth.title_review_template()}


@app.post("/skill_cert_plan")
def api_skill_cert(req: SkillCertReq):
    return growth.skill_cert_plan(req.skill_area)


@app.post("/review_templates")
def api_review_templates(req: ReviewTplReq):
    return growth.review_templates(req.kind)


@app.post("/review_writer")
def api_review_writer(req: ReviewReq):
    return {"review": growth.review_writer(req.kind, req.name, req.performance,
                                           req.traits, req.area, req.period)}


# ---------- 教学增强 ----------
class ScoresReq(BaseModel):
    scores: List[float]


class ScoreChartReq(BaseModel):
    scores: List[float]
    out_path: str = "score_dist.png"


class TimetableReq(BaseModel):
    courses: List[Dict[str, Any]]
    days: int = 5
    slots: int = 8


class HomeworkReq(BaseModel):
    title: str
    items: List[str]
    requirements: str = ""
    deadline: str = ""
    subject: str = ""


class GradingReq(BaseModel):
    subject: str = "通用"


class KnowledgeReq(BaseModel):
    topic: str
    depth: int = 3


class ReflectionReq(BaseModel):
    lesson: str
    what_went_well: str = ""
    what_to_improve: str = ""


class GroupReq(BaseModel):
    students: List[str]
    subject: str
    goal: str


@app.post("/score_stats")
def api_score_stats(req: ScoresReq):
    return teaching.score_stats(req.scores)


@app.post("/score_chart")
def api_score_chart(req: ScoreChartReq):
    return {"path": teaching.score_chart(req.scores, req.out_path)}


@app.post("/timetable_maker")
def api_timetable(req: TimetableReq):
    return teaching.timetable_maker(req.courses, req.days, req.slots)


@app.post("/homework_sheet")
def api_homework(req: HomeworkReq):
    return {"sheet": teaching.homework_sheet(req.title, req.items, req.requirements,
                                             req.deadline, req.subject)}


@app.post("/grading_tips")
def api_grading(req: GradingReq):
    return teaching.grading_tips(req.subject)


@app.post("/knowledge_map")
def api_knowledge_map(req: KnowledgeReq):
    return teaching.knowledge_map(req.topic, req.depth)


@app.post("/teaching_reflection")
def api_reflection(req: ReflectionReq):
    return teaching.teaching_reflection(req.lesson, req.what_went_well, req.what_to_improve)


@app.post("/study_group_plan")
def api_group(req: GroupReq):
    return teaching.study_group_plan(req.students, req.subject, req.goal)


# ---------- 创业辅助 ----------
class BpReq(BaseModel):
    idea: str = ""
    product: str = ""
    target_market: str = ""
    revenue_model: str = ""


class SwotReq(BaseModel):
    strengths: Optional[List[str]] = None
    weaknesses: Optional[List[str]] = None
    opportunities: Optional[List[str]] = None
    threats: Optional[List[str]] = None


class MarketReq(BaseModel):
    target_population: int = 0
    penetration_rate: float = 0
    avg_price: float = 0
    purchase_freq: float = 1


class CompetitorReq(BaseModel):
    competitors: List[str]
    dimensions: Optional[List[str]] = None
    scores: Optional[Dict[str, Dict[str, int]]] = None


class FinForecastReq(BaseModel):
    startup_cost: float = 0
    monthly_fixed: float = 0
    unit_price: float = 0
    unit_cost: float = 0


class IdeaScoreReq(BaseModel):
    idea: str
    scores: Optional[Dict[str, int]] = None


class MvpReq(BaseModel):
    idea: str
    assumptions: Optional[List[str]] = None
    core_feature: str = ""


class PitchReq(BaseModel):
    company: str
    product: str = ""
    market: str = ""
    traction: str = ""


@app.post("/business_plan")
def api_business_plan(req: BpReq):
    return startup.business_plan(req.idea, req.product, req.target_market, req.revenue_model)


@app.post("/swot_analysis")
def api_swot(req: SwotReq):
    return startup.swot_analysis(req.strengths, req.weaknesses,
                                 req.opportunities, req.threats)


@app.post("/market_size_estimate")
def api_market(req: MarketReq):
    return startup.market_size_estimate(req.target_population, req.penetration_rate,
                                        req.avg_price, req.purchase_freq)


@app.post("/competitor_matrix")
def api_competitor(req: CompetitorReq):
    return startup.competitor_matrix(req.competitors, req.dimensions or ["产品", "价格", "渠道", "服务"], req.scores)


@app.post("/financial_forecast")
def api_fin_forecast(req: FinForecastReq):
    return startup.financial_forecast(req.startup_cost, req.monthly_fixed,
                                      req.unit_price, req.unit_cost)


@app.post("/startup_idea_score")
def api_idea_score(req: IdeaScoreReq):
    return startup.startup_idea_score(req.idea, req.scores)


@app.post("/mvp_plan")
def api_mvp(req: MvpReq):
    return startup.mvp_plan(req.idea, req.assumptions, req.core_feature)


@app.post("/pitch_outline")
def api_pitch(req: PitchReq):
    return {"outline": startup.pitch_outline(req.company, req.product, req.market, req.traction)}


# ---------- 一人公司 / 个人品牌 (OPC) ----------
class BrandReq(BaseModel):
    name: str = ""
    niche: str = ""
    target_audience: str = ""
    strength: str = ""


class CalendarReq(BaseModel):
    theme: str
    platforms: Optional[List[str]] = None
    weeks: int = 4
    posts_per_week: int = 3


class ClientAddReq(BaseModel):
    path: str = "clients.db"
    name: str
    company: str = ""
    contact: str = ""
    status: str = "跟进中"
    value: float = 0
    note: str = ""


class ClientListReq(BaseModel):
    path: str = "clients.db"
    status: Optional[str] = None


class ClientUpdateReq(BaseModel):
    path: str = "clients.db"
    client_id: int
    status: str
    value: Optional[float] = None


class InvoiceReq(BaseModel):
    company: str
    client: str
    items: List[Dict[str, Any]]
    tax_rate: float = 0.0
    invoice_no: str = ""


class MultiPlatReq(BaseModel):
    topic: str
    platforms: Optional[List[str]] = None


class OpsScoreReq(BaseModel):
    completed: int
    total: int


@app.post("/brand_positioning")
def api_brand(req: BrandReq):
    return persona.brand_positioning(req.name, req.niche, req.target_audience, req.strength)


@app.post("/content_calendar")
def api_calendar(req: CalendarReq):
    return persona.content_calendar(req.theme, req.platforms, req.weeks, req.posts_per_week)


@app.post("/client_crm_init")
def api_client_init(req: DbPathReq):
    return {"path": persona.client_crm_init(req.path)}


@app.post("/client_add")
def api_client_add(req: ClientAddReq):
    return persona.client_add(req.path, req.name, req.company, req.contact,
                              req.status, req.value, req.note)


@app.post("/client_list")
def api_client_list(req: ClientListReq):
    return {"clients": persona.client_list(req.path, req.status)}


@app.post("/client_update")
def api_client_update(req: ClientUpdateReq):
    return persona.client_update(req.path, req.client_id, req.status, req.value)


@app.post("/client_stats")
def api_client_stats(req: DbPathReq):
    return persona.client_stats(req.path)


@app.post("/invoice_make")
def api_invoice(req: InvoiceReq):
    return {"invoice": persona.invoice_make(req.company, req.client, req.items,
                                            req.tax_rate, req.invoice_no)}


@app.post("/daily_ops_checklist")
def api_daily_ops():
    return persona.daily_ops_checklist()


@app.post("/multi_platform_plan")
def api_multi_platform(req: MultiPlatReq):
    return persona.multi_platform_plan(req.topic, req.platforms)


@app.post("/ops_score")
def api_ops_score(req: OpsScoreReq):
    return persona.ops_score(req.completed, req.total)


# ---------- 演讲辅助 ----------
class SpeechOutlineReq(BaseModel):
    topic: str
    audience: str = ""
    purpose: str = ""
    duration: int = 10


class SpeechScriptReq(BaseModel):
    topic: str
    key_points: Optional[List[str]] = None
    audience: str = ""
    purpose: str = ""
    duration: int = 10


class SpeechTimingReq(BaseModel):
    word_count: int
    wpm: int = 240


class TplStyleReq(BaseModel):
    style: str = "故事"


class SentenceReq(BaseModel):
    theme: str = "通用"


class PolishReq(BaseModel):
    text: str


@app.post("/speech_outline")
def api_speech_outline(req: SpeechOutlineReq):
    return speech.speech_outline(req.topic, req.audience, req.purpose, req.duration)


@app.post("/speech_script")
def api_speech_script(req: SpeechScriptReq):
    return {"script": speech.speech_script(req.topic, req.key_points,
                                           req.audience, req.purpose, req.duration)}


@app.post("/speech_timing")
def api_speech_timing(req: SpeechTimingReq):
    return speech.speech_timing(req.word_count, req.wpm)


@app.post("/openings_templates")
def api_openings(req: TplStyleReq):
    return speech.openings_templates(req.style)


@app.post("/closings_templates")
def api_closings(req: TplStyleReq):
    return speech.closings_templates(req.style)


@app.post("/key_sentences")
def api_key_sentences(req: SentenceReq):
    return speech.key_sentences(req.theme)


@app.post("/speech_checklist")
def api_speech_checklist():
    return speech.speech_checklist()


@app.post("/speech_polish")
def api_speech_polish(req: PolishReq):
    return speech.speech_polish(req.text)


# ---------- 财务进阶 ----------
class CcyReq(BaseModel):
    amount: float
    from_ccy: str
    to_ccy: str


class TaxReq(BaseModel):
    monthly_income: float
    special_deduction: float = 0
    social_insurance: float = 0


class RoiReq(BaseModel):
    investment: float
    return_amount: float
    years: int


class CashFlowReq(BaseModel):
    cash_flows: List[float]
    rate: float = 10


class CogsReq(BaseModel):
    beginning_inventory: float
    purchases: float
    ending_inventory: float


class WorkingCapReq(BaseModel):
    current_assets: float
    current_liabilities: float


class RatiosReq(BaseModel):
    current_assets: float
    current_liabilities: float
    inventory: float
    total_assets: float
    total_liabilities: float
    revenue: float
    cost: float
    net_profit: float


@app.post("/currency_convert")
def api_currency(req: CcyReq):
    return fintools.currency_convert(req.amount, req.from_ccy, req.to_ccy)


@app.post("/income_tax_calc")
def api_tax(req: TaxReq):
    return fintools.income_tax_calc(req.monthly_income, req.special_deduction, req.social_insurance)


@app.post("/roi_calc")
def api_roi(req: RoiReq):
    return fintools.roi_calc(req.investment, req.return_amount, req.years)


@app.post("/npv_irr")
def api_npv_irr(req: CashFlowReq):
    return fintools.npv_irr(req.cash_flows, req.rate)


@app.post("/cogs_calc")
def api_cogs(req: CogsReq):
    return fintools.cogs_calc(req.beginning_inventory, req.purchases, req.ending_inventory)


@app.post("/working_capital")
def api_working_cap(req: WorkingCapReq):
    return fintools.working_capital(req.current_assets, req.current_liabilities)


@app.post("/financial_ratios")
def api_ratios(req: RatiosReq):
    return fintools.financial_ratios(req.current_assets, req.current_liabilities, req.inventory,
                                     req.total_assets, req.total_liabilities, req.revenue,
                                     req.cost, req.net_profit)


# ---------- 会计辅助 ----------
class JournalCheckReq(BaseModel):
    debits: Dict[str, float]
    credits: Dict[str, float]


class JournalReq(BaseModel):
    biz_type: str
    amount: float
    counterparty: str = ""


class TrialReq(BaseModel):
    accounts: List[Dict[str, Any]]


class IncomeStmtReq(BaseModel):
    revenue: float
    cogs: float
    operating_expense: float
    tax: float = 0


class BalanceSheetReq(BaseModel):
    assets: Dict[str, float]
    liabilities: Dict[str, float]
    equity: Dict[str, float]


class CashFlowStmtReq(BaseModel):
    operating: float
    investing: float
    financing: float


class DeprReq(BaseModel):
    original_cost: float
    salvage: float
    useful_years: int
    method: str = "直线法"


class VatReq(BaseModel):
    sales_excl_tax: float
    purchases_excl_tax: float
    rate: float = 13


class CostAllocReq(BaseModel):
    direct_material: float
    direct_labor: float
    manufacturing_overhead: float


@app.post("/chart_of_accounts")
def api_chart_of_accounts():
    return accounting.chart_of_accounts()


@app.post("/journal_entry_check")
def api_journal_check(req: JournalCheckReq):
    return accounting.journal_entry_check(req.debits, req.credits)


@app.post("/journal_entry")
def api_journal(req: JournalReq):
    return accounting.journal_entry(req.biz_type, req.amount, req.counterparty)


@app.post("/trial_balance")
def api_trial(req: TrialReq):
    return accounting.trial_balance(req.accounts)


@app.post("/income_statement")
def api_income_statement(req: IncomeStmtReq):
    return accounting.income_statement(req.revenue, req.cogs, req.operating_expense, req.tax)


@app.post("/balance_sheet")
def api_balance_sheet(req: BalanceSheetReq):
    return accounting.balance_sheet(req.assets, req.liabilities, req.equity)


@app.post("/cash_flow_statement")
def api_cash_flow_stmt(req: CashFlowStmtReq):
    return accounting.cash_flow_statement(req.operating, req.investing, req.financing)


@app.post("/depreciation_calc")
def api_depreciation(req: DeprReq):
    return accounting.depreciation_calc(req.original_cost, req.salvage, req.useful_years, req.method)


@app.post("/vat_calc")
def api_vat(req: VatReq):
    return accounting.vat_calc(req.sales_excl_tax, req.purchases_excl_tax, req.rate)


@app.post("/cost_allocation")
def api_cost_allocation(req: CostAllocReq):
    return accounting.cost_allocation(req.direct_material, req.direct_labor, req.manufacturing_overhead)


# ---------- 跨境贸易 ----------
class XborderPricingReq(BaseModel):
    cost_price: float
    first_leg_fee: float
    platform_rate: float
    logistics_in: float
    target_profit_rate: float
    exchange_rate: float = 1


class LogisticsReq(BaseModel):
    total_weight_kg: float
    first_kg_price: float
    extra_kg_price: float
    first_kg: float = 1


class DutyReq(BaseModel):
    declare_value: float
    duty_rate: float
    vat_rate: float = 13
    consumption_tax: float = 0


class IncotermsReq(BaseModel):
    term: str = ""


class FobReq(BaseModel):
    exw_price: float
    domestic_freight: float
    port_charges: float
    profit_margin: float = 10


class CifReq(BaseModel):
    fob_price: float
    ocean_freight: float
    insurance_rate: float = 1.1


class RebateReq(BaseModel):
    commodity: str
    export_value: float


class PlatformCostReq(BaseModel):
    price: float
    commission_rate: float
    referral_fee: float = 0
    ad_cost: float = 0
    fulfillment: float = 0


@app.post("/cross_border_pricing")
def api_x_pricing(req: XborderPricingReq):
    return cross_border.cross_border_pricing(req.cost_price, req.first_leg_fee,
                                             req.platform_rate, req.logistics_in,
                                             req.target_profit_rate, req.exchange_rate)


@app.post("/logistics_cost")
def api_logistics(req: LogisticsReq):
    return cross_border.logistics_cost(req.total_weight_kg, req.first_kg_price,
                                       req.extra_kg_price, req.first_kg)


@app.post("/customs_duty")
def api_duty(req: DutyReq):
    return cross_border.customs_duty(req.declare_value, req.duty_rate,
                                     req.vat_rate, req.consumption_tax)


@app.post("/incoterms_brief")
def api_incoterms(req: IncotermsReq):
    return cross_border.incoterms_brief(req.term)


@app.post("/export_quote_fob")
def api_fob(req: FobReq):
    return cross_border.export_quote_fob(req.exw_price, req.domestic_freight,
                                         req.port_charges, req.profit_margin)


@app.post("/export_quote_cif")
def api_cif(req: CifReq):
    return cross_border.export_quote_cif(req.fob_price, req.ocean_freight, req.insurance_rate)


@app.post("/tax_rebate_note")
def api_rebate(req: RebateReq):
    return cross_border.tax_rebate_note(req.commodity, req.export_value)


@app.post("/platform_cost")
def api_platform_cost(req: PlatformCostReq):
    return cross_border.platform_cost(req.price, req.commission_rate,
                                      req.referral_fee, req.ad_cost, req.fulfillment)


# ---------- 摄影辅助 ----------
class ExposureReq(BaseModel):
    aperture: float
    shutter: float
    iso: int


class DofReq(BaseModel):
    aperture: float
    focal_length: float
    distance: float
    coc: float = 0.02


class SceneReq(BaseModel):
    scene: str


class ExifReq(BaseModel):
    path: str


class OrganizeReq(BaseModel):
    file_dir: str
    event: str = ""
    out_dir: str = "organized"
    by_date: bool = True


class CameraMathReq(BaseModel):
    focal_length: float
    crop_factor: float = 1.0


@app.post("/exposure_triple")
def api_exposure(req: ExposureReq):
    return photography.exposure_triple(req.aperture, req.shutter, req.iso)


@app.post("/depth_of_field")
def api_dof(req: DofReq):
    return photography.depth_of_field(req.aperture, req.focal_length, req.distance, req.coc)


@app.post("/composition_rules")
def api_composition():
    return photography.composition_rules()


@app.post("/shot_setup")
def api_shot_setup(req: SceneReq):
    return photography.shot_setup(req.scene)


@app.post("/exif_read")
def api_exif(req: ExifReq):
    return photography.exif_read(req.path)


@app.post("/photo_organize")
def api_organize(req: OrganizeReq):
    return photography.photo_organize(req.file_dir, req.event, req.out_dir, req.by_date)


@app.post("/shooting_checklist")
def api_shooting_checklist():
    return photography.shooting_checklist()


@app.post("/camera_math")
def api_camera_math(req: CameraMathReq):
    return photography.camera_math(req.focal_length, req.crop_factor)


# ---------- 编程进阶 ----------
class ScaffoldReq(BaseModel):
    language: str = "python"
    project_type: str = "python"


class ReadmeReq(BaseModel):
    name: str
    description: str = ""
    usage: str = ""
    features: Optional[List[str]] = None


class TestReq(BaseModel):
    function_name: str
    params: str = ""
    expected: str = ""


class ApiExampleReq(BaseModel):
    method: str = "POST"
    path: str = "/items"
    body: str = ""


class ReviewReq2(BaseModel):
    language: str = "python"


class ComplexityReq(BaseModel):
    code: str


class DepReq(BaseModel):
    requirements_text: str


@app.post("/project_scaffold")
def api_scaffold(req: ScaffoldReq):
    return coding.project_scaffold(req.language, req.project_type)


@app.post("/readme_generator")
def api_readme(req: ReadmeReq):
    return {"readme": coding.readme_generator(req.name, req.description, req.usage, req.features)}


@app.post("/unit_test_template")
def api_test_template(req: TestReq):
    return {"template": coding.unit_test_template(req.function_name, req.params, req.expected)}


@app.post("/api_route_example")
def api_api_example(req: ApiExampleReq):
    return {"code": coding.api_route_example(req.method, req.path, req.body)}


@app.post("/code_review_checklist")
def api_review2(req: ReviewReq2):
    return coding.code_review_checklist(req.language)


@app.post("/complexity_stats")
def api_complexity(req: ComplexityReq):
    return coding.complexity_stats(req.code)


@app.post("/git_cheatsheet")
def api_git():
    return coding.git_cheatsheet()


@app.post("/dependency_check")
def api_dep(req: DepReq):
    return coding.dependency_check(req.requirements_text)


# ---------- 办公工作流 ----------
class WeeklyReq2(BaseModel):
    week: str = ""
    achievements: Optional[List[str]] = None
    problems: Optional[List[str]] = None
    next_plan: Optional[List[str]] = None


class MonthlyReq2(BaseModel):
    month: str = ""
    summary: str = ""
    kpi: Optional[Dict[str, Any]] = None
    next_month: str = ""


class MinutesReq(BaseModel):
    title: str
    attendees: Optional[List[str]] = None
    agenda: Optional[List[str]] = None
    decisions: Optional[List[str]] = None
    actions: Optional[List[str]] = None


class NoticeReq(BaseModel):
    title: str
    body: str = ""
    issuer: str = ""
    date: str = ""


class EmailReq(BaseModel):
    scene: str
    recipient: str = ""


class HandoverReq(BaseModel):
    project: str
    tasks: Optional[List[str]] = None
    contact: str = ""
    notes: str = ""


class LeaveReq(BaseModel):
    leave_type: str
    days: float
    reason: str = ""
    date: str = ""


class OkrReq(BaseModel):
    goal: str
    key_results: Optional[List[str]] = None


@app.post("/weekly_report")
def api_weekly_report(req: WeeklyReq2):
    return {"report": officeflow.weekly_report(req.week, req.achievements, req.problems, req.next_plan)}


@app.post("/monthly_report")
def api_monthly_report(req: MonthlyReq2):
    return {"report": officeflow.monthly_report(req.month, req.summary, req.kpi, req.next_month)}


@app.post("/meeting_minutes")
def api_minutes(req: MinutesReq):
    return {"minutes": officeflow.meeting_minutes(req.title, req.attendees, req.agenda,
                                                  req.decisions, req.actions)}


@app.post("/official_notice")
def api_notice(req: NoticeReq):
    return {"notice": officeflow.official_notice(req.title, req.body, req.issuer, req.date)}


@app.post("/email_template")
def api_email(req: EmailReq):
    return officeflow.email_template(req.scene, req.recipient)


@app.post("/work_handover")
def api_handover(req: HandoverReq):
    return {"handover": officeflow.work_handover(req.project, req.tasks, req.contact, req.notes)}


@app.post("/leave_note")
def api_leave(req: LeaveReq):
    return {"note": officeflow.leave_note(req.leave_type, req.days, req.reason, req.date)}


@app.post("/okr_template")
def api_okr(req: OkrReq):
    return {"okr": officeflow.okr_template(req.goal, req.key_results)}


# ---------- 实习管理 ----------
class InternPlanReq(BaseModel):
    company: str
    duration: str = "3个月"
    goals: Optional[List[str]] = None


class InternLogReq(BaseModel):
    date: str
    tasks: Optional[List[str]] = None
    learning: str = ""
    problems: str = ""


class InternWeeklyReq(BaseModel):
    date: str
    work_summary: str = ""
    gains: str = ""
    next_plan: str = ""


class InternUnitReq(BaseModel):
    company: str
    position: str
    mentor: str = ""
    address: str = ""


class InternCertReq(BaseModel):
    name: str
    company: str
    duration: str = ""


class InternSummaryReq(BaseModel):
    name: str
    company: str
    gains: str = ""


class InternEvalReq(BaseModel):
    name: str
    company: str
    score: int = 0
    comment: str = ""


class InternTasksReq(BaseModel):
    major: str = "通用"


@app.post("/intern_plan")
def api_intern_plan(req: InternPlanReq):
    return {"plan": intern.intern_plan(req.company, req.duration, req.goals)}


@app.post("/intern_log")
def api_intern_log(req: InternLogReq):
    return {"log": intern.intern_log(req.date, req.tasks, req.learning, req.problems)}


@app.post("/intern_weekly")
def api_intern_weekly(req: InternWeeklyReq):
    return {"report": intern.intern_weekly(req.date, req.work_summary, req.gains, req.next_plan)}


@app.post("/intern_unit_register")
def api_intern_unit(req: InternUnitReq):
    return intern.intern_unit_register(req.company, req.position, req.mentor, req.address)


@app.post("/intern_certificate_template")
def api_intern_cert(req: InternCertReq):
    return {"template": intern.intern_certificate_template(req.name, req.company, req.duration)}


@app.post("/intern_summary")
def api_intern_summary(req: InternSummaryReq):
    return {"summary": intern.intern_summary(req.name, req.company, req.gains)}


@app.post("/intern_evaluation")
def api_intern_eval(req: InternEvalReq):
    return {"evaluation": intern.intern_evaluation(req.name, req.company, req.score, req.comment)}


@app.post("/intern_tasks")
def api_intern_tasks(req: InternTasksReq):
    return intern.intern_tasks(req.major)


# ---------- 授课计划 ----------
class SemesterReq(BaseModel):
    course: str
    weeks: int = 18
    hours_per_week: int = 2
    chapters: Optional[List[str]] = None


class AllocationReq(BaseModel):
    course: str
    total_hours: int
    parts: Optional[Dict[str, float]] = None


class GoalsReq(BaseModel):
    course: str
    knowledge: str = ""
    skills: str = ""
    quality: str = ""


class ExamSchemeReq(BaseModel):
    course: str
    proportions: Optional[Dict[str, float]] = None


class TextbookReq(BaseModel):
    course: str
    chapters: Optional[List[str]] = None


class WeeklyTeachReq(BaseModel):
    course: str
    week: int
    content: str = ""
    homework: str = ""
    focus: str = ""


class SyllabusReq(BaseModel):
    course: str
    overview: str = ""
    outcomes: str = ""
    topics: Optional[List[str]] = None


@app.post("/semester_plan")
def api_semester(req: SemesterReq):
    return teaching_plan.semester_plan(req.course, req.weeks, req.hours_per_week, req.chapters)


@app.post("/lesson_allocation")
def api_lesson_alloc(req: AllocationReq):
    return teaching_plan.lesson_allocation(req.course, req.total_hours, req.parts)


@app.post("/teaching_goals")
def api_teaching_goals(req: GoalsReq):
    return teaching_plan.teaching_goals(req.course, req.knowledge, req.skills, req.quality)


@app.post("/exam_scheme")
def api_exam_scheme(req: ExamSchemeReq):
    return teaching_plan.exam_scheme(req.course, req.proportions)


@app.post("/textbook_plan")
def api_textbook(req: TextbookReq):
    return teaching_plan.textbook_plan(req.course, req.chapters)


@app.post("/weekly_teaching")
def api_weekly_teaching(req: WeeklyTeachReq):
    return {"plan": teaching_plan.weekly_teaching(req.course, req.week, req.content, req.homework, req.focus)}


@app.post("/course_syllabus")
def api_syllabus(req: SyllabusReq):
    return {"syllabus": teaching_plan.course_syllabus(req.course, req.overview, req.outcomes, req.topics)}


# ---------- 招生 ----------
class EnrollPlanReq(BaseModel):
    major: str
    target: int = 100
    timeline: str = "3个月"


class FaqReq(BaseModel):
    questions: Optional[List[str]] = None


class ConsultRegReq(BaseModel):
    path: str = "enroll.db"
    name: str
    phone: str = ""
    major: str = ""
    question: str = ""


class ConsultListReq(BaseModel):
    path: str = "enroll.db"
    status: Optional[str] = None


class FunnelReq(BaseModel):
    visits: int
    consults: int
    enrolled: int


class AdmissionReq(BaseModel):
    name: str
    major: str
    school: str = ""


@app.post("/enrollment_plan")
def api_enroll_plan(req: EnrollPlanReq):
    return {"plan": enrollment.enrollment_plan(req.major, req.target, req.timeline)}


@app.post("/enrollment_faq")
def api_enroll_faq(req: FaqReq):
    return {"faq": enrollment.enrollment_faq(req.questions)}


@app.post("/consult_register")
def api_consult_register(req: ConsultRegReq):
    return enrollment.consult_register(req.path, req.name, req.phone, req.major, req.question)


@app.post("/consult_list")
def api_consult_list(req: ConsultListReq):
    return {"consults": enrollment.consult_list(req.path, req.status)}


@app.post("/enrollment_stats")
def api_enroll_stats(req: DbPathReq):
    return enrollment.enrollment_stats(req.path)


@app.post("/enrollment_funnel")
def api_enroll_funnel(req: FunnelReq):
    return enrollment.enrollment_funnel(req.visits, req.consults, req.enrolled)


@app.post("/admission_letter_template")
def api_admission(req: AdmissionReq):
    return {"letter": enrollment.admission_letter_template(req.name, req.major, req.school)}


# ---------- 销售 ----------
class SalesFunnelReq(BaseModel):
    leads: int
    qualified: int
    quoted: int
    closed: int


class FollowupReq(BaseModel):
    customer: str
    next_action: str = ""
    date: str = ""
    note: str = ""


class QuoteSheetReq(BaseModel):
    customer: str
    items: List[Dict[str, Any]]
    tax_rate: float = 0.0
    salesperson: str = ""


class SalesWeeklyReq(BaseModel):
    achievements: Optional[List[str]] = None
    pipeline: str = ""
    next_plan: str = ""


class SalesAddReq(BaseModel):
    path: str = "sales.db"
    date: str
    customer: str
    amount: float
    stage: str = "成交"
    note: str = ""


class SalesScriptsReq(BaseModel):
    scene: str = "开场"


class UpsellReq(BaseModel):
    order_value: float
    category: str = ""


@app.post("/sales_funnel")
def api_sales_funnel(req: SalesFunnelReq):
    return sales.sales_funnel(req.leads, req.qualified, req.quoted, req.closed)


@app.post("/lead_follow_up")
def api_lead_follow(req: FollowupReq):
    return sales.lead_follow_up(req.customer, req.next_action, req.date, req.note)


@app.post("/quote_sheet")
def api_quote_sheet(req: QuoteSheetReq):
    return {"quote": sales.quote_sheet(req.customer, req.items, req.tax_rate, req.salesperson)}


@app.post("/sales_weekly_report")
def api_sales_weekly(req: SalesWeeklyReq):
    return {"report": sales.sales_weekly_report(req.achievements, req.pipeline, req.next_plan)}


@app.post("/sales_record_add")
def api_sales_add(req: SalesAddReq):
    return sales.sales_record_add(req.path, req.date, req.customer, req.amount, req.stage, req.note)


@app.post("/sales_stats")
def api_sales_stats(req: DbPathReq):
    return sales.sales_stats(req.path)


@app.post("/sales_scripts")
def api_sales_scripts(req: SalesScriptsReq):
    return sales.sales_scripts(req.scene)


@app.post("/upsell_suggest")
def api_upsell(req: UpsellReq):
    return sales.upsell_suggest(req.order_value, req.category)


@app.post("/sales_pipeline")
def api_sales_pipeline(req: DbPathReq):
    return sales.sales_pipeline(req.path)


# ---------- 文旅文创 ----------
class TravelReq(BaseModel):
    city: str
    days: int = 3
    budget: float = 0
    interests: str = ""


class ItineraryReq(BaseModel):
    spots: Optional[List[str]] = None
    days: int = 3


class CulturalReq(BaseModel):
    theme: str
    types: Optional[List[str]] = None


class TourismCopyReq(BaseModel):
    city: str
    scene: str = ""


class HeritageReq(BaseModel):
    heritage: str


class MuseumReq(BaseModel):
    theme: str
    hours: float = 3


class LocalReq(BaseModel):
    region: str


@app.post("/travel_guide")
def api_travel(req: TravelReq):
    return {"guide": cultural.travel_guide(req.city, req.days, req.budget, req.interests)}


@app.post("/itinerary_route")
def api_itinerary(req: ItineraryReq):
    return cultural.itinerary_route(req.spots, req.days)


@app.post("/cultural_product_plan")
def api_cultural_product(req: CulturalReq):
    return cultural.cultural_product_plan(req.theme, req.types)


@app.post("/tourism_copy")
def api_tourism_copy(req: TourismCopyReq):
    return {"copy": cultural.tourism_copy(req.city, req.scene)}


@app.post("/heritage_intro")
def api_heritage(req: HeritageReq):
    return {"intro": cultural.heritage_intro(req.heritage)}


@app.post("/museum_guide")
def api_museum(req: MuseumReq):
    return {"guide": cultural.museum_guide(req.theme, req.hours)}


@app.post("/local_characteristics")
def api_local(req: LocalReq):
    return cultural.local_characteristics(req.region)


# ---------- 跨境电商运营 ----------
class SelScoreReq(BaseModel):
    product: str
    scores: Optional[Dict[str, int]] = None


class ListingReq(BaseModel):
    product: str
    features: Optional[List[str]] = None
    keywords: Optional[List[str]] = None
    audience: str = ""


class KeywordReq2(BaseModel):
    seed: str


class CategoryReq(BaseModel):
    product: str


class PlatformCompareReq(BaseModel):
    product: str
    prices: Optional[Dict[str, float]] = None


class AdBudgetReq(BaseModel):
    total_budget: float
    distribution: Optional[Dict[str, float]] = None


class LaunchReq(BaseModel):
    product: str
    steps: Optional[List[str]] = None


@app.post("/product_selection_score")
def api_sel_score(req: SelScoreReq):
    return ecommerce.product_selection_score(req.product, req.scores)


@app.post("/listing_writer")
def api_listing(req: ListingReq):
    return {"listing": ecommerce.listing_writer(req.product, req.features, req.keywords, req.audience)}


@app.post("/listing_keywords")
def api_listing_keywords(req: KeywordReq2):
    return ecommerce.listing_keywords(req.seed)


@app.post("/category_advice")
def api_category(req: CategoryReq):
    return ecommerce.category_advice(req.product)


@app.post("/multi_platform_compare")
def api_platform_compare(req: PlatformCompareReq):
    return ecommerce.multi_platform_compare(req.product, req.prices)


@app.post("/ad_budget")
def api_ad_budget(req: AdBudgetReq):
    return ecommerce.ad_budget(req.total_budget, req.distribution)


@app.post("/launch_plan")
def api_launch(req: LaunchReq):
    return ecommerce.launch_plan(req.product, req.steps)


# ---------- 国际留学 ----------
class AbroadReq(BaseModel):
    degree: str = "硕士"
    field: str = ""
    country: str = ""


class SchoolCompareReq(BaseModel):
    schools: Optional[List[str]] = None


class AppChecklistReq(BaseModel):
    degree: str = "硕士"


class PsReq(BaseModel):
    field: str
    motivation: str = ""
    experience: str = ""
    goal: str = ""


class TimelineReq(BaseModel):
    target_season: str = "2027秋"


class CostReq(BaseModel):
    tuition: float
    living: float
    years: int = 1


class VisaReq(BaseModel):
    country: str = ""


class ScholarshipReq(BaseModel):
    region: str = ""


@app.post("/abroad_plan")
def api_abroad(req: AbroadReq):
    return studyabroad.abroad_plan(req.degree, req.field, req.country)


@app.post("/school_compare")
def api_school_compare(req: SchoolCompareReq):
    return studyabroad.school_compare(req.schools)


@app.post("/application_checklist")
def api_app_checklist(req: AppChecklistReq):
    return studyabroad.application_checklist(req.degree)


@app.post("/ps_outline")
def api_ps(req: PsReq):
    return studyabroad.ps_outline(req.field, req.motivation, req.experience, req.goal)


@app.post("/application_timeline")
def api_app_timeline(req: TimelineReq):
    return studyabroad.application_timeline(req.target_season)


@app.post("/cost_budget")
def api_cost_budget(req: CostReq):
    return studyabroad.cost_budget(req.tuition, req.living, req.years)


@app.post("/visa_materials")
def api_visa(req: VisaReq):
    return studyabroad.visa_materials(req.country)


@app.post("/scholarship_hint")
def api_scholarship(req: ScholarshipReq):
    return studyabroad.scholarship_hint(req.region)


# ---------- 网盘资源 ----------
class ResAddReq(BaseModel):
    path: str = "netdisk.db"
    name: str
    category: str = "其他"
    link: str = ""
    note: str = ""


class ResListReq(BaseModel):
    path: str = "netdisk.db"
    category: Optional[str] = None


class ResSearchReq(BaseModel):
    path: str = "netdisk.db"
    keyword: str


class ShareLinkReq(BaseModel):
    links: Optional[List[Dict[str, Any]]] = None


class TidyReq(BaseModel):
    paths: Optional[List[str]] = None


@app.post("/resource_index_init")
def api_res_init(req: DbPathReq):
    return {"path": netdisk.resource_index_init(req.path)}


@app.post("/resource_add")
def api_res_add(req: ResAddReq):
    return netdisk.resource_add(req.path, req.name, req.category, req.link, req.note)


@app.post("/resource_list")
def api_res_list(req: ResListReq):
    return {"resources": netdisk.resource_list(req.path, req.category)}


@app.post("/resource_stats")
def api_res_stats(req: DbPathReq):
    return netdisk.resource_stats(req.path)


@app.post("/resource_search")
def api_res_search(req: ResSearchReq):
    return {"resources": netdisk.resource_search(req.path, req.keyword)}


@app.post("/share_link_manage")
def api_share_link(req: ShareLinkReq):
    return netdisk.share_link_manage(req.links)


@app.post("/resource_tidy")
def api_res_tidy(req: TidyReq):
    return netdisk.resource_tidy(req.paths)


# ---------- 亦涛教育站点对接（v2.10 新增） ----------
class AierPageReq(BaseModel):
    page: int = 1
    per_page: int = 10
    keyword: str = ""          # 文章接口非空时走全站关键词检索


class AierCourseDetailReq(BaseModel):
    course_id: int


class AierSyncReq(BaseModel):
    db_path: str = "workbench.db"
    max_pages: int = 3         # 单次最多同步页数（低频合规）
    per_page: int = 20


@app.post("/aier_overview")
def api_aier_overview():
    """站点一站式概览：连通性 + 最新文章/课程/商品数。"""
    return aier.overview()


@app.post("/aier_articles")
def api_aier_articles(req: AierPageReq):
    """拉取亦涛教育文章资讯（keyword 非空时全站关键词检索）。"""
    return aier.articles(req.page, req.per_page, req.keyword)


@app.post("/aier_courses")
def api_aier_courses(req: AierPageReq):
    """拉取站点课程列表（讲师/课时/价格/难度）。"""
    return aier.courses(req.page, req.per_page)


@app.post("/aier_course_detail")
def api_aier_course_detail(req: AierCourseDetailReq):
    """课程详情（含课时列表）。"""
    return aier.course_detail(req.course_id)


@app.post("/aier_products")
def api_aier_products(req: AierPageReq):
    """拉取商城商品（价格/销量/库存）。"""
    return aier.products(req.page, req.per_page)


@app.post("/aier_sync_articles")
def api_aier_sync(req: AierSyncReq):
    """把站点文章同步进本地检索库（按 url 去重，同步后可 db_search）。"""
    return aier.sync_articles(req.db_path, req.max_pages, req.per_page)


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8125)
