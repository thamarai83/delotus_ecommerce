from frontend.product_art import product_image_source


def test_product_art_is_local_and_category_specific():
    soap = product_image_source({
        "name": "Neem Soap",
        "category": "Soaps",
        "image_url": None,
    })
    serum = product_image_source({
        "name": "Vitamin C Serum",
        "category": "Serum",
        "image_url": None,
    })

    assert soap == "/static/images/neemsoap.png"
    assert serum == "/static/images/serum1.png"
    assert soap != serum


def test_product_art_prefers_real_catalog_image():
    image_url = "https://cdn.example.test/products/rose-soap.png"
    assert product_image_source({
        "name": "Rose Soap",
        "category": "Soaps",
        "image_url": image_url,
    }) == image_url


def test_catalog_products_use_matching_static_images():
    products = {
        "Rose Soap": "rose_soap.png",
        "Aloe Vera Soap": "soapneem.png",
        "Strawberry Lip Balm": "straberrylipbalm.png",
        "Natural Lip Balm": "lipbalm.png",
        "Vitamin C Serum": "serum1.png",
        "Hair Serum": "serum_rose.png",
        "Herbal Hair Oil": "babyoil2.png",
        "Face Oil": "baby_oil.png",
        "Body Oil": "baby_oil.png",
    }

    for product_name, image_file in products.items():
        assert product_image_source({
            "name": product_name,
            "category": "Unused",
            "image_url": None,
        }) == f"/static/images/{image_file}"


def test_product_art_escapes_product_name():
    image = product_image_source({
        "name": "<script>alert(1)</script>",
        "category": "Unknown",
        "image_url": None,
    })
    assert "%26lt%3Bscript%26gt%3B" in image
    assert "<script>" not in image


def test_category_fallback_uses_a_local_photo():
    cream = product_image_source({
        "name": "Lotus Cream",
        "category": "Cream",
        "image_url": None,
    })

    assert cream == "/static/images/cream1.png"
