import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine
from scraper import run

st.set_page_config(page_title="Web Scraping Dashboard", layout="wide")
st.title("Book Market Analysis Dashboard")

DB_PATH = "scraping.db"

def get_engine():
    return create_engine(f"sqlite:///{DB_PATH}")

# --- Scrape Button ---
st.header("Data Collection")
if st.button("Scrape Latest Data"):
    with st.spinner("Scraping books.toscrape.com..."):
        run()
    st.success("Data updated successfully.")
    st.rerun()

# --- Load Data ---
try:
    engine = get_engine()
    df = pd.read_sql("SELECT * FROM books", engine)
except:
    st.warning("No data yet. Click 'Scrape Latest Data' to collect data.")
    st.stop()

# --- KPIs ---
st.header("Market Overview")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Books", len(df))
col2.metric("Avg Price", f"£{df['price'].mean():.2f}")
col3.metric("Avg Rating", f"{df['rating'].mean():.1f}/5")
col4.metric("Last Scraped", df["scraped_at"].max()[:10])

# --- Price Distribution ---
st.subheader("Price Distribution")
fig1 = px.histogram(df, x="price", nbins=20,
                    title="Book Price Distribution",
                    labels={"price": "Price (£)"})
st.plotly_chart(fig1, use_container_width=True)

# --- Rating Distribution ---
st.subheader("Rating Distribution")
rating_counts = df["rating"].value_counts().sort_index().reset_index()
rating_counts.columns = ["rating", "count"]
fig2 = px.bar(rating_counts, x="rating", y="count",
              title="Books by Rating",
              labels={"rating": "Rating (stars)", "count": "Number of Books"})
st.plotly_chart(fig2, use_container_width=True)

# --- Price vs Rating ---
st.subheader("Price vs Rating")
fig3 = px.box(df, x="rating", y="price",
              title="Price Range by Rating",
              labels={"rating": "Rating", "price": "Price (£)"})
st.plotly_chart(fig3, use_container_width=True)

# --- Top 10 Most Expensive ---
st.subheader("Top 10 Most Expensive Books")
top10 = df.nlargest(10, "price")[["title", "price", "rating"]]
st.dataframe(top10, use_container_width=True)

# --- Raw Data ---
st.subheader("All Books")
st.dataframe(df, use_container_width=True)