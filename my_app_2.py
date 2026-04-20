import streamlit as st
from datetime import date, timedelta
from crewai import Crew, Process

from TravelAgents import guide_expert, location_expert, planner_expert
from TravelTasks import location_task, guide_task, planner_task
from Database import init_db, upsert_user, save_trip, get_user_trips, get_trip_by_id, delete_trip
from Auth import get_google_login_url, handle_oauth_callback, logout

# ── Init DB ────────────────────────────────────────────────────────
init_db()

# ── Page config ────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Travel Planner",
    page_icon="✈️",
    layout="wide",
)

# ── CSS ────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@500;700&family=Inter:wght@300;400;500&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.stApp {
    background: linear-gradient(135deg, #141e30, #243b55);
    min-height: 100vh;
}

.login-box {
    max-width: 420px;
    margin: 8vh auto;
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 20px;
    padding: 3rem 2.5rem;
    text-align: center;
    backdrop-filter: blur(12px);
}

.login-title {
    font-family: 'Playfair Display', serif;
    font-size: 2.2rem;
    color: #fff;
    margin-bottom: 0.4rem;
}

.login-sub {
    color: #a0aec0;
    font-size: 0.95rem;
    margin-bottom: 2rem;
}

.google-btn {
    display: inline-flex;
    align-items: center;
    gap: 12px;
    background: #fff;
    color: #3c4043;
    font-weight: 500;
    font-size: 0.95rem;
    padding: 0.7rem 1.8rem;
    border-radius: 8px;
    text-decoration: none;
    border: 1px solid #dadce0;
    transition: box-shadow 0.2s;
}

.google-btn:hover {
    box-shadow: 0 2px 12px rgba(0,0,0,0.3);
    text-decoration: none;
    color: #3c4043;
}

.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: 2.2rem;
    font-weight: 700;
    color: #ffffff;
    text-align: center;
    margin-bottom: 0.2rem;
}

.hero-sub {
    text-align: center;
    color: #cbd5e0;
    font-size: 0.95rem;
    margin-bottom: 1.5rem;
}

.stTextInput input, .stTextArea textarea {
    background: rgba(255,255,255,0.08) !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    border-radius: 8px !important;
    color: white !important;
}

label { color: #e2e8f0 !important; font-weight: 500 !important; }

.stButton > button {
    background: #3182ce;
    color: white !important;
    border-radius: 8px !important;
    padding: 0.6rem 1.8rem !important;
    font-size: 0.95rem !important;
    font-weight: 500 !important;
    width: 100%;
    transition: 0.2s ease;
    border: none !important;
}

.stButton > button:hover { background: #2b6cb0; }

.badge { padding: 0.3rem 0.8rem; border-radius: 20px; font-size: 0.8rem; }
.badge-running { background: rgba(66,153,225,0.2); color: #63b3ed; }
.badge-done    { background: rgba(72,187,120,0.2);  color: #68d391; }

.user-row {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 1rem;
}

.user-avatar {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    border: 2px solid #3182ce;
}

.user-name  { color: #e2e8f0; font-weight: 500; font-size: 0.9rem; }
.user-email { color: #a0aec0; font-size: 0.78rem; }

div[data-testid="stTabs"] button { color: #cbd5e0 !important; }
div[data-testid="stTabs"] button[aria-selected="true"] {
    color: #63b3ed !important;
    border-bottom: 2px solid #3182ce !important;
}

.stMarkdown p, .stMarkdown li { color: #e2e8f0 !important; }

.stDownloadButton > button {
    background: rgba(72,187,120,0.15) !important;
    color: #68d391 !important;
    border: 1px solid rgba(72,187,120,0.3) !important;
    border-radius: 8px !important;
    width: 100%;
}
</style>
""", unsafe_allow_html=True)


# ── Helper: extract text from CrewAI TaskOutput ────────────────────
def get_output_text(task_output):
    """Safely extract string from a CrewAI TaskOutput object."""
    if task_output is None:
        return "_No output generated._"
    # TaskOutput has a .raw attribute with the string content
    if hasattr(task_output, 'raw') and task_output.raw:
        return task_output.raw
    # Fallback: convert to string
    text = str(task_output)
    # If it looks like a repr of an object rather than content, return placeholder
    if text.startswith("<") and text.endswith(">"):
        return "_No output generated._"
    return text


def show_trip_tabs(plan_text, city_text, guide_text, dest_city):
    """Render the three output tabs with download buttons."""
    tab1, tab2, tab3 = st.tabs(["📅 Travel Plan", "🏨 City Info", "🗺️ Guide"])

    with tab1:
        st.markdown(plan_text)
        st.download_button(
            "⬇️ Download Travel Plan",
            data=plan_text,
            file_name=f"travel_plan_{dest_city.replace(' ', '_')}.md",
            mime="text/markdown",
            key="dl_plan"
        )

    with tab2:
        st.markdown(city_text)
        st.download_button(
            "⬇️ Download City Report",
            data=city_text,
            file_name=f"city_report_{dest_city.replace(' ', '_')}.md",
            mime="text/markdown",
            key="dl_city"
        )

    with tab3:
        st.markdown(guide_text)
        st.download_button(
            "⬇️ Download City Guide",
            data=guide_text,
            file_name=f"guide_{dest_city.replace(' ', '_')}.md",
            mime="text/markdown",
            key="dl_guide"
        )


# ── Handle OAuth callback ──────────────────────────────────────────
handle_oauth_callback()


# ══════════════════════════════════════════════════════════════════
# LOGIN PAGE
# ══════════════════════════════════════════════════════════════════
if "user" not in st.session_state:
    st.markdown(f"""
    <div class="login-box">
        <div class="login-title">✈️ AI Travel Planner</div>
        <div class="login-sub">Powered by CrewAI & Ollama<br>Sign in to save and revisit your trips</div>
        <a class="google-btn" href="{get_google_login_url()}">
            <svg width="20" height="20" viewBox="0 0 48 48">
                <path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/>
                <path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/>
                <path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/>
                <path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/>
            </svg>
            Sign in with Google
        </a>
    </div>
    """, unsafe_allow_html=True)
    st.stop()


# ══════════════════════════════════════════════════════════════════
# AUTHENTICATED — save/load user from DB
# ══════════════════════════════════════════════════════════════════
google_user = st.session_state["user"]
db_user = upsert_user(
    google_id=google_user.get("sub"),
    name=google_user.get("name"),
    email=google_user.get("email"),
    picture=google_user.get("picture"),
)
user_id = db_user["id"]


# ── Sidebar ────────────────────────────────────────────────────────
with st.sidebar:
    pic   = google_user.get("picture", "")
    name  = google_user.get("name", "Traveller")
    email = google_user.get("email", "")

    st.markdown(f"""
    <div class="user-row">
        <img class="user-avatar" src="{pic}" />
        <div>
            <div class="user-name">{name}</div>
            <div class="user-email">{email}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if st.button("🚪 Logout"):
        logout()

    st.divider()
    st.markdown("### 🗂️ My Trips")

    trips = get_user_trips(user_id)

    if not trips:
        st.caption("No saved trips yet. Generate your first plan!")
    else:
        for trip in trips:
            trip_id = trip["id"]
            col_load, col_del = st.columns([4, 1])
            with col_load:
                if st.button(
                    f"🌍 {trip['dest_city']}",
                    key=f"load_{trip_id}",
                    help=f"{trip['date_from']} → {trip['date_to']}"
                ):
                    st.session_state["loaded_trip"] = get_trip_by_id(trip_id, user_id)
                    st.rerun()
            with col_del:
                if st.button("🗑️", key=f"del_{trip_id}", help="Delete"):
                    delete_trip(trip_id, user_id)
                    if st.session_state.get("loaded_trip") and \
                       st.session_state["loaded_trip"]["id"] == trip_id:
                        st.session_state.pop("loaded_trip", None)
                    st.rerun()
            st.caption(f"📅 {trip['date_from']} → {trip['date_to']} · {trip['created_at'][:10]}")


# ── Main ───────────────────────────────────────────────────────────
st.markdown('<div class="hero-title">✈️ AI Travel Planner</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-sub">Powered by CrewAI & Ollama · Plans saved automatically</div>', unsafe_allow_html=True)

col_form, col_result = st.columns([1, 1.5], gap="large")

with col_form:
    st.markdown("### 🗺️ Trip Details")

    from_city = st.text_input("🏡 Traveling From", placeholder="e.g. Mumbai, India")
    dest_city = st.text_input("✈️ Destination City", placeholder="e.g. Paris, Tokyo, New York")

    c1, c2 = st.columns(2)
    with c1:
        date_from = st.date_input("📅 Arrival", value=date.today() + timedelta(days=7))
    with c2:
        date_to = st.date_input("📅 Departure", value=date.today() + timedelta(days=14))

    interests = st.text_area(
        "🎯 Your Interests",
        placeholder="e.g. sightseeing, local food, museums, hiking...",
        height=100,
    )

    generate = st.button("🚀 Generate Travel Plan")


# ── Results column ─────────────────────────────────────────────────
with col_result:

    # ── Load a saved trip from sidebar ─────────────────────────────
    if "loaded_trip" in st.session_state and not generate:
        t = st.session_state["loaded_trip"]
        st.markdown(
            f'<span class="badge badge-done">📂 {t["dest_city"]} · {t["date_from"]} → {t["date_to"]}</span>',
            unsafe_allow_html=True,
        )
        show_trip_tabs(
            t["plan_text"] or "_No plan saved._",
            t["city_text"] or "_No city info saved._",
            t["guide_text"] or "_No guide saved._",
            t["dest_city"],
        )

    # ── Generate a new trip ────────────────────────────────────────
    elif generate:
        if not from_city or not dest_city or not interests:
            st.warning("⚠️ Please fill in all fields.")
        elif date_to <= date_from:
            st.warning("⚠️ Departure date must be after arrival date.")
        else:
            st.session_state.pop("loaded_trip", None)

            st.markdown(
                f'<span class="badge badge-running">⏳ Planning your trip to {dest_city}...</span>',
                unsafe_allow_html=True,
            )
            progress = st.progress(0)
            status   = st.empty()

            try:
                status.markdown("🔍 **Step 1/3** — Researching destination info...")
                progress.progress(15)

                loc_task = location_task(
                    location_expert, from_city, dest_city,
                    date_from.strftime("%d %B %Y"),
                    date_to.strftime("%d %B %Y"),
                )

                status.markdown("🗺️ **Step 2/3** — Building city guide...")
                progress.progress(40)

                guid_task = guide_task(
                    guide_expert, dest_city, interests,
                    date_from.strftime("%d %B %Y"),
                    date_to.strftime("%d %B %Y"),
                )

                status.markdown("📅 **Step 3/3** — Compiling your itinerary...")
                progress.progress(70)

                plan_task = planner_task(
                    [loc_task, guid_task], planner_expert,
                    dest_city, interests,
                    date_from.strftime("%d %B %Y"),
                    date_to.strftime("%d %B %Y"),
                )

                with st.spinner("AI agents are finalising your plan..."):
                    crew = Crew(
                        agents=[location_expert, guide_expert, planner_expert],
                        tasks=[loc_task, guid_task, plan_task],
                        process=Process.sequential,
                        full_output=True,
                        verbose=True,
                    )
                    result = crew.kickoff()

                progress.progress(100)
                status.markdown(
                    f'<span class="badge badge-done">✅ Trip to {dest_city} ready & saved!</span>',
                    unsafe_allow_html=True,
                )

                # ── Extract outputs from result.tasks_output ───────
                # tasks_output is a list in the same order as tasks: [loc, guid, plan]
                tasks_output = getattr(result, 'tasks_output', [])

                if len(tasks_output) >= 3:
                    city_text  = get_output_text(tasks_output[0])
                    guide_text = get_output_text(tasks_output[1])
                    plan_text  = get_output_text(tasks_output[2])
                else:
                    # Fallback to task.output if tasks_output not available
                    city_text  = get_output_text(getattr(loc_task,  'output', None))
                    guide_text = get_output_text(getattr(guid_task, 'output', None))
                    plan_text  = get_output_text(getattr(plan_task, 'output', None))

                # Debug info in terminal
                print(f"📊 Output lengths — plan: {len(plan_text)}, city: {len(city_text)}, guide: {len(guide_text)}")

                # ── Auto-save to SQLite ────────────────────────────
                save_trip(
                    user_id=user_id,
                    from_city=from_city,
                    dest_city=dest_city,
                    date_from=date_from.strftime("%d %B %Y"),
                    date_to=date_to.strftime("%d %B %Y"),
                    interests=interests,
                    plan_text=plan_text,
                    city_text=city_text,
                    guide_text=guide_text,
                )

                show_trip_tabs(plan_text, city_text, guide_text, dest_city)

            except Exception as e:
                progress.progress(0)
                st.error(f"❌ Error: {str(e)}")
                st.info("💡 Make sure Ollama is running: `ollama serve` and `ollama pull llama3.2`")

    # ── Welcome screen ─────────────────────────────────────────────
    else:
        st.markdown(f"### 👋 Welcome back, {google_user.get('name', 'Traveller')}!")
        st.markdown("""
Fill in the form and click **Generate Travel Plan** to get:

| | |
|---|---|
| 📅 | Day-by-day itinerary with times |
| 🏨 | Accommodation & budget breakdown |
| 🍽️ | Food & restaurant recommendations |
| 🌤️ | Weather forecast for your dates |
| 🚌 | Transport & visa tips |
| 📥 | Downloadable markdown reports |

Your plans are **automatically saved** and accessible from the sidebar anytime.
        """)