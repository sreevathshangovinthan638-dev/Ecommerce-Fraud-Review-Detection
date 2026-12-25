from contextlib import closing
import os, hmac, sqlite3, json
from datetime import datetime, timezone
import streamlit as st
import pandas as pd


PUBLIC=os.getenv("PUBLIC_DEMO")=="1"

def start(title):
    st.set_page_config(page_title=title, layout="wide")
    st.caption("PUBLIC DEMO · Fictional inputs only · Session history" if PUBLIC else "RESEARCH WORKSPACE   /   LOCAL ONLY")
    st.title(title)
    if PUBLIC:
        if st.sidebar.button("Clear demo history"):
            st.session_state.pop("events",None)
            st.rerun()
        return
    password = os.getenv("DASH_PASSWORD")
    if not password:
        st.error("Set DASH_PASSWORD in the server environment.")
        st.stop()
    if not st.session_state.get("signed"):
        if hmac.compare_digest(
            st.text_input("Operator password", type="password").encode(),
            password.encode(),
        ):
            st.session_state.signed = True
            st.rerun()
        st.stop()
    if st.sidebar.button("Sign out"):
        st.session_state.clear()
        st.rerun()


def report(rows):
    return json.dumps(rows, ensure_ascii=False, indent=2, allow_nan=False)


def stored_rows(record):
    with closing(sqlite3.connect("events.sqlite3")) as db, db:
        db.execute("create table if not exists events (t text, data text)")
        if record is not None:
            db.execute(
                "insert into events values (?,?)",
                (
                    datetime.now(timezone.utc).isoformat(),
                    json.dumps(record, default=str),
                ),
            )
        rows = [
            dict(utc=t, **json.loads(d))
            for t, d in db.execute(
                "select * from events order by rowid desc limit 1000"
            )
        ]
    return rows

def history(record=None):
    if PUBLIC:
        rows=st.session_state.setdefault("events",[])
        if record is not None:
            rows.insert(0,dict(utc=datetime.now(timezone.utc).isoformat(),**record))
            del rows[100:]
    else:
        rows=stored_rows(record)
    all_rows=rows
    st.subheader("Event history")
    if rows:
        df = pd.DataFrame(rows)
        if "alert" in df:
            st.metric("Flagged events", int(df.alert.eq(True).sum()))
            if st.checkbox("Show flagged events only"):
                rows = [r for r in rows if r.get("alert")]
                df = pd.DataFrame(rows)
        st.dataframe(df)
        st.download_button(
            "Download report", report(rows), "events.json", mime="application/json"
        )
    else:
        st.caption("No events recorded yet.")

    return all_rows
