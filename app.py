import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import numpy as np
from datetime import date
from model.weight_model import predict_weight


# =========================
# PAGE CONFIG
# =========================
st.set_page_config(page_title="Fitness Calorie Tracker", layout="wide")

# =========================
# SESSION STATE
# =========================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# =========================
# LOAD USERS
# =========================
@st.cache_data
def load_users():
    try:
        df = pd.read_csv("data/user.csv")
        return df if not df.empty else pd.DataFrame(columns=["username", "password"])
    except:
        return pd.DataFrame(columns=["username", "password"])

def save_user(username, password):
    df = load_users()
    df = pd.concat([df, pd.DataFrame([[username, password]], columns=df.columns)])
    df.to_csv("data/user.csv", index=False)
    load_users.clear()

# =========================
# DAILY LOG
# =========================
def save_daily_log(intake=0, burned=0, weight=None, steps=0, distance=0.0, water_intake=0.0, sleep_hours=0.0, notes=""):
    today = date.today().isoformat()
    username = st.session_state.get("username", "default")  # Get current user
    
    # Define correct column order matching CSV structure
    correct_columns = ["date", "weight", "intake", "burned", "steps", "distance", "water_intake", "sleep_hours", "notes", "username"]
    
    try:
        df = pd.read_csv("data/daily_log.csv")
        # Clean up corrupted rows - remove rows where date is not a valid date format
        if "date" in df.columns:
            # Convert date column to string and check if it's a valid date format
            df = df[df["date"].astype(str).str.match(r'^\d{4}-\d{2}-\d{2}$', na=False)]
        
        # Ensure username column exists (for backward compatibility)
        if "username" not in df.columns:
            df["username"] = "default"  # Assign existing data to default user
        
        # Remove rows where username is in wrong column (data corruption)
        if "date" in df.columns:
            # Check if date column contains username values (corruption)
            df = df[~df["date"].astype(str).str.contains("user", case=False, na=False)]
        
        # Ensure all required columns exist
        for col in correct_columns:
            if col not in df.columns:
                df[col] = None
        
        # Reorder columns to match correct structure
        df = df[correct_columns]
    except FileNotFoundError:
        df = pd.DataFrame(columns=correct_columns)
    except Exception:
        df = pd.DataFrame(columns=correct_columns)

    # Check if entry exists for today AND current user
    user_today_mask = (df["date"] == today) & (df["username"] == username)
    
    if user_today_mask.any():
        # Update existing entry for this user (preserve targets)
        if weight is not None:
            df.loc[user_today_mask, "weight"] = weight
        df.loc[user_today_mask, "intake"] = df.loc[user_today_mask, "intake"].fillna(0) + intake
        df.loc[user_today_mask, "burned"] = df.loc[user_today_mask, "burned"].fillna(0) + burned
        df.loc[user_today_mask, "steps"] = df.loc[user_today_mask, "steps"].fillna(0) + steps
        df.loc[user_today_mask, "distance"] = df.loc[user_today_mask, "distance"].fillna(0) + distance
        df.loc[user_today_mask, "water_intake"] = df.loc[user_today_mask, "water_intake"].fillna(0) + water_intake
        df.loc[user_today_mask, "sleep_hours"] = df.loc[user_today_mask, "sleep_hours"].fillna(0) + sleep_hours
        if notes:
            df.loc[user_today_mask, "notes"] = notes
        # Preserve targets if they exist (don't overwrite with None)
        if "target_intake" in df.columns:
            existing_target_intake = df.loc[user_today_mask, "target_intake"].iloc[0] if not df.loc[user_today_mask, "target_intake"].isna().all() else None
            if existing_target_intake is not None:
                df.loc[user_today_mask, "target_intake"] = existing_target_intake
        if "target_burned" in df.columns:
            existing_target_burned = df.loc[user_today_mask, "target_burned"].iloc[0] if not df.loc[user_today_mask, "target_burned"].isna().all() else None
            if existing_target_burned is not None:
                df.loc[user_today_mask, "target_burned"] = existing_target_burned
    else:
        # Create new entry for this user with correct column order
        # Get latest targets from user's history (most recent non-null values)
        user_data = df[df["username"] == username]
        latest_target_intake = None
        latest_target_burned = None
        if not user_data.empty:
            if "target_intake" in user_data.columns:
                target_intake_vals = user_data["target_intake"].dropna()
                if not target_intake_vals.empty:
                    latest_target_intake = float(target_intake_vals.iloc[-1])
            if "target_burned" in user_data.columns:
                target_burned_vals = user_data["target_burned"].dropna()
                if not target_burned_vals.empty:
                    latest_target_burned = float(target_burned_vals.iloc[-1])
        
        new_row = pd.DataFrame([{
            "date": today,
            "weight": weight,
            "intake": intake,
            "burned": burned,
            "steps": steps,
            "distance": distance,
            "water_intake": water_intake,
            "sleep_hours": sleep_hours,
            "notes": notes,
            "username": username,
            "target_intake": latest_target_intake,
            "target_burned": latest_target_burned
        }])
        df = pd.concat([df, new_row], ignore_index=True)

    # Save with correct column order
    df = df[correct_columns]
    df.to_csv("data/daily_log.csv", index=False)


# =========================
# LOGIN / SIGNUP
# =========================

if not st.session_state.logged_in:
    #  PROJECT TITLE
    st.markdown(
        """
        <h1 style="text-align:center; color:#ff4b4b;">
        🏋️ Fitness Calorie Tracker & Weight Prediction System
        </h1>
        <h4 style="text-align:center; color:gray;">
        Machine Learning Project
        </h4>
        <hr>
        """,
        unsafe_allow_html=True
    )


    st.title("🔐 Login / Signup")

    option = st.radio("Choose Option", ["Login", "Signup"])
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    users_df = load_users()

    if option == "Login":
        if st.button("Login"):
            user = users_df[
                (users_df["username"] == username) &
                (users_df["password"] == password)
            ]
            if not user.empty:
                st.session_state.logged_in = True
                st.session_state.username = username
                st.success("Login successful ✅")
                st.rerun()
            else:
                st.error("Invalid username or password ❌")

    else:
        if st.button("Signup"):
            if not username or not password:
                st.error("Please fill all fields ")
            elif username in users_df["username"].values:
                st.error("Username already exists ")
            else:
                save_user(username, password)
                 
                st.success(" Signup Successful! Your account has been created.")
                st.info("💡 Please switch to 'Login' option above and enter your username and password to access your account.")
                # Don't rerun immediately - let user see the success message

# =========================
# MAIN APP
# =========================
else:
    # Header username (top-right)
    st.markdown(
        f"""
        <div style="display:flex; justify-content:flex-end; font-size:18px; font-weight:600;">
             Hi, {st.session_state.username}
        </div>
        """,
        unsafe_allow_html=True
    )

    # =========================
    # LOAD FOOD DATA
    # =========================
    @st.cache_data
    def load_food_data():
        try:
            return pd.read_csv("data/food_calories.csv")
        except:
            return pd.DataFrame(columns=["Food", "Calories"])

    food_df = load_food_data()

    # =========================
    # SIDEBAR
    # =========================
    st.sidebar.title(" Dashboard")
    menu = st.sidebar.radio(
        "Navigation",
        [" Home", " Calorie Intake", " Calories Burned", " Weight Goal", " Progress"]
    )
    st.sidebar.button(" Logout", on_click=lambda: st.session_state.clear())
    
    # =========================
    # DEVELOPER INFO
    # =========================
    st.sidebar.markdown(
    """
    ---
    **Developed by:**  
    22-NTU-CS-1227 (Umer Moazzam)  
    22-NTU-CS-1229 (Wasif Ali)  
    22-NTU-CS-1191 (Bilal Afzal)
    """
)

    # =========================
    # HOME
    # =========================
    if menu == " Home":
        st.title(" Fitness Calorie Tracker")

        # Initialize with empty DataFrame
        df = pd.DataFrame()
        today = date.today().isoformat()
        
        try:
            df_all = pd.read_csv("data/daily_log.csv")
            # Clean corrupted rows - remove rows where date contains username
            if "date" in df_all.columns:
                df_all = df_all[df_all["date"].astype(str).str.match(r'^\d{4}-\d{2}-\d{2}$', na=False)]
                df_all = df_all[~df_all["date"].astype(str).str.contains("user", case=False, na=False)]
            
            # Filter by current user - ensure username column exists and filter properly
            if "username" in df_all.columns:
                df = df_all[df_all["username"] == st.session_state.username].copy()
            else:
                # If no username column, create empty DataFrame for new users
                df = pd.DataFrame()
        except FileNotFoundError:
            df = pd.DataFrame()
        except Exception:
            df = pd.DataFrame()

        # Filter today's data for current user only
        if not df.empty and "date" in df.columns:
            today_data = df[df["date"] == today].copy()
        else:
            today_data = pd.DataFrame()

        # Calculate values - ensure they default to 0 for new users
        if not today_data.empty:
            intake = float(today_data["intake"].sum()) if "intake" in today_data.columns else 0.0
            burned = float(today_data["burned"].sum()) if "burned" in today_data.columns else 0.0
            # Get weight - handle NaN/None properly
            if "weight" in today_data.columns and not today_data["weight"].isna().all():
                weight_value = today_data["weight"].dropna()
                if not weight_value.empty:
                    current_weight = float(weight_value.iloc[0])
                else:
                    current_weight = None
            else:
                    current_weight = None
        else:
            intake = 0.0
            burned = 0.0
            current_weight = None

        # If user provided a current weight in Weight Goal, use that for Home metric
        if "current_weight_from_goal" in st.session_state:
            try:
                current_weight = float(st.session_state["current_weight_from_goal"])
            except Exception:
                pass

        # Display metrics - all synced with actual data
        col1, col2, col3 = st.columns(3)
        
        # Display simple metrics based solely on intake and burned values
        col1.metric(" Calories Burned Today", f"{burned:.0f} kcal")
        col2.metric(" Calories Intake Today", f"{intake:.0f} kcal")
        col3.metric(" Current Weight", f"{current_weight:.1f} kg" if current_weight is not None else "N/A")


    # =========================
    # CALORIE INTAKE
    # =========================
    elif menu == " Calorie Intake":
        st.header(" Food Intake Analyzer")

        food_input = st.text_input("Enter Food Names (comma separated)")
        quantities_input = st.text_input("Enter Quantities (grams, comma separated, same order)")

        target_calories = st.number_input("Target Calories (optional)", min_value=0.0, value=0.0)

        if st.button("Calculate Intake"):
            if not food_input.strip():
                st.error("Please enter at least one food ")
            else:
                food_list = [f.strip() for f in food_input.split(",")]
                if quantities_input.strip():
                    quantity_list = [float(q.strip()) for q in quantities_input.split(",")]
                    if len(quantity_list) != len(food_list):
                        st.error("Number of quantities must match number of foods ")
                        st.stop()
                else:
                    quantity_list = [100] * len(food_list)  # default 100g if no quantity

                total_calories = 0
                st.subheader(" Food Calories")
                for food, qty in zip(food_list, quantity_list):
                    result = food_df[food_df["Food"].str.lower() == food.lower()]
                    if not result.empty:
                        calories_per_100g = result.iloc[0]["Calories"]
                        calories = (calories_per_100g / 100) * qty
                        total_calories += calories
                        st.write(f"{food} ({qty} g): {calories:.2f} kcal")
                        save_daily_log(intake=calories)
                    else:
                        st.warning(f"{food} not found in database ")

                st.success(f" Total Calories: {total_calories:.2f} kcal")

                if target_calories > 0:
                    st.subheader(" Quantities for Target Calories")
                    for food in food_list:
                        result = food_df[food_df["Food"].str.lower() == food.lower()]
                        if not result.empty:
                            calories_per_100g = result.iloc[0]["Calories"]
                            suggested_quantity = (target_calories / calories_per_100g) * 100
                            st.info(f"{food}: approx {suggested_quantity:.2f} g needed to reach {target_calories} kcal")


    # =========================
    # CALORIES BURNED
    # =========================
    elif menu == " Calories Burned":
        st.header(" Walking Calorie Estimator")

        weight = st.number_input("Weight (kg)", min_value=1, value=70)
        distance = st.number_input("Distance (km, optional)", min_value=0.0, step=0.1, value=0.0)
        target_calories = st.number_input("Target Calories to Burn (optional)", min_value=0.0, value=0.0)

        if st.button("Calculate"):
            # Calculate calories from distance
            if distance > 0:
                calories = weight * distance * 0.9
                st.success(f" Calories Burned for {distance} km: {calories:.2f} kcal")
                save_daily_log(burned=calories)

            # Calculate distance required for target calories
            if target_calories > 0:
                if weight > 0:
                    required_distance = target_calories / (weight * 0.9)
                    st.info(f" Distance required to burn {target_calories:.2f} kcal: {required_distance:.2f} km")
                else:
                    st.error("Weight must be greater than 0 to calculate required distance.")

            # If both provided, show both results
            if distance > 0 and target_calories > 0:
                st.write("✅ Both calculations completed!")


  
    # =========================
    # WEIGHT GOAL
    # =========================
    elif menu == " Weight Goal":
        st.header(" Weight Gain / Loss Planner")

        current_weight = st.number_input("Current Weight (kg)", min_value=1, value=70)
        target_weight = st.number_input("Target Weight (kg)", min_value=1, value=72)
        days = st.number_input("Time Period (days)", min_value=1, value=30)
        
        st.markdown("---")
        if st.button("Calculate Plan"):
            # Calculate required daily surplus/deficit based on weight change only
            diff = target_weight - current_weight
            total_calories = diff * 7700
            daily_calories = total_calories / days

            # Persist current weight and plan so they remain across navigation
            st.session_state["current_weight_from_goal"] = current_weight
            st.session_state["weight_goal_last"] = {"diff": diff, "daily_calories": daily_calories}

        # If a plan was calculated previously, show it (persisted in session_state)
        if "weight_goal_last" in st.session_state:
            last = st.session_state.get("weight_goal_last", {})
            diff = last.get("diff", None)
            daily_calories = last.get("daily_calories", None)

            if diff is None or daily_calories is None:
                st.info("No plan calculated yet.")
            else:
                if diff > 0:
                    st.success(f"You need a **daily surplus of {daily_calories:.0f} kcal** to gain {diff:.1f} kg.")
                    st.subheader(" Recommended High-Calorie Foods")
                    st.table(food_df.sort_values("Calories", ascending=False).head(5))
                    st.info("Tip: Eat frequently, add nuts, milk, bananas, peanut butter.")
                elif diff < 0:
                    st.warning(f"You need a **daily deficit of {abs(daily_calories):.0f} kcal** to lose {abs(diff):.1f} kg.")
                    st.subheader(" Recommended Low-Calorie Foods")
                    st.table(food_df.sort_values("Calories").head(5))
                    st.info("Tip: Walk daily, avoid sugar, eat vegetables & lean protein.")
                else:
                    st.info("You are already at your target weight ✅")



                  # =========================
    # PROGRESS
    # =========================
    elif menu == " Progress":
        st.header(" Fitness Progress")

        try:
            df = pd.read_csv("data/daily_log.csv")
            # Clean corrupted rows - remove rows where date contains username
            if "date" in df.columns:
                df = df[df["date"].astype(str).str.match(r'^\d{4}-\d{2}-\d{2}$', na=False)]
                df = df[~df["date"].astype(str).str.contains("user", case=False, na=False)]
            
            # Filter by current user
            if "username" in df.columns:
                df = df[df["username"] == st.session_state.username].copy()
            else:
                df = pd.DataFrame()
        except:
            df = pd.DataFrame()
        
        if df.empty:
            st.warning("No data available yet.")
            st.stop()

        today = date.today().isoformat()
        today_data = df[df["date"] == today] if not df.empty else pd.DataFrame()

        intake = today_data["intake"].sum() if not today_data.empty else 0
        burned = today_data["burned"].sum() if not today_data.empty else 0

        col1, col2 = st.columns(2)
        col1.metric(" Intake", f"{intake:.0f} kcal")
        col2.metric(" Burned", f"{burned:.0f} kcal")

        fig, ax = plt.subplots()
        # Colors: intake = dark blue, burned = orange (match bar chart)
        # Move labels slightly away from pie circumference with `labeldistance`
        ax.pie(
            [intake, burned],
            labels=["Intake", "Burned"],
            colors=["#0b61a4", "#ff8a00"],
            autopct="%1.1f%%",
            startangle=90,
            labeldistance=1.05,
            pctdistance=0.6
        )
        ax.set_title("Today Calories")
        ax.axis('equal')
        st.pyplot(fig)

        df["date"] = pd.to_datetime(df["date"])
        weekly = df.tail(7)
        st.subheader("📅 Last 7 Days")

        # Prepare 7-day index ending today and aggregate values for those dates
        weekly_dates = pd.date_range(end=pd.to_datetime(today), periods=7)
        grouped = weekly.set_index("date").reindex(weekly_dates, fill_value=0)

        intake_vals = grouped["intake"].astype(float).values
        burned_vals = grouped["burned"].astype(float).values

        # Create grouped bars (separate bars for intake and burned)
        fig, ax = plt.subplots(figsize=(10, 3))
        x = np.arange(len(weekly_dates))
        bar_width = 0.22

        # Draw grid behind bars to avoid grid lines cutting through bars
        ax.set_axisbelow(True)
        ax.grid(axis='y', color='#f0f0f0', zorder=0)

        # Colors: intake = dark blue, burned = orange
        ax.bar(x - bar_width/2, burned_vals, width=bar_width, color="#ff8a00", label="burned", zorder=3, edgecolor='none')
        ax.bar(x + bar_width/2, intake_vals, width=bar_width, color="#0b61a4", label="intake", zorder=3, edgecolor='none')

        # X-axis labels like "Wed 07"
        ax.set_xticks(x)
        ax.set_xticklabels([d.strftime('%a %d') for d in weekly_dates], rotation=0, ha='center')

        # Y limits with a small margin
        ax.set_ylim(0, max(max(burned_vals.max(), intake_vals.max()), 1) * 1.15)

        # Minimal styling to match provided image
        ax.set_ylabel('')
        ax.set_xlabel('')
        ax.legend(loc='lower left')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

        # Render without expanding to full container width
        st.pyplot(fig, use_container_width=False)



  