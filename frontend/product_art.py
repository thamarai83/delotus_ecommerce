from html import escape
from urllib.parse import quote


PRODUCT_IMAGE_FILES = {
    "neem soap": "neemsoap.png",
    "rose soap": "rose_soap.png",
    "aloe vera soap": "soapneem.png",
    "strawberry lip balm": "straberrylipbalm.png",
    "natural lip balm": "lipbalm.png",
    "vitamin c serum": "serum1.png",
    "hair serum": "serum_rose.png",
    "herbal hair oil": "babyoil2.png",
    "face oil": "baby_oil.png",
    "body oil": "baby_oil.png",
}

CATEGORY_IMAGE_FILES = {
    "soaps": "neemsoap.png",
    "lip balm": "lipbalm.png",
    "serum": "serum1.png",
    "oils": "baby_oil.png",
    "cream": "cream1.png",
    "creams": "cream1.png",
}

PRODUCT_PALETTES = {
    "neem": ("#D8EBCF", "#52794D", "#A9C887"),
    "rose": ("#F7D5E4", "#9A3D70", "#D98BAF"),
    "aloe": ("#D1EFE5", "#3B806D", "#93C9B2"),
    "cream": ("#F3E2E7", "#805367", "#D7A8B5"),
    "strawberry": ("#FFE0E4", "#AC3F5B", "#E58A9C"),
    "natural": ("#F3E6D0", "#8A654C", "#D2B58B"),
    "vitamin c": ("#FFF0C9", "#A86F25", "#E4B968"),
    "hair serum": ("#E7DDF5", "#6F5795", "#B6A1D4"),
    "herbal": ("#DFEBCF", "#56744A", "#A9C28A"),
    "face oil": ("#F7E4CE", "#96653B", "#D5AE7D"),
    "body oil": ("#F4DFD0", "#956247", "#D1A084"),
}
DEFAULT_PALETTE = ("#F1E5F3", "#6E205D", "#C88BB7")


def product_image_source(product: dict) -> str:
    image_url = product.get("image_url")
    if image_url:
        return image_url

    name = str(product.get("name", "De Lotus")).strip()
    category = str(product.get("category", "")).lower()
    image_file = PRODUCT_IMAGE_FILES.get(name.lower())
    if image_file is None:
        image_file = CATEGORY_IMAGE_FILES.get(category)
    if image_file:
        return f"/static/images/{image_file}"

    palette = next(
        (
            colors
            for key, colors in PRODUCT_PALETTES.items()
            if key in name.lower()
        ),
        DEFAULT_PALETTE,
    )
    background, ink, package = palette

    if "cream" in category or "cream" in name.lower():
        package_art = f"""
            <ellipse cx="240" cy="195" rx="112" ry="17" fill="{ink}" opacity=".16"/>
            <path d="M157 124 Q157 111 173 108 L307 108 Q323 111 323 124 L316 177 Q313 190 299 192 H181 Q167 190 164 177Z" fill="url(#jar-glass)" stroke="#fff" stroke-opacity=".72" stroke-width="3"/>
            <path d="M164 125 Q240 137 316 125 L312 169 Q240 180 168 169Z" fill="{package}" opacity=".42"/>
            <rect x="149" y="91" width="182" height="42" rx="12" fill="url(#jar-lid)" stroke="#fff" stroke-opacity=".8" stroke-width="3"/>
            <path d="M158 101 Q240 112 322 101" fill="none" stroke="#fff" stroke-width="5" opacity=".8"/>
            <path d="M173 137 Q240 146 307 137" fill="none" stroke="#fff" stroke-width="2" opacity=".55"/>
            <path d="M220 153 Q240 132 260 153 Q240 173 220 153Z" fill="#FFF9F2" opacity=".94"/>
            <path d="M240 141 Q249 153 240 165 Q231 153 240 141Z" fill="{ink}" opacity=".72"/>
        """
    elif "soap" in category:
        package_art = f"""
            <ellipse cx="240" cy="192" rx="116" ry="18" fill="{ink}" opacity=".17"/>
            <path d="M137 102 Q138 87 154 84 L328 80 Q347 81 351 98 L344 170 Q342 186 325 190 L157 194 Q138 192 135 176Z" fill="url(#soap-side)"/>
            <path d="M130 91 Q131 74 149 72 L322 68 Q342 69 346 87 L339 154 Q337 171 320 175 L151 179 Q132 177 129 160Z" fill="url(#soap-face)" stroke="#fff" stroke-opacity=".78" stroke-width="3"/>
            <path d="M143 88 Q148 80 161 79 L316 76" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" opacity=".72"/>
            <path d="M153 105 Q239 89 323 98" fill="none" stroke="#fff" stroke-width="2" opacity=".38"/>
            <path d="M215 126 Q240 98 265 126 Q240 152 215 126Z" fill="#FFFDF7" opacity=".86"/>
            <path d="M240 110 Q253 124 240 140 Q227 124 240 110Z" fill="{ink}" opacity=".62"/>
            <path d="M228 129 Q240 120 252 129" fill="none" stroke="#fff" stroke-width="2" opacity=".72"/>
        """
    elif "lip balm" in category:
        package_art = f"""
            <g id="lip-balm-pot">
                <ellipse cx="240" cy="186" rx="91" ry="16" fill="{ink}" opacity=".18"/>
                <path d="M168 125 Q240 147 312 125 L307 166 Q303 184 240 190 Q177 184 173 166Z" fill="url(#jar-glass)" stroke="#fff" stroke-opacity=".72" stroke-width="3"/>
                <ellipse cx="240" cy="164" rx="68" ry="20" fill="{package}" opacity=".76"/>
                <path d="M162 102 Q162 91 178 87 L302 87 Q318 91 318 102 L313 124 Q309 138 240 143 Q171 138 167 124Z" fill="url(#jar-lid)" stroke="#fff" stroke-opacity=".8" stroke-width="3"/>
                <ellipse cx="240" cy="102" rx="78" ry="23" fill="url(#jar-glass)" stroke="#fff" stroke-opacity=".9" stroke-width="3"/>
                <ellipse cx="240" cy="103" rx="62" ry="15" fill="{package}" opacity=".56"/>
                <path d="M189 100 Q240 85 291 100" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".86"/>
                <path d="M220 107 Q240 87 260 107 Q240 128 220 107Z" fill="#FFF9F2" opacity=".94"/>
                <path d="M240 94 Q249 106 240 119 Q231 106 240 94Z" fill="{ink}" opacity=".7"/>
                <path d="M179 148 Q183 170 188 176" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".72"/>
            </g>
        """
    elif "serum" in category:
        package_art = f"""
            <g id="serum-dropper">
                <ellipse cx="240" cy="198" rx="73" ry="14" fill="{ink}" opacity=".18"/>
                <path d="M201 107 L279 107 L293 129 L288 185 Q240 197 192 185 L187 129Z" fill="url(#jar-glass)" stroke="#fff" stroke-opacity=".82" stroke-width="3"/>
                <path d="M195 146 Q240 153 285 146 L282 181 Q240 191 198 181Z" fill="{package}" opacity=".68"/>
                <path d="M206 110 L211 87 L269 87 L274 110Z" fill="url(#jar-lid)" stroke="#fff" stroke-opacity=".78" stroke-width="2"/>
                <path d="M215 86 L219 67 Q240 58 261 67 L265 86Z" fill="{ink}" opacity=".94"/>
                <ellipse cx="240" cy="67" rx="21" ry="8" fill="{package}" stroke="#fff" stroke-opacity=".7" stroke-width="2"/>
                <path d="M236 74 L236 146 Q240 153 244 146 L244 74Z" fill="#FFFDF8" opacity=".82"/>
                <path d="M199 128 Q199 119 207 115" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".86"/>
                <path d="M221 155 Q240 138 259 155 Q240 174 221 155Z" fill="#FFF9F2" opacity=".9"/>
                <path d="M240 145 Q248 155 240 166 Q232 155 240 145Z" fill="{ink}" opacity=".68"/>
            </g>
        """
    else:
        package_art = f"""
            <g id="oil-bottle">
                <ellipse cx="240" cy="199" rx="78" ry="15" fill="{ink}" opacity=".18"/>
                <path d="M197 101 Q197 91 208 87 L272 87 Q283 91 283 101 L296 124 L291 184 Q240 197 189 184 L184 124Z" fill="url(#jar-glass)" stroke="#fff" stroke-opacity=".82" stroke-width="3"/>
                <path d="M191 141 Q240 151 289 141 L286 179 Q240 191 194 179Z" fill="{package}" opacity=".78"/>
                <path d="M207 89 L210 70 L270 70 L273 89Z" fill="url(#jar-lid)" stroke="#fff" stroke-opacity=".8" stroke-width="2"/>
                <rect x="207" y="47" width="66" height="25" rx="7" fill="{ink}" opacity=".94"/>
                <path d="M214 53 Q240 46 266 53" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".64"/>
                <path d="M198 119 Q199 111 207 105" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".84"/>
                <path d="M218 154 Q240 134 262 154 Q240 174 218 154Z" fill="#FFF9F2" opacity=".9"/>
                <path d="M240 142 Q249 154 240 167 Q231 154 240 142Z" fill="{ink}" opacity=".68"/>
                <path d="M281 111 Q289 128 286 157" fill="none" stroke="#fff" stroke-width="3" opacity=".56"/>
            </g>
        """

    safe_name = escape(name[:28], quote=True)
    safe_category = escape(str(product.get("category", "Beauty care"))[:24], quote=True)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="480" height="270" viewBox="0 0 480 270" role="img" aria-label="{safe_name}">
        <defs>
            <linearGradient id="wash" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0" stop-color="{background}"/>
                <stop offset="1" stop-color="#FFF9FD"/>
            </linearGradient>
            <radialGradient id="glow">
                <stop offset="0" stop-color="#fff" stop-opacity=".85"/>
                <stop offset="1" stop-color="#fff" stop-opacity="0"/>
            </radialGradient>
            <linearGradient id="soap-face" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0" stop-color="#FFFDF9"/>
                <stop offset=".34" stop-color="{background}"/>
                <stop offset=".78" stop-color="{package}"/>
                <stop offset="1" stop-color="{ink}" stop-opacity=".5"/>
            </linearGradient>
            <linearGradient id="soap-side" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0" stop-color="{package}"/>
                <stop offset="1" stop-color="{ink}" stop-opacity=".72"/>
            </linearGradient>
            <linearGradient id="jar-glass" x1="0" y1="0" x2="1" y2=".2">
                <stop offset="0" stop-color="#FFFFFF" stop-opacity=".86"/>
                <stop offset=".28" stop-color="{package}" stop-opacity=".9"/>
                <stop offset=".68" stop-color="#FFF9F2" stop-opacity=".96"/>
                <stop offset="1" stop-color="{package}" stop-opacity=".78"/>
            </linearGradient>
            <linearGradient id="jar-lid" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0" stop-color="#FFFDF8"/>
                <stop offset=".3" stop-color="{package}"/>
                <stop offset="1" stop-color="{ink}" stop-opacity=".82"/>
            </linearGradient>
            <filter id="soft-shadow" x="-25%" y="-25%" width="150%" height="170%">
                <feGaussianBlur in="SourceAlpha" stdDeviation="8" result="blur"/>
                <feOffset in="blur" dy="8" result="offset"/>
                <feComponentTransfer>
                    <feFuncA type="linear" slope=".24"/>
                </feComponentTransfer>
                <feMerge>
                    <feMergeNode/>
                    <feMergeNode in="SourceGraphic"/>
                </feMerge>
            </filter>
        </defs>
        <rect width="480" height="270" rx="26" fill="url(#wash)"/>
        <circle cx="92" cy="54" r="52" fill="url(#glow)"/>
        <circle cx="395" cy="206" r="78" fill="#fff" opacity=".24"/>
        <path d="M45 218 C87 189 112 202 142 233 M338 36 C373 59 405 53 435 34" fill="none" stroke="{ink}" stroke-width="2" opacity=".16"/>
        <g filter="url(#soft-shadow)">{package_art}</g>
        <text x="240" y="226" text-anchor="middle" fill="{ink}" font-family="Arial, sans-serif" font-size="16" font-weight="700">{safe_name}</text>
        <text x="240" y="248" text-anchor="middle" fill="{ink}" opacity=".7" font-family="Arial, sans-serif" font-size="11" letter-spacing="2">{safe_category.upper()}</text>
    </svg>"""
    return "data:image/svg+xml;charset=UTF-8," + quote(svg, safe="")
