from typing import TypedDict, Optional, Annotated
import operator

def keep_last(a, b):
    return b

class CompanyIntelState(TypedDict):
    company_input: Annotated[str, keep_last]
    company_name: Annotated[Optional[str], keep_last]
    ticker: Annotated[Optional[str], keep_last]
    url: Annotated[Optional[str], keep_last]
    company_profile: Annotated[Optional[dict], keep_last]
    trade_execution: Annotated[Optional[dict], keep_last]
    competitive_intel: Annotated[Optional[dict], keep_last]
    risk_data: Annotated[Optional[dict], keep_last]
    liquidity_data: Annotated[Optional[dict], keep_last]
    strategic_alignment: Annotated[Optional[dict], keep_last]
    dashboard_scores: Annotated[Optional[dict], keep_last]
    memo: Annotated[Optional[str], keep_last]
    errors: Annotated[Optional[list], operator.add]
    status: Annotated[Optional[str], keep_last]
    recommendation: Annotated[Optional[str], keep_last] 
    discovered_lenders: Annotated[Optional[list], keep_last]
    morning_brief: Annotated[Optional[dict], keep_last]