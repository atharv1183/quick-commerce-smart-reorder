from streamlit.testing.v1 import AppTest
at = AppTest.from_file(str(__import__("pathlib").Path(__file__).resolve().parents[1] / "dashboard" / "app.py"), default_timeout=60).run()
print("exceptions:", [e.value for e in at.exception])
print("metrics:", len(at.metric), "warnings:", [w.value[:40] for w in at.warning])
btn = [b for b in at.button if b.label.startswith("Add")][0]
at.checkbox[0].uncheck().run()
btn = [b for b in at.button if b.label.startswith("Add")][0]
print("button:", btn.label); btn.click().run()
print("success:", [s.value[:80] for s in at.success], "exceptions:", [e.value for e in at.exception])
