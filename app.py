from flask import Flask, render_template, request, redirect, url_for, session
import pandas as pd

app = Flask(__name__)
app.secret_key = "pawdiet_secret"

data = pd.read_csv("dogs_breeds.csv")


@app.route("/")
def login():
    return render_template("login.html")


@app.route("/login", methods=["POST"])
def authenticate():

    username = request.form["username"]
    password = request.form["password"]

    if username and password:
        session["user"] = username
        return redirect(url_for("planner"))

    return "Please enter username and password"

@app.route("/guest")
def guest():

    session["user"] = "Guest"

    return redirect(url_for("planner"))


@app.route("/planner")
def planner():

    if "user" not in session:
        return redirect("/")

    breeds = data["breed"].tolist()

    return render_template(
        "index.html",
        breeds=breeds,
        user=session["user"]
    )


@app.route("/result", methods=["POST"])
def result():

    breed = request.form["breed"]
    age = int(request.form["age"])
    weight = float(request.form["weight"])
    # input validation
    if age <= 0:
     return "Age must be greater than 0"

    if weight <= 0:
     return "Weight must be greater than 0"

    dog = data[data["breed"] == breed]

    energy = dog.iloc[0]["energy_level"].capitalize()
    # emoji based on energy level
    if energy == "High":
     dog_emoji = "🐕‍🦺"
    elif energy == "Moderate":
     dog_emoji = "🐕"
    else:
     dog_emoji = "🐶"
    # care tips based on energy level
    if energy == "High":
     tip = "💡 Tip: High-energy breeds need daily exercise and mental stimulation."
    elif energy == "Moderate":
     tip = "💡 Tip: Moderate-energy dogs enjoy regular walks and playtime."
    else:
     tip = "💡 Tip: Low-energy breeds prefer relaxed activity and short walks."

    # weight range from dataset
    min_w = dog.iloc[0]["min_weight"]
    max_w = dog.iloc[0]["max_weight"]

    if weight < min_w or weight > max_w:
        warning = f"⚠ Warning: Typical weight for {breed} is between {min_w} kg and {max_w} kg."
    else:
        warning = f"✅ Weight is within the normal range for {breed} ({min_w}–{max_w} kg)."

   # veterinary calorie calculation

    rer = 70 * (weight ** 0.75)

    activity = request.form["activity"]

  # maintenance energy requirement based on activity
    if activity == "Low":
     mer = rer * 1.2
    elif activity == "Medium":
     mer = rer * 1.6
    else:
     mer = rer * 2.0

 # convert calories to food grams
    food = mer / 3.5

    per_meal = food / 2
    # calorie health indicator
    if food < 150:
     calorie_status = "Low ⚠"
    elif food <= 400:
        calorie_status = "Normal ✅"
    else:
        calorie_status = "High ⚠"
    

    # diet suggestions
    if energy == "High":
        breakfast = "Chicken and Rice"
        dinner = "High Protein Kibble"
    elif energy == "Moderate":
        breakfast = "Boiled Chicken with Vegetables"
        dinner = "Dry Kibble"
    else:
        breakfast = "Rice with Vegetables"
        dinner = "Light Kibble"

    # nutrition breakdown
    protein = 40
    carbs = 35
    fats = 25

    return render_template(
    "result.html",
    breed=breed,
    energy=energy,
    dog_emoji=dog_emoji,
    total=round(food),
    per_meal=round(per_meal),
    breakfast=breakfast,
    dinner=dinner,
    warning=warning,
    tip=tip,
    protein=protein,
    carbs=carbs,
    fats=fats,
    calorie_status=calorie_status,
)


@app.route("/test")
def test():
    return "Flask is working!"

@app.route("/logout")
def logout():

    session.pop("user", None)

    return redirect("/")



if __name__ == "__main__":
    app.run(debug=True)