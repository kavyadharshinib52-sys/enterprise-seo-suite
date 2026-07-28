import streamlit as st
import pandas as pd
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
keywords_input = st.sidebar.text_input("Target Keywords (comma separated)", "wedding ring, diamond ring, engagement ring")

# Navigation Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "🛠️ Side-by-Side Technical Audit", 
    "🕸️ Internal Link Graph", 
    "📊 Semantic Gap Matrix", 
    "🚀 Live Keyword SERP Simulator"
])

def analyze_tech(url):
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    try:
        res = requests.get(url, headers=headers, timeout=10)
        if res.status_code != 200:
            return None, f"HTTP Error {res.status_code}"
        soup = BeautifulSoup(res.text, 'html.parser')
        
        title = soup.find('title').get_text(strip=True) if soup.find('title') else "Missing Title"
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        desc_text = meta_desc.get('content', '') if meta_desc else "Missing Description"
        
        h1_count = len(soup.find_all('h1'))
        h2_count = len(soup.find_all('h2'))
        
        images = soup.find_all('img')
        missing_alt = sum(1 for img in images if not img.get('alt') or not img.get('alt').strip())
        
        return {
            "title": title,
            "title_len": len(title),
            "desc": desc_text,
            "desc_len": len(desc_text),
            "h1": h1_count,
            "h2": h2_count,
            "total_images": len(images),
            "missing_alt": missing_alt
        }, None
    except Exception as e:
        return None, str(e)

with tab1:
    st.subheader("🛠️ Side-by-Side Technical & Meta Tag Audit")
    st.markdown("Comparing structural tags, headings, and image alt-text metrics between your site and your competitor.")
    
    if st.button("Run Technical Comparison Scan"):
        with st.spinner("Crawling target and competitor pages..."):
            my_data, err_my = analyze_tech(target_url)
            comp_data, err_comp = analyze_tech(competitor_url) if competitor_url else (None, "No competitor provided")
            
            if err_my:
                st.error(f"Error scanning your site: {err_my}")
            else:
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("### 🏠 Your Website")
                    st.metric("Title Length", my_data["title_len"])
                    st.write(f"**Title:** {my_data['title']}")
                    st.metric("Meta Description Length", my_data["desc_len"])
                    st.write(f"**Description:** {my_data['desc']}")
                    st.metric("H1 / H2 Count", f"{my_data['h1']} / {my_data['h2']}")
                    st.metric("Images Missing Alt Text", f"{my_data['missing_alt']} of {my_data['total_images']}")
                    
                with col2:
                    st.markdown("### 🥊 Competitor Website")
                    if comp_data:
                        st.metric("Title Length", comp_data["title_len"])
                        st.write(f"**Title:** {comp_data['title']}")
                        st.metric("Meta Description Length", comp_data["desc_len"])
                        st.write(f"**Description:** {comp_data['desc']}")
                        st.metric("H1 / H2 Count", f"{comp_data['h1']} / {comp_data['h2']}")
                        st.metric("Images Missing Alt Text", f"{comp_data['missing_alt']} of {comp_data['total_images']}")
                    else:
                        st.info("No valid competitor URL analyzed.")

with tab2:
    st.subheader("🕸️ Internal Link Architecture & NetworkX Graph")
    if st.button("Generate Link Graph Map"):
        try:
            res = requests.get(target_url, timeout=10)
            soup = BeautifulSoup(res.text, 'html.parser')
            domain = urlparse(target_url).netloc
            G = nx.DiGraph()
            internal_count = 0
            
            for a in soup.find_all('a', href=True):
                href = a['href']
                if domain in href or href.startswith('/'):
                    G.add_edge(target_url, href)
                    internal_count += 1
                    
            st.success(f"Internal link mapping complete! Total internal links: {internal_count}")
            st.metric("Graph Nodes", G.number_of_nodes())
            st.metric("Graph Edges", G.number_of_edges())
        except Exception as e:
            st.error(f"Error: {e}")

with tab3:
    st.subheader("📊 Semantic TF-IDF Topical Gap Matrix")
    if st.button("Run Semantic Gap Calculation"):
        if not competitor_url:
            st.warning("Please provide a competitor URL in the sidebar.")
        else:
            with st.spinner("Computing math vectors..."):
                try:
                    res_my = requests.get(target_url, timeout=10)
                    res_comp = requests.get(competitor_url, timeout=10)
                    
                    text_my = BeautifulSoup(res_my.text, 'html.parser').get_text()
                    text_comp = BeautifulSoup(res_comp.text, 'html.parser').get_text()
                    
                    vectorizer = TfidfVectorizer(stop_words='english', max_features=12, ngram_range=(1, 2))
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
                    st.error(f"Error: {e}")

with tab4:
    st.subheader("🚀 Live Keyword SERP Simulator")
    st.markdown("Simulate search queries and analyze keyword visibility matching.")
    
    keyword_to_check = st.text_input("Enter a single keyword to simulate search match:", "wedding ring")
    if st.button("Simulate SERP Visibility Check"):
        with st.spinner("Checking target URLs against keyword relevance..."):
            try:
                res = requests.get(target_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
                page_text = res.text.lower()
                kw_lower = keyword_to_check.lower()
                
                found_count = page_text.count(kw_lower)
                st.success(f"Simulation completed for keyword: **'{keyword_to_check}'**")
                st.metric("Keyword Mentions on Your Page", found_count)
                
                if found_count > 0:
                    st.info("✅ Target keyword is present on your audited page content structure.")
                else:
                    st.warning("❌ Target keyword was not explicitly found in the scraped body text of your target page.")
            except Exception as e:
                st.error(f"Simulation error: {e}")
