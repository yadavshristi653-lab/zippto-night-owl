import duckdb
import streamlit as st
from google import genai

MODELS = ["gemini-3.5-flash-lite", "gemini-3.8-flash"]  # second is the backup

SCHEMA = """Table orders: one row per DELIVERED order of a grocery app.
customer_id, city (Mumbai, Bengaluru, Gurugram, Hyderabad), store_id,
hour (0-23), hour_band ('Night' = 00:00-04:00, 'Day' = the rest),
week_start (text, YYYY-MM-DD), period ('Since launch' or 'Pre-launch'),
gmv (rupees), on_time (1 or 0), contribution_margin (rupees, all costs included),
experiment_group ('control' or 'free_delivery')."""


def make_sql(question):
    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
    prompt = f"""{SCHEMA}
Write ONE DuckDB SELECT query that answers the question. Use only these columns.
Use period = 'Since launch' unless the question asks about before launch.
If the columns cannot answer it, reply with exactly: CANNOT
Reply with the SQL only, no explanation and no markdown.
Question: {question}"""
    try:
        text = client.models.generate_content(model=MODELS[0], contents=prompt).text
    except Exception:
        text = client.models.generate_content(model=MODELS[1], contents=prompt).text
    return text.replace("```sql", "").replace("```", "").strip()


def run_safely(sql, data):
    con = duckdb.connect()
    con.register("orders", data)
    con.execute("SET enable_external_access = false")  # no files, no internet
    statements = con.extract_statements(sql)
    if len(statements) != 1 or statements[0].type != duckdb.StatementType.SELECT:
        raise ValueError("Only a single SELECT query is allowed.")
    return con.execute(sql).df().head(100)


def ask_the_data(data):
    st.subheader("Ask the data")
    st.caption("Answers come from all delivered orders, not the filters above. "
               "AI can misread a question, so check the SQL.")
    question = st.text_input("Your question", placeholder="Which city loses the most per night order?",
                             max_chars=300)
    if not st.button("Ask") or not question:
        return
    try:
        sql = make_sql(question)
        if sql.upper().startswith("CANNOT"):
            st.info("This data cannot answer that question.")
            return
        st.dataframe(run_safely(sql, data), hide_index=True)
        with st.expander("SQL used"):
            st.code(sql, language="sql")
    except Exception as error:
        st.error(f"Could not answer: {error}")
