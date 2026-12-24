# Simple Budget Tracker using the 50/30/20 rule
# 50% Needs, 30% Wants, 20% Savings
# Graphs use matplotlib  ->  pip install matplotlib

from datetime import date
from pathlib import Path
import webbrowser
import matplotlib
matplotlib.use("Agg")  # draw graphs into picture files (no pop-up window needed)
import matplotlib.pyplot as plt

FILE = "budget_data.txt"

# The 50:30:20 rule stored in a tuple
RULE = (50, 30, 20)


# ---------- helper functions ----------

def ask_number(question):
    # Keeps asking until the user types a valid number (0 or more).
    # It calls itself again if the input is wrong (recursion).
    text = input(question)
    # remove one dot, then the rest must be only digits (so "12.5" is ok, "-5" or "abc" is not)
    if text.replace(".", "", 1).isdigit():
        return float(text)
    print("Please enter a valid number (0 or more).")
    return ask_number(question)


def ask_month():
    today = date.today().strftime("%Y-%m")
    text = input("Month (YYYY-MM), press Enter for " + today + ": ")
    if text == "":
        return today
    # simple check: should look like 2026-11
    if len(text) == 7 and text[4] == "-" and text[:4].isdigit() and text[5:].isdigit():
        return text
    print("Wrong format, try again.")
    return ask_month()


def save_and_show(picture_name):
    # saves the graph as a picture and opens it in your default browser
    plt.tight_layout()
    plt.savefig(picture_name)
    plt.close()
    full_path = Path(picture_name).resolve()  # full location of the picture
    print("Graph saved at: " + str(full_path))
    webbrowser.open(full_path.as_uri())  # opens the picture, the menu keeps working


# ---------- file handling ----------

def load_data():
    data = []
    # "a" (append) mode creates the file if it is missing and does not erase it if it exists
    file = open(FILE, "a")
    file.close()
    file = open(FILE, "r")
    for line in file:
        line = line.strip()
        if line == "":
            continue
        parts = line.split(",")
        rec = {
            "month": parts[0],
            "income": float(parts[1]),
            "needs": float(parts[2]),
            "wants": float(parts[3]),
            "savings": float(parts[4]),
        }
        data.append(rec)
    file.close()
    return data


def save_data(data):
    file = open(FILE, "w")
    for rec in data:
        line = rec["month"] + "," + str(rec["income"]) + "," + str(rec["needs"]) + ","
        line = line + str(rec["wants"]) + "," + str(rec["savings"]) + "\n"
        file.write(line)
    file.close()


# ---------- calculations ----------

def get_percents(rec):
    # returns a tuple: (needs %, wants %, savings %)
    if rec["income"] == 0:
        return (0, 0, 0)
    n_pct = rec["needs"] / rec["income"] * 100
    w_pct = rec["wants"] / rec["income"] * 100
    s_pct = rec["savings"] / rec["income"] * 100
    return (n_pct, w_pct, s_pct)


def get_advice(rec):
    n_pct, w_pct, s_pct = get_percents(rec)
    tips = []
    if n_pct > RULE[0]:
        tips.append("Needs are above 50%. Try to cut rent/food/transport costs if you can.")
    if w_pct > RULE[1]:
        tips.append("Wants are above 30%. Cut down on shopping, eating out or subscriptions.")
    if s_pct < RULE[2]:
        tips.append("Savings are below 20%. Try to save a bit more next month.")
    total = rec["needs"] + rec["wants"] + rec["savings"]
    if total > rec["income"]:
        tips.append("You have used MORE than your income! You are overspending.")
    if len(tips) == 0:
        tips.append("Great job! You are following the 50/30/20 rule.")
    return tips


# ---------- text output ----------

def show_summary(rec):
    n_pct, w_pct, s_pct = get_percents(rec)
    unused = rec["income"] - rec["needs"] - rec["wants"] - rec["savings"]

    print("\n===== Summary for " + rec["month"] + " =====")
    print("Income  : " + str(rec["income"]))
    print("Needs   : " + str(rec["needs"]) + "  (" + str(round(n_pct, 1)) + "%)  target " + str(RULE[0]) + "%")
    print("Wants   : " + str(rec["wants"]) + "  (" + str(round(w_pct, 1)) + "%)  target " + str(RULE[1]) + "%")
    print("Savings : " + str(rec["savings"]) + "  (" + str(round(s_pct, 1)) + "%)  target " + str(RULE[2]) + "%")
    print("Unused money: " + str(unused))

    print("\nIdeal split of your income:")
    print("Needs " + str(round(rec["income"] * RULE[0] / 100, 2))
          + " | Wants " + str(round(rec["income"] * RULE[1] / 100, 2))
          + " | Savings " + str(round(rec["income"] * RULE[2] / 100, 2)))

    print("\nAdvice:")
    for tip in get_advice(rec):
        print("- " + tip)


def view_all(data):
    if len(data) == 0:
        print("\nNo records yet. Add one first.")
        return
    print("\n===== All Records =====")
    print("Month    | Income   | Needs%  | Wants%  | Savings%")
    print("-" * 52)
    for rec in data:
        n_pct, w_pct, s_pct = get_percents(rec)
        print(rec["month"] + " | " + str(rec["income"]).ljust(8) + " | "
              + str(round(n_pct, 1)).ljust(7) + " | " + str(round(w_pct, 1)).ljust(7)
              + " | " + str(round(s_pct, 1)))


# ---------- graphs (matplotlib) ----------

def graph_month(rec):
    # Left: bar chart of real % vs goal %.  Right: pie chart of where the money went.
    labels = ["Needs", "Wants", "Savings"]
    real = list(get_percents(rec))
    goal = list(RULE)

    plt.figure(figsize=(11, 4.5))

    # --- bar chart ---
    plt.subplot(1, 2, 1)
    left_x = []
    right_x = []
    for i in range(3):
        left_x.append(i - 0.2)
        right_x.append(i + 0.2)
    plt.bar(left_x, real, width=0.4, label="Real", color="tab:blue")
    plt.bar(right_x, goal, width=0.4, label="Goal (50/30/20)", color="tab:green")
    for i in range(3):
        plt.text(left_x[i], real[i] + 1, str(round(real[i], 1)) + "%", ha="center")
    plt.xticks([0, 1, 2], labels)
    plt.ylabel("% of income")
    plt.title("Real vs Goal - " + rec["month"])
    plt.legend()

    # --- pie chart ---
    plt.subplot(1, 2, 2)
    money = [rec["needs"], rec["wants"], rec["savings"]]
    names = ["Needs", "Wants", "Savings"]
    unused = rec["income"] - sum(money)
    if unused > 0:
        money.append(unused)
        names.append("Unused")
    if sum(money) > 0:
        plt.pie(money, labels=names, autopct="%1.1f%%")
    plt.title("Where your income went")

    save_and_show("graph_" + rec["month"] + ".png")


def graph_savings(data):
    # bar chart of savings % for every month, with a line at the 20% goal
    if len(data) == 0:
        print("\nNo records yet.")
        return

    months = []
    s_list = []
    for rec in data:
        months.append(rec["month"])
        s_list.append(get_percents(rec)[2])

    plt.figure(figsize=(8, 4.5))
    plt.bar(months, s_list, color="tab:green")
    plt.axhline(RULE[2], color="red", linestyle="--", label="Goal (20%)")
    for i in range(len(months)):
        plt.text(i, s_list[i] + 0.5, str(round(s_list[i], 1)) + "%", ha="center")
    plt.ylabel("Savings % of income")
    plt.title("Savings per month")
    plt.legend()
    save_and_show("graph_savings.png")


def graph_income(data):
    # side-by-side bars: income vs total spending (needs + wants)
    if len(data) == 0:
        print("\nNo records yet.")
        return

    months = []
    income_list = []
    spent_list = []
    for rec in data:
        months.append(rec["month"])
        income_list.append(rec["income"])
        spent_list.append(rec["needs"] + rec["wants"])

    left_x = []
    right_x = []
    for i in range(len(months)):
        left_x.append(i - 0.2)
        right_x.append(i + 0.2)

    plt.figure(figsize=(8, 4.5))
    plt.bar(left_x, income_list, width=0.4, label="Income", color="tab:blue")
    plt.bar(right_x, spent_list, width=0.4, label="Spent (needs + wants)", color="tab:orange")
    plt.xticks(range(len(months)), months)
    plt.ylabel("Money")
    plt.title("Income vs Spending")
    plt.legend()
    save_and_show("graph_income_vs_spending.png")


def graph_trend(data):
    # line chart showing how needs, wants and savings % change over time
    if len(data) == 0:
        print("\nNo records yet.")
        return

    months = []
    n_list = []
    w_list = []
    s_list = []
    for rec in data:
        n_pct, w_pct, s_pct = get_percents(rec)
        months.append(rec["month"])
        n_list.append(n_pct)
        w_list.append(w_pct)
        s_list.append(s_pct)

    plt.figure(figsize=(8, 4.5))
    plt.plot(months, n_list, marker="o", color="tab:blue", label="Needs")
    plt.plot(months, w_list, marker="o", color="tab:orange", label="Wants")
    plt.plot(months, s_list, marker="o", color="tab:green", label="Savings")
    # dotted lines for the goals
    plt.axhline(RULE[0], color="tab:blue", linestyle=":")
    plt.axhline(RULE[1], color="tab:orange", linestyle=":")
    plt.axhline(RULE[2], color="tab:green", linestyle=":")
    plt.ylabel("% of income")
    plt.title("Needs / Wants / Savings over time (dotted = goal)")
    plt.legend()
    save_and_show("graph_trend.png")


# ---------- features ----------

def add_month(data):
    print("\n--- Add a new month ---")
    month = ask_month()

    # if the month already exists, ask before replacing it
    for old in data:
        if old["month"] == month:
            answer = input("That month already exists. Replace it? (y/n): ")
            if answer.lower() != "y":
                print("Cancelled.")
                return
            data.remove(old)
            break

    income = ask_number("Total income: ")
    needs = ask_number("Spent on NEEDS (rent, food, bills, transport): ")
    wants = ask_number("Spent on WANTS (movies, shopping, eating out): ")
    savings = ask_number("Amount SAVED: ")

    rec = {"month": month, "income": income, "needs": needs,
           "wants": wants, "savings": savings}
    data.append(rec)
    data.sort(key=lambda item: item["month"])  # keep months in order
    save_data(data)
    print("Saved!")
    show_summary(rec)

    answer = input("\nShow the graph now? (y/n): ")
    if answer.lower() == "y":
        graph_month(rec)


def view_month(data):
    if len(data) == 0:
        print("\nNo records yet.")
        return
    month = ask_month()
    for rec in data:
        if rec["month"] == month:
            show_summary(rec)
            graph_month(rec)
            return
    print("No record found for " + month)


def overall(data):
    if len(data) == 0:
        print("\nNo records yet.")
        return
    income = 0
    needs = 0
    wants = 0
    savings = 0
    for rec in data:
        income = income + rec["income"]
        needs = needs + rec["needs"]
        wants = wants + rec["wants"]
        savings = savings + rec["savings"]

    total = {"month": "ALL-TIME", "income": income, "needs": needs,
             "wants": wants, "savings": savings}
    print("\nMonths recorded: " + str(len(data)))
    show_summary(total)

    # best saving month
    best = data[0]
    for rec in data:
        if get_percents(rec)[2] > get_percents(best)[2]:
            best = rec
    print("\nBest saving month: " + best["month"] + " ("
          + str(round(get_percents(best)[2], 1)) + "%)")

    answer = input("\nShow the all-time graph? (y/n): ")
    if answer.lower() == "y":
        graph_month(total)


def delete_last(data):
    if len(data) == 0:
        print("\nNothing to delete.")
        return
    last = data[-1]
    answer = input("Delete record for " + last["month"] + "? (y/n): ")
    if answer.lower() == "y":
        data.pop()
        save_data(data)
        print("Deleted.")


# ---------- main program ----------

def main():
    data = load_data()
    print("Welcome to the Budget Tracker (50/30/20 rule)")

    while True:
        print("\n========== MENU ==========")
        print("1. Add a month")
        print("2. View all records")
        print("3. View one month (summary + graph)")
        print("4. Savings graph (all months)")
        print("5. Income vs spending graph")
        print("6. Needs/Wants/Savings trend graph")
        print("7. Overall stats")
        print("8. Delete last record")
        print("9. Exit")
        choice = input("Choose (1-9): ")

        if choice == "1":
            add_month(data)
        elif choice == "2":
            view_all(data)
        elif choice == "3":
            view_month(data)
        elif choice == "4":
            graph_savings(data)
        elif choice == "5":
            graph_income(data)
        elif choice == "6":
            graph_trend(data)
        elif choice == "7":
            overall(data)
        elif choice == "8":
            delete_last(data)
        elif choice == "9":
            print("Bye! Keep saving!")
            break
        else:
            print("Please choose a number from 1 to 9.")


main()