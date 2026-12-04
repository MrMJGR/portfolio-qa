def check_portfolio(browser, base_url, lang):
    path = "/en.html" if lang == "en" else "/"
    context = browser.new_context(viewport={"width": 360, "height": 780})
    try:
        page = context.new_page()
        page.set_default_timeout(5000)
        page.goto(base_url + path, wait_until="load", timeout=9000)
        anchors = page.locator(".sample-nav-links a[href^='#']").evaluate_all(
            """links => links.map(link => [
                link.hash,
                [...document.querySelectorAll('[id]')].filter(
                    node => '#' + node.id === link.hash
                ).length
            ])"""
        )
        required = {"#proba", "#uc-dostawa", "#przypadki",
                    "#automatyzacja-tytul", "#diagnoza"}
        linked = {anchor for anchor, _ in anchors}
        valid = {anchor for anchor, count in anchors if count == 1}
        width, closed_width = page.locator("html").evaluate(
            "root => [root.clientWidth, root.scrollWidth]"
        )
        demo = page.locator(".manual-first details").first
        demo.locator("summary").click()
        open_width = page.locator("html").evaluate("root => root.scrollWidth")
        content = max(closed_width, open_width)
        contact = page.locator("#contact-form").evaluate(
            """form => {
                const email = form.querySelector('#sender-email').cloneNode();
                const message = form.querySelector('#sender-message').cloneNode();
                email.value = 'not-an-email';
                const invalidEmail = !email.validity.valid;
                email.value = 'qa@example.test';
                message.value = '';
                const emptyMessage = !message.validity.valid;
                message.value = 'Portfolio test';
                return invalidEmail && email.validity.valid &&
                       emptyMessage && message.validity.valid;
            }"""
        )
        return [
            {"id": "links", "ok": required <= valid and len(valid) == len(linked) == len(anchors),
             "expected": len(required), "actual": len(required & valid)},
            {"id": "width", "ok": content <= width,
             "expected": width, "actual": content},
            {"id": "form", "ok": bool(contact),
             "expected": True, "actual": bool(contact)},
        ]
    finally:
        context.close()
