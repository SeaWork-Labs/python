"""
会计辅助模块：会计科目、分录借贷校验、常见分录模板、试算平衡、三张报表模板、
固定资产折旧、增值税、成本核算。
说明：仅做合规的账务辅助与计算，不涉及虚开发票、偷逃税等违法操作；以企业会计准则与税务机关口径为准。
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

COMMON_ACCOUNTS = {
    "资产类": ["1001 库存现金", "1002 银行存款", "1122 应收账款", "1405 库存商品", "1601 固定资产"],
    "负债类": ["2001 短期借款", "2202 应付账款", "2211 应付职工薪酬", "2221 应交税费"],
    "权益类": ["4001 实收资本", "4104 利润分配"],
    "损益类": ["6001 主营业务收入", "6401 主营业务成本", "6602 管理费用", "6603 销售费用", "6601 财务费用"],
}


def chart_of_accounts() -> Dict[str, Any]:
    """常用会计科目表（参考企业会计准则）。"""
    return {"accounts": COMMON_ACCOUNTS,
            "note": "科目编码为常见参考，具体以企业实际账套为准。"}


def journal_entry_check(debits: Dict[str, float], credits: Dict[str, float]) -> Dict[str, Any]:
    """分录借贷平衡校验。debits/credits: {科目: 金额}。"""
    d_total = sum(debits.values())
    c_total = sum(credits.values())
    return {"debit_total": round(d_total, 2), "credit_total": round(c_total, 2),
            "balanced": abs(d_total - c_total) < 1e-6,
            "diff": round(d_total - c_total, 2),
            "rule": "有借必有贷，借贷必相等；不平衡需查找错账。"}


def journal_entry(biz_type: str, amount: float, counterparty: str = "") -> Dict[str, Any]:
    """常见业务分录模板（给出借贷方参考）。"""
    templates = {
        "销售商品": {"debit": [("银行存款/应收账款", amount)], "credit": [("主营业务收入", amount)]},
        "采购入库": {"debit": [("库存商品", amount)], "credit": [("银行存款/应付账款", amount)]},
        "支付工资": {"debit": [("应付职工薪酬", amount)], "credit": [("银行存款", amount)]},
        "支付房租": {"debit": [("管理费用", amount)], "credit": [("银行存款", amount)]},
        "收到投资": {"debit": [("银行存款", amount)], "credit": [("实收资本", amount)]},
        "缴纳税费": {"debit": [("应交税费", amount)], "credit": [("银行存款", amount)]},
        "计提折旧": {"debit": [("管理费用", amount)], "credit": [("累计折旧", amount)]},
    }
    tpl = templates.get(biz_type)
    if not tpl:
        return {"biz_type": biz_type, "error": "暂未收录该场景，可用: " + "、".join(templates)}
    return {"biz_type": biz_type, "amount": amount, "entry": tpl,
            "counterparty": counterparty or "（填写对方单位）",
            "note": "模板供参考，金额与科目以实际业务为准。"}


def trial_balance(accounts: List[Dict[str, Any]]) -> Dict[str, Any]:
    """试算平衡表。accounts: [{name, debit, credit}]。"""
    rows = [{"name": a.get("name"), "debit": round(a.get("debit", 0), 2),
             "credit": round(a.get("credit", 0), 2)} for a in accounts]
    d = sum(r["debit"] for r in rows)
    c = sum(r["credit"] for r in rows)
    return {"rows": rows, "debit_total": round(d, 2), "credit_total": round(c, 2),
            "balanced": abs(d - c) < 1e-6}


def income_statement(revenue: float, cogs: float, operating_expense: float,
                     tax: float = 0) -> Dict[str, Any]:
    """利润表（简版）：毛利→营业利润→净利润。"""
    gross = revenue - cogs
    operating = gross - operating_expense
    net = operating - tax
    return {"营业收入": round(revenue, 2), "营业成本": round(cogs, 2),
            "毛利": round(gross, 2), "毛利率": round(gross / revenue * 100, 2) if revenue else None,
            "期间费用": round(operating_expense, 2), "营业利润": round(operating, 2),
            "所得税": round(tax, 2), "净利润": round(net, 2)}


def balance_sheet(assets: Dict[str, float], liabilities: Dict[str, float],
                  equity: Dict[str, float]) -> Dict[str, Any]:
    """资产负债表（简版）：资产 = 负债 + 权益。"""
    a = sum(assets.values()); l = sum(liabilities.values()); e = sum(equity.values())
    return {"assets": {k: round(v, 2) for k, v in assets.items()},
            "liabilities": {k: round(v, 2) for k, v in liabilities.items()},
            "equity": {k: round(v, 2) for k, v in equity.items()},
            "total_assets": round(a, 2), "total_liabilities": round(l, 2),
            "total_equity": round(e, 2), "balanced": abs(a - l - e) < 1e-6,
            "equation": "资产 = 负债 + 所有者权益"}


def cash_flow_statement(operating: float, investing: float, financing: float) -> Dict[str, Any]:
    """现金流量表（简版）。"""
    return {"经营活动现金流": round(operating, 2),
            "投资活动现金流": round(investing, 2),
            "筹资活动现金流": round(financing, 2),
            "净现金流": round(operating + investing + financing, 2)}


def depreciation_calc(original_cost: float, salvage: float, useful_years: int,
                      method: str = "直线法") -> Dict[str, Any]:
    """固定资产折旧：直线法 / 双倍余额递减法。"""
    if useful_years <= 0:
        return {"ok": False, "error": "使用年限需为正数"}
    if method == "直线法":
        annual = (original_cost - salvage) / useful_years
        schedule = [{"year": i + 1, "annual": round(annual, 2),
                     "book_value": round(original_cost - annual * (i + 1), 2)}
                    for i in range(useful_years)]
    elif method == "双倍余额递减":
        rate = 2 / useful_years
        book = original_cost
        schedule = []
        for y in range(1, useful_years + 1):
            if y == useful_years:
                annual = book - salvage
            else:
                annual = book * rate
            book -= annual
            schedule.append({"year": y, "annual": round(annual, 2),
                             "book_value": round(book, 2)})
    else:
        return {"ok": False, "error": "method 需为 直线法/双倍余额递减"}
    return {"original_cost": round(original_cost, 2), "salvage": round(salvage, 2),
            "useful_years": useful_years, "method": method, "schedule": schedule}


def vat_calc(sales_excl_tax: float, purchases_excl_tax: float, rate: float = 13) -> Dict[str, Any]:
    """增值税（一般计税）：销项税 - 进项税。"""
    output = sales_excl_tax * rate / 100.0
    input_ = purchases_excl_tax * rate / 100.0
    return {"sales_excl_tax": round(sales_excl_tax, 2),
            "purchases_excl_tax": round(purchases_excl_tax, 2),
            "rate": rate, "output_tax": round(output, 2), "input_tax": round(input_, 2),
            "payable_vat": round(max(output - input_, 0), 2),
            "note": "一般计税：应交增值税 = 销项税 − 进项税；小规模可适用征收率。以税务机关为准。"}


def cost_allocation(direct_material: float, direct_labor: float,
                    manufacturing_overhead: float) -> Dict[str, Any]:
    """成本核算：直接材料 + 直接人工 + 制造费用。"""
    total = direct_material + direct_labor + manufacturing_overhead
    return {"direct_material": round(direct_material, 2),
            "direct_labor": round(direct_labor, 2),
            "manufacturing_overhead": round(manufacturing_overhead, 2),
            "total_cost": round(total, 2)}
