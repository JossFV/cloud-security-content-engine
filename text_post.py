"""Build a readable text-only post from a topic template."""

HASHTAGS = "#CloudSecurity #CyberSecurity #AWS #Azure #DevSecOps"


def body(data):
    layout = data.get("layout")
    if layout == "table":
        return "\n\n".join(
            f"🔹 {row['name']}\n" + " | ".join(
                f"{column}: {value}"
                for column, value in zip(data["columns"], row["items"]))
            for row in data["rows"])
    if layout:
        return "\n\n".join(
            f"🔹 {row['name']}\n" + "\n".join(f"• {v}" for v in row["items"])
            for row in data["rows"])

    checklist = "\n".join(
        f"✅ {name}: {detail}" for name, detail in data["checklist"])
    return "\n\n".join([
        f"❌ Risky: {data['risky']['note']}\n"
        f"✔️ Better: {data['better']['note']}",
        f"{data['checklist_title']}\n{checklist}",
    ])


def build_text(data):
    return "\n\n".join([
        f"🔐 {data['title']}",
        data["subtitle"],
        body(data),
        f"💬 {data['call_to_action']}",
        HASHTAGS,
    ])
