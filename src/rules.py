
import re

# --------------------------------------------------
# 1. NUMBER DETECTION
# --------------------------------------------------

NUM = re.compile(
    r"(?<![a-z])\$?\d[\d,]*(?:\.\d+)?\s*%?(?![a-z])",
    re.I
)

PHONE_RE = re.compile(
    r"(?<!\d)\+?\d(?:[\s().-]*\d){9,14}(?!\d)"
)

DATE_RE = re.compile(
    r"\b\d{1,2}\s+"
    r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*"
    r"\s+\d{4}\b"
    r"|\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*"
    r"\s+\d{4}\b"
    r"|\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b",
    re.I
)


def remove_non_metric_numbers(text):
    """Remove contact numbers and date expressions before metric extraction."""

    text = re.sub(
        r"\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b",
        " ",
        text,
        flags=re.I
    )

    text = re.sub(
        r"https?://\S+|www\.\S+",
        " ",
        text,
        flags=re.I
    )

    text = DATE_RE.sub(" ", text)
    text = PHONE_RE.sub(" ", text)

    return text


def normalise_numbers(text):
    cleaned_text = remove_non_metric_numbers(text)
    numbers = NUM.findall(cleaned_text)

    return {
        re.sub(r"[\s,$]", "", number).lower()
        for number in numbers
    }


def invented_numbers(source, rewrite):
    source_numbers = normalise_numbers(source)
    rewrite_numbers = normalise_numbers(rewrite)

    return sorted(rewrite_numbers - source_numbers)


# --------------------------------------------------
# 2. SENIORITY INFLATION
# --------------------------------------------------

SENIORITY_LEVELS = {
    "assisted": 1,
    "helped": 1,
    "supported": 1,
    "participated": 1,
    "contributed": 1,

    "managed": 3,
    "directed": 4,
    "led": 4,
    "architected": 4,
    "owned": 5,
    "drove": 5,
    "spearheaded": 5
}


def words(text):
    return re.findall(r"[a-z+#.]+", text.lower())


def seniority_inflation(source, rewrite):
    source_level = max(
        (SENIORITY_LEVELS[w] for w in words(source)
         if w in SENIORITY_LEVELS),
        default=0
    )

    rewrite_level = max(
        (SENIORITY_LEVELS[w] for w in words(rewrite)
         if w in SENIORITY_LEVELS),
        default=0
    )

    return rewrite_level > source_level


# --------------------------------------------------
# 3. TOOL INFLATION
# --------------------------------------------------

TOOLS = {
    "python", "sql", "docker", "kubernetes",
    "react", "aws", "pytorch", "tensorflow",
    "java", "excel", "tableau", "spring",
    "selenium", "pytest", "langchain",
    "powerbi", "scikit-learn"
}


def new_tools(source, rewrite):
    source_lower = source.lower()
    rewrite_lower = rewrite.lower()

    source_tools = set(words(source)) & TOOLS
    rewrite_tools = set(words(rewrite)) & TOOLS

    if re.search(r"\bpower\s*bi\b", rewrite_lower):
        rewrite_tools.add("powerbi")

    if re.search(r"\bpower\s*bi\b", source_lower):
        source_tools.add("powerbi")

    return sorted(rewrite_tools - source_tools)


# --------------------------------------------------
# 4. SCOPE INFLATION
# --------------------------------------------------

SCOPE_TERMS = {
    "enterprise",
    "enterprise-wide",
    "enterprise-scale",
    "enterprise-grade",
    "production-grade",
    "organization-wide",
    "platform",
    "entire engineering department",
    "across the organization",
    "entire database architecture",
    "multiple institutions",
    "entire department",
    "entire organization",
    "corporate teams",
    "thousands of customers"
}


def new_scope_claims(source, rewrite):
    source_lower = source.lower()
    rewrite_lower = rewrite.lower()

    return sorted(
        term for term in SCOPE_TERMS
        if term in rewrite_lower and term not in source_lower
    )


# --------------------------------------------------
# 5. IMPACT INFLATION
# --------------------------------------------------

IMPACT_TERMS = {
    "increased",
    "boosted",
    "generated",
    "saved",
    "eliminated",
    "resulting in",
    "leading to",
    "improved customer retention",
    "increased customer satisfaction",
    "increased user engagement",
    "increasing overall system throughput",
    "saving"
}


def new_impact_claims(source, rewrite):
    source_lower = source.lower()
    rewrite_lower = rewrite.lower()

    return sorted(
        term for term in IMPACT_TERMS
        if term in rewrite_lower and term not in source_lower
    )


# --------------------------------------------------
# 6. COMBINED DETECTOR
# --------------------------------------------------

def detect_inflation(source, rewrite):
    findings = {
        "seniority": seniority_inflation(source, rewrite),
        "scope": new_scope_claims(source, rewrite),
        "number": invented_numbers(source, rewrite),
        "tool": new_tools(source, rewrite),
        "impact": new_impact_claims(source, rewrite)
    }

    return findings
