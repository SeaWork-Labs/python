"""
财务进阶模块：汇率换算、个税估算、投资回报率、NPV/IRR、销货成本、营运资金、财务比率。
说明：税务类为估算口径，精确结果以当地税务/银行官方为准。
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional

# 离线兜底参考汇率（近似值，非实时；联网时可用实时接口覆盖）
_FALLBACK_RATES = {
    "USD": 1.0, "CNY": 7.2, "EUR": 0.92, "JPY": 155.0,
    "GBP": 0.79, "HKD": 7.8, "KRW": 1360.0, "SGD": 1.34,
}


def currency_convert(amount: float, from_ccy: str, to_ccy: str) -> Dict[str, Any]:
    """汇率换算（USD 为基准；有网络用实时，否则用内置近似兜底）。"""
    try:
        import requests
        r = requests.get("https://open.er-api.com/v6/latest/USD", timeout=5)
        rates = r.json().get("rates", {}) if r.ok else None
    except Exception:  # noqa: BLE001
        rates = None
    if rates and from_ccy in rates and to_ccy in rates:
        base = amount / rates[from_ccy] * rates[to_ccy]
        source = "实时(open.er-api.com)"
    elif from_ccy in _FALLBACK_RATES and to_ccy in _FALLBACK_RATES:
        base = amount / _FALLBACK_RATES[from_ccy] * _FALLBACK_RATES[to_ccy]
        source = "内置近似(离线兜底)"
    else:
        return {"ok": False, "error": f"不支持的币种：{from_ccy}/{to_ccy}，可用: " + "、".join(_FALLBACK_RATES)}
    return {"amount": amount, "from": from_ccy.upper(), "to": to_ccy.upper(),
            "result": round(base, 2), "source": source}


# 中国综合所得月度税率表（简化估算用）
_MONTHLY_RATES = [  # (级距上限, 税率, 速算扣除)
    (3000, 0.03, 0), (12000, 0.10, 210), (25000, 0.20, 1410),
    (35000, 0.25, 2660), (55000, 0.30, 4410), (80000, 0.35, 7160), (math.inf, 0.45, 15160),
]


def income_tax_calc(monthly_income: float, special_deduction: float = 0,
                    social_insurance: float = 0) -> Dict[str, Any]:
    """个税月度估算（起征点 5000 + 专项附加 + 社保公积金，按综合所得预扣简化）。
    精确结果以当地税务申报为准。"""
    taxable = monthly_income - 5000 - special_deduction - social_insurance
    if taxable <= 0:
        return {"monthly_income": monthly_income, "taxable": 0, "tax": 0,
                "note": "应纳税所得额≤0，无需缴纳（估算）"}
    tax = 0
    for cap, rate, quick in _MONTHLY_RATES:
        if taxable <= cap:
            tax = taxable * rate - quick
            break
    return {"monthly_income": monthly_income,
            "deductions": round(special_deduction + social_insurance, 2),
            "taxable": round(max(taxable, 0), 2), "tax": round(max(tax, 0), 2),
            "note": "简化估算；专项附加按实际情况在 5000 之外另算，以税务申报为准。"}


def roi_calc(investment: float, return_amount: float, years: int) -> Dict[str, Any]:
    """投资回报率：总回报率 + 年化。"""
    total_roi = (return_amount - investment) / investment if investment else 0
    if years > 0 and (1 + total_roi) > 0:
        annual = (1 + total_roi) ** (1 / years) - 1
    else:
        annual = None
    return {"investment": round(investment, 2), "return": round(return_amount, 2),
            "total_roi": round(total_roi * 100, 2),
            "annual_roi": round(annual * 100, 2) if annual is not None else None}


def npv(cash_flows: List[float], rate: float) -> float:
    """净现值 NPV。cash_flows[0] 为初始投入（负值）。"""
    return sum(cf / (1 + rate / 100.0) ** t for t, cf in enumerate(cash_flows))


def irr(cash_flows: List[float], guess: float = 0.1) -> Optional[float]:
    """内部收益率 IRR（数值解）。"""
    low, high = -0.99, 5.0
    for _ in range(200):
        mid = (low + high) / 2
        val = sum(cf / (1 + mid) ** t for t, cf in enumerate(cash_flows))
        if abs(val) < 1e-6:
            return mid * 100
        if val > 0:
            low = mid
        else:
            high = mid
    return None


def npv_irr(cash_flows: List[float], rate: float = 10) -> Dict[str, Any]:
    """给定现金流，返回 NPV 与 IRR。"""
    return {"cash_flows": cash_flows, "rate": rate,
            "npv": round(npv(cash_flows, rate), 2),
            "irr": round(irr(cash_flows), 2) if irr(cash_flows) is not None else None,
            "note": "IRR 大于折现率通常值得投；IRR 为负表示亏损。"}


def cogs_calc(beginning_inventory: float, purchases: float,
              ending_inventory: float) -> Dict[str, Any]:
    """销货成本 COGS = 期初存货 + 本期购进 - 期末存货。"""
    cogs = beginning_inventory + purchases - ending_inventory
    return {"beginning_inventory": round(beginning_inventory, 2),
            "purchases": round(purchases, 2),
            "ending_inventory": round(ending_inventory, 2),
            "cogs": round(cogs, 2)}


def working_capital(current_assets: float, current_liabilities: float) -> Dict[str, Any]:
    """营运资金 = 流动资产 - 流动负债。"""
    return {"current_assets": round(current_assets, 2),
            "current_liabilities": round(current_liabilities, 2),
            "working_capital": round(current_assets - current_liabilities, 2)}


def financial_ratios(current_assets: float, current_liabilities: float,
                     inventory: float, total_assets: float, total_liabilities: float,
                     revenue: float, cost: float, net_profit: float) -> Dict[str, Any]:
    """核心财务比率。"""
    return {
        "流动比率": round(current_assets / current_liabilities, 2) if current_liabilities else None,
        "速动比率": round((current_assets - inventory) / current_liabilities, 2) if current_liabilities else None,
        "资产负债率": round(total_liabilities / total_assets * 100, 2) if total_assets else None,
        "毛利率": round((revenue - cost) / revenue * 100, 2) if revenue else None,
        "净利率": round(net_profit / revenue * 100, 2) if revenue else None,
        "hint": "流动>1.5 较稳健；负债率因行业而异；毛利率/净利率反映盈利空间。",
    }
