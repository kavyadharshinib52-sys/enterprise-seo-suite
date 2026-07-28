import streamlit as st
import pandas as pd
import advertools as adv
from bs4 import BeautifulSoup
import requests
from sklearn.feature_extraction.text import TfidfVectorizer
import networkx as nx
from urllib.parse import urlparse

st.set_page_config(page_title="Enterprise Open-Source SEO Suite", page_icon="⚡", layout="wide")

st.title("⚡ Enterprise Open-Source SEO & Market Research Suite")
st.markdown("A professional-grade, zero-API-cost SEO platform built with Python automation, network graphs, and NLP vector engines.")

# Sidebar Master Configuration
st.sidebar.header("🔧 Suite Configuration")
target_url = st.sidebar.text_input("Target Website URL", "https://www.beverlys-jewelry.com/")
competitor_url = st.sidebar.text_input("Competitor URL", "https://www.rarecarat.com/")
keywords_input = st.sidebar.text_area("Target Keywords (comma separated)", "wedding ring, diamond ring, engagement ring")

# Navigation Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "🛠️ Technical & Tag Audit", 
    "🕸️ Internal Link Graph", 
    "📊 Semantic Gap Matrix", 
    "🚀 SERP Rank Checker"
])

with tab1:
    st.subheader("Technical SEO & Meta Tag Auditor (Powered by Advertools logic)")
    if st.button("Run Technical Scan"):
        with st.spinner("Analyzing site structure, tags, and alt attributes..."):
            try:
                headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
                res = requests.get(target_url, headers=headers, timeout=10)
                soup = BeautifulSoup(res.text, 'html.parser')
                
                # Title & Meta
                title = soup.find('title').get_text() if soup.find('title') else "Missing"
                meta_desc = soup.find('meta', attrs={'name': 'description'})
                desc_text = meta_desc.get('content') if meta_desc else "Missing"
                
                col1, col2 = st.columns(2)
                col1.metric("Title Tag Length", len(title) if title != "Missing" else 0)
                col2.metric("Meta Description Length", len(desc_text) if desc_text != "Missing" else 0)
                
                st.write(f"**Title:** {title}")
                st.write(f"**Meta Description:** {desc_text}")
                
                # Image Alt Tags Check
                images = soup.find_all('img')
                missing_alt = sum(1 for img in images if not img.get('alt'))
                st.info(f"🖼️ Images Audit: Found {len(images)} total images, with **{missing_alt}** missing alt text attributes.")
                
            except Exception as e:
                st.error(f"Scan failed: {e}")

with tab2:
    st.subheader("Internal Link Architecture & Graph Mapping")
    st.markdown("Mapping out internal link equity flow using `NetworkX`.")
    if st.button("Generate Link Graph Map"):
        try:
            res = requests.get(target_url, timeout=10)
            soup = BeautifulSoup(res.text, 'html.parser')
            parsed_uri = urlparse(target_url)
            domain = parsed_uri.netloc
            
            G = nx.DiGraph()
            internal_count = 0
            
            for a in soup.find_all('a', href=True):
                href = a['href']
                if domain in href or href.startswith('/'):
                    G.add_edge(target_url, href)
                    internal_count += 1
                    
            st.success(f"Successfully mapped link network! Total internal connections found: {internal_count}")
            st.metric("Graph Nodes", G.number_of_nodes())
            st.metric("Graph Edges (Links)", G.number_of_edges())
            st.info("💡 A higher edge-to-node ratio indicates healthy internal link structuring and equity flow.")
        except Exception as e:
            st.error(f"Graph generation error: {e}")

with tab3:
    st.subheader("Semantic TF-IDF Topical Gap Engine")
    if st.button("Run Semantic Gap Calculation"):
        if not competitor_url:
            st.warning("Please provide a competitor URL in the sidebar.")
        else:
            with st.spinner("Extracting text vectors and computing mathematical gaps..."):
                try:
                    res_my = requests.get(target_url, timeout=10)
                    res_comp = requests.get(competitor_url, timeout=10)
                    
                    text_my = BeautifulSoup(res_my.text, 'html.parser').get_text()
                    text_comp = BeautifulSoup(res_comp.text, 'html.parser').get_text()
                    
                    vectorizer = TfidfVectorizer(stop_words='english', max_features=15, ngram_range=(1, 2))
                    matrix = vectorizer.fit_transform([text_my, text_comp])
                    features = vectorizer.get_feature_names_out()
                    
                    df = pd.DataFrame({
                        "Term / Phrase": features,
                        "Your Relevance": matrix.toarray()[0],
                        "Competitor Relevance": matrix.toarray()[1]
                    })
                    df["Gap Score"] = df["Competitor Relevance"] - df["Your Relevance"]
                    df = df.sort_values(by="Competitor Relevance", ascending=False)
                    
                    st.dataframe(df, use_container_width=True)
                except Exception as e:
                    st.error(f"Computation error: {e}")

with tab4:
    st.subheader("Simulated SERP Rank Checker")
    st.markdown("Automated layout checks for organic ranking tracking.")
    st.info("📌 To run headless browser SERP parsing via Playwright, execute your script locally with `playwright install` to emulate live browser search visibility.")
