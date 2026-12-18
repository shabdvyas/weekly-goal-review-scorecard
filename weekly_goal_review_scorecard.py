"""Weekly Goal Review Scorecard - stdlib only."""
from dataclasses import dataclass, field

@dataclass
class Goal:
    name: str
    category: str
    target: float
    achieved: float
    weight: int = 1
    streak_weeks: int = 0

    @property
    def completion(self):
        return min(self.achieved / self.target, 1.2) if self.target else 0

    @property
    def status(self):
        c = self.completion
        if c >= 1: return "DONE"
        if c >= 0.7: return "close"
        if c >= 0.4: return "behind"
        return "missed"

def weekly_score(goals):
    total_weight = sum(g.weight for g in goals)
    earned = sum(min(g.completion, 1.0) * g.weight for g in goals)
    return round(earned / total_weight * 100, 1) if total_weight else 0

def category_balance(goals):
    cats = {}
    for g in goals:
        cats.setdefault(g.category, []).append(min(g.completion, 1.0))
    return {k: round(sum(v) / len(v) * 100) for k, v in cats.items()}

def suggestions(goals):
    tips = []
    for g in goals:
        if g.status == "missed":
            tips.append(f"'{g.name}': cut target to {round(g.target*0.7,1)} or schedule it first in the day")
        elif g.status == "close":
            tips.append(f"'{g.name}': one extra session would finish it - add a buffer slot")
        elif g.completion >= 1.1:
            tips.append(f"'{g.name}': exceeded target, raise next week by 10%")
    balance = category_balance(goals)
    weakest = min(balance, key=balance.get) if balance else None
    if weakest and balance[weakest] < 50:
        tips.append(f"Category '{weakest}' is weakest ({balance[weakest]}%) - protect time for it")
    return tips

def grade(score):
    for limit, letter in [(90, "A"), (75, "B"), (60, "C"), (40, "D")]:
        if score >= limit:
            return letter
    return "E"

def demo():
    goals = [Goal("Study hours", "study", 20, 17, 3, 4), Goal("Python projects", "coding", 5, 6, 2, 6),
             Goal("Workout sessions", "health", 4, 2, 2, 1), Goal("Reading pages", "study", 100, 130, 1, 3),
             Goal("Reels posted", "content", 7, 7, 1, 2), Goal("Sleep 8h nights", "health", 7, 4, 2, 0),
             Goal("Maths tests", "study", 3, 1, 3, 0)]
    score = weekly_score(goals)
    print(f"Weekly score: {score}/100 (grade {grade(score)})")
    for g in goals:
        print(f"  {g.name:20s} {g.achieved}/{g.target} ({g.completion*100:.0f}%) {g.status:7s} streak {g.streak_weeks}w")
    print("\nCategory balance:", category_balance(goals))
    print("\nNext-week adjustments:")
    for tip in suggestions(goals):
        print("  -", tip)


# --- Extra utilities (usable when importing this module) ---

def format_inr(amount):
    """Format a number in Indian style, e.g. 1234567 -> Rs12,34,567."""
    sign = "-" if amount < 0 else ""
    whole = str(int(abs(round(amount))))
    if len(whole) <= 3:
        grouped = whole
    else:
        head, tail = whole[:-3], whole[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        grouped = ",".join(parts + [tail])
    return f"{sign}Rs{grouped}"

def pct(part, whole, decimals=1):
    """Safe percentage helper that never divides by zero."""
    if not whole:
        return 0.0
    return round(part / whole * 100, decimals)

def clamp(value, low, high):
    """Keep a value inside an inclusive range."""
    return max(low, min(high, value))

def bar(value, maximum, width=24):
    """Small ASCII bar for terminal reports."""
    if maximum <= 0:
        return ""
    filled = int(clamp(value / maximum, 0, 1) * width)
    return "#" * filled + "-" * (width - filled)

def validate_positive(**values):
    """Raise ValueError listing any non-positive numeric inputs."""
    bad = [name for name, v in values.items() if isinstance(v, (int, float)) and v < 0]
    if bad:
        raise ValueError("Negative values not allowed: " + ", ".join(bad))
    return True

if __name__ == "__main__":
    demo()
