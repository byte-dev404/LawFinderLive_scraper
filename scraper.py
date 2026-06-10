from playwright.sync_api import sync_playwright
import os

search_term = "IP Section" # Enter your search term here
search_in = "All Fields" # Available options (Headnote, Order, All Fields)

search_options_map = {
    "Headnote": "Hn",
    "Order": "Order",
    "All Fields": "All",
}

output_dir = "output"
sub_output_dir = os.path.join(output_dir, search_term)

os.makedirs(output_dir, exist_ok=True)
os.makedirs(sub_output_dir, exist_ok=True)

def save_html_file(file_name: str, html: str):
    with open(file_name, "w", encoding="utf-8") as f:
        f.write(html)

    print(file_name, "saved successfully")

def use_saved_login():


    with sync_playwright() as p:
        browser = p.firefox.launch(
            firefox_user_prefs={
                "dom.webdriver.enabled": False,
                "useAutomationExtension": False
            },
            # user_data_dir="browser_profile",
            headless=False
            
        )

        context = browser.new_context(
            storage_state="login_state.json",
            viewport={"width": 720, "height": 480}
        )

        page = context.new_page()
        page.goto("https://www.lawfinderlive.com/")

        textarea = page.locator("#MainContent_txtQuery")
        textarea.fill(search_term)

        search_in_option_id = "#MainContent_btnSearch" + search_options_map[search_in]
        page.locator(search_in_option_id).click()

        panel_heading = page.locator(".panel-heading")
        panel_heading = panel_heading.inner_text() if panel_heading else None

        if panel_heading is None:
            raise RuntimeError("Unable to extract document count, empty panel heading.")
        
        if not isinstance(panel_heading.split(), list):
            raise RuntimeError("Something unknown went wrong, empty heading")
        
        doc_count_str = panel_heading.split()[0]
        current_page = 1

        try:
            doc_count = int(doc_count_str)
        except ValueError as e:
            print(f"Received invalid document count: '{doc_count_str}'.\nError details: {e}")
            return
        
        print(f"Found total {doc_count} documents.")

        first_artical = page.locator(".list-group > :first-child")
        first_artical.click()

        while True:
            file_name = f"Page {current_page}.html"
            file_path = os.path.join(sub_output_dir, file_name)

            main_content = page.locator("#MainContent_divSel")

            for _ in range(1, 4):
                if main_content:
                    main_content_html = main_content.inner_html()
                    save_html_file(file_path, main_content_html)
                    break

                else:
                    page.reload()
            else:
                print(f"Failed to load content of page {current_page}.")

            if current_page < doc_count:
                current_page += 1

                page.mouse.wheel(0, 300)
                next_btn = page.locator("#MainContent_hyperlinkNext")

                if not next_btn:
                    print(f"All {current_page}/{doc_count} has been downloaded!")
                    context.close()
                    return
                    # raise RuntimeError("Next button was not found on the page.")

                next_btn.click()

            else:
                print(f"All {doc_count} has been downloaded!")
                context.close()
                return

use_saved_login()