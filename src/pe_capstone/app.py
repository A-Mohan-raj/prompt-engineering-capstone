import httpx
import streamlit as st

API_URL = "http://127.0.0.1:8000/compare"

st.set_page_config(page_title="GitHub PR & Code-Review Assistant", layout="wide")
st.title("GitHub PR & Code-Review Assistant")
st.caption("Compare a Baseline prompt vs. an Engineered JSON prompt side-by-side.")

input_mode = st.radio("Input type", ["GitHub PR URL", "Paste Raw Diff"], horizontal=True)

pr_url = None
diff_text = None

if input_mode == "GitHub PR URL":
    pr_url = st.text_input(
        "Pull Request URL",
        placeholder="https://github.com/owner/repo/pull/123",
    )
else:
    diff_text = st.text_area(
        "Git Diff",
        height=220,
        placeholder="diff --git a/app.py b/app.py\n...",
    )

if st.button("Compare Reviews", type="primary"):
    payload = {}
    if input_mode == "GitHub PR URL" and pr_url and pr_url.strip():
        payload["pr_url"] = pr_url.strip()
    elif input_mode == "Paste Raw Diff" and diff_text and diff_text.strip():
        payload["diff_text"] = diff_text.strip()
    else:
        st.warning("Please provide a PR URL or paste a git diff first.")
        st.stop()

    with st.spinner("Calling Amazon Nova for both prompts..."):
        try:
            response = httpx.post(API_URL, json=payload, timeout=60.0)
            response.raise_for_status()
            data = response.json()
        except httpx.HTTPError as exc:
            st.error(f"Request failed: {exc}")
            st.stop()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Baseline Prompt")
        m = data["baseline_metrics"]
        st.metric("Latency", f"{m['latency_ms']} ms")
        st.write(
            f"**Tokens:** {m['total_tokens']} (in: {m['input_tokens']}, out: {m['output_tokens']}) | "
            f"**Cost:** ${m['cost_usd']:.6f} | "
            f"**Valid JSON:** {'✅' if m['json_valid'] else '❌'}"
        )
        st.markdown(data["baseline_output"])

    with col2:
        st.subheader("Engineered Prompt")
        m = data["engineered_metrics"]
        st.metric("Latency", f"{m['latency_ms']} ms")
        st.write(
            f"**Tokens:** {m['total_tokens']} (in: {m['input_tokens']}, out: {m['output_tokens']}) | "
            f"**Cost:** ${m['cost_usd']:.6f} | "
            f"**Valid JSON:** {'✅' if m['json_valid'] else '❌'}"
        )
        if data["engineered_parsed"]:
            parsed = data["engineered_parsed"]
            st.write(f"**Status:** `{parsed['status']}`")
            st.write(f"**Summary:** {parsed['summary']}")
            for issue in parsed["issues"]:
                with st.expander(
                    f"[{issue['severity']}] {issue['category']} — {issue['file']}:{issue['line']}"
                ):
                    st.write(f"**Issue:** {issue['issue']}")
                    st.code(issue["suggested_fix"])
        else:
            st.warning("Output did not pass schema validation. Showing raw response:")
            st.code(data["engineered_raw"])#this is for pull request purpose