"""
跨境贸易模块：跨境电商定价、物流成本、关税估算、贸易术语、外贸报价(FOB/CIF)、出口退税合规提示、平台费用估算。
边界：仅做合规的计算与报价辅助，不做违规报关、避税逃税；以海关、税务与平台官方规则为准。
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

INCOTERMS = {
    "EXW": "工厂交货：卖方在工厂交货，买方承担后续所有费用与风险。",
    "FOB": "装运港船上交货：卖方负责运至装运港装船，海运费/保险归买方。",
    "CIF": "成本+保险+运费：卖方承担至目的港的运费与海运保险。",
    "DDP": "完税后交货：卖方承担运输、保险与进口关税，送至买方指定地点。",
    "FCA": "货交承运人：卖方在指定地点交货给承运人。",
}


def cross_border_pricing(cost_price: float, first_leg_fee: float,
                         platform_rate: float, logistics_in: float,
                         target_profit_rate: float, exchange_rate: float = 1) -> Dict[str, Any]:
    """跨境电商定价：成本+头程+平台佣金+尾程+目标利润 → 售价（本地币）。"""
    base = cost_price + first_leg_fee + logistics_in
    price = base / (1 - platform_rate / 100.0 - target_profit_rate / 100.0)
    return {
        "cost_price": round(cost_price, 2), "first_leg_fee": round(first_leg_fee, 2),
        "logistics_in": round(logistics_in, 2),
        "platform_rate": platform_rate, "target_profit_rate": target_profit_rate,
        "sale_price": round(price, 2),
        "sale_price_foreign": round(price * exchange_rate, 2) if exchange_rate != 1 else None,
        "estimated_profit": round(price * target_profit_rate / 100.0, 2),
        "note": "估算口径：售价=成本÷(1−佣金率−目标利润率)；不含关税与尾程派送例外。"}


def logistics_cost(total_weight_kg: float, first_kg_price: float,
                   extra_kg_price: float, first_kg: float = 1) -> Dict[str, Any]:
    """物流成本估算：首重价 + 续重价×续重。"""
    if total_weight_kg <= first_kg:
        cost = first_kg_price
    else:
        extra = (total_weight_kg - first_kg)
        cost = first_kg_price + extra * extra_kg_price
    return {"total_weight_kg": total_weight_kg, "first_kg_price": first_kg_price,
            "extra_kg_price": extra_kg_price, "estimated_cost": round(cost, 2)}


def customs_duty(declare_value: float, duty_rate: float, vat_rate: float = 13,
                 consumption_tax: float = 0) -> Dict[str, Any]:
    """进口关税估算（简版）。关税=货值×税率；增值税=(货值+关税)×增值税率。"""
    duty = declare_value * duty_rate / 100.0
    assessable = declare_value + duty + consumption_tax
    vat = assessable * vat_rate / 100.0
    return {"declare_value": round(declare_value, 2), "duty_rate": duty_rate,
            "duty": round(duty, 2), "vat": round(vat, 2),
            "total_taxes": round(duty + vat, 2),
            "note": "简化估算；实际以海关 HS 编码归类与税率、完税价格核定为准。"}


def incoterms_brief(term: str = "") -> Dict[str, Any]:
    """贸易术语说明。term: EXW/FOB/CIF/DDP/FCA。"""
    if term.upper() in INCOTERMS:
        return {"term": term.upper(), "explanation": INCOTERMS[term.upper()]}
    return {"term": term, "all": INCOTERMS, "error": "传入单个术语（EXW/FOB/CIF/DDP/FCA）获取说明，或不传返回全部。"}


def export_quote_fob(exw_price: float, domestic_freight: float,
                     port_charges: float, profit_margin: float = 10) -> Dict[str, Any]:
    """FOB 报价 = 出厂价 + 国内运输 + 港口杂费 + 目标利润。"""
    fob = (exw_price + domestic_freight + port_charges) * (1 + profit_margin / 100.0)
    return {"exw_price": round(exw_price, 2), "domestic_freight": round(domestic_freight, 2),
            "port_charges": round(port_charges, 2), "profit_margin": profit_margin,
            "fob_price": round(fob, 2),
            "note": "FOB 价不含海运与保险，通常以美元或约定币种报价。"}


def export_quote_cif(fob_price: float, ocean_freight: float,
                     insurance_rate: float = 1.1) -> Dict[str, Any]:
    """CIF 报价 ≈ FOB + 海运费 + 保险（按 CIF×110%×费率估算）。"""
    cif = (fob_price + ocean_freight) / (1 - insurance_rate / 100.0 * 0.011)
    return {"fob_price": round(fob_price, 2), "ocean_freight": round(ocean_freight, 2),
            "insurance_rate": insurance_rate,
            "cif_price": round(cif, 2),
            "note": "保险通常按 CIF 价的 110% 投保，费率为约定费率；此估算未含其他附加费。"}


def tax_rebate_note(commodity: str, export_value: float) -> Dict[str, Any]:
    """出口退税合规提示（估算参考，需凭真实单证合规申报）。"""
    return {"commodity": commodity, "export_value": round(export_value, 2),
            "note": "出口退税需提供报关单、发票、收汇等真实单证，按规定申报；"
                    "退税率因 HS 编码而异，以税务局核定为准，严禁虚报骗取退税。"}


def platform_cost(price: float, commission_rate: float, referral_fee: float = 0,
                  ad_cost: float = 0, fulfillment: float = 0) -> Dict[str, Any]:
    """平台费用估算：佣金 + 推广 + 履约 + 其他。"""
    commission = price * commission_rate / 100.0
    total = commission + referral_fee + ad_cost + fulfillment
    return {"price": round(price, 2), "commission": round(commission, 2),
            "referral_fee": round(referral_fee, 2), "ad_cost": round(ad_cost, 2),
            "fulfillment": round(fulfillment, 2), "total_fee": round(total, 2),
            "net_revenue": round(price - total, 2)}
