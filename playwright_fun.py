from playwright.sync_api import sync_playwright

def main():
    with sync_playwright() as p:
        # Launch browser (Chromium / Firefox / WebKit)
        browser = p.chromium.launch(headless=False)  # Set True for headless
        context = browser.new_context()  # New browser context (clean session)
        page = context.new_page()  # New tab

        # Interact with the page
        page.goto("https://example.com")
        print("Page title:", page.title())

        # Cleanup
        page.close()
        context.close()
        browser.close()

if __name__ == "__main__":
    main()
