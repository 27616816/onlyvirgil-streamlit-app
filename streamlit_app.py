import streamlit as st
import json
import datetime
import math
import matplotlib.pyplot as plt

# === PASSWORD PROTECTION ===
PASSWORD = "Goddoesitall16####"
KILLSWITCH = "donthackme.X"

st.set_page_config(page_title="OnlyVirgil Unified App", layout="centered")
st.title("⚽ OnlyVirgil Unified Prediction App")

# === AUTHENTICATION ===
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    password = st.text_input("Enter password:", type="password")
    if password == PASSWORD:
        st.success("Access granted")
        st.session_state.authenticated = True
    elif password != "":
        st.error("Access denied")
    st.stop()

if KILLSWITCH != "donthackme.X":
    st.error("Killswitch triggered! Access blocked.")
    st.stop()

# === INPUT SECTION ===
st.header("Match Info")
team_a = st.text_input("Team A Name")
team_b = st.text_input("Team B Name")
match_type = st.selectbox("Match Type", ["League", "Friendly", "Final", "Cup", "Other"])
user_pick = st.text_input("Your Betting Pick (e.g. Team A to win, Over 2.5)")

match_time = st.date_input("Match Date")

# === SCORE INPUT ===
st.subheader("📊 Previous Match Scores")
num_a = st.number_input(f"Number of previous matches for {team_a}", min_value=1, value=5, step=1)
team_a_scores = [st.number_input(f"{team_a} Goals - Match {i+1}", min_value=0, step=1, key=f"a{i}") for i in range(num_a)]
avg_a = sum(team_a_scores) / num_a if num_a else 0

num_b = st.number_input(f"Number of previous matches for {team_b}", min_value=1, value=5, step=1)
team_b_scores = [st.number_input(f"{team_b} Goals - Match {i+1}", min_value=0, step=1, key=f"b{i}") for i in range(num_b)]
avg_b = sum(team_b_scores) / num_b if num_b else 0

st.subheader("🔁 Head-to-Head Scores")
h2h_count = st.number_input("Number of Head-to-Head Matches", min_value=1, value=3, step=1)
teama_h2h = [st.number_input(f"Match {i+1} - {team_a} Goals", min_value=0, step=1, key=f"h2ha{i}") for i in range(h2h_count)]
teamb_h2h = [st.number_input(f"Match {i+1} - {team_b} Goals", min_value=0, step=1, key=f"h2hb{i}") for i in range(h2h_count)]

avg_a_conceded = sum(teamb_h2h) / h2h_count if h2h_count else 0
avg_b_conceded = sum(teama_h2h) / h2h_count if h2h_count else 0

a_expected = (avg_a + avg_b_conceded) / 2
b_expected = (avg_b + avg_a_conceded) / 2

# === RISK METER ENGINE ===
def calculate_confidence():
    form_score = sum([1 for x in team_a_scores if x > 1]) - sum([1 for x in team_b_scores if x > 1])
    avg_goal_diff = abs(avg_a - avg_b)
    h2h_bonus = sum([1 for a, b in zip(teama_h2h, teamb_h2h) if a > b])
    confidence = 70 + form_score * 3 + avg_goal_diff * 2 + h2h_bonus * 2
    return min(max(int(confidence), 30), 99)

confidence = calculate_confidence()

# === ONLYVIRGIL FORMULA (SIMPLIFIED 20D ENGINE) ===
def sigmoid(x):
    return 1 / (1 + math.exp(-x))

def onlyvirgil_20d():
    alpha = 0.2
    others = 0.8 / 19
    weights = [alpha] + [others] * 19
    factors = [0.85, 0.75, 0.70, 0.65, 0.60, 0.55, 0.50, 0.45, 0.55, 0.65,
               0.50, 0.65, 0.60, 0.55, 0.50, 0.45, 0.65, 0.70, 0.55, 0.50]
    base = sum([w * f for w, f in zip(weights, factors)])
    return round(sigmoid(base) * 100, 2)

probability = onlyvirgil_20d()

# === ADVISORY LOGIC ===
total_avg_goals = avg_a + avg_b
if total_avg_goals >= 2.8:
    advisory = "🔼 Consider Over 2.5 or BTTS"
elif total_avg_goals <= 1.4:
    advisory = "🔽 Consider Under 2.5 or Clean Sheet"
else:
    advisory = "⚖️ Balanced market — consider Team Totals or Double Chance"

# === OUTPUT ===
st.subheader("📈 Prediction Results")
st.markdown(f"**{team_a} Expected Goals:** {a_expected:.2f}")
st.markdown(f"**{team_b} Expected Goals:** {b_expected:.2f}")
st.markdown(f"**RiskMeter Confidence:** {confidence}%")
st.markdown(f"**OnlyVirgil Win Probability:** {probability}%")
st.markdown(f"**Advisory Pick:** {advisory}")

# === GOAL TREND CHART ===
st.subheader("📊 Goal Trends")
fig, ax = plt.subplots()
ax.plot(range(1, num_a+1), team_a_scores, label=team_a, marker='o')
ax.plot(range(1, num_b+1), team_b_scores, label=team_b, marker='o')
ax.set_title("Goals Scored in Last Matches")
ax.set_xlabel("Match Number")
ax.set_ylabel("Goals")
ax.legend()
st.pyplot(fig)

# === SAVE TO JSON ===
if st.button("💾 Save Prediction to JSON"):
    output = {
        "match_info": {
            "team_a": team_a,
            "team_b": team_b,
            "match_type": match_type,
            "match_date": str(match_time),
            "user_pick": user_pick
        },
        "stats": {
            "team_a_goals": team_a_scores,
            "team_b_goals": team_b_scores,
            "head_to_head": list(zip(teama_h2h, teamb_h2h)),
            "avg_scored": {team_a: avg_a, team_b: avg_b},
            "avg_conceded": {team_a: avg_a_conceded, team_b: avg_b_conceded},
            "expected_goals": {team_a: a_expected, team_b: b_expected}
        },
        "analysis": {
            "confidence": f"{confidence}%",
            "probability": f"{probability}%",
            "advisory": advisory
        },
        "timestamp": str(datetime.datetime.now())
    }
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"OnlyVirgil_Prediction_{timestamp}.json"
    with open(filename, "w") as f:
        json.dump(output, f, indent=4)
    st.success(f"Prediction saved to {filename}")

