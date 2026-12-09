from frontend.brand_art import brand_logo_source


def test_brand_logo_uses_the_local_logo_asset():
    assert brand_logo_source() == "/static/images/delotus_logo.png"
