import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


def duration(beginning, duration=None):
    return (beginning - 1) / 12.0 + (0 if duration is None else duration / 12.0)

# Function to check if two projects overlap
def overlap(a, b):
    return not (a["end"] <= b["start"] or b["end"] <= a["start"])

def split(df):
    groups = []
    for _, row in df.iterrows():
        row_df = pd.DataFrame([row])  # convert row to DataFrame
        placed = False
        for i, g in enumerate(groups):
            if all(not overlap(row, other) for _, other in g.iterrows()):
                groups[i] = pd.concat([g, row_df], ignore_index=True)  # concat instead of .loc
                placed = True
                break
        if not placed:
            groups.append(row_df)
    return groups

def flatten_splits(dfs):
    result = []
    for color, df in dfs:
        groups = split(df)
        result.extend([(color, x) for x in groups])  # flatten
    return result


df = pd.read_excel("/home/export.xlsx")
df = df.sort_values(by=["Topic", "PubType"], ascending=[True, True])
df = df.reset_index(drop=True)
df = df.rename(columns={
    "Titolo": "title",
    "Data pubblicazione": "year",
    "Tipologia": "venue"
})

topics = df["Topic"].unique()

for topic in topics:
    print("\n--- " + topic)
    print(df[df["Topic"] == topic].groupby("PubType").size().to_markdown())


def debug(x):
    return True if (x is None or not isinstance(x, str)) else (("Italian" not in x) and ("Symposium" not in x))

df = df[df["Book"].apply(lambda x: debug(x))]  # keep only rows where year is a number
df = df[df["title"].apply(lambda x: "DATAPLAT" not in x)]  # keep only rows where year is a number
df = df[df["year"] >= 2018]  # keep only rows where year is a number
df["topic"] = ""
df["start"] = df["year"]
df["end"] = df["year"] + duration(1, 12)

# -----------------------
# Example contracts data
# -----------------------
contracts = [
    # {"name": "AdR",     "start": 2017 + duration(1),        "end": 2017 + duration(1, 11)},
    {"name": "Ph.D.",   "start": 2017 + duration(1, 11),    "end": 2021 + duration(1, 12)},
    {"name": "AdR",     "start": 2022 + duration(1) ,       "end": 2023 + duration(1, 3)},
    {"name": "RTD-A",   "start": 2023 + duration(1, 3),     "end": 2026 + duration(1, 2)},
]
contracts_df = pd.DataFrame(contracts)

# -----------------------
# Example international data
# -----------------------
int = [
    {"name": "UTours (Invited Prof.)",          "start": 2024 + duration(1),    "end": 2024 + duration(4)},
    {"name": "UTours (Teaching)",               "start": 2023 + duration(1, 3), "end": 2023 + duration(1, 4)},
    {"name": "UQueensland",                     "start": 2019 + duration(11),   "end": 2021 + duration(1, 3)},
]
int_df = pd.DataFrame(int)

projects = [
    {"name": "Agro.Big.Data.Science (Regional)",    "start": 2019 + duration(1, 7),     "end": 2022 + duration(1, 3)},
    {"name": "WeLASER (European)",                  "start": 2020 + duration(1, 10),    "end": 2023 + duration(1, 3)},
    {"name": "PNRR Agritech (European)",            "start": 2023 + duration(1, 3),     "end": 2026 + duration(1, 2)},
    {"name": "(New!) Global South",                 "start": 2025 + duration(1, 9),     "end": 2026 + duration(1, 12)},
]
projects_df = pd.DataFrame(projects)


commissioned = [
    {"name": "Agrintesa",                       "start": 2024 + duration(1),     "end": 2025 + duration(1, 12)},
    {"name": "Agrintesa",                       "start": 2022 + duration(1),     "end": 2023 + duration(1, 12)},
    {"name": "F.In.A.F.",                       "start": 2024 + duration(1),     "end": 2026 + duration(1, 12)},
    {"name": "CRPV",                            "start": 2020 + duration(1, 6),  "end": 2020 + duration(1, 9)},
    {"name": "Onit",                            "start": 2020 + duration(1),     "end": 2020 + duration(1, 12)},
    {"name": "SYLLA",                           "start": 2018 + duration(7),     "end": 2019 + duration(1, 9)},
    {"name": "SOILMEC",                         "start": 2025 + duration(1),     "end": 2026 + duration(1, 12)},
]
commissioned_df = pd.DataFrame(commissioned)


def chart_setup():
    # -----------------------
    # Formatting
    # -----------------------
    plt.yticks([])
    plt.xlim([2018, 2026])
    plt.xlabel("Year")

    # Remove title
    plt.title("")

    # Hide all spines except bottom
    for spine in ["left", "right", "top"]:
        plt.gca().spines[spine].set_visible(False)
    plt.gca().spines["bottom"].set_color("black")

    plt.tight_layout()


def wrap_text(text, max_len=36):
    """
    Wrap text so that each line contains as many words as possible
    without exceeding max_len characters.
    """
    words = text.split()
    lines = []
    current_line = []

    for word in words:
        # check if adding this word would exceed max_len
        if current_line:
            prospective_line = " ".join(current_line + [word])
        else:
            prospective_line = word
        if len(prospective_line) <= max_len:
            current_line.append(word)
        else:
            # line full, start a new one
            lines.append(" ".join(current_line))
            current_line = [word]
    # add the last line
    if current_line:
        lines.append(" ".join(current_line))
    return "\n".join(lines)


def plot_df(df, color, y_delta=0, bar_height=0.2):
    for i, row in df.iterrows():
        y_pos = -0.3 - y_delta # - i*(bar_height+0.1)
        width = row["end"] - row["start"]
        # Draw the bar
        plt.barh(y=y_pos, width=width, left=row["start"], height=bar_height, color=color, alpha=0.7, edgecolor='black',)
        # Add text inside the bar
        plt.text(row["start"] + width/2, y_pos, row["name"], ha="center", va="center", color="black", fontsize=9, fontweight="bold")

def plot_papers():
    # -----------------------
    # Plot papers timeline
    # -----------------------
    marker_map = {
        "Conference": "s",  # square
        "Journal": "o",     # circle
        "Patent": "*"       # star
    }

    topics = df["Topic"].unique()
    colors = df["PubType"].unique()
    palette = sns.color_palette("tab10", n_colors=len(colors))
    color_map = dict(zip(colors, palette))
    bar_height = 0.2

    for topic in topics:
        plt.figure(figsize=(16, 4))
        y = 0

        for group_df in split(df[df["Topic"] == topic]):
            for i, row in group_df.iterrows():
                marker = marker_map.get(row["PubType"], "o")
                # color = color_map.get(row["Topic"], "gray")
                color = color_map.get(row["PubType"], "gray")
                x = row["year"]
                plt.scatter(x, y, marker=marker, color=color, s=120 if row.get("PubType") != "Patent" else 280, edgecolor="black", zorder=3)
                if "AWARD" in row.get("title", "").upper() or row.get("PubType", "").lower() == "patent":
                    text_color = "red"
                else:
                    text_color = "black"
                if row["PubType"] == "Journal":
                    text = wrap_text(f"[{row.get('Acronym','')} {row.get('Rank','')}] " + row["title"])
                elif row["PubType"] == "Conference":
                    text = wrap_text(f"[{row.get('Acronym','')}] " + row["title"])
                else:
                    text = wrap_text("[Patent] " + row["title"])
                plt.text(x, y + 0.05, text, rotation=0, ha="right", fontsize=8, zorder=4, color=text_color, fontweight="bold" if row.get("Selected") == "x" else "normal")
            y += 0.3
        chart_setup()
        plot_df(contracts_df, "tab:blue", y_delta=0, bar_height=bar_height)
        # create a legend manually for markers
        from matplotlib.lines import Line2D
        # Legend for PubType (markers)
        marker_legend = [
            Line2D([0], [0], marker=marker_map.get(x, "o"), color="w", label=x, markerfacecolor=color_map.get(x, "gray"), markersize=10, markeredgecolor="black") for x in colors
        ]
        # Legend for Topic (colors)
        topic_legend = [
            Line2D([0], [0], marker=marker_map.get(x, "o"), color=color, label=topic, markersize=10, linestyle="")
            for topic, color in color_map.items()
        ]
        # Add PubType legend
        legend1 = plt.legend(handles=marker_legend, ncol=3, title="Venue", loc="upper left")
        # Add Topic legend below the first one
        plt.gca().add_artist(legend1)  # keep first legend
        plt.xlim([2018.9, 2025.2])
        plt.ylim([-0.4, 1.5])
        # plt.legend(handles=topic_legend, title="Topic", loc="upper left", bbox_to_anchor=(0.1, 1))
        plt.savefig(f"/home/imgs/research_timeline_papers_{topic}.svg", bbox_inches="tight")
        plt.savefig(f"/home/imgs/research_timeline_papers_{topic}.pdf", bbox_inches="tight")

def plot_projects():
    plt.figure(figsize=(16, 3.5))
    bar_height = 0.2
    y_delta = 0
    for color, df in flatten_splits([("tab:blue", contracts_df), ("tab:orange", int_df), ("tab:green", projects_df), ("tab:red", commissioned_df)]):
        plot_df(df, color, y_delta, bar_height)
        y_delta += bar_height + 0.05

    chart_setup()
    plt.xlim([2018, 2026.2])
    from matplotlib.patches import Patch
    # Create a legend with colored bars
    legend_elements = [
        Patch(facecolor="tab:blue", edgecolor="black", label="Education"),
        Patch(facecolor="tab:orange", edgecolor="black", label="Int. experience"),
        Patch(facecolor="tab:green", edgecolor="black", label="Research proj."),
        Patch(facecolor="tab:red", edgecolor="black", label="Commissioned")
    ]

    # plt.legend(handles=legend_elements)#, title="Legend", loc="upper right")
    plt.legend(handles=legend_elements, loc="upper right", bbox_to_anchor=(0.11, 0.8))

    plt.savefig("/home/imgs/research_timeline_projects.svg", bbox_inches="tight")
    plt.savefig("/home/imgs/research_timeline_projects.pdf", bbox_inches="tight")

plot_papers()
plot_projects()

