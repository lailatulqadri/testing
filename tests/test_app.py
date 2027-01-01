from streamlit.testing.v1 import AppTest


def test_app():
    app = AppTest.from_file("app.py", default_timeout=20).run()
    app.button[0].click().run()
    assert app.metric[0].value == "500"
    for page in app.selectbox[1].options:
        app.selectbox[1].select(page).run()
        assert not app.exception
    assert len(app.get("download_button")) == 5
