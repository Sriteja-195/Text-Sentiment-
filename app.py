import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
from pathlib import Path
import json, uuid, io

from sentiment import analyze_sentiment
from storage import load_reviews, save_review, export_json, ensure_data_files
from reports import sentiment_summary, create_sentiment_chart, create_timeline_chart

ROOT = Path(__file__).parent
DATA = ROOT / "data"
CSV_PATH, JSON_PATH = DATA / "reviews.csv", DATA / "reviews.json"

st.set_page_config(page_title="MoodLens 2.0 | Sentiment Studio", page_icon="💜",
                   layout="wide", initial_sidebar_state="expanded")
ensure_data_files(CSV_PATH, JSON_PATH)

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');
:root{--ink:#20213d;--muted:#777b98;--violet:#7055e8;--pink:#df75b2}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.stApp{background:radial-gradient(ellipse at 10% 0%,#e9e5ff 0,transparent 32%),radial-gradient(ellipse at 95% 5%,#ffe6f2 0,transparent 28%),linear-gradient(135deg,#f8f8ff,#f7fbff 55%,#fff8fc);color:var(--ink)}
.block-container{max-width:1320px;padding-top:2rem;padding-bottom:3rem}
h1,h2,h3{font-family:'Manrope',sans-serif;letter-spacing:-.035em;color:#282448}
.hero{padding:32px 36px;border-radius:25px;color:white;background:linear-gradient(110deg,#4336a8,#765be9 55%,#d66fa9);box-shadow:0 18px 48px #6552bd30;animation:rise .65s ease both;position:relative;overflow:hidden}
.hero h1{color:white!important;font-size:2.7rem;margin:.25rem 0}.hero p{color:#f3efff;margin:0}
@keyframes rise{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:translateY(0)}}
div[data-testid="stMetric"]{background:#ffffffd9;border:1px solid #e8e6f5;border-radius:18px;padding:17px;box-shadow:0 8px 24px #25234b0b;transition:.2s}
div[data-testid="stMetric"]:hover{transform:translateY(-3px)}
div[data-testid="stMetricValue"]{color:#5540bd;font-weight:800}
.stButton>button,.stDownloadButton>button{border:0;border-radius:12px;background:linear-gradient(105deg,#5948cf,#9669e8);color:white;font-weight:700;padding:.65rem 1rem;transition:.2s}
.stButton>button:hover,.stDownloadButton>button:hover{color:white;transform:translateY(-2px);box-shadow:0 8px 20px #7055e833}
.panel{background:#ffffffd9;border:1px solid #e9e7f5;border-radius:19px;padding:20px 22px;box-shadow:0 8px 24px #29264b0a;margin-bottom:12px}
.pill{display:inline-block;background:#efebff;color:#644ed0;padding:5px 10px;border-radius:99px;font-size:.7rem;font-weight:800;letter-spacing:.08em}
div[data-testid="stSidebar"]{background:linear-gradient(180deg,#efedff,#f8f8ff 60%,#fff3fa);border-right:1px solid #e6e2f4}
textarea,input{border-radius:12px!important}
footer{visibility:hidden}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

def get_reviews():
    return load_reviews(CSV_PATH)

def make_header():
    st.markdown("""<div class="hero"><span style="font-size:.72rem;letter-spacing:2px;font-weight:800">PYTHON FOR GOOD · PROJECT 116</span><h1>💜 MoodLens 2.0</h1><p>Text Sentiment Studio — explore the emotion behind everyday words.</p></div>""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 💜 MoodLens 2.0")
    st.caption("TEXT SENTIMENT STUDIO")
    page = st.radio("WORKSPACE", ["🏠 Dashboard","✨ Analyse Text","🗂️ Review Library","📊 Insights","📥 Batch Analysis","ℹ️ About"])
    st.divider()
    st.caption("A simple workflow")
    st.markdown("1. Enter or upload text\n2. Analyse sentiment\n3. Save and search reviews\n4. Explore visual reports")
    st.divider()
    st.caption("Python · Streamlit · Pandas · Matplotlib")

make_header()
reviews = get_reviews()
summary = sentiment_summary(reviews)

if page == "🏠 Dashboard":
    st.write("")
    st.subheader("Your workspace at a glance")
    a,b,c,d = st.columns(4)
    a.metric("Total reviews", summary["total"])
    b.metric("😊 Positive", summary["positive"], f'{summary["positive_pct"]}%')
    c.metric("🙁 Negative", summary["negative"], f'{summary["negative_pct"]}%')
    d.metric("😐 Neutral", summary["neutral"], f'{summary["neutral_pct"]}%')
    left,right = st.columns([1.1,.9])
    with left:
        st.markdown("""<div class="panel"><span class="pill">WELCOME BACK</span><h3>Turn words into useful insights.</h3><p>Analyse individual reviews, explore saved feedback, and understand sentiment patterns through clear visual reports.</p></div>""", unsafe_allow_html=True)
        st.markdown("### What you can do")
        x,y = st.columns(2)
        x.markdown('<div class="panel">✨ <b>Smart analysis</b><br>Negation and intensity-aware word scoring.</div>',unsafe_allow_html=True)
        y.markdown('<div class="panel">📚 <b>Review library</b><br>Search, filter and export saved reviews.</div>',unsafe_allow_html=True)
        x.markdown('<div class="panel">📊 <b>Visual insights</b><br>Sentiment distribution and activity trends.</div>',unsafe_allow_html=True)
        y.markdown('<div class="panel">📥 <b>Batch analysis</b><br>Analyse multiple text rows from a CSV file.</div>',unsafe_allow_html=True)
    with right:
        st.markdown("### Sentiment distribution")
        fig=create_sentiment_chart(reviews); st.pyplot(fig,use_container_width=True); plt.close(fig)
    st.info("Start with **Analyse Text** to test a review.")

elif page == "✨ Analyse Text":
    st.subheader("Analyse a review")
    st.write("Enter a sentence or short review. MoodLens identifies recognised positive and negative expressions.")
    with st.container(border=True):
        text_input=st.text_area("Review text",height=150,max_chars=4000,placeholder="Example: The delivery was quick and the product quality is excellent!")
        run=st.button("✨ Analyse sentiment",use_container_width=True)
    if run:
        if not text_input.strip():
            st.warning("Please enter some text before analysing.")
        else:
            st.session_state["analysis"]={"text":text_input.strip(),**analyze_sentiment(text_input)}
    result=st.session_state.get("analysis")
    if result:
        emoji={"Positive":"😊","Negative":"🙁","Neutral":"😐"}[result["sentiment"]]
        st.markdown(f'<div class="panel"><span class="pill">ANALYSIS RESULT</span><h2>{emoji} {result["sentiment"]} sentiment</h2><p>{result["explanation"]}</p><b>Heuristic confidence estimate: {result["confidence"]}%</b><br><small>Method: {result["method"]}</small></div>',unsafe_allow_html=True)
        st.progress(result["confidence"]/100)
        p,n=st.columns(2)
        p.markdown("**Positive evidence**")
        p.write(", ".join(result["positive_words"]) or "No recognised positive words")
        n.markdown("**Negative evidence**")
        n.write(", ".join(result["negative_words"]) or "No recognised negative words")
        with st.expander("View scoring details"):
            st.dataframe(pd.DataFrame(result["evidence"]),use_container_width=True,hide_index=True)
        if st.button("💾 Save this review"):
            record={"id":str(uuid.uuid4())[:8],"date":datetime.now().strftime("%Y-%m-%d %H:%M:%S"),"text":result["text"],"sentiment":result["sentiment"],"score":result["score"],"confidence":result["confidence"]}
            try:
                save_review(record,CSV_PATH,JSON_PATH); st.success("Review saved to CSV and JSON."); st.rerun()
            except (OSError,ValueError) as exc: st.error(f"Could not save review: {exc}")

elif page == "🗂️ Review Library":
    st.subheader("Your saved review library")
    q=st.text_input("Search reviews",placeholder="Search words or phrases...")
    f=st.selectbox("Sentiment filter",["All","Positive","Negative","Neutral"])
    if reviews:
        df=pd.DataFrame(reviews)
        if q.strip(): df=df[df["text"].astype(str).str.contains(q.strip(),case=False,na=False,regex=False)]
        if f!="All": df=df[df["sentiment"]==f]
        st.caption(f'{len(df)} matching review(s)')
        st.dataframe(df[["date","text","sentiment","score","confidence"]],use_container_width=True,hide_index=True)
        st.download_button("⬇️ Download filtered CSV",df.to_csv(index=False).encode("utf-8-sig"),"moodlens_filtered_reviews.csv","text/csv")
    else: st.info("No saved reviews yet. Analyse and save your first review.")

elif page == "📊 Insights":
    st.subheader("Insights & reports")
    a,b,c=st.columns(3)
    a.metric("Reviews analysed",summary["total"])
    b.metric("Positive share",f'{summary["positive_pct"]}%')
    c.metric("Negative share",f'{summary["negative_pct"]}%')
    left,right=st.columns(2)
    with left:
        st.markdown("#### Sentiment breakdown")
        fig=create_sentiment_chart(reviews); st.pyplot(fig,use_container_width=True); plt.close(fig)
    with right:
        st.markdown("#### Review activity")
        fig=create_timeline_chart(reviews); st.pyplot(fig,use_container_width=True); plt.close(fig)
    st.markdown("#### Export centre")
    e1,e2=st.columns(2)
    e1.download_button("⬇️ Export JSON",json.dumps(reviews,indent=2,ensure_ascii=False).encode("utf-8"),"moodlens_reviews.json","application/json")
    e2.download_button("⬇️ Export CSV",pd.DataFrame(reviews).to_csv(index=False).encode("utf-8-sig"),"moodlens_reviews.csv","text/csv")

elif page == "📥 Batch Analysis":
    st.subheader("Batch sentiment analysis")
    st.write("Upload a CSV file containing a column named **text**. MoodLens will analyse every row and prepare a downloadable result.")
    upload=st.file_uploader("Choose a CSV file",type=["csv"])
    if upload:
        try:
            incoming=pd.read_csv(upload)
            if "text" not in incoming.columns:
                st.error("The uploaded CSV must contain a column named 'text'.")
            else:
                incoming=incoming.dropna(subset=["text"]).copy()
                analysed=[]
                for value in incoming["text"].astype(str):
                    r=analyze_sentiment(value)
                    analysed.append({"text":value,"sentiment":r["sentiment"],"score":r["score"],"confidence":r["confidence"]})
                result_df=pd.DataFrame(analysed)
                st.success(f"Successfully analysed {len(result_df)} row(s).")
                st.dataframe(result_df,use_container_width=True,hide_index=True)
                st.download_button("⬇️ Download batch results",result_df.to_csv(index=False).encode("utf-8-sig"),"moodlens_batch_results.csv","text/csv")
        except Exception as exc:
            st.error(f"Unable to read this CSV: {exc}")
    st.caption("Tip: create a CSV in Excel with one column heading: text.")

elif page == "ℹ️ About":
    st.subheader("About MoodLens 2.0")
    st.markdown('<div class="panel"><span class="pill">PROJECT 116 · PYTHON FOR GOOD</span><h3>Text Sentiment Studio</h3>MoodLens is an educational Python application that classifies written reviews as Positive, Negative or Neutral using an explainable word-scoring approach.</div>',unsafe_allow_html=True)
    st.markdown("### Technologies used")
    st.write("- **Python** — core programming and analysis logic")
    st.write("- **Streamlit** — interactive web interface")
    st.write("- **Pandas** — tabular data processing")
    st.write("- **Matplotlib** — charts and visual reports")
    st.write("- **CSV and JSON** — persistent data storage")
    st.markdown("### How it works")
    st.write("The rule-based analyser checks a vocabulary of positive and negative words. It also considers nearby negation words, intensifiers and contrast words. The score determines the final sentiment label.")
    st.warning("This is a rule-based educational tool, not a trained AI model. Confidence is a heuristic estimate, not a statistically calibrated probability. Sarcasm, complex context, spelling mistakes and unfamiliar words can affect results.")
    st.markdown("### Project structure")
    st.code("app.py       - Streamlit interface\nsentiment.py - sentiment analysis engine\nstorage.py   - CSV and JSON persistence\nreports.py   - summaries and charts\ndata/        - sample and saved reviews")
    st.markdown("### Testing examples")
    st.table(pd.DataFrame({"Input":["I love this product","This is not good","The service is very slow","The parcel arrived today"],"Expected label":["Positive","Negative","Negative","Neutral"]}))

st.divider()
st.caption("MoodLens 2.0 · Educational Python project · Built with Streamlit")
