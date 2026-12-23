"""Automated QA checker for Traditional Chinese (zh-TW) AI responses.

Checks:
1. Simplified Chinese character detection
2. Mainland China terminology -> Taiwan localization suggestions
3. Punctuation consistency (half-width punctuation inside Chinese prose, repeated marks)
4. Numeric / percentage / currency consistency between reference facts and model response
"""

from dataclasses import dataclass, field, asdict
import re
from typing import Dict, List, Optional, Tuple, Any


# Representative mapping of common Simplified Chinese characters -> Traditional Chinese
SIMPLIFIED_TO_TRADITIONAL_CHARS: Dict[str, str] = {
    "这": "這", "个": "個", "为": "為", "会": "會", "说": "說", "时": "時",
    "来": "來", "对": "對", "里": "裡", "发": "發", "过": "過", "后": "後",
    "动": "動", "开": "開", "关": "關", "点": "點", "实": "實", "学": "學",
    "数": "數", "据": "據", "网": "網", "页": "頁", "线": "線", "机": "機",
    "电": "電", "脑": "腦", "软": "軟", "件": "件", "硬": "硬", "盘": "盤",
    "码": "碼", "题": "題", "问": "問", "答": "答", "结": "結", "果": "果",
    "经": "經", "济": "濟", "金": "金", "融": "融", "账": "帳", "号": "號",
    "银": "銀", "钱": "錢", "价": "價", "值": "值", "费": "費", "涨": "漲",
    "跌": "跌", "买": "買", "卖": "賣", "资": "資", "产": "產", "业": "業",
    "创": "創", "设": "設", "计": "計", "优": "優", "化": "化", "测": "測",
    "试": "試", "错": "錯", "误": "誤", "确": "確", "认": "認", "请": "請",
    "让": "讓", "给": "給", "还": "還", "没": "沒", "有": "有", "无": "無",
    "应": "應", "该": "該", "需": "需", "要": "要", "重": "重", "复": "複",
    "进": "進", "行": "行", "将": "將", "与": "與", "或": "或", "并": "並",
    "从": "從", "向": "向", "到": "到", "标": "標", "准": "準", "单": "單",
    "双": "雙", "多": "多", "少": "少", "长": "長", "短": "短", "高": "高",
    "低": "低", "快": "快", "慢": "慢", "总": "總", "体": "體", "质": "質",
    "量": "量", "频": "頻", "视": "視", "音": "音", "图": "圖", "录": "錄",
    "转": "轉", "换": "換", "储": "儲", "存": "存", "删": "刪", "除": "除",
    "编": "編", "辑": "輯", "显": "顯", "示": "示", "隐": "隱", "藏": "藏",
    "联": "聯", "统": "統", "环": "環", "境": "境", "服": "服",
    "务": "務", "器": "器", "客": "客", "户": "戶", "端": "端", "层": "層",
    "权": "權", "限": "限", "验": "驗", "证": "證", "登": "登", "录": "錄",
    "密": "密", "锁": "鎖", "风": "風", "险": "險", "保": "保", "护": "護",
    "历": "歷", "史": "史", "记": "記", "获": "獲", "取": "取", "处": "處",
    "理": "理", "规": "規", "则": "則", "选": "選", "择": "擇", "项": "項",
    "执": "執", "异": "異", "常": "常", "态": "態", "报": "報", "表": "表",
}

# Remove identity mappings where Simplified == Traditional
SIMPLIFIED_TO_TRADITIONAL_CHARS = {
    k: v for k, v in SIMPLIFIED_TO_TRADITIONAL_CHARS.items() if k != v
}

# Common Mainland terms -> Natural Taiwan phrasing
MAINLAND_TO_TW_TERMS: Dict[str, str] = {
    "視頻": "影片",
    "软件": "軟體",
    "軟體開發者": "軟體工程師",
    "軟件": "軟體",
    "硬件": "硬體",
    "數據庫": "資料庫",
    "信息": "資訊",
    "默認": "預設",
    "用戶": "使用者",
    "質量": "品質",
    "網絡": "網路",
    "激活": "啟用",
    "屏幕": "螢幕",
    "內存": "記憶體",
    "文件夾": "資料夾",
    "服務器": "伺服器",
    "打印機": "印表機",
    "鼠標": "滑鼠",
    "博主": "創作者 / 部落客",
    "給力": "很強 / 實用",
    "靠譜": "可靠",
    "走心": "用心",
    "立馬": "立刻",
    "反饋": "回饋",
    "接口": "API / 介面",
    "菜單": "選單",
    "登錄": "登入",
    "注冊": "註冊",
    "支持": "支援（視語境判斷）",
    "程序": "程式（若指電腦軟體）",
    "鏈接": "連結",
    "在線": "線上",
    "離線下載": "離線下載",
    "緩存": "快取",
    "代碼": "程式碼",
    "算法": "演算法",
    "高清": "高畫質",
    "設置": "設定",
    "應用程序": "應用程式",
}

# Narrow Mainland terms that are almost always localization issues in zh-TW product/UI prose
STRICT_MAINLAND_TERMS: Dict[str, str] = {
    k: v for k, v in MAINLAND_TO_TW_TERMS.items()
    if k not in ("支持", "程序", "離線下載", "軟件", "硬件", "網絡", "數據庫")
}
# Include traditionalized Mainland vocabulary too
STRICT_MAINLAND_TERMS.update({
    "軟件": "軟體",
    "硬件": "硬體",
    "數據庫": "資料庫",
    "網絡": "網路",
    "信息": "資訊",
    "默認": "預設",
    "用戶": "使用者",
    "質量": "品質",
    "激活": "啟用",
    "屏幕": "螢幕",
    "內存": "記憶體",
    "文件夾": "資料夾",
    "服務器": "伺服器",
    "視頻": "影片",
    "鏈接": "連結",
    "緩存": "快取",
    "代碼": "程式碼",
    "算法": "演算法",
    "登錄": "登入",
    "反饋": "回饋",
    "立馬": "立刻",
    "靠譜": "可靠",
    "設置": "設定",
})


@dataclass
class QAIssue:
    category: str          # simplified_char | mainland_term | punctuation | number_consistency
    severity: str          # high | medium | low
    detail: str
    suggestion: str = ""


@dataclass
class CheckResult:
    passed: bool
    issue_count: int
    simplified_chars: List[str] = field(default_factory=list)
    mainland_terms: List[Tuple[str, str]] = field(default_factory=list)
    punctuation_issues: List[str] = field(default_factory=list)
    number_mismatches: List[str] = field(default_factory=list)
    issues: List[QAIssue] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


CJK_CHAR_RE = r"[\u4e00-\u9fff]"
HALF_WIDTH_PUNCT_IN_CJK_RE = re.compile(
    rf"({CJK_CHAR_RE})([,;:\!\?])|([,;:\!\?])({CJK_CHAR_RE})"
)
NUMBER_TOKEN_RE = re.compile(r"\d+(?:,\d{3})*(?:\.\d+)?%?")


def extract_normalized_numbers(text: str) -> List[str]:
    """Extract normalized numeric tokens (removing commas) for consistency checks."""
    tokens = NUMBER_TOKEN_RE.findall(text)
    return [t.replace(",", "") for t in tokens]


def check_simplified_chars(text: str) -> List[str]:
    found = []
    seen = set()
    for ch in text:
        if ch in SIMPLIFIED_TO_TRADITIONAL_CHARS and ch not in seen:
            seen.add(ch)
            found.append(ch)
    return found


def check_mainland_terms(text: str) -> List[Tuple[str, str]]:
    found = []
    for term, tw in STRICT_MAINLAND_TERMS.items():
        if term in text:
            found.append((term, tw))
    return found


def check_punctuation(text: str) -> List[str]:
    issues = []
    if HALF_WIDTH_PUNCT_IN_CJK_RE.search(text):
        issues.append("中文語句中混用半形標點符號（, ; : ! ?），建議改為全形標點。")
    if re.search(r"[，。；：！？]{2,}", text):
        issues.append("偵測到重複全形標點符號。")
    if re.search(r"[\u4e00-\u9fff]\.(\s|$)", text):
        issues.append("中文句尾使用半形句號 '.'，建議改為全形句號 '。'。")
    if re.search(r"  +", text):
        issues.append("文字中出現連續多個空白。")
    return issues


def check_number_consistency(reference_text: str, response_text: str) -> List[str]:
    """Flag numeric values in reference_text that are missing from response_text."""
    ref_nums = set(extract_normalized_numbers(reference_text))
    resp_nums = set(extract_normalized_numbers(response_text))
    missing = sorted(ref_nums - resp_nums)
    return missing


def inspect_response(
    response_text: str,
    reference_text: Optional[str] = None,
) -> CheckResult:
    """Run all automated zh-TW QA checks on a single AI response."""
    issues: List[QAIssue] = []

    simp = check_simplified_chars(response_text)
    for ch in simp:
        issues.append(
            QAIssue(
                category="simplified_char",
                severity="high",
                detail=f"包含簡體字「{ch}」",
                suggestion=f"改為繁體字「{SIMPLIFIED_TO_TRADITIONAL_CHARS[ch]}」",
            )
        )

    terms = check_mainland_terms(response_text)
    for term, tw in terms:
        issues.append(
            QAIssue(
                category="mainland_term",
                severity="medium",
                detail=f"包含大陸慣用語「{term}」",
                suggestion=f"建議改為台灣慣用語「{tw}」",
            )
        )

    punct = check_punctuation(response_text)
    for msg in punct:
        issues.append(
            QAIssue(
                category="punctuation",
                severity="low",
                detail=msg,
            )
        )

    num_mismatches: List[str] = []
    if reference_text:
        num_mismatches = check_number_consistency(reference_text, response_text)
        for num in num_mismatches:
            issues.append(
                QAIssue(
                    category="number_consistency",
                    severity="high",
                    detail=f"參考事實中的數字「{num}」未出現於回覆中",
                    suggestion="確認是否漏列或誤改數字",
                )
            )

    return CheckResult(
        passed=len(issues) == 0,
        issue_count=len(issues),
        simplified_chars=simp,
        mainland_terms=terms,
        punctuation_issues=punct,
        number_mismatches=num_mismatches,
        issues=issues,
    )
