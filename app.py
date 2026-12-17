import json, os, random
import groq
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

MODEL = "openai/gpt-oss-20b"
COLS = ["fact_id", "subject", "topic", "fact", "difficulty"]
MCQ_PROMPT = """Write ONE multiple-choice question from the fact below.
Difficulty: {difficulty}
Fact: {fact}
Return only raw JSON with keys:
"question": string
"options": list of exactly 4 different strings
"answer": copied exactly from options
"explanation": one line
"evidence": words copied exactly from the fact that support the answer
Distractors must be plausible but clearly wrong according to the fact."""


def get_key():
    try:
        key = st.secrets.get("GROQ_API_KEY")
    except Exception:  # no secrets.toml
        key = None
    load_dotenv()
    return key or os.getenv("GROQ_API_KEY")


def norm(text):
    return " ".join(str(text).split()).casefold()


def validate(raw, fact):
    """Return (mcq, None) or (None, reason)."""
    try:
        text = raw.strip()
        if text.startswith("```"):
            text = text.strip("`").strip()
            if text.lower().startswith("json"):
                text = text[4:]
        q = json.loads(text)
    except (ValueError, AttributeError):
        return None, "Invalid JSON"
    keys = ["question", "options", "answer", "explanation", "evidence"]
    if not isinstance(q, dict) or any(k not in q for k in keys):
        return None, "Missing key"
    opts = q["options"]
    if not isinstance(opts, list) or len(opts) != 4 or not all(isinstance(o, str) and o.strip() for o in opts):
        return None, "Need exactly 4 non-empty options"
    if len({norm(o) for o in opts}) != 4:
        return None, "Duplicate options"
    if any(not isinstance(q[k], str) or not q[k].strip() for k in keys if k != "options"):
        return None, "Empty or non-text value"
    match = [o for o in opts if norm(o) == norm(q["answer"])]
    if len(match) != 1:
        return None, "Answer does not match one option"
    if "\n" in q["explanation"].strip():
        return None, "Explanation is not one line"
    if norm(q["evidence"]) not in norm(fact):
        return None, "Evidence not found in fact"
    q["answer"] = match[0]
    return q, None


def load_data(source):
    try:
        df = pd.read_csv(source, dtype=str, keep_default_na=False)
    except Exception as e:
        st.error(f"The file is empty or unreadable: {e}")
        st.stop()
    missing = [c for c in COLS if c not in df.columns]
    if missing:
        st.error("Missing columns: " + ", ".join(missing))
        st.stop()
    if df.empty:
        st.error("The file has no data rows.")
        st.stop()
    df = df[COLS].apply(lambda s: s.str.strip())
    df["difficulty"] = df["difficulty"].str.title()
    checks = {
        "empty fact": df["fact"] == "",
        "duplicate fact_id": df["fact_id"].duplicated(),
        "invalid difficulty": ~df["difficulty"].isin(["Easy", "Medium", "Hard"]),
    }
    bad = pd.Series(False, index=df.index)
    for reason, mask in checks.items():
        if mask.any():
            st.warning(f"Skipping {int(mask.sum())} row(s): {reason}")
        bad |= mask
    return df[~bad]


def generate(rows, key):
    client = groq.Groq(api_key=key)
    good, rejected, failed = [], [], 0
    bar = st.progress(0.0, "Generating questions")
    for i, row in enumerate(rows.to_dict("records"), 1):
        prompt = MCQ_PROMPT.replace("{difficulty}", row["difficulty"]).replace("{fact}", row["fact"])
        try:
            res = client.chat.completions.create(
                model=MODEL,
                messages=[{"role": "user", "content": prompt}],
                reasoning_effort="low",
                max_completion_tokens=2000,
            )
            q, reason = validate(res.choices[0].message.content or "", row["fact"])
            if q:
                random.shuffle(q["options"])
                q.update({c: row[c] for c in ["fact_id", "subject", "topic", "difficulty", "fact"]})
                good.append(q)
            else:
                rejected.append({"fact_id": row["fact_id"], "reason": reason})
        except groq.RateLimitError:
            failed += 1
            st.warning("Rate limit reached. Wait a minute and try fewer questions.")
            break
        except groq.AuthenticationError:
            failed += 1
            st.error("Groq rejected the API key.")
            break
        except Exception as e:
            failed += 1
            st.warning(f"API call failed for {row['fact_id']}: {e}")
        bar.progress(i / len(rows))
    bar.empty()
    return good, rejected, failed


def to_lms(quiz):
    out = []
    for q in quiz:
        row = {c: q[c] for c in ["fact_id", "subject", "topic", "difficulty", "question"]}
        row.update({f"option_{l}": o for l, o in zip("abcd", q["options"])})
        row["correct_option"] = "ABCD"[q["options"].index(q["answer"])]
        row["explanation"] = q["explanation"]
        out.append(row)
    return pd.DataFrame(out).to_csv(index=False)


st.set_page_config(page_title="MCQ Quiz Generator")
st.title("MCQ Quiz Generator")
key = get_key()
if not key:
    st.error("GROQ_API_KEY is missing. Add it to .env or Streamlit Secrets.")
    st.stop()

upload = st.file_uploader("Upload topic_facts.csv", type="csv")
sample = st.checkbox("Use sample data")
if upload is None and not sample:
    st.info("Upload a CSV or tick 'Use sample data'.")
    st.stop()
df = load_data(upload if upload is not None else "data/topic_facts.csv")
st.dataframe(df, hide_index=True)

# Filters
view = df
for col in ["subject", "topic", "difficulty"]:
    choice = st.selectbox(col.title(), ["All"] + sorted(view[col].unique()))
    if choice != "All":
        view = view[view[col] == choice]
if view.empty:
    st.warning("No facts match these filters.")
    st.stop()
st.caption(f"{len(view)} matching facts")
limit = min(10, len(view))
n = st.slider("Number of questions", 1, limit, min(5, limit)) if limit > 1 else 1

if st.button("Generate quiz", type="primary"):
    good, rejected, failed = generate(view.sample(n), key)
    st.session_state.result = (good, rejected, failed)
    st.session_state.run = st.session_state.get("run", 0) + 1
    st.session_state.pop("submitted", None)

if "result" in st.session_state:
    quiz, rejected, failed = st.session_state.result
    total = len(quiz) + len(rejected)
    cols = st.columns(4)
    cols[0].metric("Generated", total)
    cols[1].metric("Accepted", len(quiz))
    cols[2].metric("Rejected", len(rejected))
    cols[3].metric("Rejection rate", f"{len(rejected) / total:.0%}" if total else "N/A")
    st.write(f"Failed API calls: {failed}")
    if rejected:
        st.dataframe(pd.DataFrame(rejected), hide_index=True)
    if not quiz:
        st.warning("No valid questions. Try again.")
    else:
        st.info("Automatic checks cannot prove the other options are wrong. Review every question.")
        preview, take = st.tabs(["Preview", "Take Quiz"])
        with preview:
            for i, q in enumerate(quiz, 1):
                st.markdown(f"**{i}. {q['question']}**")
                st.caption(f"{q['subject']} / {q['topic']} / {q['difficulty']} / {q['fact_id']}")
                for letter, o in zip("ABCD", q["options"]):
                    st.text(f"{letter}. {o}")
                with st.expander("Reveal answer"):
                    st.write(f"Answer: {q['answer']}")
                    st.write(q["explanation"])
                    st.caption(f"Source fact: {q['fact']}")
            st.download_button("Download LMS CSV", to_lms(quiz), "quiz.csv", "text/csv")
        with take:
            picks = [
                st.radio(f"{i}. {q['question']}", q["options"], index=None, key=f"q{st.session_state.run}_{i}")
                for i, q in enumerate(quiz, 1)
            ]
            if st.button("Submit answers"):
                st.session_state.submitted = True
            if st.session_state.get("submitted"):
                score = sum(p == q["answer"] for p, q in zip(picks, quiz))
                st.success(f"Score: {score} / {len(quiz)}")
                for i, (p, q) in enumerate(zip(picks, quiz), 1):
                    st.write(f"{i}. {'Correct' if p == q['answer'] else 'Wrong'}. Answer: {q['answer']}. {q['explanation']}")

st.divider()
st.caption("AI-generated questions may be wrong. A subject expert must review them before use. "
           "Use no real personal or confidential data.")
