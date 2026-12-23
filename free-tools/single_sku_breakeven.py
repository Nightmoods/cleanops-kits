#!/usr/bin/env python3
"""
Single-SKU Unit Contribution Margin & Break-Even ROAS Calculator (MIT License).

Pure Python 3 standard-library utility (zero external dependencies).
Computes net revenue, variable costs, pre-ad contribution margin ($ and %),
and break-even ROAS for a single SKU.

Usage (CLI flags):
    python free-tools/single_sku_breakeven.py \
        --price 48 --cogs 12 --shipping-subsidy 3.50 \
        --payment-fee-pct 2.9 --platform-fee-pct 0 --discount-pct 10

Usage (Interactive prompts):
    python free-tools/single_sku_breakeven.py

Need multi-SKU CSV batching, return-adjusted margin drag, RMA reason-code
tracking, and supplier reorder risk flags?
See the E-Commerce Return, Margin & Supplier Ops Vault:
https://cleanopskits.gumroad.com/l/ecommerce-ops-vault
"""

from __future__ import annotations

import argparse
import sys
from typing import Optional


def prompt_float(label: str, default: float) -> float:
    raw = input(f"{label} [{default}]: ").strip()
    return float(raw) if raw else default


def calculate_single_sku(
    price: float,
    cogs: float,
    shipping_subsidy: float,
    payment_fee_pct: float,
    platform_fee_pct: float,
    discount_pct: float,
) -> dict[str, Optional[float]]:
    net_revenue = price * (1.0 - discount_pct / 100.0)
    payment_fee = net_revenue * (payment_fee_pct / 100.0)
    platform_fee = net_revenue * (platform_fee_pct / 100.0)
    variable_costs = cogs + shipping_subsidy + payment_fee + platform_fee
    contribution_margin = net_revenue - variable_costs
    contribution_margin_pct = (contribution_margin / net_revenue * 100.0) if net_revenue > 0 else 0.0
    break_even_roas = (net_revenue / contribution_margin) if contribution_margin > 0 else None
    return {
        "net_revenue": net_revenue,
        "payment_fee": payment_fee,
        "platform_fee": platform_fee,
        "variable_costs": variable_costs,
        "contribution_margin": contribution_margin,
        "contribution_margin_pct": contribution_margin_pct,
        "break_even_roas": break_even_roas,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Single-SKU unit contribution margin & break-even ROAS calculator.")
    parser.add_argument("--price", type=float, help="List unit selling price.")
    parser.add_argument("--cogs", type=float, help="Landed unit COGS (product + freight + packaging).")
    parser.add_argument("--shipping-subsidy", type=float, default=None, help="Unrecovered outbound shipping cost per unit.")
    parser.add_argument("--payment-fee-pct", type=float, default=None, help="Payment processor fee percentage (e.g., 2.9).")
    parser.add_argument("--platform-fee-pct", type=float, default=None, help="Marketplace/platform referral fee percentage (e.g., 0 or 12).")
    parser.add_argument("--discount-pct", type=float, default=None, help="Average discount percentage (e.g., 10).")
    args = parser.parse_args()

    try:
        price = args.price if args.price is not None else prompt_float("List unit price", 48.0)
        cogs = args.cogs if args.cogs is not None else prompt_float("Landed unit COGS", 12.0)
        shipping_subsidy = args.shipping_subsidy if args.shipping_subsidy is not None else prompt_float("Outbound shipping subsidy", 3.50)
        payment_fee_pct = args.payment_fee_pct if args.payment_fee_pct is not None else prompt_float("Payment fee %", 2.9)
        platform_fee_pct = args.platform_fee_pct if args.platform_fee_pct is not None else prompt_float("Platform fee %", 0.0)
        discount_pct = args.discount_pct if args.discount_pct is not None else prompt_float("Average discount %", 10.0)
    except (ValueError, EOFError) as exc:
        print(f"[ERROR] Invalid numeric input: {exc}", file=sys.stderr)
        return 1

    res = calculate_single_sku(price, cogs, shipping_subsidy, payment_fee_pct, platform_fee_pct, discount_pct)
    roas_str = f"{res['break_even_roas']:.2f}x" if res["break_even_roas"] is not None else "N/A (non-positive margin)"

    print("=== SINGLE-SKU BREAK-EVEN SUMMARY ===")
    print(f"Net Revenue              : {res['net_revenue']:.2f}")
    print(f"Total Variable Costs     : {res['variable_costs']:.2f}")
    print(f"Contribution Margin ($)  : {res['contribution_margin']:.2f}")
    print(f"Contribution Margin (%)  : {res['contribution_margin_pct']:.2f}%")
    print(f"Break-Even ROAS          : {roas_str}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
