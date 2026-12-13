import streamlit as st
import sqlite3
import os
from datetime import datetime
from PIL import Image

# ---------------------------------------------------------
# 1. PAGE CONFIG & ARCHITECTURAL EDITORIAL STYLING
# ---------------------------------------------------------
st.set_page_config(
    page_title="KOVA | Architectural Studio",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for Minimalist Alabaster & Charcoal Luxury Aesthetic
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,600;1,400&family=Inter:wght@300;400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        background-color: #FAF9F6;
        color: #1A1918;
    }

    h1, h2, h3, .serif-title {
        font-family: 'Cormorant Garamond', Georgia, serif !important;
        font-weight: 400 !important;
        letter-spacing: -0.02em;
        color: #1A1918;
    }

    .hero-eyebrow {
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.22em;
        color: #8C6D46;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }

    .hero-title {
        font-family: 'Cormorant Garamond', serif;
        font-size: 3.4rem;
        line-height: 1.08;
        color: #1A1918;
        margin-bottom: 1rem;
    }

    .hero-subtitle {
        font-size: 1.05rem;
        color: #5C5852;
        max-width: 680px;
        line-height: 1.65;
        font-weight: 300;
    }

    .project-card {
        background-color: #FFFFFF;
        border: 1px solid #E6E2DA;
        padding: 1.25rem;
        margin-bottom: 1.5rem;
        transition: all 0.25s ease;
    }

    .meta-tag {
        font-size: 0.75rem;
        text-transform: uppercase;
        letter-spacing: 0.14em;
        color: #8C6D46;
        font-weight: 600;
    }

    .review-box {
        background-color: #F4F1EA;
        border-left: 3px solid #8C6D46;
        padding: 1rem 1.25rem;
        margin-bottom: 0.85rem;
    }

    .stButton > button {
        background-color: #1A1918;
        color: #FAF9F6;
        border-radius: 0px;
        border: 1px solid #1A1918;
        padding: 0.5rem 1.4rem;
        font-size: 0.82rem;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        transition: all 0.2s ease;
    }

    .stButton > button:hover {
        background-color: #8C6D46;
        border-color: #8C6D46;
        color: #FFFFFF;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 2. DATABASE & IMAGE FOLDER SETUP
# ---------------------------------------------------------
DB_FILE = "architect_portfolio.db"
UPLOAD_DIR = "project_images"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Architect Password (Uses Streamlit Secrets in cloud, or fallback locally)
try:
    ADMIN_PASSWORD = st.secrets["ADMIN_PASSWORD"]
except Exception:
    ADMIN_PASSWORD = "architect123"


def get_connection():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # Table 1: Projects (Only Architect can Insert/Update/Delete)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            location TEXT NOT NULL,
            year TEXT NOT NULL,
            area TEXT NOT NULL,
            materials TEXT NOT NULL,
            description TEXT NOT NULL,
            image_source TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    # Table 2: Reviews (Visitors can View and Insert)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            reviewer_name TEXT NOT NULL,
            reviewer_role TEXT NOT NULL,
            rating INTEGER NOT NULL,
            comment TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
        )
    """)

    # Seed initial showcase projects if database is empty
    cur.execute("SELECT COUNT(*) FROM projects")
    if cur.fetchone()[0] == 0:
        sample_projects = [
            (
                "The Monolith Courtyard House",
                "Residential",
                "Nagpur, Maharashtra",
                "2026",
                "4,850 sq. ft.",
                "Board-formed concrete, Burmese teak, local basalt stone",
                "Designed around a double-height shaded internal courtyard to temper central Indian summers while framing natural daylight across raw concrete planes.",
                "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?auto=format&fit=crop&w=1200&q=80",
                datetime.now().strftime("%Y-%m-%d %H:%M")
            ),
            (
                "Atelier Vira Pavilion & Gallery",
                "Commercial",
                "Pune, Maharashtra",
                "2025",
                "7,200 sq. ft.",
                "Weathered Corten steel, travertine slabs, low-iron glass",
                "A cantilevered exhibition space balancing heavy travertine plinths with slender steel louvers that filter afternoon glare into soft gallery illumination.",
                "https://images.unsplash.com/photo-1513694203232-719a280e022f?auto=format&fit=crop&w=1200&q=80",
                datetime.now().strftime("%Y-%m-%d %H:%M")
            ),
            (
                "Satori Minimalist Residence",
                "Interior",
                "Mumbai, Maharashtra",
                "2026",
                "2,400 sq. ft.",
                "Lime plaster walls, smoked oak, brushed bronze",
                "An understated coastal apartment stripped back to tactile plaster surfaces, custom joinery, and uninterrupted Arabian Sea sightlines.",
                "https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=1200&q=80",
                datetime.now().strftime("%Y-%m-%d %H:%M")
            )
        ]
        cur.executemany("""
            INSERT INTO projects (title, category, location, year, area, materials, description, image_source, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, sample_projects)

        sample_reviews = [
            (1, "Aarav Deshmukh", "Homeowner", 5, "The central courtyard keeps the entire house cool even in May. Every proportion feels intentional and calm.", "2026-11-14"),
            (2, "Meera Kulkarni", "Curator", 5, "Natural light inside the gallery shifts beautifully throughout the day without ever damaging the artwork.", "2026-11-28")
        ]
        cur.executemany("""
            INSERT INTO reviews (project_id, reviewer_name, reviewer_role, rating, comment, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, sample_reviews)

    conn.commit()
    conn.close()


init_db()

# ---------------------------------------------------------
# 3. SESSION STATE FOR ARCHITECT AUTHENTICATION
# ---------------------------------------------------------
if "is_architect" not in st.session_state:
    st.session_state.is_architect = False

# ---------------------------------------------------------
# 4. HELPER FUNCTIONS
# ---------------------------------------------------------
def save_uploaded_image(uploaded_file):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    clean_name = f"{timestamp}_{uploaded_file.name.replace(' ', '_')}"
    file_path = os.path.join(UPLOAD_DIR, clean_name)
    image = Image.open(uploaded_file)
    image.save(file_path)
    return file_path


def fetch_projects(category_filter="All"):
    conn = get_connection()
    cur = conn.cursor()
    if category_filter == "All":
        cur.execute("SELECT * FROM projects ORDER BY id DESC")
    else:
        cur.execute("SELECT * FROM projects WHERE category = ? ORDER BY id DESC", (category_filter,))
    rows = cur.fetchall()
    conn.close()
    return rows


def fetch_reviews_for_project(project_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM reviews WHERE project_id = ? ORDER BY id DESC", (project_id,))
    rows = cur.fetchall()
    conn.close()
    return rows


def get_project_rating_summary(project_id):
    reviews = fetch_reviews_for_project(project_id)
    if not reviews:
        return None, 0
    avg = sum(r["rating"] for r in reviews) / len(reviews)
    return round(avg, 1), len(reviews)


# ---------------------------------------------------------
# 5. SIDEBAR: ARCHITECT LOGIN / ADMIN CONTROLS
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("### Studio Access")
    if not st.session_state.is_architect:
        st.caption("Visitors can browse works and leave reviews freely. Architects may sign in below to manage works.")
        pwd_input = st.text_input("Architect Password", type="password", placeholder="Enter studio password")
        if st.button("Unlock Studio Mode", use_container_width=True):
            if pwd_input == ADMIN_PASSWORD:
                st.session_state.is_architect = True
                st.success("Studio Mode unlocked.")
                st.rerun()
            else:
                st.error("Incorrect password.")
    else:
        st.success("Signed in as Principal Architect")
        st.caption("You can now add, edit, or delete portfolio works on the main page.")
        if st.button("Lock Studio Mode (Logout)", use_container_width=True):
            st.session_state.is_architect = False
            st.rerun()

# ---------------------------------------------------------
# 6. TOP NAVIGATION & EDITORIAL HERO SECTION
# ---------------------------------------------------------
top_left, top_right = st.columns([4, 1])
with top_left:
    st.markdown('<div class="hero-eyebrow">KOVA ARCHITECTURAL PRACTICE • EST. 2019</div>', unsafe_allow_html=True)
with top_right:
    mode_label = "🔓 Architect Mode Active" if st.session_state.is_architect else "👁️ Public Visitor View"
    st.caption(mode_label)

st.markdown('<div class="hero-title">Space, Light & Honest Materiality.</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-subtitle">Selected residential, commercial, and interior architecture crafted with climate responsiveness, structural clarity, and timeless tactile materials.</div>',
    unsafe_allow_html=True
)
st.markdown("---")

# ---------------------------------------------------------
# 7. ARCHITECT ONLY: ADD NEW WORK PANEL
# ---------------------------------------------------------
if st.session_state.is_architect:
    with st.expander("➕ ARCHITECT STUDIO: ADD NEW COMPLETED WORK", expanded=True):
        with st.form("add_project_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                title = st.text_input("Project Title *", placeholder="e.g., Courtyard Brick House")
                category = st.selectbox("Category *", ["Residential", "Commercial", "Interior", "Public & Cultural"])
                location = st.text_input("Location *", placeholder="e.g., Nagpur, Maharashtra")
            with col2:
                year = st.text_input("Completion Year *", value="2026")
                area = st.text_input("Built-up Area *", placeholder="e.g., 3,600 sq. ft.")
                materials = st.text_input("Primary Materials *", placeholder="e.g., Exposed brick, teakwood, lime plaster")

            description = st.text_area("Architectural Concept & Description *", height=100)

            img_col1, img_col2 = st.columns(2)
            with img_col1:
                uploaded_img = st.file_uploader("Upload Project Photograph (JPG/PNG)", type=["jpg", "jpeg", "png"])
            with img_col2:
                image_url = st.text_input("Or Paste Image URL", placeholder="https://...")

            submitted = st.form_submit_button("Publish Work to Portfolio")
            if submitted:
                if not (title and location and year and area and materials and description):
                    st.error("Please fill in all required text fields.")
                elif not uploaded_img and not image_url:
                    st.error("Please either upload a photograph or paste an image URL.")
                else:
                    final_image = save_uploaded_image(uploaded_img) if uploaded_img else image_url.strip()
                    conn = get_connection()
                    cur = conn.cursor()
                    cur.execute("""
                        INSERT INTO projects (title, category, location, year, area, materials, description, image_source, created_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (title.strip(), category, location.strip(), year.strip(), area.strip(), materials.strip(), description.strip(), final_image, datetime.now().strftime("%Y-%m-%d %H:%M")))
                    conn.commit()
                    conn.close()
                    st.success(f"'{title}' has been published to the portfolio!")
                    st.rerun()

# ---------------------------------------------------------
# 8. SELECTED WORKS GALLERY (FILTERABLE)
# ---------------------------------------------------------
header_col, filter_col = st.columns([3, 1])
with header_col:
    st.markdown("## Selected Works")
with filter_col:
    selected_category = st.selectbox(
        "Filter by Discipline",
        ["All", "Residential", "Commercial", "Interior", "Public & Cultural"],
        label_visibility="collapsed"
    )

projects = fetch_projects(selected_category)

if not projects:
    st.info("No projects found in this category yet.")
else:
    for proj in projects:
        avg_rating, review_count = get_project_rating_summary(proj["id"])
        rating_badge = f"★ {avg_rating} ({review_count} reviews)" if avg_rating else "No reviews yet"

        with st.container():
            st.markdown('<div class="project-card">', unsafe_allow_html=True)
            img_col, info_col = st.columns([1.15, 1.35], gap="large")

            with img_col:
                try:
                    st.image(proj["image_source"], use_container_width=True)
                except Exception:
                    st.warning("Image could not be loaded.")

            with info_col:
                st.markdown(f'<div class="meta-tag">{proj["category"]} • {proj["location"]} • {proj["year"]}</div>', unsafe_allow_html=True)
                st.markdown(f"### {proj['title']}")
                st.caption(f"**Built Area:** {proj['area']}  |  **Materials:** {proj['materials']}  |  **Rating:** {rating_badge}")
                st.write(proj["description"])

                # -------------------------------------------------
                # ARCHITECT ONLY: EDIT & DELETE CONTROLS
                # -------------------------------------------------
                if st.session_state.is_architect:
                    with st.expander("✏️ Edit or Delete This Work (Architect Only)"):
                        with st.form(f"edit_form_{proj['id']}"):
                            e_title = st.text_input("Title", value=proj["title"])
                            e_cat_options = ["Residential", "Commercial", "Interior", "Public & Cultural"]
                            e_cat_idx = e_cat_options.index(proj["category"]) if proj["category"] in e_cat_options else 0
                            e_category = st.selectbox("Category", e_cat_options, index=e_cat_idx)
                            e_loc = st.text_input("Location", value=proj["location"])
                            e_year = st.text_input("Year", value=proj["year"])
                            e_area = st.text_input("Area", value=proj["area"])
                            e_mat = st.text_input("Materials", value=proj["materials"])
                            e_desc = st.text_area("Description", value=proj["description"])
                            e_new_img = st.file_uploader("Replace Photo (Optional)", type=["jpg", "jpeg", "png"], key=f"up_{proj['id']}")

                            c_save, c_del = st.columns(2)
                            save_btn = c_save.form_submit_button("Save Changes")
                            del_btn = c_del.form_submit_button("Delete Work")

                            if save_btn:
                                updated_img = save_uploaded_image(e_new_img) if e_new_img else proj["image_source"]
                                conn = get_connection()
                                cur = conn.cursor()
                                cur.execute("""
                                    UPDATE projects
                                    SET title=?, category=?, location=?, year=?, area=?, materials=?, description=?, image_source=?
                                    WHERE id=?
                                """, (e_title, e_category, e_loc, e_year, e_area, e_mat, e_desc, updated_img, proj["id"]))
                                conn.commit()
                                conn.close()
                                st.success("Project updated.")
                                st.rerun()

                            if del_btn:
                                conn = get_connection()
                                cur = conn.cursor()
                                cur.execute("DELETE FROM reviews WHERE project_id=?", (proj["id"],))
                                cur.execute("DELETE FROM projects WHERE id=?", (proj["id"],))
                                conn.commit()
                                conn.close()
                                st.warning("Project deleted.")
                                st.rerun()

                # -------------------------------------------------
                # VISITOR & CLIENT REVIEWS SECTION (OPEN TO ALL)
                # -------------------------------------------------
                with st.expander(f"💬 Client & Visitor Reviews ({review_count}) — Leave a Review"):
                    proj_reviews = fetch_reviews_for_project(proj["id"])
                    if proj_reviews:
                        for rev in proj_reviews:
                            stars = "★" * rev["rating"] + "☆" * (5 - rev["rating"])
                            st.markdown(f"""
                            <div class="review-box">
                                <strong>{rev['reviewer_name']}</strong> <span style="color:#8C6D46; font-size:0.85rem;">({rev['reviewer_role']})</span>
                                <span style="float:right; color:#8C6D46;">{stars}</span><br/>
                                <span style="font-size:0.92rem; color:#2C2A27;">{rev['comment']}</span><br/>
                                <span style="font-size:0.75rem; color:#7A756E;">Posted on {rev['created_at']}</span>
                            </div>
                            """, unsafe_allow_html=True)
                    else:
                        st.caption("No reviews yet. Be the first visitor or client to share feedback on this work.")

                    st.markdown("**Write a Review**")
                    with st.form(f"review_form_{proj['id']}", clear_on_submit=True):
                        r_col1, r_col2, r_col3 = st.columns([1.2, 1, 0.8])
                        with r_col1:
                            r_name = st.text_input("Your Name *", placeholder="e.g., Rohan Joshi")
                        with r_col2:
                            r_role = st.selectbox("Your Role", ["Visitor", "Client / Homeowner", "Fellow Architect", "Consultant"])
                        with r_col3:
                            r_rating = st.selectbox("Rating", [5, 4, 3, 2, 1], format_func=lambda x: f"{x} ★")

                        r_comment = st.text_area("Your Feedback *", placeholder="Share your thoughts on the spatial design, light, or materials...", height=80)
                        submit_review = st.form_submit_button("Submit Review")

                        if submit_review:
                            if not r_name.strip() or not r_comment.strip():
                                st.error("Please enter your name and review comment.")
                            else:
                                conn = get_connection()
                                cur = conn.cursor()
                                cur.execute("""
                                    INSERT INTO reviews (project_id, reviewer_name, reviewer_role, rating, comment, created_at)
                                    VALUES (?, ?, ?, ?, ?, ?)
                                """, (proj["id"], r_name.strip(), r_role, r_rating, r_comment.strip(), datetime.now().strftime("%Y-%m-%d")))
                                conn.commit()
                                conn.close()
                                st.success("Thank you! Your review has been posted.")
                                st.rerun()

            st.markdown('</div>', unsafe_allow_html=True)

# ---------------------------------------------------------
# 9. ARCHITECTURAL PHILOSOPHY & STUDIO CONTACT FOOTER
# ---------------------------------------------------------
st.markdown("---")
st.markdown("## Architectural Philosophy & Studio Inquiries")
p1, p2, p3 = st.columns(3)
with p1:
    st.markdown("#### 01. Climate & Context")
    st.write("Every structure responds directly to local sun paths, prevailing winds, and regional stone and timber traditions.")
with p2:
    st.markdown("#### 02. Honest Materials")
    st.write("We celebrate raw concrete, lime plaster, exposed brick, and natural wood that age gracefully over decades.")
with p3:
    st.markdown("#### 03. Studio Contact")
    st.write("📍 Civil Lines, Nagpur, Maharashtra\n\n✉️ studio@kova-architects.in\n\n📞 +91 712 255 0194")