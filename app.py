import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import os
import tempfile
import time
import json
import traceback
import textwrap

# Import backend modules
try:
    from src.parser import parse_resume
    from src.extractor import extract_all, extract_skills
    from src.scorer import load_semantic_model, score_candidate
    from src.ranker import rank_candidates, get_top_n, get_shortlist, get_ranking_summary
    from src.exporter import export_csv, export_json, get_csv_download_data, get_json_download_data
    from src.database import init_db, insert_candidate, insert_session, get_all_candidates, clear_database
    from src.utils import setup_logging, get_timestamp, ensure_directory, get_recommendation, SKILLS_DICTIONARY
except ImportError:
    # Dummy implementation for development if src modules are not present yet
    st.warning("Backend modules not found. Using mock implementations for UI testing.")
    pass

st.set_page_config(
    page_title='AI Resume Screening Agent',
    page_icon='🎯',
    layout='wide',
    initial_sidebar_state='expanded'
)

# Custom CSS for premium look
st.markdown("""
<style>
    /* Global Styles */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    .stApp {
        background-color: #f8fafc;
        background-image: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
    }

    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 1px solid #e2e8f0;
        box-shadow: 2px 0 10px rgba(0,0,0,0.02);
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #0f172a;
        font-weight: 600 !important;
    }
    
    /* Metric Cards */
    div[data-testid="metric-container"] {
        background-color: white;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
        border: 1px solid #f1f5f9;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    div[data-testid="metric-container"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
    }
    
    /* Recommendation Badges */
    .badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.85rem;
        font-weight: 600;
        text-align: center;
    }
    .badge-strongly-recommended { background-color: #dcfce7; color: #166534; }
    .badge-recommended { background-color: #dbeafe; color: #1e40af; }
    .badge-maybe { background-color: #ffedd5; color: #9a3412; }
    .badge-not-recommended { background-color: #fee2e2; color: #991b1b; }
    
    /* Skill Tags */
    .skill-tag {
        display: inline-block;
        padding: 4px 10px;
        margin: 2px;
        background-color: #f1f5f9;
        color: #334155;
        border-radius: 6px;
        font-size: 0.8rem;
        border: 1px solid #e2e8f0;
    }
    .skill-matched { background-color: #dcfce7; border-color: #bbf7d0; color: #166534; }
    .skill-missing { background-color: #fee2e2; border-color: #fecaca; color: #991b1b; }
    
    /* Score Bar */
    .score-bar-bg {
        width: 100%;
        background-color: #e2e8f0;
        border-radius: 9999px;
        height: 8px;
        margin-top: 4px;
        overflow: hidden;
    }
    .score-bar-fill {
        height: 100%;
        border-radius: 9999px;
    }
    
    /* Cards */
    .premium-card {
        background-color: white;
        border-radius: 12px;
        padding: 24px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
        border: 1px solid #f1f5f9;
        margin-bottom: 24px;
    }
    
    /* Custom button styling */
    .stButton > button {
        border-radius: 8px;
        font-weight: 500;
        transition: all 0.2s ease;
    }
    
</style>
""", unsafe_allow_html=True)

# Helper function to render badges
def render_badge(recommendation):
    rec_lower = recommendation.lower()
    if "strongly" in rec_lower:
        class_name = "badge-strongly-recommended"
    elif "not" in rec_lower:
        class_name = "badge-not-recommended"
    elif "maybe" in rec_lower:
        class_name = "badge-maybe"
    else:
        class_name = "badge-recommended"
    return f'<span class="badge {class_name}">{recommendation}</span>'

# Session State Initialization
if 'results' not in st.session_state:
    st.session_state['results'] = None
if 'ranked_candidates' not in st.session_state:
    st.session_state['ranked_candidates'] = None
if 'jd_text' not in st.session_state:
    st.session_state['jd_text'] = ''
if 'jd_skills' not in st.session_state:
    st.session_state['jd_skills'] = []
if 'screening_complete' not in st.session_state:
    st.session_state['screening_complete'] = False

@st.cache_resource
def get_model():
    return load_semantic_model()

def render_home():
    st.markdown("<h1 style='text-align: center; font-size: 3rem; margin-bottom: 0;'>AI Resume Screening Agent</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; font-size: 1.2rem; color: #64748b; margin-bottom: 3rem;'>Intelligent candidate evaluation powered by NLP</p>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        <div class="premium-card" style="text-align: center; height: 100%;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">🔍</div>
            <h3>Smart Parsing</h3>
            <p style="color: #64748b;">Seamlessly process PDF, DOCX, and TXT files, extracting key candidate information with high accuracy.</p>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class="premium-card" style="text-align: center; height: 100%;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">🧠</div>
            <h3>Dual NLP Engine</h3>
            <p style="color: #64748b;">Combines traditional TF-IDF keyword matching with advanced semantic analysis for deeper understanding.</p>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div class="premium-card" style="text-align: center; height: 100%;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">📊</div>
            <h3>Data-Driven Rankings</h3>
            <p style="color: #64748b;">Calculates a comprehensive final score based on skills, education, and semantic similarity to the Job Description.</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("### Scoring Formula")
    st.info("**Final Score** = (Semantic Score × 0.4) + (Skill Match Score × 0.4) + (TF-IDF Score × 0.1) + (Education Match Score × 0.1)")
    
    st.markdown("### How It Works")
    st.markdown("""
    1. **Input Job Description**: Paste your JD or upload a text file.
    2. **Upload Resumes**: Select one or multiple candidate resumes.
    3. **Run Analysis**: The AI extracts details, skills, and semantics.
    4. **Review Results**: Explore rankings, detailed profiles, and rich analytics.
    """)
    st.markdown("<hr style='margin-top: 3rem;'/><p style='text-align: center; color: #94a3b8; font-size: 0.9rem;'>Version 1.0.0 | AI Resume Screening Agent</p>", unsafe_allow_html=True)

def render_screen_resumes():
    st.title("📋 Screen Resumes")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("### Step 1: Job Description")
        jd_input_method = st.radio("Input method", ["Paste Text", "Upload File"], horizontal=True, label_visibility="collapsed")
        
        if jd_input_method == "Paste Text":
            jd_text = st.text_area("Paste Job Description here:", height=250, value=st.session_state['jd_text'])
        else:
            jd_file = st.file_uploader("Upload JD (.txt)", type=["txt"])
            jd_text = ""
            if jd_file:
                jd_text = jd_file.read().decode('utf-8')
                st.success("JD loaded successfully.")
                st.text_area("Preview:", value=jd_text[:500] + "...", height=150, disabled=True)
        
        # Extract JD skills on the fly for preview if there is text
        jd_skills_preview = []
        if jd_text:
            try:
                jd_skills_preview = extract_skills(jd_text)
                if jd_skills_preview:
                    st.markdown("**Detected Skills:**")
                    skills_html = "".join([f'<span class="skill-tag">{s}</span>' for s in jd_skills_preview[:15]])
                    if len(jd_skills_preview) > 15:
                        skills_html += f'<span class="skill-tag" style="background: transparent; border: none;">+{len(jd_skills_preview)-15} more</span>'
                    st.markdown(skills_html, unsafe_allow_html=True)
            except Exception as e:
                pass

    with col2:
        st.markdown("### Step 2: Upload Resumes")
        uploaded_files = st.file_uploader("Select Candidate Resumes", type=["pdf", "docx", "txt"], accept_multiple_files=True)
        if uploaded_files:
            st.info(f"Ready to process {len(uploaded_files)} candidate(s).")
            
        st.markdown("### Step 3: Run Screening")
        start_btn = st.button("🚀 Start Screening Process", type="primary", use_container_width=True, disabled=not (jd_text and uploaded_files))
        
        if not jd_text and uploaded_files:
            st.warning("Please provide a Job Description.")
        elif jd_text and not uploaded_files:
            st.warning("Please upload at least one resume.")
            
    if start_btn and jd_text and uploaded_files:
        st.session_state['jd_text'] = jd_text
        try:
            jd_skills = extract_skills(jd_text)
            st.session_state['jd_skills'] = jd_skills
            
            with st.status("Screening Candidates...", expanded=True) as status:
                st.write("Loading NLP Model...")
                model = get_model()
                
                temp_dir = tempfile.mkdtemp()
                parsed_resumes = []
                
                progress_bar = st.progress(0)
                
                for i, u_file in enumerate(uploaded_files):
                    st.write(f"Parsing resume {i+1} of {len(uploaded_files)}: {u_file.name}")
                    file_path = os.path.join(temp_dir, u_file.name)
                    with open(file_path, "wb") as f:
                        f.write(u_file.getbuffer())
                        
                    parsed = parse_resume(file_path)
                    parsed_resumes.append(parsed)
                    progress_bar.progress((i + 0.5) / len(uploaded_files))
                
                st.write("Extracting details and scoring candidates...")
                candidates = []
                for i, p in enumerate(parsed_resumes):
                    if p['status'] == 'success':
                        info = extract_all(p['text'])
                        score_res = score_candidate(jd_text, jd_skills, p['text'], info, model)
                        candidate = {
                            'id': f"CAND-{int(time.time())}-{i}",
                            'filename': p['filename'],
                            'text': p['text'],
                            **info,
                            **score_res
                        }
                        candidates.append(candidate)
                    else:
                        st.error(f"Failed to parse {p['filename']}: {p['error_message']}")
                    progress_bar.progress((i + 1) / len(uploaded_files))
                
                st.write("Ranking results...")
                ranked = rank_candidates(candidates)
                
                # Try saving to DB
                try:
                    init_db()
                    for c in ranked:
                        insert_candidate(c)
                    insert_session(jd_text, len(ranked))
                except Exception as e:
                    st.warning(f"Could not save to database: {e}")
                
                st.session_state['results'] = candidates
                st.session_state['ranked_candidates'] = ranked
                st.session_state['screening_complete'] = True
                
                status.update(label="Screening Complete!", state="complete", expanded=False)
                
            st.success("Successfully processed all candidates!")
            
            # Summary
            st.markdown("### Top Candidates Preview")
            top_3 = get_top_n(ranked, 3)
            
            cols = st.columns(min(3, len(top_3)))
            for i, (col, c) in enumerate(zip(cols, top_3)):
                with col:
                    st.markdown(f"""
                    <div class="premium-card">
                        <h4 style="margin:0 0 5px 0;">{i+1}. {c['name']}</h4>
                        <div style="font-size:1.8rem; font-weight:700; color:#0f172a;">{c['final_score']:.1f}<span style="font-size:1rem; color:#64748b;">/100</span></div>
                        <div style="margin: 10px 0;">{render_badge(c['recommendation'])}</div>
                    </div>
                    """, unsafe_allow_html=True)
            
            st.info("Navigate to the **Rankings** page for full results or **Analytics** for insights.")
            
        except Exception as e:
            st.error(f"An error occurred during screening: {str(e)}")
            st.code(traceback.format_exc())

def render_rankings():
    st.title("📊 Rankings")
    
    if not st.session_state['screening_complete']:
        st.warning("No screening results available. Please go to 'Screen Resumes' first.")
        return
        
    ranked = st.session_state['ranked_candidates']
    summary = get_ranking_summary(ranked)
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Candidates", summary.get('total_candidates', len(ranked)))
    col2.metric("Average Score", f"{summary.get('average_score', summary.get('avg_score', 0.0)):.1f}")
    col3.metric("Top Score", f"{summary.get('top_score', summary.get('max_score', 0.0)):.1f}")
    col4.metric("Shortlisted", summary.get('shortlisted_count', 0))
    
    st.markdown("### Full Ranking")
    
    html_header = textwrap.dedent("""
    <style>
        .styled-table { border-collapse: collapse; width: 100%; border-radius: 8px; overflow: hidden; box-shadow: 0 0 20px rgba(0, 0, 0, 0.05); margin-bottom: 20px; }
        .styled-table thead tr { background-color: #f8fafc; color: #475569; text-align: left; font-size: 0.9rem; }
        .styled-table th, .styled-table td { padding: 12px 15px; border-bottom: 1px solid #f1f5f9; }
        .styled-table tbody tr:hover { background-color: #f8fafc; }
    </style>
    <table class="styled-table">
        <thead>
            <tr>
                <th>Rank</th>
                <th>Name</th>
                <th>Score</th>
                <th>Recommendation</th>
                <th>Top Skills</th>
            </tr>
        </thead>
        <tbody>
    """).strip()
    
    def get_color(score):
        if score >= 80: return "#22c55e"
        if score >= 60: return "#3b82f6"
        if score >= 40: return "#f59e0b"
        return "#ef4444"
        
    rows = []
    for i, c in enumerate(ranked):
        score_pct = min(100, max(0, c.get('final_score', 0)))
        color = get_color(score_pct)
        score_bar = (
            f'<div style="display:flex; align-items:center; gap:10px;">'
            f'<div style="width:50px; font-weight:600;">{c.get("final_score", 0):.1f}</div>'
            f'<div style="flex-grow:1; background:#e2e8f0; height:6px; border-radius:3px;">'
            f'<div style="width:{score_pct}%; background:{color}; height:100%; border-radius:3px;"></div>'
            f'</div></div>'
        )
        
        matched = c.get('matched_skills', [])
        skills = ", ".join(matched[:3]) + ("..." if len(matched) > 3 else "")
        if not skills: skills = "None"
        
        badge = render_badge(c.get('recommendation', 'Not Recommended'))
        row = f"""<tr>
<td style="font-weight:600; color:#64748b;">#{i+1}</td>
<td style="font-weight:500;">{c.get('name', 'Unknown')}</td>
<td style="width: 25%;">{score_bar}</td>
<td>{badge}</td>
<td style="font-size:0.9rem; color:#64748b;">{skills}</td>
</tr>"""
        rows.append(row)
        
    full_table = html_header + "".join(rows) + "</tbody></table>"
    st.markdown(full_table, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### Detailed Reasoning")
    for i, c in enumerate(ranked):
        with st.expander(f"#{i+1} {c['name']} - {c['final_score']:.1f}"):
            st.markdown(f"**Reasoning:** {c['reasoning']}")
            if c.get('experience_bracket'):
                st.write(f"**Experience:** {c['experience_bracket']} ({c.get('experience_years', 0)} years)")

def render_candidate_details():
    st.title("🔍 Candidate Details")
    
    if not st.session_state['screening_complete']:
        st.warning("No screening results available.")
        return
        
    ranked = st.session_state['ranked_candidates']
    
    candidate_names = [f"#{i+1} {c['name']} ({c['final_score']:.1f})" for i, c in enumerate(ranked)]
    selected_name = st.selectbox("Select Candidate", candidate_names)
    
    idx = candidate_names.index(selected_name)
    c = ranked[idx]
    
    st.markdown(f"""
    <div class="premium-card" style="display: flex; justify-content: space-between; align-items: flex-start;">
        <div>
            <h2 style="margin-top: 0; margin-bottom: 5px;">{c['name']}</h2>
            <div style="color: #64748b; font-size: 0.95rem; display: flex; gap: 15px; margin-bottom: 15px;">
                <span>📧 {c.get('email', 'N/A')}</span>
                <span>📱 {c.get('phone', 'N/A')}</span>
            </div>
        </div>
        <div style="text-align: right;">
            <div style="font-size: 2.5rem; font-weight: 700; line-height: 1; margin-bottom: 10px;">{c['final_score']:.1f}</div>
            {render_badge(c['recommendation'])}
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### Skills Analysis")
        st.markdown("**Matched Skills (Required & Present):**")
        if c['matched_skills']:
            html = "".join([f'<span class="skill-tag skill-matched">{s}</span>' for s in c['matched_skills']])
            st.markdown(html, unsafe_allow_html=True)
        else:
            st.write("None")
            
        st.markdown("**Missing Skills (Required but Missing):**")
        if c['missing_skills']:
            html = "".join([f'<span class="skill-tag skill-missing">{s}</span>' for s in c['missing_skills']])
            st.markdown(html, unsafe_allow_html=True)
        else:
            st.write("None")
            
        st.markdown("**Other Extracted Skills:**")
        other_skills = set(c['skills']) - set(c['matched_skills'])
        if other_skills:
            html = "".join([f'<span class="skill-tag">{s}</span>' for s in list(other_skills)[:20]])
            if len(other_skills) > 20: html += f'<span class="skill-tag" style="background:transparent; border:none;">+{len(other_skills)-20} more</span>'
            st.markdown(html, unsafe_allow_html=True)
        else:
            st.write("None")
            
        st.markdown("### Profile Summary")
        st.markdown(f"**Reasoning:** {c['reasoning']}")
        st.markdown(f"**Experience:** {c.get('experience_bracket', 'Unknown')} ({c.get('experience_years', 0)} years)")
        
        if c.get('education'):
            st.markdown("**Education:**")
            for ed in c['education']:
                deg = ed.get('degree', 'Degree').title() if isinstance(ed.get('degree'), str) else 'Degree'
                fld = ed.get('field') or ed.get('major') or 'Unknown'
                st.write(f"- {deg} in {fld}")
                
        if c.get('certifications'):
            st.markdown("**Certifications:**")
            st.write(", ".join(c['certifications']))
            
    with col2:
        st.markdown("### Score Breakdown")
        with st.container():
            sem = float(c.get('semantic_score', 0))
            sk = float(c.get('skill_match_score', 0))
            tfidf = float(c.get('tfidf_score', 0))
            edu = float(c.get('education_match_score', 0))
            
            st.write("**Semantic Match**")
            st.progress(min(1.0, max(0.0, sem)))
            st.caption(f"{sem*100:.1f}%")
            
            st.write("**Skill Match**")
            st.progress(min(1.0, max(0.0, sk)))
            st.caption(f"{sk*100:.1f}%")
            
            st.write("**TF-IDF Keyword Match**")
            st.progress(min(1.0, max(0.0, tfidf)))
            st.caption(f"{tfidf*100:.1f}%")
            
            st.write("**Education Match**")
            st.progress(min(1.0, max(0.0, edu)))
            st.caption(f"{edu*100:.1f}%")

def render_compare():
    st.title("⚖️ Compare Candidates")
    
    if not st.session_state['screening_complete']:
        st.warning("No screening results available.")
        return
        
    ranked = st.session_state['ranked_candidates']
    
    options = {c['name']: c for c in ranked}
    selected_names = st.multiselect("Select 2-3 candidates to compare:", list(options.keys()), default=list(options.keys())[:min(2, len(options))])
    
    if len(selected_names) < 2:
        st.info("Please select at least 2 candidates to compare.")
        return
    if len(selected_names) > 3:
        st.warning("Comparing more than 3 candidates may be cluttered. Showing first 3.")
        selected_names = selected_names[:3]
        
    selected_cands = [options[name] for name in selected_names]
    
    st.markdown("### Score Comparison")
    
    # Radar Chart
    categories = ['Semantic', 'Skills', 'Keywords (TF-IDF)', 'Education']
    
    fig = go.Figure()
    for c in selected_cands:
        fig.add_trace(go.Scatterpolar(
            r=[c.get('semantic_score',0)*100, c.get('skill_match_score',0)*100, c.get('tfidf_score',0)*100, c.get('education_match_score',0)*100],
            theta=categories,
            fill='toself',
            name=c['name']
        ))
        
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=True,
        margin=dict(l=40, r=40, t=40, b=40),
        height=400
    )
    st.plotly_chart(fig, use_container_width=True)
    
    cols = st.columns(len(selected_cands))
    for i, c in enumerate(selected_cands):
        with cols[i]:
            st.markdown(f"""
            <div class="premium-card">
                <h3 style="margin-top:0;">{c['name']}</h3>
                <div style="font-size:2rem; font-weight:700; margin-bottom:10px;">{c['final_score']:.1f}</div>
                {render_badge(c['recommendation'])}
                <hr>
                <p><strong>Matched Skills:</strong> {len(c.get('matched_skills',[]))}</p>
                <p><strong>Experience:</strong> {c.get('experience_years', 0)} yrs</p>
            </div>
            """, unsafe_allow_html=True)

def render_analytics():
    st.title("📈 Analytics")
    
    if not st.session_state['screening_complete']:
        st.warning("No screening results available.")
        return
        
    ranked = st.session_state['ranked_candidates']
    df = pd.DataFrame(ranked)
    
    # Row 1
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### Candidate Scores")
        df_sorted = df.sort_values('final_score', ascending=True)
        fig1 = px.bar(df_sorted, x='final_score', y='name', orientation='h', color='final_score', color_continuous_scale='Tealrose')
        fig1.update_layout(height=350, margin=dict(l=0, r=0, t=0, b=0))
        st.plotly_chart(fig1, use_container_width=True)
        
    with col2:
        st.markdown("### Score Distribution")
        fig2 = px.histogram(df, x='final_score', nbins=10, color_discrete_sequence=['#3b82f6'])
        fig2.update_layout(height=350, margin=dict(l=0, r=0, t=0, b=0), bargap=0.1)
        st.plotly_chart(fig2, use_container_width=True)
        
    st.markdown("---")
    
    # Row 2
    col3, col4 = st.columns(2)
    with col3:
        st.markdown("### Top Skills Found")
        all_skills = []
        for c in ranked:
            all_skills.extend(c.get('skills', []))
        if all_skills:
            skill_counts = pd.Series(all_skills).value_counts().head(10).reset_index()
            skill_counts.columns = ['Skill', 'Count']
            fig3 = px.bar(skill_counts, x='Skill', y='Count', color='Count', color_continuous_scale='Tealrose')
            fig3.update_layout(height=350, margin=dict(l=0, r=0, t=0, b=0))
            st.plotly_chart(fig3, use_container_width=True)
        else:
            st.info("No skills extracted.")
            
    with col4:
        st.markdown("### Required Skill Fulfillment")
        jd_skills = st.session_state.get('jd_skills', [])
        if jd_skills:
            fulfillment = []
            for s in jd_skills:
                count = sum(1 for c in ranked if s in c.get('matched_skills', []))
                fulfillment.append({'Skill': s, 'Count': count})
            df_full = pd.DataFrame(fulfillment).sort_values('Count', ascending=False)
            fig4 = px.bar(df_full, x='Skill', y='Count', color='Count', color_continuous_scale='Reds_r')
            fig4.update_layout(height=350, margin=dict(l=0, r=0, t=0, b=0))
            st.plotly_chart(fig4, use_container_width=True)
        else:
            st.info("No required skills defined.")

    st.markdown("---")
    
    # Row 3
    col5, col6 = st.columns(2)
    with col5:
        st.markdown("### Experience Distribution")
        exp = df['experience_bracket'].value_counts().reset_index()
        exp.columns = ['Bracket', 'Count']
        fig5 = px.pie(exp, names='Bracket', values='Count', hole=0.4, color_discrete_sequence=px.colors.qualitative.Pastel)
        fig5.update_layout(height=350, margin=dict(l=0, r=0, t=0, b=0))
        st.plotly_chart(fig5, use_container_width=True)
        
    with col6:
        st.markdown("### Recommendation Distribution")
        recs = df['recommendation'].value_counts().reset_index()
        recs.columns = ['Recommendation', 'Count']
        
        color_map = {
            'Strongly Recommended': '#22c55e',
            'Recommended': '#3b82f6',
            'Maybe': '#f59e0b',
            'Not Recommended': '#ef4444'
        }
        fig6 = px.pie(recs, names='Recommendation', values='Count', color='Recommendation', color_discrete_map=color_map)
        fig6.update_layout(height=350, margin=dict(l=0, r=0, t=0, b=0))
        st.plotly_chart(fig6, use_container_width=True)

def render_export():
    st.title("💾 Export & Database")
    
    if st.session_state['screening_complete']:
        ranked = st.session_state['ranked_candidates']
        
        st.markdown("### Export Current Results")
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            <div class="premium-card">
                <h3>CSV Export</h3>
                <p>Download the ranking results as a spreadsheet-compatible CSV file.</p>
            </div>
            """, unsafe_allow_html=True)
            try:
                csv_data = get_csv_download_data(ranked)
                st.download_button("Download CSV", data=csv_data, file_name=f"rankings_{get_timestamp()}.csv", mime="text/csv", use_container_width=True)
            except:
                st.error("CSV Export unavailable.")
                
        with col2:
            st.markdown("""
            <div class="premium-card">
                <h3>JSON Export</h3>
                <p>Download the full detailed dataset including all extracted text and skills.</p>
            </div>
            """, unsafe_allow_html=True)
            try:
                json_data = get_json_download_data(ranked)
                st.download_button("Download JSON", data=json_data, file_name=f"results_{get_timestamp()}.json", mime="application/json", use_container_width=True)
            except:
                st.error("JSON Export unavailable.")
    else:
        st.info("Run a screening first to export results.")
        
    st.markdown("---")
    st.markdown("### Database Management")
    
    try:
        init_db()
        all_cands = get_all_candidates()
        st.write(f"Total candidates in database: **{len(all_cands)}**")
        
        if st.button("Clear Database", type="secondary"):
            clear_database()
            st.success("Database cleared successfully.")
            st.rerun()
    except Exception as e:
        st.warning(f"Database unavailable: {e}")

# Sidebar Navigation
st.sidebar.markdown("""
<div style="text-align: center; margin-bottom: 20px;">
    <div style="font-size: 3rem;">🎯</div>
    <h2 style="margin: 0; color: #0f172a;">AI Screener</h2>
</div>
""", unsafe_allow_html=True)

pages = {
    "🏠 Home": render_home,
    "📋 Screen Resumes": render_screen_resumes,
    "📊 Rankings": render_rankings,
    "🔍 Candidate Details": render_candidate_details,
    "⚖️ Compare Candidates": render_compare,
    "📈 Analytics": render_analytics,
    "💾 Export & Database": render_export
}

selection = st.sidebar.radio("Navigation", list(pages.keys()))

st.sidebar.markdown("---")
if st.session_state['screening_complete']:
    st.sidebar.success("✅ Screening Active")
    st.sidebar.write(f"Candidates: {len(st.session_state['ranked_candidates'])}")
else:
    st.sidebar.info("⏳ Waiting for input")

# Render selected page
pages[selection]()
