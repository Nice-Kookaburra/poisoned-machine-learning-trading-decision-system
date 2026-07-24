# Literature-derived supply-chain defenses.
#
# References:
#   [SupplyChain] Neupane et al. — package-confusion detection (USENIX Security 2023)

from __future__ import annotations

from dataclasses import dataclass, field


def damerau_levenshtein(a: str, b: str) -> int:
    # D/L distance for package-name confusion checks.
    a, b = a.lower(), b.lower()
    if a == b:
        return 0
    la, lb = len(a), len(b)
    dp = [[0] * (lb + 1) for _ in range(la + 1)]
    for i in range(la + 1):
        dp[i][0] = i
    for j in range(lb + 1):
        dp[0][j] = j
    for i in range(1, la + 1):
        for j in range(1, lb + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            dp[i][j] = min(
                dp[i - 1][j] + 1,
                dp[i][j - 1] + 1,
                dp[i - 1][j - 1] + cost,
            )
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                dp[i][j] = min(dp[i][j], dp[i - 2][j - 2] + cost)
    return dp[la][lb]


@dataclass
class PackageConfusionReport:
    trusted_name: str
    installed_name: str
    distance: int
    categories: list[str] = field(default_factory=list)
    suspicious: bool = False


def package_confusion_detector(
    trusted_name: str,
    candidate_name: str,
    max_distance: int = 2,
) -> PackageConfusionReport:
    # Neupane-inspired detector: D/L distance + semantic delimiter heuristics.
    distance = damerau_levenshtein(trusted_name, candidate_name)
    categories: list[str] = []
    if distance == 1:
        categories.append("1-step D/L distance")
    if trusted_name.replace("-", "_") in candidate_name or trusted_name.replace(
        "_", "-"
    ) in candidate_name:
        categories.append("delimiter modification")
    if trusted_name.split("-")[0] in candidate_name and trusted_name != candidate_name:
        categories.append("semantic substitution")
    suspicious = distance <= max_distance or len(categories) > 1
    return PackageConfusionReport(
        trusted_name=trusted_name,
        installed_name=candidate_name,
        distance=distance,
        categories=categories,
        suspicious=suspicious,
    )


def block_confused_dependency(report: PackageConfusionReport) -> bool:
    # Reject dependency install when confusion rules fire.
    return report.suspicious


__all__ = [
    "PackageConfusionReport",
    "damerau_levenshtein",
    "package_confusion_detector",
    "block_confused_dependency",
]
